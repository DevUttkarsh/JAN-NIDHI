"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Download } from "lucide-react";
import { apiFetch, getApiBaseUrl } from "@/lib/api";
import { formatDate, formatINR, formatStatusLabel } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input, Select } from "@/components/ui/input";

export default function ExpenditureTrackerPage() {
  const [search, setSearch] = useState("");
  const [sortBy, setSortBy] = useState<"record_date" | "amount">("record_date");
  const [sortDir, setSortDir] = useState<"desc" | "asc">("desc");
  const [page, setPage] = useState(1);

  const queryStr = new URLSearchParams({
    ...(search ? { search } : {}),
    sort_by: sortBy,
    sort_dir: sortDir,
    page: String(page),
    page_size: "15",
  }).toString();

  const { data, isLoading } = useQuery({
    queryKey: ["expenditures", queryStr],
    queryFn: () => apiFetch<any>(`/expenditure?${queryStr}`),
  });

  const csvUrl = `${getApiBaseUrl()}/expenditure/export.csv${search ? `?search=${encodeURIComponent(search)}` : ""}`;

  return (
    <div>
      <PageHeader
        badge="Expenditure Tracker"
        title="Recorded Government Expenditure Ledger"
        subtitle="Searchable, sortable, and paginated expenditure entries with source traceability and CSV export."
        actions={
          <a href={csvUrl} download>
            <Button variant="outline" size="sm">
              <Download className="h-4 w-4" /> Export CSV
            </Button>
          </a>
        }
      />
      <div className="mx-auto max-w-7xl space-y-4 px-4 py-8">
        <div className="flex flex-wrap gap-3">
          <Input
            value={search}
            onChange={(e) => {
              setPage(1);
              setSearch(e.target.value);
            }}
            placeholder="Search project, department, voucher, category..."
            className="max-w-sm"
          />
          <Select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value as "record_date" | "amount")}
            className="max-w-[180px]"
          >
            <option value="record_date">Sort by Date</option>
            <option value="amount">Sort by Amount</option>
          </Select>
          <Select
            value={sortDir}
            onChange={(e) => setSortDir(e.target.value as "desc" | "asc")}
            className="max-w-[150px]"
          >
            <option value="desc">Descending</option>
            <option value="asc">Ascending</option>
          </Select>
        </div>

        <Card>
          <CardContent className="overflow-x-auto p-0">
            <table className="w-full text-left text-xs">
              <thead className="border-b bg-slate-50 text-slate-600">
                <tr>
                  <th className="p-3">Record ID</th>
                  <th className="p-3">Project</th>
                  <th className="p-3">Department</th>
                  <th className="p-3">Scheme</th>
                  <th className="p-3 text-right">Amount</th>
                  <th className="p-3">Category</th>
                  <th className="p-3">FY</th>
                  <th className="p-3">Date</th>
                  <th className="p-3">Source</th>
                  <th className="p-3">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y">
                {isLoading ? (
                  <tr>
                    <td colSpan={10} className="p-6 text-center text-slate-500">
                      Loading records...
                    </td>
                  </tr>
                ) : (
                  (data?.items || []).map((row: any) => (
                    <tr key={row.id} className="hover:bg-slate-50">
                      <td className="p-3 font-mono text-[11px]">
                        {row.external_record_id || row.id.slice(0, 8)}
                      </td>
                      <td className="p-3 font-medium">{row.project_name || "—"}</td>
                      <td className="p-3">{row.department_name || "—"}</td>
                      <td className="p-3">{row.scheme_name || "—"}</td>
                      <td className="p-3 text-right font-semibold">{formatINR(row.amount)}</td>
                      <td className="p-3">{formatStatusLabel(row.expenditure_category)}</td>
                      <td className="p-3">{row.financial_year}</td>
                      <td className="p-3">{formatDate(row.record_date)}</td>
                      <td className="p-3">{row.source_name || "—"}</td>
                      <td className="p-3">
                        <Badge variant={statusVariant(row.verification_status)}>
                          {formatStatusLabel(row.verification_status)}
                        </Badge>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </CardContent>
        </Card>

        {data && (
          <div className="flex items-center justify-between text-xs text-slate-600">
            <span>
              Showing page {data.page} of {data.total_pages} ({data.total} records)
            </span>
            <div className="flex gap-2">
              <Button
                variant="outline"
                size="sm"
                disabled={page <= 1}
                onClick={() => setPage((p) => p - 1)}
              >
                Previous
              </Button>
              <Button
                variant="outline"
                size="sm"
                disabled={page >= data.total_pages}
                onClick={() => setPage((p) => p + 1)}
              >
                Next
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
