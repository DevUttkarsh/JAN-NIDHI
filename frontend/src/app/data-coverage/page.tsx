"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import { formatStatusLabel } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function DataCoveragePage() {
  const { data, isLoading } = useQuery({
    queryKey: ["coverage"],
    queryFn: () => apiFetch<{ coverage_matrix: any[] }>("/sources"),
  });

  const matrix = data?.coverage_matrix || [];
  const integratedCount = matrix.filter((m) => m.integration_status !== "not_integrated").length;

  return (
    <div>
      <PageHeader
        badge="Data Coverage"
        title="All-India State & Union Territory Coverage Matrix"
        subtitle={`${integratedCount} of ${matrix.length} States & UTs currently carry active datasets; remaining jurisdictions are openly labeled 'Not integrated'.`}
      />
      <div className="mx-auto max-w-7xl px-4 py-8">
        {isLoading ? (
          <div className="text-sm text-slate-500">Loading coverage matrix...</div>
        ) : (
          <Card>
            <CardHeader>
              <CardTitle>36 States &amp; Union Territories Status</CardTitle>
            </CardHeader>
            <CardContent className="grid gap-2.5 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4">
              {matrix.map((item) => (
                <Link
                  key={item.state_id}
                  href={`/states/${item.slug}`}
                  className="flex items-center justify-between rounded-lg border border-slate-200 p-3 text-xs hover:bg-slate-50"
                >
                  <div>
                    <div className="font-semibold text-navy-900">{item.name}</div>
                    <div className="text-[11px] text-slate-500">
                      {item.entity_type === "union_territory" ? "UT" : "State"} · {item.code}
                    </div>
                  </div>
                  <Badge variant={statusVariant(item.integration_status)}>
                    {formatStatusLabel(item.integration_status)}
                  </Badge>
                </Link>
              ))}
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
