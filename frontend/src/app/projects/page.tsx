"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import { formatINR, formatStatusLabel } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Select } from "@/components/ui/input";

function ProjectsContent() {
  const sp = useSearchParams();
  const [search, setSearch] = useState(sp.get("search") || "");
  const [status, setStatus] = useState("");
  const [stateId, setStateId] = useState("");
  const [districtId, setDistrictId] = useState("");
  const [page, setPage] = useState(1);

  const { data: states = [] } = useQuery({
    queryKey: ["projects-states"],
    queryFn: () => apiFetch<any[]>("/states"),
  });

  const { data: districts = [] } = useQuery({
    queryKey: ["projects-districts", stateId],
    queryFn: () =>
      apiFetch<any[]>(`/districts${stateId ? `?state_id=${encodeURIComponent(stateId)}` : ""}`),
  });

  const { data, isLoading } = useQuery({
    queryKey: ["projects", search, status, stateId, districtId, page],
    queryFn: () => {
      const params = new URLSearchParams();
      if (search) params.set("search", search);
      if (status) params.set("status", status);
      if (stateId) params.set("state_id", stateId);
      if (districtId) params.set("district_id", districtId);
      params.set("page", String(page));
      params.set("page_size", "12");
      return apiFetch<{ items: any[]; total: number; page: number; total_pages: number }>(
        `/projects?${params.toString()}`,
      );
    },
  });

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8">
      <div className="flex flex-wrap gap-3">
        <Input
          value={search}
          onChange={(e) => {
            setPage(1);
            setSearch(e.target.value);
          }}
          placeholder="Search project name or code..."
          className="max-w-sm"
        />
        <Select
          value={stateId}
          onChange={(e) => {
            setPage(1);
            setStateId(e.target.value);
            setDistrictId("");
          }}
          className="max-w-xs"
        >
          <option value="">All States &amp; UTs</option>
          {states.map((s) => (
            <option key={s.id} value={s.id}>
              {s.name}
            </option>
          ))}
        </Select>
        <Select
          value={districtId}
          onChange={(e) => {
            setPage(1);
            setDistrictId(e.target.value);
          }}
          className="max-w-xs"
        >
          <option value="">All Districts ({districts.length})</option>
          {districts.map((d) => (
            <option key={d.id} value={d.id}>
              {d.name}
            </option>
          ))}
        </Select>
        <Select
          value={status}
          onChange={(e) => {
            setPage(1);
            setStatus(e.target.value);
          }}
          className="max-w-xs"
        >
          <option value="">All Project Statuses</option>
          <option value="in_progress">In Progress</option>
          <option value="completed">Completed</option>
          <option value="delayed">Delayed</option>
          <option value="sanctioned">Sanctioned</option>
        </Select>
      </div>

      {isLoading ? (
        <div className="text-sm text-slate-500">Loading projects...</div>
      ) : (
        <>
          <div className="grid gap-4 md:grid-cols-2">
            {(data?.items || []).map((p) => (
              <Link key={p.id} href={`/projects/${p.id}`}>
                <Card className="h-full transition hover:border-navy-600/50 hover:shadow-md">
                  <CardHeader>
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-mono text-xs text-slate-500">{p.project_code}</span>
                      <Badge variant={statusVariant(p.status)}>{formatStatusLabel(p.status)}</Badge>
                    </div>
                    <CardTitle className="mt-1">{p.name}</CardTitle>
                    <CardDescription>
                      {p.state_name} · {p.district_name} · {p.department_name}
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="grid grid-cols-2 gap-2 text-xs">
                    <div>
                      Sanctioned: <span className="font-semibold">{formatINR(p.sanctioned)}</span>
                    </div>
                    <div>
                      Released: <span className="font-semibold">{formatINR(p.released)}</span>
                    </div>
                    <div>
                      Expenditure:{" "}
                      <span className="font-semibold text-emerald-700">
                        {formatINR(p.recorded_expenditure)}
                      </span>
                    </div>
                    <div>
                      Physical Progress:{" "}
                      <span className="font-semibold">
                        {p.official_physical_progress_pct !== null
                          ? `${p.official_physical_progress_pct}%`
                          : "N/A"}
                      </span>
                    </div>
                  </CardContent>
                </Card>
              </Link>
            ))}
          </div>

          {data && (
            <div className="flex items-center justify-between text-xs text-slate-600">
              <span>
                Page {data.page} of {data.total_pages} ({data.total} integrated projects)
              </span>
              <div className="flex gap-2">
                <Button
                  variant="outline"
                  size="sm"
                  disabled={page <= 1}
                  onClick={() => setPage((p) => p - 1)}
                >
                  Previous
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  disabled={page >= data.total_pages}
                  onClick={() => setPage((p) => p + 1)}
                >
                  Next
                </Button>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}

export default function ProjectsDirectoryPage() {
  return (
    <div>
      <PageHeader
        badge="Project Directory"
        title="Public Infrastructure & Development Projects"
        subtitle="Financial utilization and official physical progress are always displayed separately with source traceability."
      />
      <Suspense fallback={<div className="mx-auto max-w-7xl px-4 py-8 text-sm">Loading...</div>}>
        <ProjectsContent />
      </Suspense>
    </div>
  );
}
