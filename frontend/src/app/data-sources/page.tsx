"use client";

import { useQuery } from "@tanstack/react-query";
import { ExternalLink } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { formatDate, formatStatusLabel } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export default function DataSourcesPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["sources"],
    queryFn: () => apiFetch<{ sources: any[] }>("/sources"),
  });

  return (
    <div>
      <PageHeader
        badge="Data Sources"
        title="Authorized Government Data Sources & API Connectors"
        subtitle="Transparent status, update frequency, and documented coverage limitations for every candidate source."
      />
      <div className="mx-auto max-w-7xl px-4 py-8">
        {isLoading ? (
          <div className="text-sm text-slate-500">Loading data sources...</div>
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {(data?.sources || []).map((s) => (
              <Card key={s.id}>
                <CardHeader>
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono text-xs text-slate-500">
                      {s.code} · {formatStatusLabel(s.source_type)}
                    </span>
                    <Badge variant={statusVariant(s.integration_status)}>
                      {formatStatusLabel(s.integration_status)}
                    </Badge>
                  </div>
                  <CardTitle className="mt-1">{s.name}</CardTitle>
                  <CardDescription>
                    Frequency: {s.update_frequency || "Documented per dataset"} · Last sync:{" "}
                    {s.last_synced_at ? formatDate(s.last_synced_at) : "Not yet synced"}
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-2 text-xs">
                  <div className="flex flex-wrap gap-1.5">
                    {(s.dataset_categories || []).map((c: string) => (
                      <Badge key={c} variant="default">
                        {c}
                      </Badge>
                    ))}
                  </div>
                  <p className="text-slate-600">
                    <strong>Limitations:</strong> {s.coverage_limitations || "—"}
                  </p>
                  {s.last_error && (
                    <p className="text-rose-600">
                      <strong>Last Error:</strong> {s.last_error}
                    </p>
                  )}
                  <a
                    href={s.base_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 font-medium text-navy-700 hover:underline"
                  >
                    {s.base_url} <ExternalLink className="h-3.5 w-3.5" />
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
