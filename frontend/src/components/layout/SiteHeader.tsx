"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Bot, ChevronDown, Menu, Shield, X } from "lucide-react";
import { useState } from "react";
import { cn } from "@/lib/utils";

export const PUBLIC_NAV_ITEMS = [
  { label: "Home", href: "/" },
  { label: "National Dashboard", href: "/dashboard" },
  { label: "States & UTs", href: "/states" },
  { label: "Departments", href: "/departments" },
  { label: "Schemes", href: "/schemes" },
  { label: "Projects", href: "/projects" },
  { label: "Fund Tracker", href: "/fund-tracker" },
  { label: "Expenditure Tracker", href: "/expenditure-tracker" },
  { label: "Contractors", href: "/contractors" },
  { label: "Project Progress", href: "/progress" },
  { label: "Analytics", href: "/analytics" },
  { label: "India Map", href: "/map" },
  { label: "Documents & Reports", href: "/documents" },
  { label: "Data Sources", href: "/data-sources" },
  { label: "Data Coverage", href: "/data-coverage" },
  { label: "Citizen Feedback", href: "/feedback" },
  { label: "About JAN NIDHI", href: "/about" },
];

const PRIMARY_LINKS = PUBLIC_NAV_ITEMS.slice(0, 7);
const MORE_LINKS = PUBLIC_NAV_ITEMS.slice(7);

export function SiteHeader() {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [moreOpen, setMoreOpen] = useState(false);

  return (
    <header className="sticky top-0 z-40 border-b border-slate-200 bg-white/95 backdrop-blur">
      {/* Top civic banner */}
      <div className="bg-navy-900 px-4 py-1.5 text-xs text-slate-200">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-2">
          <span>
            JAN NIDHI — Independent National Public Transparency &amp; Fund Accountability Platform
            (All India)
          </span>
          <div className="flex items-center gap-4">
            <Link
              href="/assistant"
              className="inline-flex items-center gap-1 text-amber-300 hover:text-amber-200"
            >
              <Bot className="h-3.5 w-3.5" />
              JAN NIDHI AI (EN / हिंदी)
            </Link>
            <Link
              href="/admin"
              className="inline-flex items-center gap-1 text-slate-300 hover:text-white"
            >
              <Shield className="h-3.5 w-3.5" />
              Admin Portal
            </Link>
          </div>
        </div>
      </div>

      {/* Main Nav */}
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 py-3">
        <Link href="/" className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-navy-800 font-bold text-white shadow-sm">
            JN
          </div>
          <div>
            <div className="text-base font-bold tracking-tight text-navy-900">JAN NIDHI</div>
            <div className="text-[11px] font-medium text-amber-700">
              Every Rupee Accounted For. Every Project Visible.
            </div>
          </div>
        </Link>

        <nav className="hidden items-center gap-1 lg:flex" aria-label="Public Citizen Navigation">
          {PRIMARY_LINKS.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "rounded-md px-2.5 py-1.5 text-xs font-medium transition-colors",
                pathname === item.href
                  ? "bg-navy-800 text-white"
                  : "text-slate-700 hover:bg-slate-100 hover:text-navy-900",
              )}
            >
              {item.label}
            </Link>
          ))}

          <div className="relative">
            <button
              type="button"
              onClick={() => setMoreOpen((v) => !v)}
              className="inline-flex items-center gap-1 rounded-md px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-100"
            >
              More Modules <ChevronDown className="h-3.5 w-3.5" />
            </button>
            {moreOpen && (
              <div
                onMouseLeave={() => setMoreOpen(false)}
                className="absolute right-0 mt-1 w-56 rounded-xl border border-slate-200 bg-white p-1.5 shadow-lg"
              >
                {MORE_LINKS.map((item) => (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={() => setMoreOpen(false)}
                    className={cn(
                      "block rounded-lg px-3 py-2 text-xs font-medium",
                      pathname === item.href
                        ? "bg-navy-50 text-navy-900"
                        : "text-slate-700 hover:bg-slate-50",
                    )}
                  >
                    {item.label}
                  </Link>
                ))}
              </div>
            )}
          </div>
        </nav>

        <div className="flex items-center gap-2 lg:hidden">
          <button
            type="button"
            aria-label="Toggle navigation menu"
            onClick={() => setMobileOpen((v) => !v)}
            className="rounded-lg border border-slate-200 p-2 text-slate-700"
          >
            {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>
      </div>

      {mobileOpen && (
        <div className="border-t border-slate-200 bg-white px-4 py-3 lg:hidden">
          <div className="grid grid-cols-2 gap-1.5">
            {PUBLIC_NAV_ITEMS.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                onClick={() => setMobileOpen(false)}
                className={cn(
                  "rounded-md px-2.5 py-2 text-xs font-medium",
                  pathname === item.href
                    ? "bg-navy-800 text-white"
                    : "bg-slate-50 text-slate-700 hover:bg-slate-100",
                )}
              >
                {item.label}
              </Link>
            ))}
          </div>
        </div>
      )}
    </header>
  );
}
