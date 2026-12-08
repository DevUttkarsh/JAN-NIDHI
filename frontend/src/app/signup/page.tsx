"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Mail, Moon, Phone, Sun, UserPlus } from "lucide-react";
import { apiFetch, setStoredAuth } from "@/lib/api";
import { useTheme } from "@/components/providers/ThemeProvider";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

type OtpChannel = "email" | "phone";

export default function CitizenSignupPage() {
  const router = useRouter();
  const { resolvedTheme, toggleTheme } = useTheme();

  const [fullName, setFullName] = useState("");
  const [otpChannel, setOtpChannel] = useState<OtpChannel>("email");
  const [email, setEmail] = useState("");
  const [phoneNumber, setPhoneNumber] = useState("");
  const [password, setPassword] = useState("");

  const [otpCode, setOtpCode] = useState("");
  const [otpSent, setOtpSent] = useState(false);
  const [cooldown, setCooldown] = useState(0);
  const [devPreview, setDevPreview] = useState<string | null>(null);
  const [statusMsg, setStatusMsg] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const activeTarget = otpChannel === "email" ? email.trim() : phoneNumber.trim();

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

  async function handleRequestOtp() {
    setError("");
    setStatusMsg("");
    setDevPreview(null);

    if (fullName.trim().length < 2) {
      setError("Full name must be at least 2 characters.");
      return;
    }
    if (!activeTarget) {
      setError(
        otpChannel === "email"
          ? "Enter your email address to receive the OTP."
          : "Enter your phone number to receive the OTP.",
      );
      return;
    }
    if (password.length < 8) {
      setError("Password must be at least 8 characters before verifying OTP.");
      return;
    }

    setLoading(true);
    try {
      const res = await apiFetch<{
        message: string;
        resend_cooldown_seconds: number;
        expires_in_seconds: number;
        dev_otp_preview: string | null;
      }>("/auth/otp/request", {
        method: "POST",
        body: JSON.stringify(
          otpChannel === "email"
            ? {
                channel: "email",
                email: email.trim(),
                full_name: fullName.trim(),
                purpose: "signup",
              }
            : {
                channel: "phone",
                phone_number: phoneNumber.trim(),
                full_name: fullName.trim(),
                purpose: "signup",
              },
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

  async function handleCreateAccount(e: React.FormEvent) {
    e.preventDefault();
    setError("");

    if (fullName.trim().length < 2) {
      setError("Full name must be at least 2 characters.");
      return;
    }
    if (password.length < 8) {
      setError("Password must be at least 8 characters.");
      return;
    }
    if (!otpSent || otpCode.length !== 6) {
      setError("Please request and enter the 6-digit OTP sent to your email or phone.");
      return;
    }

    setLoading(true);
    try {
      const res = await apiFetch<{
        access_token: string;
        refresh_token: string;
        role: string;
        email?: string | null;
        phone_number?: string | null;
        full_name: string;
      }>("/auth/register", {
        method: "POST",
        body: JSON.stringify({
          full_name: fullName.trim(),
          email: email.trim() || null,
          phone_number: phoneNumber.trim() || null,
          password,
          otp_code: otpCode,
          otp_channel: otpChannel,
        }),
      });
      setStoredAuth(res);
      router.push("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Registration failed");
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
              <UserPlus className="h-5 w-5" />
            </div>
            <Button type="button" variant="outline" size="sm" onClick={toggleTheme}>
              {resolvedTheme === "dark" ? (
                <Sun className="h-3.5 w-3.5" />
              ) : (
                <Moon className="h-3.5 w-3.5" />
              )}
              {resolvedTheme === "dark" ? "Light Mode" : "Dark Mode"}
            </Button>
          </div>
          <CardTitle className="mt-2 text-xl">Citizen Sign Up — JAN NIDHI</CardTitle>
          <CardDescription>
            Create a Public Citizen account verified via 6-digit OTP sent to your Email or Phone
            Number
          </CardDescription>
        </CardHeader>

        <CardContent>
          <form onSubmit={handleCreateAccount} className="space-y-4">
            <div>
              <label className="mb-1 block text-xs font-medium">Full Name</label>
              <Input
                required
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="Uttkarsh Raj"
              />
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-medium">Send Verification OTP To</label>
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
            </div>

            {otpChannel === "email" ? (
              <>
                <div>
                  <label className="mb-1 block text-xs font-medium">Email Address *</label>
                  <Input
                    type="email"
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="citizen@example.com"
                  />
                </div>
                <div>
                  <label className="mb-1 block text-xs font-medium">
                    Phone Number <span className="text-slate-400">(optional)</span>
                  </label>
                  <Input
                    type="tel"
                    value={phoneNumber}
                    onChange={(e) => setPhoneNumber(e.target.value)}
                    placeholder="+91 98765 43210"
                  />
                </div>
              </>
            ) : (
              <>
                <div>
                  <label className="mb-1 block text-xs font-medium">Mobile / Phone Number *</label>
                  <Input
                    type="tel"
                    required
                    value={phoneNumber}
                    onChange={(e) => setPhoneNumber(e.target.value)}
                    placeholder="+91 98765 43210"
                  />
                  <p className="mt-1 text-[11px] text-slate-500 dark:text-slate-400">
                    10-digit Indian mobile numbers automatically use +91, or include country code.
                  </p>
                </div>
                <div>
                  <label className="mb-1 block text-xs font-medium">
                    Email Address <span className="text-slate-400">(optional)</span>
                  </label>
                  <Input
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="citizen@example.com"
                  />
                </div>
              </>
            )}

            <div>
              <label className="mb-1 block text-xs font-medium">Password</label>
              <Input
                type="password"
                required
                minLength={8}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Minimum 8 characters"
              />
            </div>

            <div className="flex items-center justify-between gap-2">
              <Button
                type="button"
                variant="secondary"
                className="w-full"
                disabled={!activeTarget || cooldown > 0 || loading}
                onClick={handleRequestOtp}
              >
                {cooldown > 0
                  ? `Resend OTP (${cooldown}s)`
                  : otpSent
                    ? `Resend ${otpChannel === "email" ? "Email" : "SMS"} OTP`
                    : `Send OTP to ${otpChannel === "email" ? "Email" : "Phone"}`}
              </Button>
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
              {loading ? "Creating account..." : "Verify OTP & Sign Up"}
            </Button>
          </form>

          <div className="mt-4 border-t border-slate-200 pt-3 text-center text-xs text-slate-500 dark:border-slate-800 dark:text-slate-400">
            Already registered?{" "}
            <Link
              href="/login"
              className="font-semibold text-navy-700 hover:underline dark:text-amber-300"
            >
              Sign in with Password or OTP
            </Link>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
