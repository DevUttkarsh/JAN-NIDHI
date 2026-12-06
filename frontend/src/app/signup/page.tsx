"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { Moon, Sun, UserPlus } from "lucide-react";
import { apiFetch, setStoredAuth } from "@/lib/api";
import { useTheme } from "@/components/providers/ThemeProvider";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

const signupSchema = z.object({
  full_name: z.string().min(2, "Full name must be at least 2 characters"),
  email: z.string().email("Enter a valid email address"),
  password: z.string().min(8, "Password must be at least 8 characters"),
});

type SignupForm = z.infer<typeof signupSchema>;

export default function CitizenSignupPage() {
  const router = useRouter();
  const { resolvedTheme, toggleTheme } = useTheme();
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<SignupForm>({
    resolver: zodResolver(signupSchema),
  });

  async function onSubmit(values: SignupForm) {
    setError("");
    setLoading(true);
    try {
      const res = await apiFetch<{
        access_token: string;
        refresh_token: string;
        role: string;
        email: string;
        full_name: string;
      }>("/auth/register", {
        method: "POST",
        body: JSON.stringify(values),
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
            Register for a Public Citizen account to track projects, save AI sessions, and submit
            verified feedback
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <div>
              <label className="mb-1 block text-xs font-medium">Full Name</label>
              <Input {...register("full_name")} placeholder="Uttkarsh Raj" />
              {errors.full_name && (
                <p className="mt-1 text-xs text-rose-600">{errors.full_name.message}</p>
              )}
            </div>
            <div>
              <label className="mb-1 block text-xs font-medium">Email Address</label>
              <Input type="email" {...register("email")} placeholder="citizen@example.com" />
              {errors.email && <p className="mt-1 text-xs text-rose-600">{errors.email.message}</p>}
            </div>
            <div>
              <label className="mb-1 block text-xs font-medium">Password</label>
              <Input type="password" {...register("password")} placeholder="Minimum 8 characters" />
              {errors.password && (
                <p className="mt-1 text-xs text-rose-600">{errors.password.message}</p>
              )}
            </div>
            {error && <div className="rounded bg-rose-50 p-2 text-xs text-rose-700">{error}</div>}
            <Button type="submit" className="w-full" disabled={loading}>
              {loading ? "Creating account..." : "Sign Up as Public Citizen"}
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
