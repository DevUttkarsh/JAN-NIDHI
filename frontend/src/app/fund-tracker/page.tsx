"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import { formatINR, formatStatusLabel } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Select } from "@/components/ui/input";

export default function FundTrackerPage() {
  const [stateId, setStateId] = useState("");
  const [districtId, setDistrictId] = useState("");
  const [departmentId, setDepartmentId] = useState("");
  const [schemeId, setSchemeId] = useState("");
  const [projectId, setProjectId] = useState("");
  const [fyId, setFyId] = useState("");
  const [releaseStatus, setReleaseStatus] = useState("");
  const [activeTab, setActiveTab] = useState<"releases" | "sanctions" | "allocations">("releases");

  const { data: states = [] } = useQuery({
    queryKey: ["states-filter"],
    queryFn: () => apiFetch<any[]>("/states"),
  });
  const { data: districts = [] } = useQuery({
    queryKey: ["districts-filter", stateId],
    queryFn: () => apiFetch<any[]>(`/districts${stateId ? `?state_id=${stateId}` : ""}`),
  });
  const { data: departments = [] } = useQuery({
    queryKey: ["departments-filter"],
    queryFn: () => apiFetch<any[]>("/departments"),
  });
  const { data: schemes = [] } = useQuery({
    queryKey: ["schemes-filter"],
    queryFn: () => apiFetch<any[]>("/schemes"),
  });
  const { data: projectsData } = useQuery({
    queryKey: ["projects-filter"],
    queryFn: () => apiFetch<{ items: any[] }>("/projects?page_size=100"),
  });
  const { data: geo } = useQuery({
    queryKey: ["geo-hierarchy"],
    queryFn: () => apiFetch<any>("/geography/hierarchy"),
  });

  const { data, isLoading } = useQuery({
    queryKey: [
      "funds",
      stateId,
      districtId,
      departmentId,
      schemeId,
      projectId,
      fyId,
      releaseStatus,
    ],
    queryFn: () => {
      const params = new URLSearchParams();
      if (stateId) params.set("state_id", stateId);
      if (districtId) params.set("district_id", districtId);
      if (departmentId) params.set("department_id", departmentId);
      if (schemeId) params.set("scheme_id", schemeId);
      if (projectId) params.set("project_id", projectId);
      if (fyId) params.set("financial_year_id", fyId);
      if (releaseStatus) params.set("release_status", releaseStatus);
      const qs = params.toString();
      return apiFetch<any>(`/funds${qs ? `?${qs}` : ""}`);
    },
  });

  const rows =
    activeTab === "releases"
      ? data?.releases || []
      : activeTab === "sanctions"
        ? data?.sanctions || []
        : data?.allocations || [];

  return (
    <div>
      <PageHeader
        badge="Fund Tracker"
        title="Budget Allocations, Sanctions, Releases & Balances"
        subtitle="Each financial stage is maintained separately and never merged into one ambiguous figure."
      />
      <div className="mx-auto max-w-7xl space-y-6 px-4 py-8">
        <div className="grid gap-3 sm:grid-cols-2 md:grid-cols-4">
          <Select
            value={stateId}
            onChange={(e) => {
              setStateId(e.target.value);
              setDistrictId("");
            }}
          >
            <option value="">All States &amp; UTs</option>
            {states.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </Select>

          <Select value={districtId} onChange={(e) => setDistrictId(e.target.value)}>
            <option value="">All Districts</option>
            {districts.map((d) => (
              <option key={d.id} value={d.id}>
                {d.name} ({d.state_name})
              </option>
            ))}
          </Select>

          <Select value={departmentId} onChange={(e) => setDepartmentId(e.target.value)}>
            <option value="">All Departments</option>
            {departments.map((d) => (
              <option key={d.id} value={d.id}>
                {d.name}
              </option>
            ))}
          </Select>

          <Select value={schemeId} onChange={(e) => setSchemeId(e.target.value)}>
            <option value="">All Schemes</option>
            {schemes.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </Select>

          <Select value={projectId} onChange={(e) => setProjectId(e.target.value)}>
            <option value="">All Projects</option>
            {(projectsData?.items || []).map((p) => (
              <option key={p.id} value={p.id}>
                {p.project_code} — {p.name}
              </option>
            ))}
          </Select>

          <Select value={fyId} onChange={(e) => setFyId(e.target.value)}>
            <option value="">All Financial Years</option>
            {(geo?.financial_years || []).map((f: any) => (
              <option key={f.id} value={f.id}>
                FY {f.label}
              </option>
            ))}
          </Select>

          <Select value={releaseStatus} onChange={(e) => setReleaseStatus(e.target.value)}>
            <option value="">All Release Statuses</option>
            <option value="released">Released</option>
            <option value="pending">Pending</option>
          </Select>

          <Button
            variant="outline"
            onClick={() => {
              setStateId("");
              setDistrictId("");
              setDepartmentId("");
              setSchemeId("");
              setProjectId("");
              setFyId("");
              setReleaseStatus("");
            }}
          >
            Reset Filters
          </Button>
        </div>

        {/* 5 Separate Financial Categories */}
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
          <Card>
            <CardHeader>
              <CardDescription>1. Budget Allocation</CardDescription>
              <CardTitle className="text-xl">{formatINR(data?.summary?.allocated)}</CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader>
              <CardDescription>2. Financial Sanction</CardDescription>
              <CardTitle className="text-xl">{formatINR(data?.summary?.sanctioned)}</CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader>
              <CardDescription>3. Fund Release</CardDescription>
              <CardTitle className="text-xl">{formatINR(data?.summary?.released)}</CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader>
              <CardDescription>4. Recorded Expenditure</CardDescription>
              <CardTitle className="text-xl text-emerald-700">
                {formatINR(data?.summary?.recorded_expenditure)}
              </CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader>
              <CardDescription>5. Unspent Released Balance</CardDescription>
              <CardTitle className="text-xl text-amber-700">
                {data?.summary?.unspent_calculable
                  ? formatINR(data?.summary?.unspent_released_balance)
                  : "Not calculable"}
              </CardTitle>
            </CardHeader>
          </Card>
        </div>

        <div className="flex gap-2">
          <Button
            size="sm"
            variant={activeTab === "releases" ? "primary" : "outline"}
            onClick={() => setActiveTab("releases")}
          >
            Fund Releases ({data?.releases?.length || 0})
          </Button>
          <Button
            size="sm"
            variant={activeTab === "sanctions" ? "primary" : "outline"}
            onClick={() => setActiveTab("sanctions")}
          >
            Financial Sanctions ({data?.sanctions?.length || 0})
          </Button>
          <Button
            size="sm"
            variant={activeTab === "allocations" ? "primary" : "outline"}
            onClick={() => setActiveTab("allocations")}
          >
            Budget Allocations ({data?.allocations?.length || 0})
          </Button>
        </div>

        {isLoading ? (
          <div className="text-sm text-slate-500">Loading fund records...</div>
        ) : (
          <Card>
            <CardHeader>
              <CardTitle className="capitalize">{activeTab} Ledger</CardTitle>
              <CardDescription>Individual official records with source provenance</CardDescription>
            </CardHeader>
            <CardContent className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="border-b bg-slate-50 text-slate-600">
                  <tr>
                    <th className="p-2.5">Reference No.</th>
                    <th className="p-2.5">Project</th>
                    <th className="p-2.5">Department</th>
                    <th className="p-2.5">State</th>
                    <th className="p-2.5">FY</th>
                    <th className="p-2.5 text-right">Amount</th>
                    <th className="p-2.5">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y">
                  {rows.map((r: any) => (
                    <tr key={r.id}>
                      <td className="p-2.5 font-mono">{r.reference_no || "—"}</td>
                      <td className="p-2.5 font-medium">{r.project_name || "—"}</td>
                      <td className="p-2.5">{r.department_name || "—"}</td>
                      <td className="p-2.5">{r.state_name || "—"}</td>
                      <td className="p-2.5">{r.financial_year}</td>
                      <td className="p-2.5 text-right font-semibold">{formatINR(r.amount)}</td>
                      <td className="p-2.5">
                        <Badge variant={statusVariant(r.verification_status)}>
                          {formatStatusLabel(r.verification_status)}
                        </Badge>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
