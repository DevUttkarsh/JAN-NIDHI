import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";
import { QueryProvider } from "@/components/providers/QueryProvider";
import { ThemeProvider } from "@/components/providers/ThemeProvider";
import { PublicShell } from "@/components/layout/PublicShell";

export const metadata: Metadata = {
  title: "JAN NIDHI — National Government Fund Tracking & Accountability Platform",
  description:
    "Every Rupee Accounted For. Every Project Visible. Independent public transparency and monitoring platform for India.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="min-h-screen font-sans antialiased transition-colors">
        <ThemeProvider>
          <QueryProvider>
            <PublicShell>{children}</PublicShell>
          </QueryProvider>
        </ThemeProvider>
      </body>
    </html>
  );
}
