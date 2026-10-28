import type { Claim } from "./types";

export function reportMetrics(claims: Claim[]) {
  const supported = claims.filter((claim) => claim.verdict === "supported").length;
  const contradicted = claims.filter((claim) => claim.verdict === "contradicted").length;
  const uncertain = claims.filter((claim) => claim.verdict === "uncertain").length;
  const total = claims.length;
  const decided = supported + contradicted;
  // Count unresolved claims in the denominator, but never imply they were contradicted.
  // With no decisive verdicts, a number would imply evidence we do not have.
  const supportedShare = decided > 0 ? Math.round((supported / total) * 100) : null;
  return { supported, contradicted, uncertain, total, decided, supportedShare };
}

export function scoreDescription(metrics: ReturnType<typeof reportMetrics>): string {
  if (metrics.decided === 0) return `No claims have a decisive evidence verdict yet. ${metrics.uncertain} remain unresolved, so a supported share cannot be calculated.`;
  const unresolved = metrics.uncertain
    ? ` ${metrics.uncertain} ${metrics.uncertain === 1 ? "claim remains" : "claims remain"} unresolved; unresolved does not mean contradicted.`
    : " Every claim has a decisive verdict.";
  return `${metrics.supported} of ${metrics.total} claims are supported by available evidence (${metrics.supportedShare}% supported).${unresolved} This is not the probability that the answer is true.`;
}
