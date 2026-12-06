"use client";

import Link from "next/link";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { ExternalLink, Eye, FileText, X } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { formatDate, formatStatusLabel } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Select } from "@/components/ui/input";

export default function DocumentsPage() {
  const [search, setSearch] = useState("");
  const [docType, setDocType] = useState("");
  const [selectedDoc, setSelectedDoc] = useState<any | null>(null);

  const { data: docs = [], isLoading } = useQuery({
    queryKey: ["documents", docType, search],
    queryFn: () => {
      const params = new URLSearchParams();
      if (docType) params.set("document_type", docType);
      if (search) params.set("search", search);
      const qs = params.toString();
      return apiFetch<any[]>(`/documents${qs ? `?${qs}` : ""}`);
    },
  });

  return (
    <div>
      <PageHeader
        badge="Documents & Evidence"
        title="Official Sanction Orders, Utilization Certificates & Audit Evidence"
        subtitle="Inspect extracted evidence inline or follow the original government source URL."
      />
      <div className="mx-auto max-w-7xl px-4 py-8">
        <div className="mb-6 flex flex-wrap gap-3">
          <Input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search documents & evidence..."
            className="max-w-sm"
          />
          <Select value={docType} onChange={(e) => setDocType(e.target.value)} className="max-w-xs">
            <option value="">All Document Types</option>
            <option value="sanction_order">Sanction Order</option>
            <option value="utilization_certificate">Utilization Certificate</option>
            <option value="progress_report">Progress Report</option>
            <option value="audit_report">Audit Report</option>
          </Select>
        </div>

        {isLoading ? (
          <div className="text-sm text-slate-500">Loading documents...</div>
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {docs.map((d) => (
              <Card key={d.id}>
                <CardHeader>
                  <div className="flex items-center justify-between gap-2">
                    <Badge variant="navy">{formatStatusLabel(d.document_type)}</Badge>
                    <Badge variant={statusVariant(d.verification_status)}>
                      {formatStatusLabel(d.verification_status)}
                    </Badge>
                  </div>
                  <CardTitle className="mt-1 flex items-start gap-2 text-base">
                    <FileText className="mt-0.5 h-4 w-4 shrink-0 text-navy-700 dark:text-amber-300" />
                    <span>{d.title}</span>
                  </CardTitle>
                  <CardDescription>
                    {d.department_name} · {d.state_name || "Central"}
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-3 text-xs">
                  {d.extracted_text && (
                    <p className="line-clamp-3 rounded-lg bg-slate-50 p-2.5 text-slate-700 dark:bg-slate-800 dark:text-slate-200">
                      {d.extracted_text}
                    </p>
                  )}
                  <div className="flex flex-wrap items-center justify-between gap-2 text-slate-500">
                    <span>
                      Published: {formatDate(d.published_date)} · {d.source_name}
                    </span>
                    <div className="flex items-center gap-3">
                      <Button
                        type="button"
                        size="sm"
                        variant="outline"
                        onClick={() => setSelectedDoc(d)}
                      >
                        <Eye className="h-3.5 w-3.5" /> View Evidence
                      </Button>
                      <a
                        href={d.file_url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 font-semibold text-navy-700 hover:underline dark:text-amber-300"
                      >
                        Source <ExternalLink className="h-3.5 w-3.5" />
                      </a>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>

      {selectedDoc && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4">
          <Card className="w-full max-w-2xl">
            <CardHeader>
              <div className="flex items-start justify-between gap-2">
                <div>
                  <Badge variant={statusVariant(selectedDoc.verification_status)}>
                    {formatStatusLabel(selectedDoc.document_type)} ·{" "}
                    {formatStatusLabel(selectedDoc.verification_status)}
                  </Badge>
                  <CardTitle className="mt-2">{selectedDoc.title}</CardTitle>
                  <CardDescription>
                    {selectedDoc.department_name} · {selectedDoc.state_name || "Central"} ·{" "}
                    {formatDate(selectedDoc.published_date)}
                  </CardDescription>
                </div>
                <button
                  type="button"
                  onClick={() => setSelectedDoc(null)}
                  className="rounded p-1 text-slate-500 hover:bg-slate-100"
                >
                  <X className="h-5 w-5" />
                </button>
              </div>
            </CardHeader>
            <CardContent className="space-y-4 text-sm">
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-4 leading-relaxed dark:border-slate-700 dark:bg-slate-800">
                {selectedDoc.extracted_text || "No extracted text stored."}
              </div>
              <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                {selectedDoc.project_id ? (
                  <Link
                    href={`/projects/${selectedDoc.project_id}`}
                    className="font-semibold text-navy-700 hover:underline dark:text-amber-300"
                  >
                    Open Linked Project ({selectedDoc.project_name}) →
                  </Link>
                ) : (
                  <span />
                )}
                <Button size="sm" onClick={() => setSelectedDoc(null)}>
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
