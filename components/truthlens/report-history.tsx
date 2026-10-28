"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, CircleHelp, FileSearch, Files, RefreshCw, Search, XCircle } from "lucide-react";
import type { ReportListItem } from "@/lib/types";
import { Skeleton } from "@/components/ui/skeleton";

interface HistoryPage { items: ReportListItem[]; hasMore: boolean; nextOffset: number }
const PAGE_SIZE = 20;

async function fetchHistoryPage(offset: number, signal?: AbortSignal): Promise<HistoryPage> {
  const response = await fetch(`/api/analyses?limit=${PAGE_SIZE}&offset=${offset}`, { signal });
  const payload = await response.json() as HistoryPage & { error?: string };
  if (!response.ok) throw new Error(payload.error ?? "Could not load report history.");
  if (!Array.isArray(payload.items)) throw new Error("Report history returned an invalid response.");
  return payload;
}

function errorMessage(cause: unknown): string {
  return cause instanceof Error ? cause.message : "Could not load report history.";
}

export function ReportHistory() {
  const [reports, setReports] = useState<ReportListItem[]>([]);
  const [nextOffset, setNextOffset] = useState(0);
  const [hasMore, setHasMore] = useState(false);
  const [loading, setLoading] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");
  const [reviewOnly, setReviewOnly] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    void fetchHistoryPage(0, controller.signal)
      .then((payload) => {
        setReports(payload.items);
        setNextOffset(payload.nextOffset);
        setHasMore(payload.hasMore);
      })
      .catch((cause: unknown) => { if (!controller.signal.aborted) setError(errorMessage(cause)); })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, []);

  function retryFirst() {
    setLoading(true);
    setError("");
    void fetchHistoryPage(0)
      .then((payload) => { setReports(payload.items); setNextOffset(payload.nextOffset); setHasMore(payload.hasMore); })
      .catch((cause: unknown) => setError(errorMessage(cause)))
      .finally(() => setLoading(false));
  }
  function loadMoreReports() {
    setLoadingMore(true);
    setError("");
    void fetchHistoryPage(nextOffset)
      .then((payload) => { setReports((current) => [...current, ...payload.items]); setNextOffset(payload.nextOffset); setHasMore(payload.hasMore); })
      .catch((cause: unknown) => setError(errorMessage(cause)))
      .finally(() => setLoadingMore(false));
  }

  const filtered = reports.filter((report) => {
    const matchesText = `${report.title} ${report.preview}`.toLowerCase().includes(query.trim().toLowerCase());
    return matchesText && (!reviewOnly || report.uncertain > 0 || report.contradicted > 0);
  });

  if (loading) return <div className="space-y-4" aria-label="Loading reports"><Skeleton className="h-11 w-full max-w-md"/><Skeleton className="h-36 w-full"/><Skeleton className="h-36 w-full"/><Skeleton className="h-36 w-full"/></div>;
  if (error && reports.length === 0) return <div role="alert" className="card mx-auto max-w-xl p-8 text-center"><Files className="mx-auto size-8 text-muted-foreground"/><h2 className="mt-4 text-lg font-semibold">Report history is unavailable</h2><p className="mt-2 text-sm text-muted-foreground">{error}</p><button onClick={retryFirst} className="button button-secondary mt-5 h-10 px-4"><RefreshCw className="size-4"/>Try again</button></div>;
  if (reports.length === 0) return <div className="card mx-auto max-w-xl p-8 text-center"><FileSearch className="mx-auto size-8 text-primary"/><h2 className="mt-4 text-lg font-semibold">No reports yet</h2><p className="mt-2 text-sm text-muted-foreground">Analyze an AI response to create your first saved verification report.</p><Link href="/analyze" className="button button-primary mt-5 h-10 px-4">Analyze a response <ArrowRight className="size-4"/></Link></div>;

  return <div className="space-y-5">
    <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
      <p className="text-sm text-muted-foreground">{reports.length} recent {reports.length === 1 ? "report" : "reports"} loaded</p>
      <div className="flex flex-col gap-2 sm:flex-row">
        <label className="relative"><Search className="pointer-events-none absolute left-3 top-3 size-4 text-muted-foreground"/><span className="sr-only">Search loaded reports</span><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search loaded reports" className="h-10 w-full rounded-lg border border-border bg-card pl-9 pr-3 text-sm sm:w-60"/></label>
        <label className="flex h-10 items-center gap-2 rounded-lg border border-border bg-card px-3 text-sm"><input type="checkbox" checked={reviewOnly} onChange={(event) => setReviewOnly(event.target.checked)} className="accent-primary"/>Needs review</label>
      </div>
    </div>
    {filtered.length ? <div className="space-y-3">{filtered.map((report) => <HistoryCard key={report.id} report={report}/>)}</div> : <div className="card p-8 text-center text-sm text-muted-foreground">No loaded reports match this search or filter.</div>}
    {error && <p role="alert" className="text-sm text-danger">{error} <button onClick={loadMoreReports} className="font-semibold underline">Retry</button></p>}
    {hasMore && <div className="text-center"><button disabled={loadingMore} onClick={loadMoreReports} className="button button-secondary h-10 px-5 disabled:opacity-50">{loadingMore ? "Loading…" : "Load more reports"}</button></div>}
  </div>;
}

function HistoryCard({ report }: { report: ReportListItem }) {
  const date = new Date(report.createdAt);
  const dateText = Number.isNaN(date.getTime()) ? "Date unavailable" : new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", year: "numeric", hour: "numeric", minute: "2-digit" }).format(date);
  return <article className="card p-5 sm:p-6">
    <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
      <div className="min-w-0"><div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground"><span>{dateText}</span><span aria-hidden="true">·</span><span>{report.mode === "academic" ? "Research / Academic" : "General verification"}</span></div><h2 className="mt-2 break-words text-base font-semibold">{report.title}</h2><p className="mt-2 line-clamp-2 text-sm leading-6 text-muted-foreground">{report.preview}</p></div>
      <div className="flex shrink-0 items-center gap-3 sm:flex-col sm:items-end"><span className="text-xl font-semibold text-success">{report.supportedShare === null ? "—" : `${report.supportedShare}%`}</span><span className="text-xs text-muted-foreground">supported share</span></div>
    </div>
    <div className="mt-4 flex flex-wrap items-center gap-3 border-t border-border pt-4 text-xs text-muted-foreground"><span className="text-success">{report.supported} supported</span><span className="inline-flex items-center gap-1 text-danger"><XCircle className="size-3.5"/>{report.contradicted} contradicted</span><span className="inline-flex items-center gap-1 text-warning"><CircleHelp className="size-3.5"/>{report.uncertain} uncertain</span><span>{report.total} total claims</span><Link href={`/report/${report.id}`} className="ml-auto inline-flex items-center gap-1 font-semibold text-primary hover:underline">Open report <ArrowRight className="size-3.5"/></Link></div>
  </article>;
}
