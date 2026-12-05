"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import { formatDate, formatINR, formatStatusLabel } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export default function StateDetailPage() {
  const params = useParams<{ slug: string }>();
  const slug = params?.slug;

  const { data, isLoading, error } = useQuery({
    queryKey: ["state-detail", slug],
    queryFn: () => apiFetch<any>(`/states/${slug}`),
    enabled: Boolean(slug),
  });

  if (isLoading) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-12 text-sm text-slate-500">
        Loading State dashboard...
      </div>
    );
  }
  if (error || !data) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-12 text-sm text-rose-600">
        State or Union Territory not found.
      </div>
    );
  }

  const isNotIntegrated = data.integration_status === "not_integrated";

  return (
    <div>
      <PageHeader
        badge={`${data.entity_type === "union_territory" ? "Union Territory" : "State"} · ${data.code}`}
        title={data.name}
        subtitle={`Capital: ${data.capital || "—"} · Last sync: ${data.last_synced_at ? formatDate(data.last_synced_at) : "Not integrated"}`}
        actions={
          <Badge variant={statusVariant(data.integration_status)} className="px-3 py-1 text-sm">
            {data.integration_label}
          </Badge>
        }
      />

      <div className="mx-auto max-w-7xl space-y-8 px-4 py-8">
        {isNotIntegrated ? (
          <Card className="border-amber-200 bg-amber-50/50">
            <CardHeader>
              <CardTitle>Status: Not integrated</CardTitle>
              <CardDescription>
                {data.name} is registered in JAN NIDHI&apos;s national geographical hierarchy, but
                no authorized state financial or project feed has been integrated yet.
              </CardDescription>
            </CardHeader>
            <CardContent className="text-sm text-slate-700">
              JAN NIDHI never displays fabricated estimates. Once an authorized State IFMS,
              data.gov.in, or Central Sector feed for {data.name} is onboarded, departments,
              schemes, districts, and projects will appear here automatically.
            </CardContent>
          </Card>
        ) : (
          <>
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
              <Card>
                <CardHeader>
                  <CardDescription>Funds Sanctioned</CardDescription>
                  <CardTitle className="text-2xl">
                    {formatINR(data.financials.sanctioned)}
                  </CardTitle>
                </CardHeader>
              </Card>
              <Card>
                <CardHeader>
                  <CardDescription>Funds Released</CardDescription>
                  <CardTitle className="text-2xl">{formatINR(data.financials.released)}</CardTitle>
                </CardHeader>
              </Card>
              <Card>
                <CardHeader>
                  <CardDescription>Recorded Expenditure</CardDescription>
                  <CardTitle className="text-2xl text-emerald-700">
                    {formatINR(data.financials.recorded_expenditure)}
                  </CardTitle>
                </CardHeader>
              </Card>
              <Card>
                <CardHeader>
                  <CardDescription>Unspent Released Balance</CardDescription>
                  <CardTitle className="text-2xl text-amber-700">
                    {data.financials.unspent_calculable
                      ? formatINR(data.financials.unspent_released_balance)
                      : "Not supported"}
                  </CardTitle>
                </CardHeader>
              </Card>
            </div>

            <div className="grid gap-6 lg:grid-cols-2">
              <Card>
                <CardHeader>
                  <CardTitle>District-wise Statistics</CardTitle>
                </CardHeader>
                <CardContent className="space-y-2 text-xs">
                  {(data.districts || []).map((d: any) => (
                    <div
                      key={d.district_id}
                      className="flex items-center justify-between rounded-lg border border-slate-100 p-3"
                    >
                      <div>
                        <div className="font-semibold text-slate-900">{d.district_name}</div>
                        <div className="text-slate-500">{d.projects_count} integrated projects</div>
                      </div>
                      <div className="text-right">
                        <div>Released: {formatINR(d.released)}</div>
                        <div className="text-emerald-700">Spent: {formatINR(d.expenditure)}</div>
                      </div>
                    </div>
                  ))}
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Integrated Projects in {data.name}</CardTitle>
                </CardHeader>
                <CardContent className="space-y-2 text-xs">
                  {(data.projects || []).map((p: any) => (
                    <Link
                      key={p.id}
                      href={`/projects/${p.id}`}
                      className="flex items-center justify-between rounded-lg border border-slate-100 p-3 hover:bg-slate-50"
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
          </>
        )}
      </div>
    </div>
  );
}
