"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { LogOut, RefreshCw, Shield } from "lucide-react";
import { apiFetch, clearStoredAuth, getStoredToken } from "@/lib/api";
import { formatDate, formatINR, formatStatusLabel } from "@/lib/utils";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Select, Textarea } from "@/components/ui/input";

const ADMIN_MODULES = [
  { id: "dashboard", label: "1. Admin Dashboard" },
  { id: "users", label: "2. User Management" },
  { id: "roles", label: "3. Roles & Permissions" },
  { id: "sources", label: "4. API Source Management" },
  { id: "connectors", label: "5. Connector Configuration" },
  { id: "sync", label: "6. Data Synchronization" },
  { id: "sync_history", label: "7. Sync History" },
  { id: "departments", label: "8. Department Management" },
  { id: "schemes", label: "9. Scheme Management" },
  { id: "projects", label: "10. Project Management" },
  { id: "financial_review", label: "11. Financial Record Review" },
  { id: "contractors", label: "12. Contractor Management" },
  { id: "documents", label: "13. Document Management" },
  { id: "verification", label: "14. Data Verification" },
  { id: "quality", label: "15. Data Quality Reports" },
  { id: "feedback", label: "16. Citizen Feedback" },
  { id: "audit", label: "17. Audit Logs" },
  { id: "ai_config", label: "18. AI Configuration" },
  { id: "settings", label: "19. Platform Settings" },
] as const;

type ModuleId = (typeof ADMIN_MODULES)[number]["id"];

export default function AdminPortalPage() {
  const router = useRouter();
  const qc = useQueryClient();
  const [active, setActive] = useState<ModuleId>("dashboard");
  const [ready, setReady] = useState(false);

  useEffect(() => {
    if (!getStoredToken()) {
      router.replace("/admin/login");
      return;
    }
    setReady(true);
  }, [router]);

  const { data: me } = useQuery({
    queryKey: ["admin-me"],
    queryFn: () => apiFetch<any>("/auth/me"),
    enabled: ready,
  });
  const { data: overview } = useQuery({
    queryKey: ["admin-overview"],
    queryFn: () => apiFetch<any>("/admin/overview"),
    enabled: ready,
  });
  const { data: connectors = [] } = useQuery({
    queryKey: ["admin-connectors"],
    queryFn: () => apiFetch<any[]>("/admin/connectors"),
    enabled: ready,
  });
  const { data: syncHistory = [] } = useQuery({
    queryKey: ["admin-sync-history"],
    queryFn: () => apiFetch<any[]>("/admin/sync-history"),
    enabled: ready,
  });
  const { data: qualityReports = [] } = useQuery({
    queryKey: ["admin-quality"],
    queryFn: () => apiFetch<any[]>("/admin/quality-reports"),
    enabled: ready,
  });
  const { data: feedbackList = [] } = useQuery({
    queryKey: ["admin-feedback"],
    queryFn: () => apiFetch<any[]>("/admin/feedback"),
    enabled: ready,
  });
  const { data: auditLogs = [] } = useQuery({
    queryKey: ["admin-audit"],
    queryFn: () => apiFetch<any[]>("/admin/audit-logs"),
    enabled: ready && active === "audit",
  });
  const { data: users = [] } = useQuery({
    queryKey: ["admin-users"],
    queryFn: () => apiFetch<any[]>("/users"),
    enabled: ready && active === "users",
  });
  const { data: rolesData } = useQuery({
    queryKey: ["admin-roles"],
    queryFn: () => apiFetch<any>("/users/roles"),
    enabled: ready && active === "roles",
  });
  const { data: sourcesBundle } = useQuery({
    queryKey: ["admin-sources"],
    queryFn: () => apiFetch<any>("/sources"),
    enabled: ready && active === "sources",
  });
  const { data: settingsList = [] } = useQuery({
    queryKey: ["admin-settings"],
    queryFn: () => apiFetch<any[]>("/admin/settings"),
    enabled: ready && (active === "ai_config" || active === "settings"),
  });
  const { data: verifications = [] } = useQuery({
    queryKey: ["admin-verifications"],
    queryFn: () => apiFetch<any[]>("/admin/verifications"),
    enabled: ready && (active === "verification" || active === "financial_review"),
  });
  const { data: departments = [] } = useQuery({
    queryKey: ["admin-departments"],
    queryFn: () => apiFetch<any[]>("/departments"),
    enabled: ready && (active === "departments" || active === "schemes"),
  });
  const { data: schemes = [] } = useQuery({
    queryKey: ["admin-schemes"],
    queryFn: () => apiFetch<any[]>("/schemes"),
    enabled: ready && active === "schemes",
  });
  const { data: projectsData } = useQuery({
    queryKey: ["admin-projects"],
    queryFn: () => apiFetch<{ items: any[] }>("/projects?page_size=50"),
    enabled: ready && active === "projects",
  });
  const { data: contractors = [] } = useQuery({
    queryKey: ["admin-contractors"],
    queryFn: () => apiFetch<any[]>("/contractors"),
    enabled: ready && active === "contractors",
  });
  const { data: docs = [] } = useQuery({
    queryKey: ["admin-documents"],
    queryFn: () => apiFetch<any[]>("/documents"),
    enabled: ready && active === "documents",
  });

  // Mutations
  const syncMutation = useMutation({
    mutationFn: (connectorId: string) =>
      apiFetch(`/admin/connectors/${connectorId}/sync`, { method: "POST" }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["admin-connectors"] });
      qc.invalidateQueries({ queryKey: ["admin-sync-history"] });
      qc.invalidateQueries({ queryKey: ["admin-overview"] });
    },
  });

  const syncAllMutation = useMutation({
    mutationFn: () => apiFetch<{ open_public_feed?: { records_fetched?: number } }>("/admin/sync-all", { method: "POST" }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["admin-connectors"] });
      qc.invalidateQueries({ queryKey: ["admin-sync-history"] });
      qc.invalidateQueries({ queryKey: ["admin-overview"] });
    },
  });

  const toggleConnectorMutation = useMutation({
    mutationFn: ({ id, is_enabled }: { id: string; is_enabled: boolean }) =>
      apiFetch(`/admin/connectors/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ is_enabled }),
      }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["admin-connectors"] }),
  });

  // Verification form
  const [verifyProjectId, setVerifyProjectId] = useState("");
  const [verifyNotes, setVerifyNotes] = useState("");
  const [verifyStatus, setVerifyStatus] = useState("verified");
  const verifyMutation = useMutation({
    mutationFn: () =>
      apiFetch("/admin/verifications", {
        method: "POST",
        body: JSON.stringify({
          entity_type: "project",
          entity_id: verifyProjectId,
          new_status: verifyStatus,
          review_notes: verifyNotes,
          discrepancy_flag: verifyStatus === "flagged",
        }),
      }),
    onSuccess: () => {
      setVerifyNotes("");
      qc.invalidateQueries({ queryKey: ["admin-verifications"] });
    },
  });

  // User creation form
  const [newUserEmail, setNewUserEmail] = useState("");
  const [newUserName, setNewUserName] = useState("");
  const [newUserPass, setNewUserPass] = useState("");
  const [newUserRole, setNewUserRole] = useState("data_reviewer");
  const createUserMutation = useMutation({
    mutationFn: () =>
      apiFetch("/users", {
        method: "POST",
        body: JSON.stringify({
          email: newUserEmail,
          full_name: newUserName,
          password: newUserPass,
          role_code: newUserRole,
        }),
      }),
    onSuccess: () => {
      setNewUserEmail("");
      setNewUserName("");
      setNewUserPass("");
      qc.invalidateQueries({ queryKey: ["admin-users"] });
    },
  });

  // Source creation form
  const [srcCode, setSrcCode] = useState("");
  const [srcName, setSrcName] = useState("");
  const [srcUrl, setSrcUrl] = useState("");
  const createSourceMutation = useMutation({
    mutationFn: () =>
      apiFetch("/admin/sources", {
        method: "POST",
        body: JSON.stringify({
          code: srcCode,
          name: srcName,
          source_type: "state_ifms",
          base_url: srcUrl,
          integration_status: "pending_authorization",
        }),
      }),
    onSuccess: () => {
      setSrcCode("");
      setSrcName("");
      setSrcUrl("");
      qc.invalidateQueries({ queryKey: ["admin-sources"] });
      qc.invalidateQueries({ queryKey: ["admin-connectors"] });
    },
  });

  // Department & Scheme creation forms
  const [deptName, setDeptName] = useState("");
  const [deptCode, setDeptCode] = useState("");
  const createDeptMutation = useMutation({
    mutationFn: () =>
      apiFetch("/admin/departments", {
        method: "POST",
        body: JSON.stringify({
          name: deptName,
          code: deptCode || null,
          government_level_code: "central",
        }),
      }),
    onSuccess: () => {
      setDeptName("");
      setDeptCode("");
      qc.invalidateQueries({ queryKey: ["admin-departments"] });
    },
  });

  const [schemeName, setSchemeName] = useState("");
  const [schemeDeptId, setSchemeDeptId] = useState("");
  const createSchemeMutation = useMutation({
    mutationFn: () =>
      apiFetch("/admin/schemes", {
        method: "POST",
        body: JSON.stringify({
          name: schemeName,
          department_id: schemeDeptId || departments[0]?.id,
          government_level_code: "central",
        }),
      }),
    onSuccess: () => {
      setSchemeName("");
      qc.invalidateQueries({ queryKey: ["admin-schemes"] });
    },
  });

  // Document upload form
  const [docTitle, setDocTitle] = useState("");
  const [docType, setDocType] = useState("sanction_order");
  const [docSourceUrl, setDocSourceUrl] = useState("");
  const [docText, setDocText] = useState("");
  const uploadDocMutation = useMutation({
    mutationFn: () => {
      const form = new FormData();
      form.append("title", docTitle);
      form.append("document_type", docType);
      form.append("source_url", docSourceUrl);
      if (docText) form.append("extracted_text", docText);
      return apiFetch("/admin/documents", { method: "POST", body: form });
    },
    onSuccess: () => {
      setDocTitle("");
      setDocSourceUrl("");
      setDocText("");
      qc.invalidateQueries({ queryKey: ["admin-documents"] });
    },
  });

  // Feedback moderation
  const moderateFeedbackMutation = useMutation({
    mutationFn: ({
      id,
      status,
      admin_response,
    }: {
      id: string;
      status: string;
      admin_response: string;
    }) =>
      apiFetch(`/admin/feedback/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ status, admin_response }),
      }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["admin-feedback"] }),
  });

  const [aiProvider, setAiProvider] = useState("fallback");
  const updateSettingMutation = useMutation({
    mutationFn: () =>
      apiFetch("/admin/settings/ai_config", {
        method: "PUT",
        body: JSON.stringify({
          value_json: {
            provider: aiProvider,
            supported_languages: ["en", "hi"],
            citation_strict_mode: true,
          },
        }),
      }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["admin-settings"] }),
  });

  if (!ready) {
    return <div className="p-8 text-sm text-slate-500">Checking authentication...</div>;
  }

  return (
    <div className="flex min-h-screen flex-col md:flex-row">
      <aside className="w-full shrink-0 border-r border-slate-200 bg-navy-900 text-slate-200 md:w-64">
        <div className="border-b border-slate-800 p-4">
          <div className="flex items-center gap-2 font-bold text-white">
            <Shield className="h-5 w-5 text-amber-300" />
            JAN NIDHI Admin
          </div>
          <div className="mt-1 text-xs text-slate-400">
            {me?.full_name || "Administrator"} · {me?.role ? formatStatusLabel(me.role) : ""}
          </div>
        </div>

        <nav className="max-h-[70vh] space-y-0.5 overflow-y-auto p-2 text-xs">
          {ADMIN_MODULES.map((m) => (
            <button
              key={m.id}
              type="button"
              onClick={() => setActive(m.id)}
              className={`block w-full rounded-lg px-3 py-2 text-left font-medium transition ${
                active === m.id ? "bg-amber-500 text-navy-900" : "text-slate-300 hover:bg-navy-800"
              }`}
            >
              {m.label}
            </button>
          ))}
        </nav>

        <div className="border-t border-slate-800 p-3 text-xs">
          <Link href="/" className="mb-2 block text-slate-300 hover:text-white">
            ← Public Citizen Portal
          </Link>
          <button
            type="button"
            onClick={() => {
              clearStoredAuth();
              router.push("/admin/login");
            }}
            className="inline-flex items-center gap-1.5 text-rose-300 hover:text-rose-200"
          >
            <LogOut className="h-3.5 w-3.5" /> Sign Out
          </button>
        </div>
      </aside>

      <div className="flex-1 p-6">
        <h1 className="mb-6 text-2xl font-bold text-navy-900">
          {ADMIN_MODULES.find((m) => m.id === active)?.label}
        </h1>

        {active === "dashboard" && overview && (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Card>
              <CardHeader>
                <CardDescription>Integrated Sources</CardDescription>
                <CardTitle>{overview.total_integrated_sources}</CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader>
                <CardDescription>Active Connectors</CardDescription>
                <CardTitle>{overview.active_connectors}</CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader>
                <CardDescription>Failed Connectors</CardDescription>
                <CardTitle className="text-rose-600">{overview.failed_connectors}</CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader>
                <CardDescription>Total Imported Records</CardDescription>
                <CardTitle>{overview.total_imported_records}</CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader>
                <CardDescription>Records Pending Review</CardDescription>
                <CardTitle className="text-amber-700">{overview.records_pending_review}</CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader>
                <CardDescription>Data Quality Warnings</CardDescription>
                <CardTitle>{overview.data_quality_warnings}</CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader>
                <CardDescription>Database Health</CardDescription>
                <CardTitle className="text-emerald-700">
                  {overview.database_health?.healthy ? "Healthy" : "Degraded"}
                </CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader>
                <CardDescription>Background Jobs</CardDescription>
                <CardTitle className="text-sm">{overview.background_job_status}</CardTitle>
              </CardHeader>
            </Card>
          </div>
        )}

        {active === "users" && (
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Create Staff / Reviewer Account</CardTitle>
              </CardHeader>
              <CardContent className="grid gap-3 sm:grid-cols-4">
                <Input
                  value={newUserName}
                  onChange={(e) => setNewUserName(e.target.value)}
                  placeholder="Full name"
                />
                <Input
                  value={newUserEmail}
                  onChange={(e) => setNewUserEmail(e.target.value)}
                  placeholder="Email"
                />
                <Input
                  type="password"
                  value={newUserPass}
                  onChange={(e) => setNewUserPass(e.target.value)}
                  placeholder="Password (8+ chars)"
                />
                <div className="flex gap-2">
                  <Select value={newUserRole} onChange={(e) => setNewUserRole(e.target.value)}>
                    <option value="data_reviewer">Data Reviewer</option>
                    <option value="data_administrator">Data Administrator</option>
                    <option value="super_administrator">Super Administrator</option>
                    <option value="public_citizen">Public Citizen</option>
                  </Select>
                  <Button
                    onClick={() => createUserMutation.mutate()}
                    disabled={!newUserEmail || !newUserPass}
                  >
                    Add
                  </Button>
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="overflow-x-auto p-0">
                <table className="w-full text-left text-xs">
                  <thead className="border-b bg-slate-50">
                    <tr>
                      <th className="p-3">Name</th>
                      <th className="p-3">Email</th>
                      <th className="p-3">Role</th>
                      <th className="p-3">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y">
                    {users.map((u) => (
                      <tr key={u.id}>
                        <td className="p-3 font-medium">{u.full_name}</td>
                        <td className="p-3">{u.email}</td>
                        <td className="p-3">{u.role_name}</td>
                        <td className="p-3">
                          <Badge variant={u.is_active ? "success" : "muted"}>
                            {u.is_active ? "Active" : "Inactive"}
                          </Badge>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </CardContent>
            </Card>
          </div>
        )}

        {active === "roles" && rolesData && (
          <div className="grid gap-4 md:grid-cols-2">
            {(rolesData.roles || []).map((r: any) => (
              <Card key={r.id}>
                <CardHeader>
                  <CardTitle>{r.name}</CardTitle>
                  <CardDescription>{r.code}</CardDescription>
                </CardHeader>
                <CardContent className="text-xs text-slate-600">{r.description}</CardContent>
              </Card>
            ))}
          </div>
        )}

        {active === "sources" && (
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Register Authorized Government Source</CardTitle>
              </CardHeader>
              <CardContent className="grid gap-3 sm:grid-cols-4">
                <Input
                  value={srcCode}
                  onChange={(e) => setSrcCode(e.target.value)}
                  placeholder="Code (e.g. KA_IFMS)"
                />
                <Input
                  value={srcName}
                  onChange={(e) => setSrcName(e.target.value)}
                  placeholder="Official Source Name"
                />
                <Input
                  value={srcUrl}
                  onChange={(e) => setSrcUrl(e.target.value)}
                  placeholder="https://..."
                />
                <Button
                  onClick={() => createSourceMutation.mutate()}
                  disabled={!srcCode || !srcName || !srcUrl}
                >
                  Register Source
                </Button>
              </CardContent>
            </Card>
            <div className="grid gap-3 md:grid-cols-2">
              {(sourcesBundle?.sources || []).map((s: any) => (
                <Card key={s.id}>
                  <CardHeader>
                    <CardTitle className="text-sm">{s.name}</CardTitle>
                    <CardDescription>
                      {s.code} · {formatStatusLabel(s.integration_status)}
                    </CardDescription>
                  </CardHeader>
                </Card>
              ))}
            </div>
          </div>
        )}

        {(active === "connectors" || active === "sync") && (
          <div className="space-y-3">
            <Card>
              <CardContent className="flex flex-wrap items-center justify-between gap-3 p-4 text-xs">
                <div>
                  <div className="font-semibold text-navy-900">
                    Live Open-Data &amp; Connector Sync
                  </div>
                  <div className="text-slate-500">
                    Fetches live official datasets from data.gov.in &amp; World Bank India API,
                    plus any configured OGD/IFMS/PFMS/PAIMANA endpoints.
                  </div>
                </div>
                <Button
                  size="sm"
                  onClick={() => syncAllMutation.mutate()}
                  disabled={syncAllMutation.isPending}
                >
                  <RefreshCw className="h-3.5 w-3.5" />{" "}
                  {syncAllMutation.isPending ? "Syncing..." : "Fetch Live Open Data & Sync All"}
                </Button>
              </CardContent>
            </Card>
            {syncAllMutation.isSuccess && (
              <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-xs text-emerald-800">
                Live sync completed ({syncAllMutation.data?.open_public_feed?.records_fetched ?? 0}{" "}
                open-data catalog &amp; fiscal records processed).
              </div>
            )}
            {connectors.map((c) => (
              <Card key={c.id}>
                <CardContent className="flex flex-wrap items-center justify-between gap-3 p-4 text-xs">
                  <div>
                    <div className="font-semibold text-navy-900">{c.display_name}</div>
                    <div className="text-slate-500">
                      Key: {c.connector_key} · Schedule: {c.schedule_cron || "Manual"} · Last Run:{" "}
                      {formatStatusLabel(c.last_run_status)}
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() =>
                        toggleConnectorMutation.mutate({ id: c.id, is_enabled: !c.is_enabled })
                      }
                    >
                      {c.is_enabled ? "Disable" : "Enable"}
                    </Button>
                    <Button
                      size="sm"
                      onClick={() => syncMutation.mutate(c.id)}
                      disabled={syncMutation.isPending}
                    >
                      <RefreshCw className="h-3.5 w-3.5" /> Run Sync
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}

        {active === "sync_history" && (
          <Card>
            <CardContent className="overflow-x-auto p-0">
              <table className="w-full text-left text-xs">
                <thead className="border-b bg-slate-50">
                  <tr>
                    <th className="p-3">Source</th>
                    <th className="p-3">Status</th>
                    <th className="p-3">Fetched</th>
                    <th className="p-3">Inserted</th>
                    <th className="p-3">Started</th>
                  </tr>
                </thead>
                <tbody className="divide-y">
                  {syncHistory.map((sh) => (
                    <tr key={sh.id}>
                      <td className="p-3 font-medium">{sh.source_name}</td>
                      <td className="p-3">
                        <Badge variant={statusVariant(sh.status)}>
                          {formatStatusLabel(sh.status)}
                        </Badge>
                      </td>
                      <td className="p-3">{sh.records_fetched}</td>
                      <td className="p-3">{sh.records_inserted}</td>
                      <td className="p-3">{formatDate(sh.started_at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardContent>
          </Card>
        )}

        {active === "departments" && (
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Add Department Record</CardTitle>
              </CardHeader>
              <CardContent className="flex flex-wrap gap-3">
                <Input
                  value={deptName}
                  onChange={(e) => setDeptName(e.target.value)}
                  placeholder="Department Name"
                  className="max-w-sm"
                />
                <Input
                  value={deptCode}
                  onChange={(e) => setDeptCode(e.target.value)}
                  placeholder="Code"
                  className="max-w-[140px]"
                />
                <Button onClick={() => createDeptMutation.mutate()} disabled={!deptName}>
                  Add Department
                </Button>
              </CardContent>
            </Card>
            <div className="grid gap-3 md:grid-cols-2">
              {departments.map((d) => (
                <Card key={d.id}>
                  <CardHeader>
                    <CardTitle className="text-sm">{d.name}</CardTitle>
                    <CardDescription>
                      {d.code} · {d.state_name}
                    </CardDescription>
                  </CardHeader>
                </Card>
              ))}
            </div>
          </div>
        )}

        {active === "schemes" && (
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Add Government Scheme</CardTitle>
              </CardHeader>
              <CardContent className="flex flex-wrap gap-3">
                <Input
                  value={schemeName}
                  onChange={(e) => setSchemeName(e.target.value)}
                  placeholder="Scheme Name"
                  className="max-w-sm"
                />
                <Select
                  value={schemeDeptId}
                  onChange={(e) => setSchemeDeptId(e.target.value)}
                  className="max-w-xs"
                >
                  <option value="">Select Department</option>
                  {departments.map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.name}
                    </option>
                  ))}
                </Select>
                <Button onClick={() => createSchemeMutation.mutate()} disabled={!schemeName}>
                  Add Scheme
                </Button>
              </CardContent>
            </Card>
            <div className="grid gap-3 md:grid-cols-2">
              {schemes.map((s) => (
                <Card key={s.id}>
                  <CardHeader>
                    <CardTitle className="text-sm">{s.name}</CardTitle>
                    <CardDescription>
                      {s.scheme_code} · {s.department_name}
                    </CardDescription>
                  </CardHeader>
                </Card>
              ))}
            </div>
          </div>
        )}

        {active === "projects" && (
          <div className="grid gap-3 md:grid-cols-2">
            {(projectsData?.items || []).map((p) => (
              <Card key={p.id}>
                <CardHeader>
                  <CardTitle className="text-sm">
                    {p.project_code} — {p.name}
                  </CardTitle>
                  <CardDescription>
                    {p.state_name} · Released: {formatINR(p.released)} · Physical:{" "}
                    {p.official_physical_progress_pct ?? "N/A"}%
                  </CardDescription>
                </CardHeader>
              </Card>
            ))}
          </div>
        )}

        {active === "contractors" && (
          <div className="grid gap-3 md:grid-cols-2">
            {contractors.map((c) => (
              <Card key={c.id}>
                <CardHeader>
                  <CardTitle className="text-sm">{c.name}</CardTitle>
                  <CardDescription>Reg: {c.registration_number || "—"}</CardDescription>
                </CardHeader>
              </Card>
            ))}
          </div>
        )}

        {active === "documents" && (
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Register / Upload Approved Supporting Document</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="grid gap-3 sm:grid-cols-3">
                  <Input
                    value={docTitle}
                    onChange={(e) => setDocTitle(e.target.value)}
                    placeholder="Document Title"
                  />
                  <Select value={docType} onChange={(e) => setDocType(e.target.value)}>
                    <option value="sanction_order">Sanction Order</option>
                    <option value="utilization_certificate">Utilization Certificate</option>
                    <option value="progress_report">Progress Report</option>
                    <option value="audit_report">Audit Report</option>
                  </Select>
                  <Input
                    value={docSourceUrl}
                    onChange={(e) => setDocSourceUrl(e.target.value)}
                    placeholder="Official Source PDF URL"
                  />
                </div>
                <Textarea
                  value={docText}
                  onChange={(e) => setDocText(e.target.value)}
                  placeholder="Extracted text summary for RAG search (optional)"
                />
                <Button
                  onClick={() => uploadDocMutation.mutate()}
                  disabled={!docTitle || !docSourceUrl}
                >
                  Publish Document
                </Button>
              </CardContent>
            </Card>
            <div className="grid gap-3 md:grid-cols-2">
              {docs.map((d) => (
                <Card key={d.id}>
                  <CardHeader>
                    <CardTitle className="text-sm">{d.title}</CardTitle>
                    <CardDescription>
                      {formatStatusLabel(d.document_type)} ·{" "}
                      {formatStatusLabel(d.verification_status)}
                    </CardDescription>
                  </CardHeader>
                </Card>
              ))}
            </div>
          </div>
        )}

        {(active === "verification" || active === "financial_review") && (
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Add Verification Annotation</CardTitle>
                <CardDescription>
                  Preserves original government financial &amp; project source data intact
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-3">
                <Input
                  value={verifyProjectId}
                  onChange={(e) => setVerifyProjectId(e.target.value)}
                  placeholder="Project UUID"
                />
                <Select value={verifyStatus} onChange={(e) => setVerifyStatus(e.target.value)}>
                  <option value="verified">Verified</option>
                  <option value="under_review">Under Review</option>
                  <option value="flagged">Flagged for Inconsistency</option>
                </Select>
                <Textarea
                  value={verifyNotes}
                  onChange={(e) => setVerifyNotes(e.target.value)}
                  placeholder="Reviewer notes..."
                />
                <Button
                  onClick={() => verifyMutation.mutate()}
                  disabled={!verifyProjectId || !verifyNotes}
                >
                  Save Annotation
                </Button>
              </CardContent>
            </Card>
            <Card>
              <CardHeader>
                <CardTitle>Verification Audit Trail</CardTitle>
              </CardHeader>
              <CardContent className="space-y-2 text-xs">
                {verifications.map((v) => (
                  <div key={v.id} className="rounded border p-3">
                    <div className="font-semibold">
                      {v.entity_type} · {v.entity_id}
                    </div>
                    <div>
                      Status: {v.new_status} · {v.review_notes}
                    </div>
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>
        )}

        {active === "quality" && (
          <div className="space-y-3">
            {qualityReports.map((q) => (
              <Card key={q.id}>
                <CardContent className="flex items-center justify-between p-4 text-xs">
                  <div>
                    <div className="font-semibold">
                      {q.category} ({q.entity_type})
                    </div>
                    <div className="text-slate-600">{q.summary}</div>
                  </div>
                  <Badge variant={statusVariant(q.severity)}>{q.severity}</Badge>
                </CardContent>
              </Card>
            ))}
          </div>
        )}

        {active === "feedback" && (
          <div className="space-y-3">
            {feedbackList.map((f) => (
              <Card key={f.id}>
                <CardContent className="space-y-2 p-4 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="font-semibold">{f.subject}</span>
                    <Badge variant={statusVariant(f.status)}>{formatStatusLabel(f.status)}</Badge>
                  </div>
                  <p className="text-slate-600">{f.message}</p>
                  <div className="flex gap-2">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() =>
                        moderateFeedbackMutation.mutate({
                          id: f.id,
                          status: "under_review",
                          admin_response: "Assigned to Data Reviewer.",
                        })
                      }
                    >
                      Mark Under Review
                    </Button>
                    <Button
                      size="sm"
                      onClick={() =>
                        moderateFeedbackMutation.mutate({
                          id: f.id,
                          status: "resolved",
                          admin_response: "Verified and updated in source queue.",
                        })
                      }
                    >
                      Resolve
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}

        {active === "audit" && (
          <Card>
            <CardContent className="overflow-x-auto p-0">
              <table className="w-full text-left text-xs">
                <thead className="border-b bg-slate-50">
                  <tr>
                    <th className="p-3">Actor</th>
                    <th className="p-3">Action</th>
                    <th className="p-3">Resource</th>
                    <th className="p-3">Timestamp</th>
                  </tr>
                </thead>
                <tbody className="divide-y">
                  {auditLogs.map((a) => (
                    <tr key={a.id}>
                      <td className="p-3">{a.actor_email}</td>
                      <td className="p-3 font-mono">{a.action}</td>
                      <td className="p-3">
                        {a.resource_type} ({a.resource_id})
                      </td>
                      <td className="p-3">{formatDate(a.created_at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardContent>
          </Card>
        )}

        {(active === "ai_config" || active === "settings") && (
          <Card>
            <CardHeader>
              <CardTitle>AI &amp; Platform Configuration</CardTitle>
              <CardDescription>
                Configure provider-agnostic AI backend (Hosted OpenAI, Ollama, or Grounded Fallback)
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4 text-xs">
              <div className="flex items-center gap-3">
                <Select
                  value={aiProvider}
                  onChange={(e) => setAiProvider(e.target.value)}
                  className="max-w-xs"
                >
                  <option value="fallback">Database-Grounded Fallback (Zero Key)</option>
                  <option value="nvidia">NVIDIA NIM (moonshotai/kimi-k3.1-pro)</option>
                  <option value="hosted_openai">Hosted OpenAI-Compatible API</option>
                  <option value="ollama">Local / Self-Hosted Ollama</option>
                </Select>
                <Button size="sm" onClick={() => updateSettingMutation.mutate()}>
                  Save AI Config
                </Button>
              </div>
              <pre className="rounded-lg bg-slate-100 p-3 text-[11px]">
                {JSON.stringify(settingsList, null, 2)}
              </pre>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
