"use client";

import { AlertCircle, ArrowRight, Eraser, FileText, LoaderCircle, Sparkles } from "lucide-react";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { Skeleton } from "@/components/ui/skeleton";
import { exampleQuestion, exampleResponse } from "@/lib/mock-data";
import type { VerificationMode } from "@/lib/types";

const MAX = 12000;

export function AnalyzeForm() {
  const router = useRouter();
  const [question, setQuestion] = useState("");
  const [response, setResponse] = useState("");
  const [mode, setMode] = useState<VerificationMode>("general");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function useExample() { setQuestion(exampleQuestion); setResponse(exampleResponse); setError(""); }
  function clear() { setQuestion(""); setResponse(""); setError(""); }

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    if (response.trim().length < 40) {
      setError("Add a response of at least 40 characters so there is enough context to check.");
      return;
    }
    setError("");
    setLoading(true);
    try {
      const result = await fetch("/api/analyses", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ question: question.trim() || undefined, response: response.trim(), mode }),
      });
      const data = await result.json();
      if (!result.ok) throw new Error(data.error ?? "Analysis failed. Please try again.");
      router.push(`/report/${data.id}`);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Analysis failed. Please try again.");
      setLoading(false);
    }
  }

  return <div className="grid gap-6 xl:grid-cols-[minmax(0,1fr)_340px]">
    <form onSubmit={submit} className="card overflow-hidden">
      <div className="border-b border-border p-5 sm:p-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
          <div><h2 className="font-semibold">Response to verify</h2><p className="mt-1 text-sm text-muted-foreground">Claims are checked against curated evidence, then unresolved claims are searched on the web when LangSearch is configured.</p></div>
          <div className="flex gap-2">
            <button type="button" onClick={useExample} disabled={loading} className="button button-secondary h-9 px-3 disabled:opacity-40"><Sparkles className="size-3.5"/>Use example</button>
            <button type="button" onClick={clear} disabled={loading || (!response && !question)} className="button button-secondary h-9 px-3 disabled:opacity-40"><Eraser className="size-3.5"/><span className="sr-only sm:not-sr-only">Clear</span></button>
          </div>
        </div>
      </div>
      <div className="space-y-6 p-5 sm:p-6">
        <label className="block"><span className="mb-2 block text-sm font-medium">Original Question <span className="font-normal text-muted-foreground">(optional)</span></span><input disabled={loading} value={question} maxLength={2000} onChange={(event) => setQuestion(event.target.value)} placeholder="What question was the AI answering?" className="h-11 w-full rounded-lg border border-border bg-background px-3 text-sm placeholder:text-muted-foreground/70 focus:border-primary focus:ring-2 focus:ring-primary/10"/></label>
        <label className="block"><span className="mb-2 block text-sm font-medium">AI Generated Response <span className="text-danger">*</span></span><textarea disabled={loading} value={response} maxLength={MAX} onChange={(event) => { setResponse(event.target.value); if (error) setError(""); }} placeholder="Paste the full AI-generated answer here…" className="min-h-64 w-full resize-y rounded-lg border border-border bg-background p-4 text-sm leading-6 placeholder:text-muted-foreground/70 focus:border-primary focus:ring-2 focus:ring-primary/10"/><span className="mt-1.5 block text-right text-xs text-muted-foreground">{response.length.toLocaleString()} / {MAX.toLocaleString()} characters</span></label>
        <label className="block"><span className="mb-2 block text-sm font-medium">Verification Mode</span><select disabled={loading} value={mode} onChange={(event) => setMode(event.target.value as VerificationMode)} className="h-11 w-full rounded-lg border border-border bg-background px-3 text-sm"><option value="general">General Verification</option><option value="academic">Research / Academic</option><option value="uploaded" disabled>Uploaded Sources (coming later)</option></select><p className="mt-1.5 text-xs text-muted-foreground">Research / Academic searches selected scholarly domains and the local research collection. When live search is enabled, unresolved claim text is sent to LangSearch.</p></label>
        {error && <div role="alert" className="flex items-start gap-2 rounded-lg border border-danger/20 bg-danger/5 p-3 text-sm text-danger"><AlertCircle className="mt-0.5 size-4 shrink-0"/>{error}</div>}
        <button disabled={response.trim().length < 40 || loading} className="button button-primary h-12 w-full disabled:cursor-not-allowed disabled:opacity-45" type="submit">{loading ? <><LoaderCircle className="size-4 animate-spin"/>Retrieving evidence and checking claims…</> : <>Analyze Response <ArrowRight className="size-4"/></>}</button>
      </div>
    </form>
    <aside className="space-y-4">{loading ? <AnalysisSkeleton/> : <><div className="card p-5"><div className="flex items-center gap-2 font-semibold"><FileText className="size-4 text-primary"/>What you’ll receive</div><ul className="mt-4 space-y-3 text-sm text-muted-foreground">{["Extracted statement-level claims", "Source passages and NLI verdicts", "A response with contradicted claims removed", "A transparent supported-claim score"].map((item) => <li className="flex gap-2" key={item}><span className="mt-2 size-1.5 shrink-0 rounded-full bg-primary"/>{item}</li>)}</ul></div><div className="rounded-xl border border-primary/15 bg-primary/5 p-5"><p className="text-sm font-semibold text-primary">Evidence scope</p><p className="mt-2 text-sm leading-6 text-muted-foreground">Curated passages are checked first. If a claim remains unresolved, configured LangSearch retrieves live source text. Missing or inconclusive evidence stays uncertain.</p></div></>}</aside>
  </div>;
}

function AnalysisSkeleton() {
  return <div className="card p-5"><div className="flex items-center gap-2 text-sm font-semibold"><LoaderCircle className="size-4 animate-spin text-primary"/>Checking evidence</div><div className="mt-5 space-y-4"><Skeleton className="h-4 w-4/5"/><Skeleton className="h-20 w-full"/><Skeleton className="h-20 w-full"/><Skeleton className="h-4 w-2/3"/></div></div>;
}
