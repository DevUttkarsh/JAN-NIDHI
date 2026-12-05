"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { apiFetch } from "@/lib/api";
import { formatDate, formatStatusLabel } from "@/lib/utils";
import { PageHeader } from "@/components/layout/PageHeader";
import { Badge, statusVariant } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Select, Textarea } from "@/components/ui/input";

const feedbackSchema = z.object({
  citizen_name: z.string().optional(),
  citizen_email: z.string().email("Enter a valid email").optional().or(z.literal("")),
  category: z.enum(["general", "missing_data", "discrepancy_report", "suggestion"]),
  subject: z.string().min(4, "Subject must be at least 4 characters"),
  message: z.string().min(10, "Message must be at least 10 characters"),
});

type FeedbackForm = z.infer<typeof feedbackSchema>;

export default function CitizenFeedbackPage() {
  const qc = useQueryClient();
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<FeedbackForm>({
    resolver: zodResolver(feedbackSchema),
    defaultValues: { category: "discrepancy_report" },
  });

  const { data: recent = [] } = useQuery({
    queryKey: ["public-feedback"],
    queryFn: () => apiFetch<any[]>("/feedback/public-summary"),
  });

  const mutation = useMutation({
    mutationFn: (payload: FeedbackForm) =>
      apiFetch("/feedback", {
        method: "POST",
        body: JSON.stringify({
          ...payload,
          citizen_email: payload.citizen_email || null,
        }),
      }),
    onSuccess: () => {
      reset();
      qc.invalidateQueries({ queryKey: ["public-feedback"] });
    },
  });

  return (
    <div>
      <PageHeader
        badge="Citizen Feedback"
        title="Submit Feedback or Report Data Discrepancies"
        subtitle="Citizens can report missing official records, request source verification, or suggest dataset onboarding."
      />
      <div className="mx-auto grid max-w-7xl gap-8 px-4 py-8 lg:grid-cols-12">
        <Card className="lg:col-span-6">
          <CardHeader>
            <CardTitle>Submit Civic Feedback</CardTitle>
            <CardDescription>
              Reviewed by JAN NIDHI Data Reviewers with full audit trail
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit((vals) => mutation.mutate(vals))} className="space-y-4">
              <div>
                <label className="mb-1 block text-xs font-medium">Your Name (Optional)</label>
                <Input {...register("citizen_name")} placeholder="Citizen Name" />
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium">Email (Optional)</label>
                <Input {...register("citizen_email")} placeholder="citizen@example.com" />
                {errors.citizen_email && (
                  <p className="mt-1 text-xs text-rose-600">{errors.citizen_email.message}</p>
                )}
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium">Category</label>
                <Select {...register("category")}>
                  <option value="discrepancy_report">Data Discrepancy Report</option>
                  <option value="missing_data">Missing State / Project Data</option>
                  <option value="suggestion">Platform Suggestion</option>
                  <option value="general">General Inquiry</option>
                </Select>
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium">Subject</label>
                <Input {...register("subject")} placeholder="Summary of issue or request" />
                {errors.subject && (
                  <p className="mt-1 text-xs text-rose-600">{errors.subject.message}</p>
                )}
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium">Details</label>
                <Textarea
                  {...register("message")}
                  placeholder="Include project code, state, or source link if applicable..."
                />
                {errors.message && (
                  <p className="mt-1 text-xs text-rose-600">{errors.message.message}</p>
                )}
              </div>
              <Button type="submit" disabled={mutation.isPending}>
                {mutation.isPending ? "Submitting..." : "Submit Feedback"}
              </Button>
              {mutation.isSuccess && (
                <p className="text-xs font-medium text-emerald-700">
                  Feedback submitted for review.
                </p>
              )}
            </form>
          </CardContent>
        </Card>

        <Card className="lg:col-span-6">
          <CardHeader>
            <CardTitle>Recent Public Feedback Status</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3 text-xs">
            {recent.length === 0 ? (
              <div className="text-slate-500">No feedback entries submitted yet.</div>
            ) : (
              recent.map((item) => (
                <div key={item.id} className="rounded-lg border p-3">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-semibold text-navy-900">{item.subject}</span>
                    <Badge variant={statusVariant(item.status)}>
                      {formatStatusLabel(item.status)}
                    </Badge>
                  </div>
                  <div className="mt-1 text-slate-500">
                    {formatStatusLabel(item.category)} · {formatDate(item.created_at)}
                  </div>
                  {item.admin_response && (
                    <div className="mt-2 rounded bg-slate-50 p-2 text-slate-700">
                      <strong>Reviewer Response:</strong> {item.admin_response}
                    </div>
                  )}
                </div>
              ))
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
