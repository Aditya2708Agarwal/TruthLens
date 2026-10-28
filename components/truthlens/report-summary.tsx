import { CheckCircle2, CircleHelp, Files, XCircle } from "lucide-react";
import type { VerificationReport } from "@/lib/types";
import { reportMetrics, scoreDescription } from "@/lib/report-metrics";
import { ReliabilityScore } from "./reliability-score";
import { StatsCard } from "./stats-card";

export function ReportSummary({ report }: { report: VerificationReport }) {
  const metrics = reportMetrics(report.claims);
  return <section className="card p-5 sm:p-6">
    <div className="flex flex-col gap-6 2xl:flex-row 2xl:items-center">
      <div className="flex flex-1 flex-col items-start gap-5 sm:flex-row sm:items-center">
        <ReliabilityScore score={metrics.supportedShare}/>
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Overall assessment</p>
          <h2 className="mt-2 text-xl font-semibold">{metrics.uncertain ? `${metrics.supported} supported, ${metrics.contradicted} contradicted, ${metrics.uncertain} unresolved.` : report.assessment ?? "Illustrative verification report"}</h2>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-muted-foreground">{scoreDescription(metrics)}</p>
          <p className="mt-2 text-xs text-muted-foreground">Evidence coverage: {metrics.decided} of {metrics.total} claims received a decisive verdict.</p>
          <div className="mt-3 h-1.5 max-w-2xl overflow-hidden rounded-full bg-muted" role="progressbar" aria-label="Evidence coverage" aria-valuenow={metrics.decided} aria-valuemin={0} aria-valuemax={metrics.total}><div className="h-full rounded-full bg-primary" style={{ width: `${metrics.total ? (metrics.decided / metrics.total) * 100 : 0}%` }}/></div>
          {report.sourceScope && <p className="mt-2 max-w-2xl text-xs leading-5 text-muted-foreground">{report.sourceScope}</p>}
          {report.uncertaintyStatus && <p className="mt-2 max-w-2xl text-xs leading-5 text-muted-foreground">UQLM consistency signal: {report.uncertaintyStatus === "completed" && report.uncertaintyScore != null ? `${Math.round(report.uncertaintyScore * 100)}%` : report.uncertaintyStatus === "failed" ? "unavailable for this run" : "not configured"}. This is separate from the evidence score.</p>}
        </div>
      </div>
      <div className="grid min-w-0 flex-1 grid-cols-2 gap-3 sm:grid-cols-4 2xl:max-w-2xl">
        <StatsCard label="Supported" value={metrics.supported} icon={CheckCircle2} tone="success"/>
        <StatsCard label="Contradicted" value={metrics.contradicted} icon={XCircle} tone="danger"/>
        <StatsCard label="Uncertain" value={metrics.uncertain} icon={CircleHelp} tone="warning"/>
        <StatsCard label="Total claims" value={metrics.total} icon={Files}/>
      </div>
    </div>
  </section>;
}
