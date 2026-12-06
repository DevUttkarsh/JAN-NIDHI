"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { ExternalLink, Eye, FileCheck2, X } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { formatDate, formatINR, formatStatusLabel } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export default function ProjectDetailPage() {
  const params = useParams<{ id: string }>();
  const [previewDoc, setPreviewDoc] = useState<any | null>(null);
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
        badge={`Project ${data.project_code} · ${formatStatusLabel(data.category)}`}
        title={data.name}
        subtitle={`${data.department?.name || ""} · ${data.geography?.state || ""} (${data.geography?.district || ""})`}
        actions={
          <Badge variant={statusVariant(data.status)} className="px-3 py-1 text-sm">
            {formatStatusLabel(data.status)}
          </Badge>
        }
      />

      <div className="mx-auto max-w-7xl space-y-6 px-4 py-8">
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
          <Card className="border-navy-200 bg-navy-50/40 dark:border-navy-700 dark:bg-navy-900/40">
            <CardHeader>
              <CardDescription>Official Physical Progress</CardDescription>
              <CardTitle className="text-xl text-navy-900 dark:text-white">
                {data.physical_progress.official_physical_progress_pct !== null
                  ? `${data.physical_progress.official_physical_progress_pct}%`
                  : "Not reported"}
              </CardTitle>
            </CardHeader>
            <CardContent className="text-[11px] text-slate-600 dark:text-slate-300">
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
              <p className="text-sm text-slate-700 dark:text-slate-300">{data.description}</p>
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
                  <span className="text-slate-500">Coordinates:</span>{" "}
                  <span className="font-mono">
                    {data.geography.latitude?.toFixed(4)}, {data.geography.longitude?.toFixed(4)}
                  </span>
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
                  <div
                    key={c.id}
                    className="rounded-lg border border-slate-100 p-3 dark:border-slate-800"
                  >
                    <div className="font-semibold">{c.name}</div>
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

        {/* Inline Supporting Documents & Evidence */}
        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <FileCheck2 className="h-4 w-4 text-emerald-600" />
                Official Evidence &amp; Supporting Documents ({data.documents?.length || 0})
              </CardTitle>
              <CardDescription>
                Verified sanction orders, utilization certificates, and inspection reports
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-3 text-xs">
              {(data.documents || []).length === 0 ? (
                <div className="text-slate-500">No supporting documents attached yet.</div>
              ) : (
                data.documents.map((d: any) => (
                  <div
                    key={d.id}
                    className="rounded-lg border border-slate-200 p-3 dark:border-slate-800"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <div className="font-semibold text-navy-900 dark:text-white">{d.title}</div>
                        <div className="text-slate-500">
                          {formatStatusLabel(d.document_type)} · {formatDate(d.published_date)}
                        </div>
                      </div>
                      <Badge variant={statusVariant(d.verification_status)}>
                        {formatStatusLabel(d.verification_status)}
                      </Badge>
                    </div>
                    {d.extracted_text && (
                      <p className="mt-2 rounded bg-slate-50 p-2.5 text-slate-700 dark:bg-slate-800 dark:text-slate-200">
                        {d.extracted_text}
                      </p>
                    )}
                    <div className="mt-2 flex items-center gap-3">
                      <Button
                        type="button"
                        size="sm"
                        variant="outline"
                        onClick={() => setPreviewDoc(d)}
                      >
                        <Eye className="h-3.5 w-3.5" /> View Full Evidence
                      </Button>
                      <a
                        href={d.file_url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 text-navy-700 hover:underline dark:text-amber-300"
                      >
                        Source URL <ExternalLink className="h-3.5 w-3.5" />
                      </a>
                    </div>
                  </div>
                ))
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Original Government Source &amp; Raw API Evidence</CardTitle>
              <CardDescription>
                Immutable provenance preserved from authorized source snapshot
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-2.5 text-xs">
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
              {data.source_provenance.raw_record_payload && (
                <div>
                  <div className="mb-1 font-semibold text-slate-600 dark:text-slate-300">
                    Raw Source Record Snapshot:
                  </div>
                  <pre className="max-h-48 overflow-auto rounded-lg bg-slate-900 p-3 text-[11px] text-emerald-300">
                    {JSON.stringify(data.source_provenance.raw_record_payload, null, 2)}
                  </pre>
                </div>
              )}
              {data.source_provenance.source_url && (
                <a
                  href={data.source_provenance.source_url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 font-medium text-navy-700 hover:underline dark:text-amber-300"
                >
                  Open Original Government Record <ExternalLink className="h-3.5 w-3.5" />
                </a>
              )}
              <div className="pt-1">
                <Link
                  href="/feedback"
                  className="text-amber-700 hover:underline dark:text-amber-400"
                >
                  Report a data discrepancy for this project →
                </Link>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Inline Evidence Modal */}
      {previewDoc && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4">
          <Card className="w-full max-w-2xl">
            <CardHeader>
              <div className="flex items-start justify-between gap-2">
                <div>
                  <Badge variant={statusVariant(previewDoc.verification_status)}>
                    {formatStatusLabel(previewDoc.document_type)} ·{" "}
                    {formatStatusLabel(previewDoc.verification_status)}
                  </Badge>
                  <CardTitle className="mt-2">{previewDoc.title}</CardTitle>
                  <CardDescription>
                    Published: {formatDate(previewDoc.published_date)}
                  </CardDescription>
                </div>
                <button
                  type="button"
                  onClick={() => setPreviewDoc(null)}
                  className="rounded p-1 text-slate-500 hover:bg-slate-100"
                >
                  <X className="h-5 w-5" />
                </button>
              </div>
            </CardHeader>
            <CardContent className="space-y-4 text-sm">
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-4 leading-relaxed dark:border-slate-700 dark:bg-slate-800">
                {previewDoc.extracted_text || "No extracted text summary stored for this document."}
              </div>
              <div className="flex items-center justify-between text-xs text-slate-500">
                <span>Source URL: {previewDoc.source_url || previewDoc.file_url}</span>
                <Button size="sm" onClick={() => setPreviewDoc(null)}>
                  Close
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
