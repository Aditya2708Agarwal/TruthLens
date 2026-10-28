"use client";

import Link from "next/link";
import { AlertCircle, ArrowLeft, LoaderCircle } from "lucide-react";
import { useEffect, useState } from "react";
import type { VerificationReport } from "@/lib/types";
import { ReportWorkspace } from "./report-workspace";

export function ReportLoader({ id }: { id: string }) {
  const [report, setReport] = useState<VerificationReport | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    const controller = new AbortController();
    fetch(`/api/analyses/${id}`, { signal: controller.signal })
      .then(async (response) => {
        const data = await response.json();
        if (!response.ok) throw new Error(data.error ?? "Could not load the report.");
        setReport(data as VerificationReport);
      })
      .catch((cause) => { if (!controller.signal.aborted) setError(cause instanceof Error ? cause.message : "Could not load the report."); });
    return () => controller.abort();
  }, [id]);

  if (error) return <div role="alert" className="card mx-auto max-w-xl p-6"><AlertCircle className="size-6 text-danger"/><h2 className="mt-3 font-semibold">Report unavailable</h2><p className="mt-2 text-sm text-muted-foreground">{error}</p><Link href="/analyze" className="button button-secondary mt-5 h-10 px-4"><ArrowLeft className="size-4"/>New analysis</Link></div>;
  if (!report) return <div className="card flex items-center gap-3 p-6 text-sm text-muted-foreground"><LoaderCircle className="size-4 animate-spin text-primary"/>Loading verification report…</div>;
  return <ReportWorkspace report={report}/>;
}
