"use client";

import "leaflet/dist/leaflet.css";
import L from "leaflet";
import { useEffect, useRef } from "react";
import { formatINR, formatStatusLabel } from "@/lib/utils";

export interface MarkerItem {
  id: string;
  project_code: string;
  name: string;
  category: string;
  status: string;
  department_name: string;
  scheme_name?: string | null;
  state_name: string;
  district_name: string | null;
  latitude: number;
  longitude: number;
  sanctioned: number;
  released: number;
  recorded_expenditure: number;
  official_physical_progress_pct: number | null;
  evidence_count: number;
  primary_evidence_title?: string | null;
  primary_evidence_excerpt?: string | null;
  source_url?: string | null;
}

interface AreaSelection {
  lat: number;
  lon: number;
  radiusKm: number;
}

export function IndiaMapClient({
  markers,
  showHeatmap,
  areaSelectMode,
  selectedArea,
  onSelectArea,
}: {
  markers: MarkerItem[];
  showHeatmap: boolean;
  areaSelectMode: boolean;
  selectedArea: AreaSelection | null;
  onSelectArea: (area: AreaSelection) => void;
}) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<L.Map | null>(null);
  const onSelectAreaRef = useRef(onSelectArea);
  onSelectAreaRef.current = onSelectArea;
  const areaSelectModeRef = useRef(areaSelectMode);
  areaSelectModeRef.current = areaSelectMode;
  const radiusRef = useRef(selectedArea?.radiusKm || 250);
  radiusRef.current = selectedArea?.radiusKm || 250;

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = L.map(containerRef.current).setView([22.5, 80.9], 5);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors",
    }).addTo(map);

    map.on("click", (evt: L.LeafletMouseEvent) => {
      if (areaSelectModeRef.current) {
        onSelectAreaRef.current({
          lat: Number(evt.latlng.lat.toFixed(4)),
          lon: Number(evt.latlng.lng.toFixed(4)),
          radiusKm: radiusRef.current,
        });
      }
    });

    mapRef.current = map;
    return () => {
      map.remove();
      mapRef.current = null;
    };
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    const layerGroup = L.layerGroup().addTo(map);

    // Optional Heatmap density layer weighted by sanctioned amount
    if (showHeatmap && markers.length > 0) {
      const maxSanctioned = Math.max(...markers.map((m) => Number(m.sanctioned || 1)), 1);
      markers.forEach((m) => {
        const intensity = Math.max(0.25, Math.min(1, Number(m.sanctioned || 0) / maxSanctioned));
        L.circle([m.latitude, m.longitude], {
          radius: 95000 * (0.6 + intensity * 0.8),
          stroke: false,
          fillColor: intensity > 0.65 ? "#dc2626" : intensity > 0.35 ? "#f59e0b" : "#0ea5e9",
          fillOpacity: 0.22 + intensity * 0.22,
          interactive: false,
        }).addTo(layerGroup);
        L.circle([m.latitude, m.longitude], {
          radius: 42000,
          stroke: false,
          fillColor: intensity > 0.65 ? "#b91c1c" : "#ea580c",
          fillOpacity: 0.32,
          interactive: false,
        }).addTo(layerGroup);
      });
    }

    // Selected Area Circle
    if (selectedArea) {
      L.circle([selectedArea.lat, selectedArea.lon], {
        radius: selectedArea.radiusKm * 1000,
        color: "#d97706",
        weight: 2.5,
        dashArray: "6 4",
        fillColor: "#f59e0b",
        fillOpacity: 0.12,
      }).addTo(layerGroup);
      L.circleMarker([selectedArea.lat, selectedArea.lon], {
        radius: 6,
        color: "#d97706",
        fillColor: "#fbbf24",
        fillOpacity: 1,
      })
        .bindTooltip(
          `Selected Center (${selectedArea.lat}, ${selectedArea.lon}) · ${selectedArea.radiusKm} km`,
        )
        .addTo(layerGroup);
    }

    // Project markers
    markers.forEach((m) => {
      const color =
        m.category === "road"
          ? "#0f2942"
          : m.category === "building"
            ? "#7c3aed"
            : m.status === "completed"
              ? "#15803d"
              : m.status === "delayed"
                ? "#dc2626"
                : "#0369a1";

      const circle = L.circleMarker([m.latitude, m.longitude], {
        radius: 8,
        fillColor: color,
        color: "#ffffff",
        weight: 2,
        opacity: 1,
        fillOpacity: 0.92,
      });

      circle.bindPopup(`
        <div style="font-size:12px;line-height:1.45;min-width:230px">
          <div style="font-weight:700;color:#0f2942">${m.name}</div>
          <div style="color:#64748b;margin-bottom:4px">${m.project_code} · ${m.state_name} (${formatStatusLabel(m.category)})</div>
          <div>Coordinates: <strong>${m.latitude.toFixed(4)}, ${m.longitude.toFixed(4)}</strong></div>
          <div>Sanctioned: <strong>${formatINR(m.sanctioned)}</strong></div>
          <div>Released: <strong>${formatINR(m.released)}</strong></div>
          <div>Expenditure: <strong>${formatINR(m.recorded_expenditure)}</strong></div>
          <div>Physical Progress: <strong>${m.official_physical_progress_pct ?? "N/A"}%</strong></div>
          <div>Evidence Docs: <strong>${m.evidence_count}</strong></div>
          <div style="margin-top:6px"><a href="/projects/${m.id}" style="color:#1e4e79;font-weight:600">Inspect Project &amp; Evidence →</a></div>
        </div>
      `);
      circle.addTo(layerGroup);
    });

    return () => {
      layerGroup.remove();
    };
  }, [markers, showHeatmap, selectedArea]);

  return (
    <div
      ref={containerRef}
      className={`h-[540px] w-full rounded-xl border border-slate-200 dark:border-slate-700 ${
        areaSelectMode ? "cursor-crosshair ring-2 ring-amber-500" : ""
      }`}
    />
  );
}
