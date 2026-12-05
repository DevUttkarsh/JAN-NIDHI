"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import { formatINR } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Select } from "@/components/ui/input";

export default function DepartmentsPage() {
  const [search, setSearch] = useState("");
  const [level, setLevel] = useState("");

  const { data: departments = [], isLoading } = useQuery({
    queryKey: ["departments", level, search],
    queryFn: () => {
      const params = new URLSearchParams();
      if (level) params.set("government_level_code", level);
      if (search) params.set("search", search);
      const qs = params.toString();
      return apiFetch<any[]>(`/departments${qs ? `?${qs}` : ""}`);
    },
  });

  return (
    <div>
      <PageHeader
        badge="Department Directory"
        title="Responsible Government Departments"
        subtitle="Filter central and state ministries/departments, schemes, associated projects, and original source provenance."
      />
      <div className="mx-auto max-w-7xl px-4 py-8">
        <div className="mb-6 flex flex-wrap gap-3">
          <Input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search department name..."
            className="max-w-xs"
          />
          <Select value={level} onChange={(e) => setLevel(e.target.value)} className="max-w-xs">
            <option value="">All Government Levels</option>
            <option value="central">Central Government</option>
            <option value="state">State / UT Government</option>
          </Select>
        </div>

        {isLoading ? (
          <div className="text-sm text-slate-500">Loading departments...</div>
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {departments.map((d) => (
              <Card key={d.id}>
                <CardHeader>
                  <div className="flex items-center justify-between gap-2">
                    <Badge variant="navy">{d.government_level}</Badge>
                    <span className="text-xs font-mono text-slate-500">{d.code}</span>
                  </div>
                  <CardTitle className="mt-1">{d.name}</CardTitle>
                  <CardDescription>{d.state_name}</CardDescription>
                </CardHeader>
                <CardContent className="space-y-2 text-xs">
                  <p className="text-slate-600">{d.description}</p>
                  <div className="grid grid-cols-2 gap-2 rounded-lg bg-slate-50 p-3">
                    <div>
                      Schemes: <span className="font-semibold">{d.schemes_count}</span>
                    </div>
                    <div>
                      Projects: <span className="font-semibold">{d.projects_count}</span>
                    </div>
                    <div>
                      Released: <span className="font-semibold">{formatINR(d.released)}</span>
                    </div>
                    <div>
                      Expenditure:{" "}
                      <span className="font-semibold text-emerald-700">
                        {formatINR(d.recorded_expenditure)}
                      </span>
                    </div>
                  </div>
                  <div className="text-slate-500">
                    Source: {d.source_name || "Authorized Registry"}
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
