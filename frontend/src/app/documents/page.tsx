"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { ExternalLink, FileText } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { formatDate, formatStatusLabel } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Select } from "@/components/ui/input";

export default function DocumentsPage() {
  const [search, setSearch] = useState("");
  const [docType, setDocType] = useState("");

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
        badge="Documents & Reports"
        title="Official Sanction Orders, Utilization Certificates & Reports"
        subtitle="Supporting public documents indexed for transparency and AI-assisted citation."
      />
      <div className="mx-auto max-w-7xl px-4 py-8">
        <div className="mb-6 flex flex-wrap gap-3">
          <Input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search documents..."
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
                    <FileText className="mt-0.5 h-4 w-4 shrink-0 text-navy-700" />
                    <span>{d.title}</span>
                  </CardTitle>
                  <CardDescription>
                    {d.department_name} · {d.state_name || "Central"}
                  </CardDescription>
                </CardHeader>
                <CardContent className="flex items-center justify-between text-xs text-slate-500">
                  <span>
                    Published: {formatDate(d.published_date)} · {d.source_name}
                  </span>
                  <a
                    href={d.file_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 font-semibold text-navy-700 hover:underline"
                  >
                    Original PDF <ExternalLink className="h-3.5 w-3.5" />
                  </a>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
