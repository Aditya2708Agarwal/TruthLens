import { formatPercent } from "@/lib/utils";

export function ConfidenceBar({ value }: { value: number | null }) {
  return <div>
    <div className="mb-2 flex items-center justify-between text-xs">
      <span className="text-muted-foreground">NLI model confidence</span>
      <span className="font-semibold">{value == null ? "Not decisive" : formatPercent(value)}</span>
    </div>
    <div className="h-1.5 overflow-hidden rounded-full bg-muted">
      {value != null && <div className="h-full rounded-full bg-primary transition-all duration-500" style={{ width: `${value * 100}%` }}/>}</div>
  </div>;
}
