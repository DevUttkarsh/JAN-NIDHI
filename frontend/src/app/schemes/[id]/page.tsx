"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import { formatINR, formatStatusLabel } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function SchemeDetailPage() {
  const params = useParams<{ id: string }>();
  const { data, isLoading } = useQuery({
    queryKey: ["scheme-detail", params?.id],
    queryFn: () => apiFetch<any>(`/schemes/${params?.id}`),
    enabled: Boolean(params?.id),
  });

  if (isLoading)
    return (
      <div className="mx-auto max-w-7xl px-4 py-12 text-sm text-slate-500">Loading scheme...</div>
    );
  if (!data)
    return (
      <div className="mx-auto max-w-7xl px-4 py-12 text-sm text-rose-600">Scheme not found.</div>
    );

  return (
    <div>
      <PageHeader
        badge={`Scheme · ${data.scheme_code || "N/A"}`}
        title={data.name}
        subtitle={`${data.department_name} · ${data.geographical_coverage} · FY ${data.financial_year_label || "—"}`}
      />
      <div className="mx-auto max-w-7xl space-y-6 px-4 py-8">
        <div className="grid gap-4 sm:grid-cols-4">
          <Card>
            <CardHeader>
              <CardTitle className="text-sm text-slate-500">Allocated</CardTitle>
              <div className="text-xl font-bold">{formatINR(data.financials.allocated)}</div>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle className="text-sm text-slate-500">Sanctioned</CardTitle>
              <div className="text-xl font-bold">{formatINR(data.financials.sanctioned)}</div>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle className="text-sm text-slate-500">Released</CardTitle>
              <div className="text-xl font-bold">{formatINR(data.financials.released)}</div>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle className="text-sm text-slate-500">Expenditure</CardTitle>
              <div className="text-xl font-bold text-emerald-700">
                {formatINR(data.financials.recorded_expenditure)}
              </div>
            </CardHeader>
          </Card>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>Associated Projects</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-xs">
            {(data.projects || []).map((p: any) => (
              <Link
                key={p.id}
                href={`/projects/${p.id}`}
                className="flex items-center justify-between rounded-lg border p-3 hover:bg-slate-50"
              >
                <div>
                  <div className="font-semibold text-navy-900">{p.name}</div>
                  <div className="text-slate-500">{p.project_code}</div>
                </div>
                <Badge variant={statusVariant(p.status)}>{formatStatusLabel(p.status)}</Badge>
              </Link>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
