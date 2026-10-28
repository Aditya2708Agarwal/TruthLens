import type { Claim, ReportListItem, RetrievalSummary, VerificationMode, VerificationReport } from "../../lib/types";
import { reportMetrics, scoreDescription } from "../../lib/report-metrics";

export interface MlResult {
  claims: Claim[];
  corpusSize: number;
  retrieval?: RetrievalSummary;
  models: { embedding: string; nli: string };
}

export function makeReport(input: {
  id: string;
  question?: string;
  response: string;
  mode: VerificationMode;
  result: MlResult;
  uncertainty?: { status: "not_configured" | "completed" | "failed"; score: number | null };
}): VerificationReport {
  const metrics = reportMetrics(input.result.claims);
  const { supported, contradicted, uncertain, decided } = metrics;
  const verifiedResponse = input.result.claims
    .filter((claim) => claim.verdict !== "contradicted")
    .map((claim) => claim.verdict === "uncertain" ? `[Unverified] ${claim.text}` : claim.text)
    .join(" ");

  return {
    id: input.id,
    question: input.question,
    response: input.response,
    mode: input.mode,
    createdAt: new Date().toISOString(),
    reliabilityScore: metrics.supportedShare,
    scoreMethod: scoreDescription(metrics),
    assessment: decided ? `${supported} supported and ${contradicted} contradicted claims; ${uncertain} remain uncertain.` : "Not enough evidence to assess these claims.",
    verifiedResponse: verifiedResponse || "No claims could be retained as verified. Review the evidence before using this response.",
    sourceScope: sourceScope(input.result),
    retrieval: input.result.retrieval,
    modelInfo: input.result.models,
    uncertaintyStatus: input.uncertainty?.status ?? "not_configured",
    uncertaintyScore: input.uncertainty?.score ?? null,
    claims: input.result.claims,
  };
}

/** Recalculate the presentation score for reports saved before this scoring rule. */
export function currentReportScore(report: VerificationReport): VerificationReport {
  const metrics = reportMetrics(report.claims);
  return { ...report, reliabilityScore: metrics.supportedShare, scoreMethod: scoreDescription(metrics) };
}

/** Return only the fields needed by history; do not send full responses or evidence. */
export function summarizeReport(report: VerificationReport): ReportListItem {
  const metrics = reportMetrics(report.claims);
  const preview = report.response.replace(/\s+/g, " ").trim().slice(0, 180);
  return {
    id: report.id,
    title: report.question?.trim() || `${preview.slice(0, 90)}${preview.length > 90 ? "…" : ""}`,
    preview,
    createdAt: report.createdAt,
    mode: report.mode,
    supported: metrics.supported,
    contradicted: metrics.contradicted,
    uncertain: metrics.uncertain,
    total: metrics.total,
    supportedShare: metrics.supportedShare,
  };
}

function sourceScope(result: MlResult): string {
  const local = `${result.corpusSize} curated passages`;
  const retrieval = result.retrieval;
  if (!retrieval || retrieval.status === "not_configured") {
    return `Checked against ${local}. Live web search is not configured; claims outside this collection may remain uncertain.`;
  }
  if (retrieval.status === "not_needed") return `Checked against ${local}. All claims had a local evidence verdict, so web search was not needed.`;
  const web = `LangSearch searched ${retrieval.searchedClaims} unresolved claims and returned ${retrieval.webPages} pages`;
  const errors = retrieval.failedSearches ? ` ${retrieval.failedSearches} ${retrieval.failedSearches === 1 ? "search" : "searches"} failed; those claims may remain uncertain.` : "";
  return `Checked against ${local}. ${web}.${errors} Web results are evidence candidates, not independently verified facts.`;
}
