"use client";

import Link from "next/link";
import { BarChart3, ChevronLeft, FileSearch, Files, GitCompareArrows, Menu, Moon, Settings, ShieldCheck, Sun, X } from "lucide-react";
import { usePathname } from "next/navigation";
import { useState } from "react";

const links = [
  { href: "/dashboard", label: "Dashboard", icon: BarChart3 },
  { href: "/analyze", label: "Analyze", icon: FileSearch },
  { href: "/reports", label: "Reports", icon: Files },
  { href: "/compare", label: "Compare", icon: GitCompareArrows },
  { href: "/sources", label: "Sources", icon: Files },
  { href: "/settings", label: "Settings", icon: Settings },
];

export function AppSidebar() {
  const path = usePathname();
  const [open, setOpen] = useState(false);
  const toggle = () => {
    const next = !document.documentElement.classList.contains("dark");
    document.documentElement.classList.toggle("dark", next);
    localStorage.setItem("truthlens-theme", next ? "dark" : "light");
  };

  return <>
    <div className="fixed inset-x-0 top-0 z-50 flex h-16 items-center justify-between border-b border-border bg-card px-4 lg:hidden">
      <Link href="/" className="flex items-center gap-2 font-semibold"><span className="grid size-8 place-items-center rounded-lg bg-primary text-white"><ShieldCheck className="size-4"/></span>TruthLens AI</Link>
      <button onClick={() => setOpen(!open)} aria-label="Toggle menu" className="grid size-9 place-items-center rounded-lg border border-border">{open ? <X className="size-4"/> : <Menu className="size-4"/>}</button>
    </div>
    {open && <button className="fixed inset-0 z-40 bg-slate-950/45 lg:hidden" aria-label="Close menu" onClick={() => setOpen(false)}/>}
    <aside className={`fixed inset-y-0 left-0 z-50 flex w-64 flex-col border-r border-border bg-card p-4 transition-transform duration-200 lg:translate-x-0 ${open ? "translate-x-0" : "-translate-x-full"}`}>
      <div className="flex h-12 items-center justify-between">
        <Link href="/" className="flex items-center gap-2.5 font-semibold"><span className="grid size-8 place-items-center rounded-lg bg-primary text-white"><ShieldCheck className="size-4.5"/></span>TruthLens <span className="text-primary">AI</span></Link>
        <button className="grid size-8 place-items-center lg:hidden" onClick={() => setOpen(false)} aria-label="Close menu"><ChevronLeft className="size-4"/></button>
      </div>
      <nav className="mt-8 space-y-1">{links.map(({ href, label, icon: Icon }) => {
        const active = path === href || (href === "/reports" && path.startsWith("/report"));
        return <Link onClick={() => setOpen(false)} key={href} href={href} className={`flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition ${active ? "bg-primary/10 text-primary" : "text-muted-foreground hover:bg-muted hover:text-foreground"}`}><Icon className="size-4"/>{label}</Link>;
      })}</nav>
      <div className="mt-auto">
        <div className="rounded-xl border border-border bg-muted/50 p-3"><p className="text-xs font-semibold">Verification scope</p><p className="mt-1 text-xs leading-5 text-muted-foreground">Curated evidence first; unresolved claims use live web search when configured.</p></div>
        <button onClick={toggle} className="mt-3 flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-muted-foreground hover:bg-muted hover:text-foreground"><Sun className="hidden size-4 dark:block"/><Moon className="size-4 dark:hidden"/>Toggle theme</button>
      </div>
    </aside>
  </>;
}
