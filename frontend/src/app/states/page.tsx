"use client";

import Link from "next/link";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import { formatINR, formatStatusLabel } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Select } from "@/components/ui/input";

export default function StatesDirectoryPage() {
  const [search, setSearch] = useState("");
  const [entityType, setEntityType] = useState("");

  const { data: states = [], isLoading } = useQuery({
    queryKey: ["states", entityType, search],
    queryFn: () => {
      const params = new URLSearchParams();
      if (entityType) params.set("entity_type", entityType);
      if (search) params.set("search", search);
      const qs = params.toString();
      return apiFetch<any[]>(`/states${qs ? `?${qs}` : ""}`);
    },
  });

  return (
    <div>
      <PageHeader
        badge="28 States & 8 Union Territories"
        title="States & Union Territories Directory"
        subtitle="All 36 States and Union Territories of India are supported in the schema. Entities awaiting source onboarding are marked 'Not integrated'."
      />

      <div className="mx-auto max-w-7xl px-4 py-8">
        <div className="mb-6 flex flex-wrap gap-3">
          <Input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Filter by State or UT name..."
            className="max-w-xs"
          />
          <Select
            value={entityType}
            onChange={(e) => setEntityType(e.target.value)}
            className="max-w-xs"
          >
            <option value="">All Entities (28 States + 8 UTs)</option>
            <option value="state">States (28)</option>
            <option value="union_territory">Union Territories (8)</option>
          </Select>
        </div>

        {isLoading ? (
          <div className="text-sm text-slate-500">Loading States &amp; UTs...</div>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {states.map((st) => {
              const integrated = st.integration_status !== "not_integrated";
              return (
                <Link key={st.id} href={`/states/${st.slug}`}>
                  <Card className="h-full transition hover:border-navy-600/50 hover:shadow-md">
                    <CardHeader>
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-xs font-semibold uppercase tracking-wide text-slate-400">
                          {st.entity_type === "union_territory" ? "Union Territory" : "State"} ·{" "}
                          {st.code}
                        </span>
                        <Badge variant={statusVariant(st.integration_status)}>
                          {formatStatusLabel(st.integration_status)}
                        </Badge>
                      </div>
                      <CardTitle className="mt-1 text-base">{st.name}</CardTitle>
                      <CardDescription>Capital: {st.capital || "—"}</CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-1.5 text-xs">
                      {integrated ? (
                        <>
                          <div className="flex justify-between">
                            <span className="text-slate-500">Projects / Depts:</span>
                            <span className="font-semibold">
                              {st.projects_count} projects · {st.departments_count} depts
                            </span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-slate-500">Released:</span>
                            <span className="font-semibold">
                              {formatINR(st.financials.released)}
                            </span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-slate-500">Expenditure:</span>
                            <span className="font-semibold text-emerald-700">
                              {formatINR(st.financials.recorded_expenditure)}
                            </span>
                          </div>
                        </>
                      ) : (
                        <div className="rounded-lg bg-slate-50 p-2.5 text-slate-500">
                          Not integrated — official state financial/project API feed not yet
                          connected.
                        </div>
                      )}
                    </CardContent>
                  </Card>
                </Link>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
