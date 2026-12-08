"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { KeyRound, Mail, Moon, Phone, Sun, UserCheck } from "lucide-react";
import { apiFetch, setStoredAuth } from "@/lib/api";
import { useTheme } from "@/components/providers/ThemeProvider";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

type OtpChannel = "email" | "phone";

export default function CitizenLoginPage() {
  const router = useRouter();
  const { mode, setMode } = useTheme();
  const [tab, setTab] = useState<"otp" | "password">("otp");

  // Password login state (accepts email or phone number)
  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");

  // OTP state
  const [otpChannel, setOtpChannel] = useState<OtpChannel>("email");
  const [otpEmail, setOtpEmail] = useState("");
  const [otpPhone, setOtpPhone] = useState("");
  const [otpCode, setOtpCode] = useState("");
  const [otpSent, setOtpSent] = useState(false);
  const [cooldown, setCooldown] = useState(0);
  const [devPreview, setDevPreview] = useState<string | null>(null);
  const [statusMsg, setStatusMsg] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const activeTarget = otpChannel === "email" ? otpEmail.trim() : otpPhone.trim();

  useEffect(() => {
    if (cooldown <= 0) return;
    const t = setInterval(() => {
      setCooldown((c) => (c <= 1 ? 0 : c - 1));
    }, 1000);
    return () => clearInterval(t);
  }, [cooldown]);

  function handleChannelSwitch(next: OtpChannel) {
    setOtpChannel(next);
    setOtpSent(false);
    setOtpCode("");
    setDevPreview(null);
    setStatusMsg("");
    setError("");
  }

  async function handlePasswordLogin(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await apiFetch<{
        access_token: string;
        refresh_token: string;
        role: string;
        email?: string | null;
        phone_number?: string | null;
        full_name: string;
      }>("/auth/login", {
        method: "POST",
        body: JSON.stringify({ identifier: identifier.trim(), password }),
      });
      setStoredAuth(res);
      router.push(res.role === "public_citizen" ? "/" : "/admin");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleRequestOtp() {
    if (!activeTarget || cooldown > 0 || loading) return;
    setError("");
    setStatusMsg("");
    setDevPreview(null);
    setLoading(true);
    try {
      const res = await apiFetch<{
        message: string;
        channel: OtpChannel;
        resend_cooldown_seconds: number;
        expires_in_seconds: number;
        email_sent: boolean;
        sms_sent: boolean;
        dev_otp_preview: string | null;
      }>("/auth/otp/request", {
        method: "POST",
        body: JSON.stringify(
          otpChannel === "email"
            ? { channel: "email", email: otpEmail.trim(), purpose: "login" }
            : { channel: "phone", phone_number: otpPhone.trim(), purpose: "login" },
        ),
      });
      setOtpSent(true);
      setCooldown(res.resend_cooldown_seconds || 60);
      setDevPreview(res.dev_otp_preview);
      setStatusMsg(
        `${res.message} Valid for ${Math.floor((res.expires_in_seconds || 300) / 60)} minutes.`,
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to send OTP");
    } finally {
      setLoading(false);
    }
  }

  async function handleVerifyOtp(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await apiFetch<{
        access_token: string;
        refresh_token: string;
        role: string;
        email?: string | null;
        phone_number?: string | null;
        full_name: string;
      }>("/auth/otp/verify", {
        method: "POST",
        body: JSON.stringify(
          otpChannel === "email"
            ? { channel: "email", email: otpEmail.trim(), otp_code: otpCode }
            : { channel: "phone", phone_number: otpPhone.trim(), otp_code: otpCode },
        ),
      });
      setStoredAuth(res);
      router.push(res.role === "public_citizen" ? "/" : "/admin");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Invalid OTP");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto flex max-w-lg flex-col gap-4 px-4 py-12">
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div className="inline-flex h-10 w-10 items-center justify-center rounded-lg bg-navy-800 text-amber-300">
              <UserCheck className="h-5 w-5" />
            </div>
            <div className="flex items-center gap-1 rounded-lg border border-slate-200 p-1 text-xs dark:border-slate-700">
              {(["light", "dark", "system"] as const).map((m) => (
                <button
                  key={m}
                  type="button"
                  onClick={() => setMode(m)}
                  className={`inline-flex items-center gap-1 rounded px-2 py-1 capitalize ${
                    mode === m ? "bg-navy-800 text-white" : "text-slate-600 dark:text-slate-300"
                  }`}
                >
                  {m === "dark" ? (
                    <Moon className="h-3 w-3" />
                  ) : m === "light" ? (
                    <Sun className="h-3 w-3" />
                  ) : null}
                  {m}
                </button>
              ))}
            </div>
          </div>
          <CardTitle className="mt-2 text-xl">Citizen Login — JAN NIDHI</CardTitle>
          <CardDescription>
            Sign in using a 6-digit OTP sent to your Email or Phone Number, or with your password
          </CardDescription>
        </CardHeader>

        <CardContent className="space-y-4">
          <div className="grid grid-cols-2 gap-2">
            <Button
              type="button"
              variant={tab === "otp" ? "primary" : "outline"}
              size="sm"
              onClick={() => {
                setTab("otp");
                setError("");
              }}
            >
              <Mail className="h-4 w-4" /> Login with OTP
            </Button>
            <Button
              type="button"
              variant={tab === "password" ? "primary" : "outline"}
              size="sm"
              onClick={() => {
                setTab("password");
                setError("");
              }}
            >
              <KeyRound className="h-4 w-4" /> Password Login
            </Button>
          </div>

          {tab === "otp" ? (
            <form onSubmit={handleVerifyOtp} className="space-y-4">
              <div className="grid grid-cols-2 gap-2 rounded-lg bg-slate-100 p-1 dark:bg-slate-800">
                <button
                  type="button"
                  onClick={() => handleChannelSwitch("email")}
                  className={`inline-flex items-center justify-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium transition ${
                    otpChannel === "email"
                      ? "bg-white text-navy-900 shadow-sm dark:bg-slate-900 dark:text-white"
                      : "text-slate-600 hover:text-slate-900 dark:text-slate-300"
                  }`}
                >
                  <Mail className="h-3.5 w-3.5" /> Email OTP
                </button>
                <button
                  type="button"
                  onClick={() => handleChannelSwitch("phone")}
                  className={`inline-flex items-center justify-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium transition ${
                    otpChannel === "phone"
                      ? "bg-white text-navy-900 shadow-sm dark:bg-slate-900 dark:text-white"
                      : "text-slate-600 hover:text-slate-900 dark:text-slate-300"
                  }`}
                >
                  <Phone className="h-3.5 w-3.5" /> Phone OTP
                </button>
              </div>

              <div>
                <label className="mb-1 block text-xs font-medium">
                  {otpChannel === "email" ? "Email Address" : "Mobile / Phone Number"}
                </label>
                <div className="flex gap-2">
                  {otpChannel === "email" ? (
                    <Input
                      type="email"
                      required
                      value={otpEmail}
                      onChange={(e) => setOtpEmail(e.target.value)}
                      placeholder="you@example.com"
                    />
                  ) : (
                    <Input
                      type="tel"
                      required
                      value={otpPhone}
                      onChange={(e) => setOtpPhone(e.target.value)}
                      placeholder="+91 98765 43210"
                    />
                  )}
                  <Button
                    type="button"
                    variant="secondary"
                    disabled={!activeTarget || cooldown > 0 || loading}
                    onClick={handleRequestOtp}
                    className="shrink-0"
                  >
                    {cooldown > 0 ? `Resend (${cooldown}s)` : otpSent ? "Resend OTP" : "Send OTP"}
                  </Button>
                </div>
                {otpChannel === "phone" && (
                  <p className="mt-1 text-[11px] text-slate-500 dark:text-slate-400">
                    10-digit Indian mobile numbers automatically use +91, or include country code.
                  </p>
                )}
              </div>

              {statusMsg && (
                <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-2.5 text-xs text-emerald-800 dark:border-emerald-800 dark:bg-emerald-950 dark:text-emerald-200">
                  {statusMsg}
                </div>
              )}
              {devPreview && (
                <div className="rounded-lg border border-amber-200 bg-amber-50 p-2.5 text-xs text-amber-900 dark:border-amber-800 dark:bg-amber-950 dark:text-amber-200">
                  <strong>Development OTP Preview:</strong>{" "}
                  <span className="font-mono font-bold">{devPreview}</span> (provider not configured
                  locally)
                </div>
              )}

              {otpSent && (
                <div>
                  <label className="mb-1 block text-xs font-medium">Enter 6-Digit OTP</label>
                  <Input
                    required
                    maxLength={6}
                    value={otpCode}
                    onChange={(e) => setOtpCode(e.target.value.replace(/\D/g, ""))}
                    placeholder="123456"
                    className="font-mono tracking-widest"
                  />
                </div>
              )}

              {error && (
                <div className="rounded bg-rose-50 p-2 text-xs text-rose-700 dark:bg-rose-950 dark:text-rose-200">
                  {error}
                </div>
              )}

              <Button
                type="submit"
                className="w-full"
                disabled={!otpSent || otpCode.length !== 6 || loading}
              >
                {loading ? "Verifying..." : "Verify OTP & Sign In"}
              </Button>
            </form>
          ) : (
            <form onSubmit={handlePasswordLogin} className="space-y-4">
              <div>
                <label className="mb-1 block text-xs font-medium">Email or Phone Number</label>
                <Input
                  type="text"
                  required
                  value={identifier}
                  onChange={(e) => setIdentifier(e.target.value)}
                  placeholder="you@example.com or +91 98765 43210"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium">Password</label>
                <Input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                />
              </div>
              {error && (
                <div className="rounded bg-rose-50 p-2 text-xs text-rose-700 dark:bg-rose-950 dark:text-rose-200">
                  {error}
                </div>
              )}
              <Button type="submit" className="w-full" disabled={loading}>
                {loading ? "Signing in..." : "Sign In"}
              </Button>
            </form>
          )}

          <div className="flex items-center justify-between border-t border-slate-200 pt-3 text-xs text-slate-500 dark:border-slate-800 dark:text-slate-400">
            <span>
              New citizen?{" "}
              <Link
                href="/signup"
                className="font-semibold text-navy-700 hover:underline dark:text-amber-300"
              >
                Create an account
              </Link>
            </span>
            <Link href="/admin/login" className="hover:underline">
              Staff / Admin Login →
            </Link>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
