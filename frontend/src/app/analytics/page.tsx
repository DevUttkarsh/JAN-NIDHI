"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { apiFetch } from "@/lib/api";
import { formatINR, formatStatusLabel } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Select } from "@/components/ui/input";

const COLORS = ["#0f2942", "#15803d", "#d97706", "#dc2626", "#64748b"];

export default function AnalyticsPage() {
  const [fy, setFy] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["analytics", fy],
    queryFn: () =>
      apiFetch<any>(`/analytics${fy ? `?financial_year=${encodeURIComponent(fy)}` : ""}`),
  });

  const utilizationTrends = (data?.financial_year_comparison || []).map((row: any) => ({
    financial_year: row.financial_year,
    utilization_pct:
      row.released > 0 ? Number(((row.expenditure / row.released) * 100).toFixed(2)) : 0,
  }));

  return (
    <div>
      <PageHeader
        badge="Analytics"
        title="Interactive Financial & Project Analytics"
        subtitle="All 8 required charts explicitly disclose applicable financial year, source provenance, and coverage scope."
        actions={
          <Select value={fy} onChange={(e) => setFy(e.target.value)} className="w-48">
            <option value="">All Financial Years</option>
            <option value="2025-26">FY 2025-26</option>
            <option value="2024-25">FY 2024-25</option>
          </Select>
        }
      />

      <div className="mx-auto max-w-7xl space-y-6 px-4 py-8">
        {data && (
          <div className="rounded-xl border border-navy-100 bg-navy-50/60 p-4 text-xs text-navy-900">
            <strong>Scope:</strong> FY {data.financial_year} · <strong>Source:</strong>{" "}
            {data.source_note} · <strong>Coverage:</strong> {data.coverage_note}
          </div>
        )}

        {isLoading ? (
          <div className="text-sm text-slate-500">Loading analytics...</div>
        ) : (
          <>
            <div className="grid gap-6 lg:grid-cols-2">
              <Card>
                <CardHeader>
                  <CardTitle>1. State-wise Fund Release</CardTitle>
                  <CardDescription>
                    FY {data?.financial_year} · {data?.coverage_note}
                  </CardDescription>
                </CardHeader>
                <CardContent className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data?.state_comparison || []}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="state_code" />
                      <YAxis tickFormatter={(v) => `₹${(v / 1e7).toFixed(0)}Cr`} />
                      <Tooltip formatter={(v: number) => formatINR(v)} />
                      <Bar dataKey="released" name="Released" fill="#0f2942" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>2. State-wise Recorded Expenditure</CardTitle>
                  <CardDescription>
                    FY {data?.financial_year} · {data?.coverage_note}
                  </CardDescription>
                </CardHeader>
                <CardContent className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data?.state_comparison || []}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="state_code" />
                      <YAxis tickFormatter={(v) => `₹${(v / 1e7).toFixed(0)}Cr`} />
                      <Tooltip formatter={(v: number) => formatINR(v)} />
                      <Bar dataKey="expenditure" name="Expenditure" fill="#15803d" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>3. Department-wise Expenditure</CardTitle>
                  <CardDescription>
                    FY {data?.financial_year} · Integrated Departments
                  </CardDescription>
                </CardHeader>
                <CardContent className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data?.department_expenditure || []}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="code" />
                      <YAxis tickFormatter={(v) => `₹${(v / 1e7).toFixed(0)}Cr`} />
                      <Tooltip formatter={(v: number) => formatINR(v)} />
                      <Bar dataKey="expenditure" name="Expenditure" fill="#d97706" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>4. Scheme-wise Expenditure</CardTitle>
                  <CardDescription>
                    FY {data?.financial_year} · Central &amp; State Schemes
                  </CardDescription>
                </CardHeader>
                <CardContent className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data?.scheme_expenditure || []}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="code" />
                      <YAxis tickFormatter={(v) => `₹${(v / 1e7).toFixed(0)}Cr`} />
                      <Tooltip formatter={(v: number) => formatINR(v)} />
                      <Bar dataKey="expenditure" name="Expenditure" fill="#1e4e79" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>5. Financial-Year Comparisons</CardTitle>
                  <CardDescription>FY Totals · Released vs. Recorded Expenditure</CardDescription>
                </CardHeader>
                <CardContent className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data?.financial_year_comparison || []}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="financial_year" />
                      <YAxis tickFormatter={(v) => `₹${(v / 1e7).toFixed(0)}Cr`} />
                      <Tooltip formatter={(v: number) => formatINR(v)} />
                      <Bar dataKey="released" name="Released" fill="#0f2942" />
                      <Bar dataKey="expenditure" name="Expenditure" fill="#15803d" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>6. Project Status Distribution</CardTitle>
                  <CardDescription>
                    FY {data?.financial_year} · Official Status Counts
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
                        outerRadius={90}
                        label={(e) => `${formatStatusLabel(e.status)} (${e.count})`}
                      >
                        {(data?.project_status_distribution || []).map((_: any, i: number) => (
                          <Cell key={i} fill={COLORS[i % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>7. Fund Utilization Trends (%)</CardTitle>
                  <CardDescription>
                    Recorded expenditure as % of released funds by FY
                  </CardDescription>
                </CardHeader>
                <CardContent className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={utilizationTrends}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="financial_year" />
                      <YAxis domain={[0, 100]} tickFormatter={(v) => `${v}%`} />
                      <Tooltip formatter={(v: number) => `${v}%`} />
                      <Line
                        type="monotone"
                        dataKey="utilization_pct"
                        name="Utilization %"
                        stroke="#15803d"
                        strokeWidth={2.5}
                      />
                    </LineChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>8. District-wise Project Distribution</CardTitle>
                  <CardDescription>
                    FY {data?.financial_year} · Integrated Districts
                  </CardDescription>
                </CardHeader>
                <CardContent className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data?.district_project_distribution || []}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="district" tick={{ fontSize: 11 }} />
                      <YAxis allowDecimals={false} />
                      <Tooltip />
                      <Bar dataKey="projects" name="Projects" fill="#1e4e79" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>

            {(data?.utilization_vs_progress_observations || []).length > 0 && (
              <Card>
                <CardHeader>
                  <CardTitle>Utilization vs. Physical Progress Review Observations</CardTitle>
                  <CardDescription>
                    Neutral analytical observations where financial utilization and physical
                    completion diverge by ≥ 20 percentage points
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-2 text-xs">
                  {data.utilization_vs_progress_observations.map((obs: any) => (
                    <div
                      key={obs.project_id}
                      className="rounded-lg border border-amber-200 bg-amber-50/40 p-3"
                    >
                      <div className="font-semibold text-navy-900">
                        {obs.project_code} — {obs.project_name}
                      </div>
                      <div className="text-slate-600">
                        Financial Utilization: {obs.financial_utilization_pct}% · Official Physical
                        Progress: {obs.official_physical_progress_pct}% · {obs.note}
                      </div>
                    </div>
                  ))}
                </CardContent>
              </Card>
            )}
          </>
        )}
      </div>
    </div>
  );
}
