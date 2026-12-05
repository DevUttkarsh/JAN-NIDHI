import * as React from "react";
import { cn } from "@/lib/utils";

type BadgeVariant = "default" | "success" | "warning" | "danger" | "muted" | "navy";

const VARIANT_CLASSES: Record<BadgeVariant, string> = {
  default: "bg-slate-100 text-slate-800 border-slate-200",
  success: "bg-emerald-50 text-emerald-800 border-emerald-200",
  warning: "bg-amber-50 text-amber-800 border-amber-200",
  danger: "bg-rose-50 text-rose-800 border-rose-200",
  muted: "bg-slate-100 text-slate-500 border-slate-200",
  navy: "bg-navy-50 text-navy-800 border-navy-100",
};

export function Badge({
  className,
  variant = "default",
  ...props
}: React.HTMLAttributes<HTMLSpanElement> & { variant?: BadgeVariant }) {
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium",
        VARIANT_CLASSES[variant],
        className,
      )}
      {...props}
    />
  );
}

export function statusVariant(status: string | null | undefined): BadgeVariant {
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
