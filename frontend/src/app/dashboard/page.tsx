"use client";

import Link from "next/link";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { apiFetch } from "@/lib/api";
import { formatDate, formatINR, formatStatusLabel } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Select } from "@/components/ui/input";

const PIE_COLORS = ["#0f2942", "#15803d", "#d97706", "#dc2626", "#64748b"];

export default function NationalDashboardPage() {
  const [fy, setFy] = useState("");

  const { data, isLoading, isError, error } = useQuery({
    queryKey: ["national-dashboard", fy],
    queryFn: () =>
      apiFetch<any>(`/dashboard/overview${fy ? `?financial_year=${encodeURIComponent(fy)}` : ""}`),
  });

  return (
    <div>
      <PageHeader
        badge="National Dashboard"
        title="All-India Government Fund & Project Overview"
        subtitle="Database-driven financial categories, department & scheme breakdowns, project status distribution, and synchronization freshness."
        actions={
          <Select value={fy} onChange={(e) => setFy(e.target.value)} className="w-48">
            <option value="">All Financial Years</option>
            <option value="2025-26">FY 2025-26</option>
            <option value="2024-25">FY 2024-25</option>
            <option value="2023-24">FY 2023-24</option>
          </Select>
        }
      />

      <div className="mx-auto max-w-7xl space-y-8 px-4 py-8">
        {isError && (
          <div className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-xs text-rose-800 dark:border-rose-800 dark:bg-rose-950 dark:text-rose-200">
            <strong>Unable to load dashboard metrics:</strong>{" "}
            {error instanceof Error ? error.message : "Backend API request failed."}
          </div>
        )}
        {/* 8 Required KPIs */}
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Card>
            <CardHeader>
              <CardDescription>Total Sanctioned Funds</CardDescription>
              <CardTitle className="text-2xl">
                {isLoading ? "..." : formatINR(data?.total_sanctioned)}
              </CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader>
              <CardDescription>Total Funds Released</CardDescription>
              <CardTitle className="text-2xl">
                {isLoading ? "..." : formatINR(data?.total_released)}
              </CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader>
              <CardDescription>Total Recorded Expenditure</CardDescription>
              <CardTitle className="text-2xl text-emerald-700">
                {isLoading ? "..." : formatINR(data?.total_recorded_expenditure)}
              </CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader>
              <CardDescription>Unspent Released Funds</CardDescription>
              <CardTitle className="text-2xl text-amber-700">
                {isLoading
                  ? "..."
                  : data?.unspent_calculable
                    ? formatINR(data?.unspent_released_funds)
                    : "Not calculable"}
              </CardTitle>
            </CardHeader>
            <CardContent className="text-[11px] text-slate-500">{data?.unspent_note}</CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardDescription>Integrated Projects</CardDescription>
              <CardTitle className="text-2xl">{data?.integrated_projects_count ?? "..."}</CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader>
              <CardDescription>Integrated Departments</CardDescription>
              <CardTitle className="text-2xl">
                {data?.integrated_departments_count ?? "..."}
              </CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader>
              <CardDescription>Integrated States &amp; UTs</CardDescription>
              <CardTitle className="text-2xl">
                {data
                  ? `${data.integrated_states_uts_count} / ${data.total_states_uts_count}`
                  : "..."}
              </CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader>
              <CardDescription>Connected Data Sources</CardDescription>
              <CardTitle className="text-2xl">
                {data ? `${data.connected_sources_count} / ${data.total_sources_count}` : "..."}
              </CardTitle>
            </CardHeader>
            <CardContent className="text-xs text-slate-500">
              {data?.data_freshness_label}
            </CardContent>
          </Card>
        </div>

        {/* Charts Row 1 */}
        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle>State-wise Fund Comparison</CardTitle>
              <CardDescription>Sanctioned, Released, and Recorded Expenditure</CardDescription>
            </CardHeader>
            <CardContent className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data?.state_comparison || []}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="state_code" />
                  <YAxis tickFormatter={(v) => `₹${(v / 1e7).toFixed(0)}Cr`} />
                  <Tooltip formatter={(val: number) => formatINR(val)} />
                  <Bar dataKey="sanctioned" name="Sanctioned" fill="#94a3b8" />
                  <Bar dataKey="released" name="Released" fill="#0f2942" />
                  <Bar dataKey="expenditure" name="Expenditure" fill="#15803d" />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Project Status Distribution</CardTitle>
              <CardDescription>
                Official lifecycle states across integrated projects
              </CardDescription>
            </CardHeader>
            <CardContent className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={data?.project_status_distribution || []}
                    dataKey="count"
                    nameKey="status"
                    cx="50%"
                    cy="50%"
                    outerRadius={95}
                    label={(entry) => `${formatStatusLabel(entry.status)} (${entry.count})`}
                  >
                    {(data?.project_status_distribution || []).map((_: any, i: number) => (
                      <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </div>

        {/* Charts Row 2 */}
        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle>Department-wise Expenditure</CardTitle>
              <CardDescription>
                Recorded expenditure grouped by responsible department
              </CardDescription>
            </CardHeader>
            <CardContent className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data?.department_expenditure || []} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis type="number" tickFormatter={(v) => `₹${(v / 1e7).toFixed(0)}Cr`} />
                  <YAxis type="category" dataKey="code" width={90} tick={{ fontSize: 11 }} />
                  <Tooltip formatter={(val: number) => formatINR(val)} />
                  <Bar dataKey="expenditure" name="Expenditure" fill="#0f2942" />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Financial-Year Comparison</CardTitle>
              <CardDescription>
                Released vs. Recorded Expenditure across Financial Years
              </CardDescription>
            </CardHeader>
            <CardContent className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data?.financial_year_comparison || []}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="financial_year" />
                  <YAxis tickFormatter={(v) => `₹${(v / 1e7).toFixed(0)}Cr`} />
                  <Tooltip formatter={(val: number) => formatINR(val)} />
                  <Bar dataKey="released" name="Released" fill="#d97706" />
                  <Bar dataKey="expenditure" name="Expenditure" fill="#15803d" />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </div>

        {/* Recent Sync & Projects */}
        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle>Recent Data Synchronization Activity</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2.5 text-xs">
              {(data?.recent_sync_activity || []).map((sync: any) => (
                <div
                  key={sync.id}
                  className="flex items-center justify-between rounded-lg border border-slate-100 p-2.5"
                >
                  <div>
                    <div className="font-semibold text-slate-900">{sync.source_name}</div>
                    <div className="text-slate-500">
                      Fetched: {sync.records_fetched} · Inserted: {sync.records_inserted} ·{" "}
                      {formatDate(sync.started_at)}
                    </div>
                  </div>
                  <Badge variant={statusVariant(sync.status)}>
                    {formatStatusLabel(sync.status)}
                  </Badge>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Recently Updated Projects</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2.5 text-xs">
              {(data?.recent_projects || []).map((proj: any) => (
                <Link
                  key={proj.id}
                  href={`/projects/${proj.id}`}
                  className="flex items-center justify-between rounded-lg border border-slate-100 p-2.5 hover:bg-slate-50"
                >
                  <div className="min-w-0 pr-3">
                    <div className="truncate font-semibold text-navy-900">{proj.name}</div>
                    <div className="text-slate-500">
                      {proj.project_code} · {proj.state_name}
                    </div>
                  </div>
                  <Badge variant={statusVariant(proj.status)}>
                    {formatStatusLabel(proj.status)}
                  </Badge>
                </Link>
              ))}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
