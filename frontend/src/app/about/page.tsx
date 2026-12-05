import { PageHeader } from "@/components/layout/PageHeader";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function AboutPage() {
  return (
    <div>
      <PageHeader
        badge="About JAN NIDHI"
        title="Every Rupee Accounted For. Every Project Visible."
        subtitle="Operational principles, source accountability standards, and non-transactional transparency mandate."
      />
      <div className="mx-auto max-w-5xl space-y-6 px-4 py-8">
        <Card>
          <CardHeader>
            <CardTitle>Platform Mandate</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3 text-sm leading-relaxed text-slate-700">
            <p>
              JAN NIDHI is an independent national government fund tracking and public
              accountability platform designed to make publicly available Indian financial and
              infrastructure project information accessible, comparable, and verifiable.
            </p>
            <p>
              <strong>What JAN NIDHI Does NOT Do:</strong> It does not allocate government budgets,
              sanction funds, release payments, transfer money, modify official financial records,
              or replace PFMS, IFMS, PAIMANA, or eGramSwaraj.
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Financial &amp; Data Integrity Rules</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-sm text-slate-700">
            <p>
              1. Budget Allocations, Sanctions, Releases, Recorded Expenditure, Adjustments, and
              Unspent Balances are never merged.
            </p>
            <p>2. Physical work progress is tracked independently from financial utilization.</p>
            <p>
              3. Every imported record preserves its source ID, external record ID, source URL, and
              sync timestamp.
            </p>
            <p>
              4. Unintegrated States, Union Territories, or districts are explicitly marked
              &ldquo;Not integrated&rdquo;.
            </p>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
