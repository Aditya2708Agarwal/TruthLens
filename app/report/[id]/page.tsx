import type { Metadata } from "next";
import { AppShell } from "@/components/truthlens/app-shell";
import { ReportLoader } from "@/components/truthlens/report-loader";
import { ReportWorkspace } from "@/components/truthlens/report-workspace";
import { mockReport } from "@/lib/mock-data";

export async function generateMetadata({ params }: { params: Promise<{ id: string }> }): Promise<Metadata> {
  const { id } = await params;
  const title = id === mockReport.id ? "Demo verification report" : "Verification report";
  const description = "Claim-level verdicts with retrieved evidence and a transparent reliability score.";
  return { title, description, openGraph: { title, description, images: [] }, twitter: { card: "summary", title, description, images: [] } };
}

export default async function ReportPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <AppShell title="Verification report" description={id === mockReport.id ? "Illustrative demo report" : `Analysis ${id}`}>
    {id === mockReport.id ? <ReportWorkspace report={mockReport}/> : <ReportLoader id={id}/>}
  </AppShell>;
}
