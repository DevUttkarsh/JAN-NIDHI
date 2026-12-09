(function (global) {
  "use strict";

  function resolveApiBaseUrl() {
    if (global.__JANNIDHI_API_URL__) {
      return String(global.__JANNIDHI_API_URL__).replace(/\/$/, "");
    }
    var loc = global.location;
    if (!loc) return "http://localhost:8000/api/v1";
    // When served directly by FastAPI (port 8000 or same origin in production)
    if (loc.port === "8000" || (!loc.port && loc.hostname !== "localhost" && loc.hostname !== "127.0.0.1")) {
      return loc.origin + "/api/v1";
    }
    // Local static server (e.g. port 3000 / 5500) -> point to FastAPI on 8000
    if (loc.hostname === "localhost" || loc.hostname === "127.0.0.1") {
      return "http://" + loc.hostname + ":8000/api/v1";
    }
    return loc.origin + "/api/v1";
  }

  function escapeHtml(value) {
    if (value === null || value === undefined) return "";
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function formatINR(value) {
    if (value === null || value === undefined || value === "") return "Not reported";
    var num = Number(value);
    if (!Number.isFinite(num)) return "Not reported";
    if (Math.abs(num) >= 1e7) {
      return "\u20B9" + (num / 1e7).toLocaleString("en-IN", { maximumFractionDigits: 2 }) + " Cr";
    }
    if (Math.abs(num) >= 1e5) {
      return "\u20B9" + (num / 1e5).toLocaleString("en-IN", { maximumFractionDigits: 2 }) + " L";
    }
    return "\u20B9" + num.toLocaleString("en-IN", { maximumFractionDigits: 0 });
  }

  function formatDate(iso) {
    if (!iso) return "Not synced yet";
    var d = new Date(iso);
    if (Number.isNaN(d.getTime())) return String(iso);
    return d.toLocaleDateString("en-IN", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    });
  }

  function formatDateTime(iso) {
    if (!iso) return "Not synced yet";
    var d = new Date(iso);
    if (Number.isNaN(d.getTime())) return String(iso);
    return d.toLocaleString("en-IN", {
      day: "2-digit",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  }

  function formatStatusLabel(status) {
    if (!status) return "Unknown";
    return String(status)
      .replace(/_/g, " ")
      .replace(/\b\w/g, function (c) { return c.toUpperCase(); });
  }

  function statusVariant(status) {
    switch (status) {
      case "active":
      case "connected":
      case "completed":
      case "verified":
      case "released":
      case "success":
      case "resolved":
        return "success";
      case "in_progress":
      case "under_review":
      case "pending_authorization":
      case "submitted":
        return "warning";
      case "delayed":
      case "stalled":
      case "failed":
      case "failed_synchronization":
      case "flagged":
        return "danger";
      case "not_integrated":
      case "temporarily_unavailable":
        return "muted";
      default:
        return "navy";
    }
  }

  global.JanNidhiConfig = {
    getApiBaseUrl: resolveApiBaseUrl,
    escapeHtml: escapeHtml,
    formatINR: formatINR,
    formatDate: formatDate,
    formatDateTime: formatDateTime,
    formatStatusLabel: formatStatusLabel,
    statusVariant: statusVariant,
  };
})(window);
