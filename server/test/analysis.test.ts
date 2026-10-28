import assert from "node:assert/strict";
import test from "node:test";
import { extractClaims } from "../src/claims";
import { currentReportScore, makeReport, summarizeReport } from "../src/report";
import { reportMetrics } from "../../lib/report-metrics";
import type { Claim } from "../../lib/types";

test("extracts input-specific statements with source positions", () => {
  const response = "BERT was introduced in 2018. The Transformer uses attention; it does not require recurrence.";
  const claims = extractClaims(response);
  assert.equal(claims.length, 3);
  assert.equal(claims[0].text, "BERT was introduced in 2018.");
  assert.equal(response.slice(claims[0].start, claims[0].end), claims[0].text);
});

test("report score and filtered response reflect verdicts", () => {
  const claims: Claim[] = [
    { id: "claim-1", text: "BERT was introduced in 2018.", verdict: "supported", confidence: 0.9, explanation: "Source supports it.", evidence: [] },
    { id: "claim-2", text: "BERT was introduced in 2020.", verdict: "contradicted", confidence: 0.8, explanation: "Source conflicts.", evidence: [] },
    { id: "claim-3", text: "BERT is the best model.", verdict: "uncertain", confidence: null, explanation: "No decisive source.", evidence: [] },
  ];
  const report = makeReport({ id: "report-test", response: claims.map((claim) => claim.text).join(" "), mode: "general", result: { claims, corpusSize: 6, models: { embedding: "test", nli: "test" } } });
  assert.equal(report.reliabilityScore, 33);
  assert.ok(report.verifiedResponse?.includes("[Unverified] BERT is the best model."));
  assert.ok(!report.verifiedResponse?.includes("BERT was introduced in 2020."));
});

test("one supported claim out of six scores 17 percent across all claims", () => {
  const claims: Claim[] = Array.from({ length: 6 }, (_, index) => ({
    id: `claim-${index + 1}`,
    text: `Statement ${index + 1}.`,
    verdict: index === 0 ? "supported" : "uncertain",
    confidence: index === 0 ? 0.9 : null,
    explanation: "Test evidence.",
    evidence: [],
  }));
  assert.equal(reportMetrics(claims).supportedShare, 17);
  const report = makeReport({ id: "partial", response: claims.map((claim) => claim.text).join(" "), mode: "general", result: { claims, corpusSize: 15, models: { embedding: "test", nli: "test" } } });
  assert.equal(report.reliabilityScore, 17);
  assert.match(report.scoreMethod ?? "", /1 of 6 claims/);
});

test("four supported claims out of six score 67 percent", () => {
  const claims: Claim[] = Array.from({ length: 6 }, (_, index) => ({
    id: `claim-${index + 1}`, text: `Statement ${index + 1}.`,
    verdict: index < 4 ? "supported" : "uncertain", confidence: index < 4 ? 0.9 : null,
    explanation: "Test evidence.", evidence: [],
  }));
  assert.equal(reportMetrics(claims).supportedShare, 67);
  const report = makeReport({ id: "partial", response: "Six statements.", mode: "general", result: { claims, corpusSize: 15, models: { embedding: "test", nli: "test" } } });
  assert.equal(report.reliabilityScore, 67);
  assert.match(report.scoreMethod ?? "", /2 claims remain unresolved/);
  const savedBeforeChange = { ...report, reliabilityScore: null, scoreMethod: "No whole-response score is shown." };
  assert.equal(currentReportScore(savedBeforeChange).reliabilityScore, 67);
});

test("complete evidence coverage permits a score", () => {
  const claims: Claim[] = [
    { id: "a", text: "A", verdict: "supported", confidence: 0.9, explanation: "", evidence: [] },
    { id: "b", text: "B", verdict: "contradicted", confidence: 0.9, explanation: "", evidence: [] },
  ];
  assert.equal(reportMetrics(claims).supportedShare, 50);
});

test("skips table headers and turns season rows into checkable statements", () => {
  const response = "2. Seasonal weather variations\n\nIndia experiences four main weather seasons:\n\nSeason\tMonths\tGeneral conditions\n❄️ Winter\tDecember–February\tCold in northern India, relatively mild in southern India";
  const claims = extractClaims(response);
  assert.equal(claims.length, 3);
  assert.equal(claims[0].text, "India experiences four main weather seasons:");
  assert.match(claims[1].text, /winter season occurs from December to February/);
  assert.match(claims[2].text, /cold in northern India/);
  assert.ok(response.slice(claims[1].start, claims[1].end).includes("Winter"));
});

test("does not display a zero reliability score when all claims lack evidence", () => {
  const claim: Claim = { id: "claim-1", text: "Unknown claim.", verdict: "uncertain", confidence: null, explanation: "No evidence.", evidence: [] };
  const report = makeReport({ id: "unknown", response: claim.text, mode: "general", result: { claims: [claim], corpusSize: 0, models: { embedding: "test", nli: "test" } } });
  assert.equal(report.reliabilityScore, null);
  assert.match(report.assessment ?? "", /Not enough evidence/);
});

test("report identifies live retrieval and partial failures", () => {
  const claim: Claim = { id: "claim-1", text: "A sourced claim.", verdict: "uncertain", confidence: null, explanation: "No decisive evidence.", evidence: [] };
  const report = makeReport({ id: "web-test", response: claim.text, mode: "general", result: {
    claims: [claim], corpusSize: 15, models: { embedding: "test", nli: "test" },
    retrieval: { provider: "langsearch", status: "partial", searchedClaims: 2, failedSearches: 1, webPages: 3 },
  } });
  assert.match(report.sourceScope ?? "", /LangSearch searched 2 unresolved claims/);
  assert.match(report.sourceScope ?? "", /1 search failed/);
  assert.equal(report.retrieval?.status, "partial");
});

test("history summary includes counts and omits response evidence", () => {
  const claims: Claim[] = [
    { id: "a", text: "A claim.", verdict: "supported", confidence: 0.9, explanation: "Source supports it.", evidence: [] },
    { id: "b", text: "Another claim.", verdict: "uncertain", confidence: null, explanation: "No decisive source.", evidence: [] },
  ];
  const report = makeReport({ id: "history-test", question: "What is true?", response: "A claim. Another claim.", mode: "general", result: { claims, corpusSize: 15, models: { embedding: "test", nli: "test" } } });
  const summary = summarizeReport(report);
  assert.equal(summary.title, "What is true?");
  assert.equal(summary.supportedShare, 50);
  assert.equal(summary.uncertain, 1);
  assert.ok(!("claims" in summary));
  assert.ok(!("evidence" in summary));
});
