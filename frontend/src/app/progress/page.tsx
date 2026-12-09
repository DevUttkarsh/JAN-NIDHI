"use client";

import { useState } from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import { formatStatusLabel } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export default function ProjectProgressPage() {
  const [statusFilter, setStatusFilter] = useState<string>("all");
  const { data: items = [], isLoading } = useQuery({
    queryKey: ["project-progress"],
    queryFn: () => apiFetch<any[]>("/progress"),
  });
  const filteredItems =
    statusFilter === "all" ? items : items.filter((item) => item.status === statusFilter);
  const completedCount = items.filter((item) => item.status === "completed").length;

  return (
    <div>
      <PageHeader
        badge="Project Progress"
        title="Official Physical Progress vs. Financial Utilization"
        subtitle="Physical work completion and financial expenditure are always reported as separate indicators."
      />
      <div className="mx-auto max-w-7xl space-y-6 px-4 py-8">
        <div className="flex flex-wrap items-center gap-2">
          {[
            { key: "all", label: `All Works (${items.length})` },
            { key: "completed", label: `Completed (${completedCount})` },
            { key: "in_progress", label: "In Progress" },
            { key: "delayed", label: "Delayed" },
          ].map((opt) => (
            <Button
              key={opt.key}
              size="sm"
              variant={statusFilter === opt.key ? "primary" : "outline"}
              onClick={() => setStatusFilter(opt.key)}
            >
              {opt.label}
            </Button>
          ))}
        </div>
        {isLoading ? (
          <div className="text-sm text-slate-500">Loading progress reports...</div>
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {filteredItems.map((item) => (
              <Card key={item.project_id}>
                <CardHeader>
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono text-xs text-slate-500">{item.project_code}</span>
                    <Badge variant={statusVariant(item.status)}>
                      {formatStatusLabel(item.status)}
                    </Badge>
                  </div>
                  <Link href={`/projects/${item.project_id}`}>
                    <CardTitle className="mt-1 hover:text-navy-700">{item.project_name}</CardTitle>
                  </Link>
                  <CardDescription>
                    {item.state_name} · {item.department_name}
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-3 text-xs">
                  <div>
                    <div className="mb-1 flex justify-between">
                      <span>Official Physical Progress</span>
                      <span className="font-semibold">
                        {item.official_physical_progress_pct ?? 0}%
                      </span>
                    </div>
                    <div className="h-2 rounded-full bg-slate-100">
                      <div
                        className="h-2 rounded-full bg-navy-800"
                        style={{
                          width: `${Math.min(item.official_physical_progress_pct || 0, 100)}%`,
                        }}
                      />
                    </div>
                  </div>
                  <div>
                    <div className="mb-1 flex justify-between">
                      <span>Financial Release Utilization (Separate Metric)</span>
                      <span className="font-semibold">
                        {item.financial_utilization_pct ?? "N/A"}%
                      </span>
                    </div>
                    <div className="h-2 rounded-full bg-slate-100">
                      <div
                        className="h-2 rounded-full bg-emerald-600"
                        style={{ width: `${Math.min(item.financial_utilization_pct || 0, 100)}%` }}
                      />
                    </div>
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
