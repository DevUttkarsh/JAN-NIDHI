"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  ArrowRight,
  Bot,
  Building2,
  Database,
  FileText,
  Landmark,
  MapPin,
  Search,
  ShieldCheck,
} from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { apiFetch } from "@/lib/api";
import { formatDate, formatINR, formatStatusLabel } from "@/lib/utils";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

interface DashboardOverview {
  total_allocated: string | number;
  total_sanctioned: string | number;
  total_released: string | number;
  total_recorded_expenditure: string | number;
  unspent_released_funds: string | number | null;
  unspent_calculable: boolean;
  unspent_note: string;
  integrated_projects_count: number;
  integrated_departments_count: number;
  integrated_states_uts_count: number;
  total_states_uts_count: number;
  connected_sources_count: number;
  total_sources_count: number;
  last_sync_at: string | null;
  data_freshness_label: string;
  state_comparison: Array<{
    state_name: string;
    state_code: string;
    released: number;
    expenditure: number;
  }>;
  recent_projects: Array<{
    id: string;
    project_code: string;
    name: string;
    state_name: string;
    department_name: string;
    status: string;
    released: number;
    expenditure: number;
    official_physical_progress_pct: number | null;
    last_synced_at: string | null;
  }>;
}

export default function HomePage() {
  const router = useRouter();
  const [searchQuery, setSearchQuery] = useState("");

  const { data, isLoading, isError, error } = useQuery({
    queryKey: ["dashboard-overview"],
    queryFn: () => apiFetch<DashboardOverview>("/dashboard/overview"),
  });

  function handleSearch(e: React.FormEvent) {
    e.preventDefault();
    const q = searchQuery.trim();
    router.push(q ? `/projects?search=${encodeURIComponent(q)}` : "/projects");
  }

  return (
    <div>
      {/* Hero Section */}
      <section className="bg-gradient-to-br from-navy-900 via-navy-800 to-navy-700 text-white">
        <div className="mx-auto max-w-7xl px-4 py-14">
          <div className="grid gap-10 lg:grid-cols-12 lg:items-center">
            <div className="lg:col-span-7">
              <div className="inline-flex items-center gap-2 rounded-full border border-amber-400/30 bg-amber-500/10 px-3 py-1 text-xs font-medium text-amber-300">
                <ShieldCheck className="h-3.5 w-3.5" />
                Independent Public Transparency Platform · All India Coverage
              </div>
              <h1 className="mt-4 text-3xl font-extrabold tracking-tight sm:text-5xl">JAN NIDHI</h1>
              <p className="mt-2 text-lg font-semibold text-amber-300">
                Every Rupee Accounted For. Every Project Visible.
              </p>
              <p className="mt-4 max-w-2xl text-sm leading-relaxed text-slate-200 sm:text-base">
                Access, compare, and monitor publicly available government allocations, sanctions,
                fund releases, officially recorded expenditure, contractors, and physical work
                progress across Central, State/UT, District, Municipal, and Panchayati Raj levels.
              </p>

              <form onSubmit={handleSearch} className="mt-6 flex max-w-xl gap-2">
                <div className="relative flex-1">
                  <Search className="absolute left-3 top-3 h-4 w-4 text-slate-400" />
                  <Input
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    placeholder="Search projects, codes (e.g. JN-OD-2025-001), or keywords..."
                    className="h-11 border-0 bg-white pl-9 text-slate-900"
                  />
                </div>
                <Button type="submit" variant="secondary" size="lg">
                  Search Projects
                </Button>
              </form>

              <div className="mt-6 flex flex-wrap gap-3">
                <Link href="/dashboard">
                  <Button
                    variant="outline"
                    className="border-white/30 bg-white/10 text-white hover:bg-white/20"
                  >
                    National Dashboard <ArrowRight className="h-4 w-4" />
                  </Button>
                </Link>
                <Link href="/states">
                  <Button
                    variant="outline"
                    className="border-white/30 bg-white/10 text-white hover:bg-white/20"
                  >
                    Explore 28 States &amp; 8 UTs
                  </Button>
                </Link>
                <Link href="/assistant">
                  <Button
                    variant="outline"
                    className="border-amber-400/40 bg-amber-500/20 text-amber-100 hover:bg-amber-500/30"
                  >
                    <Bot className="h-4 w-4" /> Ask JAN NIDHI AI
                  </Button>
                </Link>
              </div>
            </div>

            {/* Operational Principle Box */}
            <div className="lg:col-span-5">
              <Card className="border-white/15 bg-white/10 text-white backdrop-blur">
                <CardHeader>
                  <CardTitle className="text-amber-300">
                    Transparency &amp; Integrity Standard
                  </CardTitle>
                  <CardDescription className="text-slate-200">
                    Strict separation between official monitoring and treasury operations
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-2.5 text-xs text-slate-200">
                  <p>• Preserves original government source IDs, URLs, and sync timestamps.</p>
                  <p>
                    • Separates Allocated, Sanctioned, Released, Expenditure, and Unspent Balance.
                  </p>
                  <p>
                    • Tracks official physical completion independently from financial utilization.
                  </p>
                  <p>
                    • Marks unavailable state/local feeds transparently as &ldquo;Not
                    integrated&rdquo;.
                  </p>
                  <p>
                    • Does NOT allocate, sanction, release, transfer, or modify official records.
                  </p>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </section>

      {/* National Overview KPIs */}
      <section className="mx-auto max-w-7xl px-4 py-10">
        {isError && (
          <div className="mb-6 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-xs text-rose-800 dark:border-rose-800 dark:bg-rose-950 dark:text-rose-200">
            <strong>Unable to load live data:</strong>{" "}
            {error instanceof Error ? error.message : "Backend API request failed."}
          </div>
        )}
        <div className="mb-5 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-xl font-bold text-navy-900">National Financial Overview</h2>
            <p className="text-xs text-slate-500">
              Database-driven totals from connected sources ·{" "}
              {data?.last_sync_at
                ? `Last synced: ${formatDate(data.last_sync_at)}`
                : "Sync status active"}
            </p>
          </div>
          <Link
            href="/data-coverage"
            className="text-xs font-semibold text-navy-700 hover:underline"
          >
            View Data Coverage Matrix →
          </Link>
        </div>

        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Card>
            <CardHeader>
              <CardDescription>Total Sanctioned Funds</CardDescription>
              <CardTitle className="text-2xl text-navy-900">
                {isLoading ? "Loading..." : formatINR(data?.total_sanctioned)}
              </CardTitle>
            </CardHeader>
            <CardContent className="text-xs text-slate-500">
              Allocated: {isLoading ? "..." : formatINR(data?.total_allocated)}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardDescription>Total Funds Released</CardDescription>
              <CardTitle className="text-2xl text-navy-900">
                {isLoading ? "Loading..." : formatINR(data?.total_released)}
              </CardTitle>
            </CardHeader>
            <CardContent className="text-xs text-slate-500">
              Actual disbursement releases recorded
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardDescription>Total Recorded Expenditure</CardDescription>
              <CardTitle className="text-2xl text-emerald-700">
                {isLoading ? "Loading..." : formatINR(data?.total_recorded_expenditure)}
              </CardTitle>
            </CardHeader>
            <CardContent className="text-xs text-slate-500">
              {data?.unspent_calculable
                ? `Unspent balance: ${formatINR(data.unspent_released_funds)}`
                : "Unspent balance shown only where reconcilable"}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardDescription>Platform Coverage</CardDescription>
              <CardTitle className="text-2xl text-amber-700">
                {data
                  ? `${data.integrated_states_uts_count} / ${data.total_states_uts_count} States & UTs`
                  : "..."}
              </CardTitle>
            </CardHeader>
            <CardContent className="text-xs text-slate-500">
              {data
                ? `${data.integrated_projects_count} projects · ${data.connected_sources_count}/${data.total_sources_count} sources connected`
                : "Loading coverage..."}
            </CardContent>
          </Card>
        </div>
      </section>

      {/* Featured Analytics + Quick Navigation */}
      <section className="mx-auto max-w-7xl px-4 pb-10">
        <div className="grid gap-6 lg:grid-cols-12">
          <Card className="lg:col-span-7">
            <CardHeader>
              <CardTitle>State-wise Fund Release vs. Recorded Expenditure</CardTitle>
              <CardDescription>
                Integrated States &amp; UTs only (non-integrated regions excluded from totals)
              </CardDescription>
            </CardHeader>
            <CardContent className="h-72">
              {data && data.state_comparison.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.state_comparison}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="state_code" tick={{ fontSize: 12 }} />
                    <YAxis
                      tickFormatter={(v) => `₹${(v / 1e7).toFixed(0)}Cr`}
                      tick={{ fontSize: 11 }}
                    />
                    <Tooltip formatter={(val: number) => formatINR(val)} />
                    <Bar dataKey="released" name="Released" fill="#0f2942" radius={[4, 4, 0, 0]} />
                    <Bar
                      dataKey="expenditure"
                      name="Expenditure"
                      fill="#15803d"
                      radius={[4, 4, 0, 0]}
                    />
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <div className="flex h-full items-center justify-center text-sm text-slate-500">
                  Loading chart data...
                </div>
              )}
            </CardContent>
          </Card>

          <Card className="lg:col-span-5">
            <CardHeader>
              <CardTitle>Explore JAN NIDHI Modules</CardTitle>
              <CardDescription>Direct entry points into verified public registries</CardDescription>
            </CardHeader>
            <CardContent className="grid grid-cols-2 gap-3 text-xs">
              <Link
                href="/fund-tracker"
                className="flex items-center gap-2 rounded-lg border border-slate-200 p-3 hover:bg-slate-50"
              >
                <Landmark className="h-4 w-4 text-navy-700" /> Fund Tracker
              </Link>
              <Link
                href="/expenditure-tracker"
                className="flex items-center gap-2 rounded-lg border border-slate-200 p-3 hover:bg-slate-50"
              >
                <FileText className="h-4 w-4 text-navy-700" /> Expenditure CSV
              </Link>
              <Link
                href="/map"
                className="flex items-center gap-2 rounded-lg border border-slate-200 p-3 hover:bg-slate-50"
              >
                <MapPin className="h-4 w-4 text-navy-700" /> India Map
              </Link>
              <Link
                href="/contractors"
                className="flex items-center gap-2 rounded-lg border border-slate-200 p-3 hover:bg-slate-50"
              >
                <Building2 className="h-4 w-4 text-navy-700" /> Contractors
              </Link>
              <Link
                href="/data-sources"
                className="flex items-center gap-2 rounded-lg border border-slate-200 p-3 hover:bg-slate-50"
              >
                <Database className="h-4 w-4 text-navy-700" /> Data Sources
              </Link>
              <Link
                href="/assistant"
                className="flex items-center gap-2 rounded-lg border border-amber-200 bg-amber-50 p-3 font-semibold text-amber-900 hover:bg-amber-100"
              >
                <Bot className="h-4 w-4 text-amber-700" /> AI Assistant
              </Link>
            </CardContent>
          </Card>
        </div>
      </section>

      {/* Recently Updated Projects */}
      <section className="mx-auto max-w-7xl px-4 pb-12">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-xl font-bold text-navy-900">Recently Updated Projects</h2>
          <Link href="/projects" className="text-xs font-semibold text-navy-700 hover:underline">
            View All Projects →
          </Link>
        </div>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {(data?.recent_projects || []).map((p) => (
            <Link key={p.id} href={`/projects/${p.id}`}>
              <Card className="h-full transition hover:border-navy-600/50 hover:shadow-md">
                <CardHeader>
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-mono text-slate-500">{p.project_code}</span>
                    <Badge variant={statusVariant(p.status)}>{formatStatusLabel(p.status)}</Badge>
                  </div>
                  <CardTitle className="mt-1 line-clamp-2 text-sm">{p.name}</CardTitle>
                  <CardDescription>
                    {p.state_name} · {p.department_name}
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-1.5 text-xs">
                  <div className="flex justify-between">
                    <span className="text-slate-500">Released:</span>
                    <span className="font-semibold">{formatINR(p.released)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-500">Expenditure:</span>
                    <span className="font-semibold text-emerald-700">
                      {formatINR(p.expenditure)}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-500">Official Physical Progress:</span>
                    <span className="font-semibold">
                      {p.official_physical_progress_pct !== null
                        ? `${p.official_physical_progress_pct}%`
                        : "Not reported"}
                    </span>
                  </div>
                </CardContent>
              </Card>
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}
