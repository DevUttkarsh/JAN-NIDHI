const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

export function getApiBaseUrl(): string {
  return API_BASE.replace(/\/$/, "");
}

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem("jan_nidhi_access_token");
}

export function setStoredAuth(payload: {
  access_token: string;
  refresh_token: string;
  role: string;
  email: string;
  full_name: string;
}) {
  if (typeof window === "undefined") return;
  window.localStorage.setItem("jan_nidhi_access_token", payload.access_token);
  window.localStorage.setItem("jan_nidhi_refresh_token", payload.refresh_token);
  window.localStorage.setItem(
    "jan_nidhi_user",
    JSON.stringify({ role: payload.role, email: payload.email, full_name: payload.full_name }),
  );
}

export function clearStoredAuth() {
  if (typeof window === "undefined") return;
  window.localStorage.removeItem("jan_nidhi_access_token");
  window.localStorage.removeItem("jan_nidhi_refresh_token");
  window.localStorage.removeItem("jan_nidhi_user");
}

export async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers || {});
  if (!headers.has("Content-Type") && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const res = await fetch(`${getApiBaseUrl()}${path}`, {
    ...options,
    headers,
    cache: "no-store",
  });

  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const errBody = await res.json();
      detail = errBody.detail || detail;
    } catch {
      // ignore parse failure
    }
    throw new Error(detail);
  }

  return res.json() as Promise<T>;
}
