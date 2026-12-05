"use client";

import Link from "next/link";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import { formatINR } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

export default function SchemesPage() {
  const [search, setSearch] = useState("");
  const { data: schemes = [], isLoading } = useQuery({
    queryKey: ["schemes", search],
    queryFn: () =>
      apiFetch<any[]>(`/schemes${search ? `?search=${encodeURIComponent(search)}` : ""}`),
  });

  return (
    <div>
      <PageHeader
        badge="Scheme Directory"
        title="Government Schemes & Programmes"
        subtitle="Central Sector and State schemes with responsible department, geographical coverage, financial year, and associated projects."
      />
      <div className="mx-auto max-w-7xl px-4 py-8">
        <Input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search schemes or codes..."
          className="mb-6 max-w-sm"
        />

        {isLoading ? (
          <div className="text-sm text-slate-500">Loading schemes...</div>
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {schemes.map((s) => (
              <Link key={s.id} href={`/schemes/${s.id}`}>
                <Card className="h-full transition hover:border-navy-600/50 hover:shadow-md">
                  <CardHeader>
                    <div className="flex items-center justify-between gap-2">
                      <Badge variant="navy">{s.government_level}</Badge>
                      <span className="text-xs font-mono text-slate-500">{s.scheme_code}</span>
                    </div>
                    <CardTitle className="mt-1">{s.name}</CardTitle>
                    <CardDescription>
                      {s.department_name} · Coverage: {s.geographical_coverage}
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-2 text-xs">
                    <p className="line-clamp-2 text-slate-600">{s.description}</p>
                    <div className="grid grid-cols-2 gap-2 rounded-lg bg-slate-50 p-3">
                      <div>
                        FY: <span className="font-semibold">{s.financial_year_label || "—"}</span>
                      </div>
                      <div>
                        Projects: <span className="font-semibold">{s.projects_count}</span>
                      </div>
                      <div>
                        Released: <span className="font-semibold">{formatINR(s.released)}</span>
                      </div>
                      <div>
                        Expenditure:{" "}
                        <span className="font-semibold text-emerald-700">
                          {formatINR(s.recorded_expenditure)}
                        </span>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
