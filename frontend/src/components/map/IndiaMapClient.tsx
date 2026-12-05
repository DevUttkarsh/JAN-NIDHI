"use client";

import "leaflet/dist/leaflet.css";
import L from "leaflet";
import { useEffect, useRef } from "react";
import { formatINR, formatStatusLabel } from "@/lib/utils";

interface MarkerItem {
  id: string;
  project_code: string;
  name: string;
  status: string;
  department_name: string;
  state_name: string;
  district_name: string | null;
  latitude: number;
  longitude: number;
  released: number;
  recorded_expenditure: number;
  official_physical_progress_pct: number | null;
}

export function IndiaMapClient({ markers }: { markers: MarkerItem[] }) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<L.Map | null>(null);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = L.map(containerRef.current).setView([22.5, 80.9], 5);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors",
    }).addTo(map);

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
    markers.forEach((m) => {
      const color =
        m.status === "completed" ? "#15803d" : m.status === "delayed" ? "#dc2626" : "#0f2942";

      const circle = L.circleMarker([m.latitude, m.longitude], {
        radius: 9,
        fillColor: color,
        color: "#ffffff",
        weight: 2,
        opacity: 1,
        fillOpacity: 0.9,
      });

      circle.bindPopup(`
        <div style="font-size:12px;line-height:1.45;min-width:210px">
          <div style="font-weight:700;color:#0f2942">${m.name}</div>
          <div style="color:#64748b;margin-bottom:4px">${m.project_code} · ${m.state_name}</div>
          <div>Status: <strong>${formatStatusLabel(m.status)}</strong></div>
          <div>Released: <strong>${formatINR(m.released)}</strong></div>
          <div>Expenditure: <strong>${formatINR(m.recorded_expenditure)}</strong></div>
          <div>Physical Progress: <strong>${m.official_physical_progress_pct ?? "N/A"}%</strong></div>
          <div style="margin-top:6px"><a href="/projects/${m.id}" style="color:#1e4e79;font-weight:600">View Project Details →</a></div>
        </div>
      `);
      circle.addTo(layerGroup);
    });

    return () => {
      layerGroup.remove();
    };
  }, [markers]);

  return <div ref={containerRef} className="h-[520px] w-full rounded-xl border border-slate-200" />;
}
