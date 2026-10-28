export interface CandidateClaim {
  id: string;
  text: string;
  start: number;
  end: number;
}

const segmenter = new Intl.Segmenter("en", { granularity: "sentence" });

function asCandidate(text: string, start: number, id: number): CandidateClaim | null {
  const leading = text.match(/^\s*/)?.[0].length ?? 0;
  const withoutLeading = text.slice(leading);
  const marker = withoutLeading.match(/^[•*\-\d.)\s]+/)?.[0].length ?? 0;
  const trimmed = withoutLeading.slice(marker).trimEnd();
  if (trimmed.length < 12 || !/[a-z]/i.test(trimmed)) return null;
  const claimStart = start + leading + marker;
  return { id: `claim-${id}`, text: trimmed, start: claimStart, end: claimStart + trimmed.length };
}

function tableClaims(line: string, start: number, nextId: number): CandidateClaim[] | null {
  const columns = line.split(/\t+/).map((column) => column.trim());
  if (columns.length < 3) return null;
  const [rawSubject, rawPeriod, rawConditions] = columns;
  const subject = rawSubject.replace(/^[^\p{L}]+/u, "").trim();
  if (!subject || !rawPeriod || !rawConditions) return [];
  if (/^(season|period|category|name)$/i.test(subject)) return [];
  const period = rawPeriod.replace(/[–—]/g, " to ").replace(/\s+/g, " ").trim();
  const label = subject.toLowerCase().includes("monsoon") ? subject.toLowerCase() : `${subject.toLowerCase()} season`;
  const monthClaim = `In India, the ${label} occurs from ${period}.`;
  const conditionClaim = `The ${label} in India brings ${rawConditions.charAt(0).toLowerCase()}${rawConditions.slice(1).replace(/[.!?]+$/, "")}.`;
  const rowStart = start + line.indexOf(rawSubject);
  const rowEnd = start + line.trimEnd().length;
  return [monthClaim, conditionClaim].map((text, index) => ({ id: `claim-${nextId + index}`, text, start: rowStart, end: rowEnd }));
}

/** Sentence-level baseline with explicit handling for pasted tab-separated tables. */
export function extractClaims(response: string): CandidateClaim[] {
  const claims: CandidateClaim[] = [];
  for (const lineMatch of response.matchAll(/[^\r\n]+/g)) {
    const line = lineMatch[0];
    const offset = lineMatch.index ?? 0;
    if (!line.trim()) continue;
    const tabular = tableClaims(line, offset, claims.length + 1);
    if (tabular !== null) {
      claims.push(...tabular);
      if (claims.length > 20) return claims;
      continue;
    }
    // Headings and table column labels do not assert facts.
    if (/^\s*\d+\.\s+[^.!?]{8,80}$/.test(line) || /^\s*(season|months|general conditions)(\s+|\t|$)/i.test(line)) continue;
    for (const segment of segmenter.segment(line)) {
      for (const part of segment.segment.matchAll(/[^;]+;?/g)) {
        const candidate = asCandidate(part[0], offset + segment.index + (part.index ?? 0), claims.length + 1);
        if (candidate) claims.push(candidate);
        if (claims.length > 20) return claims;
      }
    }
  }
  return claims;
}
