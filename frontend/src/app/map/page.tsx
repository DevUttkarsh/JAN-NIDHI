"use client";

import dynamic from "next/dynamic";
import Link from "next/link";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import { formatINR, formatStatusLabel } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Select } from "@/components/ui/input";

const IndiaMapClient = dynamic(
  () => import("@/components/map/IndiaMapClient").then((mod) => mod.IndiaMapClient),
  {
    ssr: false,
    loading: () => (
      <div className="flex h-[520px] items-center justify-center text-sm text-slate-500">
        Loading India Map...
      </div>
    ),
  },
);

export default function IndiaMapPage() {
  const [stateId, setStateId] = useState("");
  const [status, setStatus] = useState("");

  const { data: states = [] } = useQuery({
    queryKey: ["map-states"],
    queryFn: () => apiFetch<any[]>("/states"),
  });

  const { data: markers = [] } = useQuery({
    queryKey: ["map-markers", stateId, status],
    queryFn: () => {
      const params = new URLSearchParams();
      if (stateId) params.set("state_id", stateId);
      if (status) params.set("status", status);
      const qs = params.toString();
      return apiFetch<any[]>(`/geography/map-markers${qs ? `?${qs}` : ""}`);
    },
  });

  return (
    <div>
      <PageHeader
        badge="India Map"
        title="Geospatial Project Explorer (India)"
        subtitle="Displays only projects with verified geographical coordinates from official sources. Coordinates are never invented."
      />
      <div className="mx-auto max-w-7xl space-y-6 px-4 py-8">
        <div className="flex flex-wrap gap-3">
          <Select value={stateId} onChange={(e) => setStateId(e.target.value)} className="max-w-xs">
            <option value="">All States &amp; UTs</option>
            {states.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </Select>
          <Select value={status} onChange={(e) => setStatus(e.target.value)} className="max-w-xs">
            <option value="">All Project Statuses</option>
            <option value="in_progress">In Progress</option>
            <option value="completed">Completed</option>
            <option value="delayed">Delayed</option>
          </Select>
        </div>

        <IndiaMapClient markers={markers} />

        <Card>
          <CardHeader>
            <CardTitle>Plotted Projects ({markers.length})</CardTitle>
          </CardHeader>
          <CardContent className="grid gap-3 md:grid-cols-2">
            {markers.map((m) => (
              <Link
                key={m.id}
                href={`/projects/${m.id}`}
                className="flex items-center justify-between rounded-lg border p-3 text-xs hover:bg-slate-50"
              >
                <div>
                  <div className="font-semibold text-navy-900">{m.name}</div>
                  <div className="text-slate-500">
                    {m.state_name} · {m.district_name} · {formatINR(m.released)} released
                  </div>
                </div>
                <Badge variant={statusVariant(m.status)}>{formatStatusLabel(m.status)}</Badge>
              </Link>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
