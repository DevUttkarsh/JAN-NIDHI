"use client";

import Link from "next/link";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import { formatDate, formatINR } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

export default function ContractorsPage() {
  const [search, setSearch] = useState("");
  const { data: contractors = [], isLoading } = useQuery({
    queryKey: ["contractors", search],
    queryFn: () =>
      apiFetch<any[]>(`/contractors${search ? `?search=${encodeURIComponent(search)}` : ""}`),
  });

  return (
    <div>
      <PageHeader
        badge="Contractor Directory"
        title="Publicly Listed Contractors & Executing Agencies"
        subtitle="Displays officially disclosed registration and contract award details without confidential personal data or accusatory classifications."
      />
      <div className="mx-auto max-w-7xl px-4 py-8">
        <Input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search contractor name or registration number..."
          className="mb-6 max-w-sm"
        />
        {isLoading ? (
          <div className="text-sm text-slate-500">Loading contractors...</div>
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {contractors.map((c) => (
              <Card key={c.id}>
                <CardHeader>
                  <CardTitle>{c.name}</CardTitle>
                  <CardDescription>
                    Reg No: {c.registration_number || "Not disclosed"} · Authority:{" "}
                    {c.registration_authority || "—"}
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-2 text-xs">
                  {(c.contracts || []).map((ct: any) => (
                    <Link
                      key={ct.project_id}
                      href={`/projects/${ct.project_id}`}
                      className="block rounded-lg border border-slate-100 p-2.5 hover:bg-slate-50"
                    >
                      <div className="font-semibold text-navy-900">{ct.project_name}</div>
                      <div className="mt-1 flex justify-between text-slate-500">
                        <span>
                          {ct.department_name} · Award: {formatDate(ct.award_date)}
                        </span>
                        <span className="font-semibold text-slate-900">
                          {formatINR(ct.contract_amount)}
                        </span>
                      </div>
                    </Link>
                  ))}
                  <div className="text-[11px] text-slate-400">
                    Source: {c.source_name || "Official Disclosure"}
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
