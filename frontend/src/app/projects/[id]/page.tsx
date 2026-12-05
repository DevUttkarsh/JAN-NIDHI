"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { ExternalLink } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { formatDate, formatINR, formatStatusLabel } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export default function ProjectDetailPage() {
  const params = useParams<{ id: string }>();
  const { data, isLoading } = useQuery({
    queryKey: ["project-detail", params?.id],
    queryFn: () => apiFetch<any>(`/projects/${params?.id}`),
    enabled: Boolean(params?.id),
  });

  if (isLoading)
    return (
      <div className="mx-auto max-w-7xl px-4 py-12 text-sm text-slate-500">Loading project...</div>
    );
  if (!data)
    return (
      <div className="mx-auto max-w-7xl px-4 py-12 text-sm text-rose-600">Project not found.</div>
    );

  return (
    <div>
      <PageHeader
        badge={`Project ${data.project_code}`}
        title={data.name}
        subtitle={`${data.department?.name || ""} · ${data.geography?.state || ""} (${data.geography?.district || ""})`}
        actions={
          <Badge variant={statusVariant(data.status)} className="px-3 py-1 text-sm">
            {formatStatusLabel(data.status)}
          </Badge>
        }
      />

      <div className="mx-auto max-w-7xl space-y-6 px-4 py-8">
        {/* Financial Categories + Separated Physical Progress */}
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
          <Card>
            <CardHeader>
              <CardDescription>Sanctioned Amount</CardDescription>
              <CardTitle className="text-xl">{formatINR(data.financials.sanctioned)}</CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader>
              <CardDescription>Released Amount</CardDescription>
              <CardTitle className="text-xl">{formatINR(data.financials.released)}</CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader>
              <CardDescription>Recorded Expenditure</CardDescription>
              <CardTitle className="text-xl text-emerald-700">
                {formatINR(data.financials.recorded_expenditure)}
              </CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader>
              <CardDescription>Unspent Released Balance</CardDescription>
              <CardTitle className="text-xl text-amber-700">
                {data.financials.unspent_calculable
                  ? formatINR(data.financials.unspent_released_balance)
                  : "Not calculable"}
              </CardTitle>
            </CardHeader>
          </Card>
          <Card className="border-navy-200 bg-navy-50/40">
            <CardHeader>
              <CardDescription>Official Physical Progress</CardDescription>
              <CardTitle className="text-xl text-navy-900">
                {data.physical_progress.official_physical_progress_pct !== null
                  ? `${data.physical_progress.official_physical_progress_pct}%`
                  : "Not reported"}
              </CardTitle>
            </CardHeader>
            <CardContent className="text-[11px] text-slate-600">
              {data.physical_progress.separation_notice}
            </CardContent>
          </Card>
        </div>

        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle>Project Details &amp; Geography</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-xs">
              <p className="text-sm text-slate-700">{data.description}</p>
              <div className="grid grid-cols-2 gap-2 pt-2">
                <div>
                  <span className="text-slate-500">Scheme:</span>{" "}
                  <span className="font-medium">{data.scheme?.name || "—"}</span>
                </div>
                <div>
                  <span className="text-slate-500">Gov Level:</span>{" "}
                  <span className="font-medium">{data.government_level}</span>
                </div>
                <div>
                  <span className="text-slate-500">State / District:</span>{" "}
                  <span className="font-medium">
                    {data.geography.state} / {data.geography.district}
                  </span>
                </div>
                <div>
                  <span className="text-slate-500">Block / Local Body:</span>{" "}
                  <span className="font-medium">
                    {data.geography.block} · {data.geography.local_body}
                  </span>
                </div>
                <div>
                  <span className="text-slate-500">Start Date:</span>{" "}
                  <span className="font-medium">{formatDate(data.dates.start_date)}</span>
                </div>
                <div>
                  <span className="text-slate-500">Expected Completion:</span>{" "}
                  <span className="font-medium">
                    {formatDate(data.dates.expected_completion_date)}
                  </span>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Listed Contractors &amp; Contracts</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-xs">
              {(data.contractors || []).length === 0 ? (
                <div className="text-slate-500">
                  No contractor publicly listed in source record.
                </div>
              ) : (
                data.contractors.map((c: any) => (
                  <div key={c.id} className="rounded-lg border border-slate-100 p-3">
                    <div className="font-semibold text-slate-900">{c.name}</div>
                    <div className="text-slate-500">
                      Reg: {c.registration_number || "—"} (
                      {c.registration_authority || "Public Registry"})
                    </div>
                    <div className="mt-1 flex justify-between">
                      <span>Contract: {c.contract_reference || "—"}</span>
                      <span className="font-semibold">{formatINR(c.contract_amount)}</span>
                    </div>
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        </div>

        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle>Supporting Documents</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-xs">
              {(data.documents || []).map((d: any) => (
                <div key={d.id} className="flex items-center justify-between rounded-lg border p-3">
                  <div>
                    <div className="font-semibold">{d.title}</div>
                    <div className="text-slate-500">
                      {formatStatusLabel(d.document_type)} · {formatDate(d.published_date)}
                    </div>
                  </div>
                  <a
                    href={d.file_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 text-navy-700 hover:underline"
                  >
                    Source <ExternalLink className="h-3.5 w-3.5" />
                  </a>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Original Government Source Provenance</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-xs">
              <div>
                <span className="text-slate-500">Source:</span>{" "}
                <span className="font-semibold">{data.source_provenance.source_name}</span>
              </div>
              <div>
                <span className="text-slate-500">External ID:</span>{" "}
                <span className="font-mono">{data.source_provenance.external_record_id}</span>
              </div>
              <div>
                <span className="text-slate-500">Last Synchronized:</span>{" "}
                <span>{formatDate(data.source_provenance.last_synced_at)}</span>
              </div>
              <div>
                <span className="text-slate-500">Verification:</span>{" "}
                <Badge variant={statusVariant(data.source_provenance.verification_status)}>
                  {formatStatusLabel(data.source_provenance.verification_status)}
                </Badge>
              </div>
              {data.source_provenance.source_url && (
                <a
                  href={data.source_provenance.source_url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 font-medium text-navy-700 hover:underline"
                >
                  View Original Record URL <ExternalLink className="h-3.5 w-3.5" />
                </a>
              )}
              <div className="pt-2">
                <Link href="/feedback" className="text-amber-700 hover:underline">
                  Report a data discrepancy for this project →
                </Link>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
