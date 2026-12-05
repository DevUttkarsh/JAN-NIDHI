import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatINR(amount: number | string | null | undefined, compact = true): string {
  if (amount === null || amount === undefined || amount === "") {
    return "Not available";
  }
  const num = typeof amount === "string" ? Number(amount) : amount;
  if (Number.isNaN(num)) {
    return "Not available";
  }
  if (compact) {
    if (Math.abs(num) >= 1e7) {
      return `₹${(num / 1e7).toFixed(2)} Cr`;
    }
    if (Math.abs(num) >= 1e5) {
      return `₹${(num / 1e5).toFixed(2)} L`;
    }
  }
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(num);
}

export function formatDate(value: string | null | undefined): string {
  if (!value) return "—";
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return value;
  return d.toLocaleDateString("en-IN", { day: "2-digit", month: "short", year: "numeric" });
}

export function formatStatusLabel(status: string | null | undefined): string {
  if (!status) return "Unknown";
  if (status === "not_integrated") return "Not integrated";
  return status.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}
