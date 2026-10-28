import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { AppShell } from "@/components/truthlens/app-shell";
import { ReportHistory } from "@/components/truthlens/report-history";

export default function Page() {
  return <AppShell
    title="Reports"
    description="Reopen your saved verification analyses."
    action={<Link href="/analyze" className="button button-primary h-10 px-4">Analyze a response <ArrowRight className="size-4"/></Link>}
  >
    <ReportHistory/>
  </AppShell>;
}
