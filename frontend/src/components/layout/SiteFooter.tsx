import Link from "next/link";
import { PUBLIC_NAV_ITEMS } from "@/components/layout/SiteHeader";

export function SiteFooter() {
  return (
    <footer className="mt-16 border-t border-slate-200 bg-navy-900 text-slate-300">
      <div className="mx-auto max-w-7xl px-4 py-12">
        <div className="grid gap-8 md:grid-cols-4">
          <div className="md:col-span-2">
            <h3 className="text-lg font-bold text-white">JAN NIDHI</h3>
            <p className="mt-1 text-xs font-medium text-amber-400">
              Every Rupee Accounted For. Every Project Visible.
            </p>
            <p className="mt-3 max-w-xl text-sm leading-relaxed text-slate-300">
              JAN NIDHI is an independent public transparency and monitoring platform. It does not
              allocate budgets, sanction funds, release payments, modify official financial records,
              or replace PFMS/IFMS. All figures preserve original authorized government source
              traceability.
            </p>
          </div>

          <div>
            <h4 className="text-sm font-semibold text-white">Citizen Modules</h4>
            <ul className="mt-3 space-y-1.5 text-xs">
              {PUBLIC_NAV_ITEMS.slice(0, 9).map((item) => (
                <li key={item.href}>
                  <Link href={item.href} className="hover:text-white">
                    {item.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>

          <div>
            <h4 className="text-sm font-semibold text-white">Governance &amp; Policies</h4>
            <ul className="mt-3 space-y-1.5 text-xs">
              {PUBLIC_NAV_ITEMS.slice(9).map((item) => (
                <li key={item.href}>
                  <Link href={item.href} className="hover:text-white">
                    {item.label}
                  </Link>
                </li>
              ))}
              <li>
                <Link href="/assistant" className="text-amber-300 hover:text-amber-200">
                  JAN NIDHI AI Assistant
                </Link>
              </li>
              <li>
                <Link href="/admin" className="hover:text-white">
                  Administrative Portal
                </Link>
              </li>
            </ul>
            <div className="mt-4 border-t border-slate-700 pt-3 text-xs text-slate-400">
              Contact: transparency@jannidhi.org
            </div>
          </div>
        </div>

        <div className="mt-8 flex flex-wrap items-center justify-between gap-2 border-t border-slate-800 pt-6 text-xs text-slate-400">
          <span>© {new Date().getFullYear()} JAN NIDHI Public Transparency Platform.</span>
          <span>
            Data Coverage Policy · Source Attribution Standard · Non-Transactional Read-Only Display
          </span>
        </div>
      </div>
    </footer>
  );
}
