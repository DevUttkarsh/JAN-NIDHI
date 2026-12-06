"use client";

import dynamic from "next/dynamic";
import Link from "next/link";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Crosshair, FileCheck2, Flame, X } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { formatINR, formatStatusLabel } from "@/lib/utils";
import type { MarkerItem } from "@/components/map/IndiaMapClient";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Select } from "@/components/ui/input";

const IndiaMapClient = dynamic(
  () => import("@/components/map/IndiaMapClient").then((mod) => mod.IndiaMapClient),
  {
    ssr: false,
    loading: () => (
      <div className="flex h-[540px] items-center justify-center text-sm text-slate-500">
        Loading India Map...
      </div>
    ),
  },
);

export default function IndiaMapPage() {
  const [stateId, setStateId] = useState("");
  const [status, setStatus] = useState("");
  const [category, setCategory] = useState("");
  const [showHeatmap, setShowHeatmap] = useState(true);
  const [areaSelectMode, setAreaSelectMode] = useState(false);
  const [selectedArea, setSelectedArea] = useState<{
    lat: number;
    lon: number;
    radiusKm: number;
  } | null>(null);

  const { data: states = [] } = useQuery({
    queryKey: ["map-states"],
    queryFn: () => apiFetch<any[]>("/states"),
  });

  const { data: markers = [] } = useQuery({
    queryKey: ["map-markers", stateId, status, category, selectedArea],
    queryFn: () => {
      const params = new URLSearchParams();
      if (stateId) params.set("state_id", stateId);
      if (status) params.set("status", status);
      if (category) params.set("category", category);
      if (selectedArea) {
        params.set("center_lat", String(selectedArea.lat));
        params.set("center_lon", String(selectedArea.lon));
        params.set("radius_km", String(selectedArea.radiusKm));
      }
      const qs = params.toString();
      return apiFetch<MarkerItem[]>(`/geography/map-markers${qs ? `?${qs}` : ""}`);
    },
  });

  return (
    <div>
      <PageHeader
        badge="India Map & Heatmap"
        title="Geospatial Project Explorer & Area Sanction Inspector"
        subtitle="Toggle the fund intensity heatmap, click anywhere on the map to select a region, and inspect sanctioned roads, buildings, and official evidence."
      />
      <div className="mx-auto max-w-7xl space-y-6 px-4 py-8">
        {/* Filter + Heatmap + Area Selection Toolbar */}
        <div className="flex flex-wrap items-center gap-3">
          <Select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="max-w-[210px]"
          >
            <option value="">All Work Categories</option>
            <option value="road">Roads &amp; Highways</option>
            <option value="building">Buildings, Schools &amp; Hospitals</option>
            <option value="water_supply">Water Supply</option>
            <option value="drainage">Drainage &amp; Sewerage</option>
            <option value="infrastructure">Other Infrastructure</option>
          </Select>

          <Select
            value={stateId}
            onChange={(e) => setStateId(e.target.value)}
            className="max-w-[200px]"
          >
            <option value="">All States &amp; UTs</option>
            {states.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </Select>

          <Select
            value={status}
            onChange={(e) => setStatus(e.target.value)}
            className="max-w-[180px]"
          >
            <option value="">All Statuses</option>
            <option value="in_progress">In Progress</option>
            <option value="completed">Completed</option>
            <option value="delayed">Delayed</option>
          </Select>

          <Button
            type="button"
            variant={showHeatmap ? "secondary" : "outline"}
            size="sm"
            onClick={() => setShowHeatmap((v) => !v)}
          >
            <Flame className="h-4 w-4" /> {showHeatmap ? "Heatmap: ON" : "Heatmap: OFF"}
          </Button>

          <Button
            type="button"
            variant={areaSelectMode ? "primary" : "outline"}
            size="sm"
            onClick={() => setAreaSelectMode((v) => !v)}
          >
            <Crosshair className="h-4 w-4" />{" "}
            {areaSelectMode ? "Click Map to Select Area..." : "Select Area on Map"}
          </Button>

          {selectedArea && (
            <div className="flex items-center gap-2 rounded-lg border border-amber-300 bg-amber-50 px-3 py-1.5 text-xs dark:border-amber-700 dark:bg-amber-950">
              <span>
                Area: ({selectedArea.lat}, {selectedArea.lon}) · {selectedArea.radiusKm} km
              </span>
              <input
                type="range"
                min={50}
                max={600}
                step={25}
                value={selectedArea.radiusKm}
                onChange={(e) =>
                  setSelectedArea((prev) =>
                    prev ? { ...prev, radiusKm: Number(e.target.value) } : null,
                  )
                }
                aria-label="Area radius km"
              />
              <button
                type="button"
                onClick={() => {
                  setSelectedArea(null);
                  setAreaSelectMode(false);
                }}
                className="text-rose-600 hover:text-rose-800"
                title="Clear selected area"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
          )}
        </div>

        <IndiaMapClient
          markers={markers}
          showHeatmap={showHeatmap}
          areaSelectMode={areaSelectMode}
          selectedArea={selectedArea}
          onSelectArea={(area) => {
            setSelectedArea(area);
            setAreaSelectMode(false);
          }}
        />

        <Card>
          <CardHeader>
            <CardTitle>
              {selectedArea
                ? `Sanctioned Works & Evidence in Selected Area (${markers.length} found within ${selectedArea.radiusKm} km)`
                : `Sanctioned Projects & Verified Coordinates (${markers.length})`}
            </CardTitle>
            <CardDescription>
              Filter by Roads, Buildings, or click &ldquo;Select Area on Map&rdquo; to inspect works
              sanctioned in that region along with official evidence excerpts.
            </CardDescription>
          </CardHeader>
          <CardContent className="grid gap-3 md:grid-cols-2">
            {markers.map((m) => (
              <div
                key={m.id}
                className="rounded-xl border border-slate-200 p-4 text-xs dark:border-slate-700"
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="font-mono text-[11px] text-slate-500">
                      {m.project_code} · {formatStatusLabel(m.category)} · ({m.latitude.toFixed(3)},{" "}
                      {m.longitude.toFixed(3)})
                    </div>
                    <Link
                      href={`/projects/${m.id}`}
                      className="mt-0.5 block text-sm font-semibold text-navy-900 hover:underline dark:text-white"
                    >
                      {m.name}
                    </Link>
                    <div className="text-slate-500">
                      {m.state_name} · {m.district_name} · {m.department_name}
                    </div>
                  </div>
                  <Badge variant={statusVariant(m.status)}>{formatStatusLabel(m.status)}</Badge>
                </div>

                <div className="mt-2 grid grid-cols-3 gap-2 rounded-lg bg-slate-50 p-2 dark:bg-slate-800">
                  <div>
                    Sanctioned: <strong>{formatINR(m.sanctioned)}</strong>
                  </div>
                  <div>
                    Released: <strong>{formatINR(m.released)}</strong>
                  </div>
                  <div>
                    Physical: <strong>{m.official_physical_progress_pct ?? "N/A"}%</strong>
                  </div>
                </div>

                {m.primary_evidence_excerpt && (
                  <div className="mt-2 rounded-lg border border-emerald-200 bg-emerald-50/60 p-2.5 text-[11px] text-slate-700 dark:border-emerald-900 dark:bg-emerald-950/50 dark:text-slate-200">
                    <div className="mb-0.5 flex items-center gap-1 font-semibold text-emerald-800 dark:text-emerald-300">
                      <FileCheck2 className="h-3.5 w-3.5" /> Evidence ({m.evidence_count}):{" "}
                      {m.primary_evidence_title}
                    </div>
                    <p>{m.primary_evidence_excerpt}</p>
                  </div>
                )}
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
