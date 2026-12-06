import type { ReactNode } from "react";

export function PageHeader({
  title,
  subtitle,
  badge,
  actions,
}: {
  title: string;
  subtitle?: string;
  badge?: string;
  actions?: ReactNode;
}) {
  return (
    <div className="border-b border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900">
      <div className="mx-auto flex max-w-7xl flex-col gap-3 px-4 py-6 md:flex-row md:items-center md:justify-between">
        <div>
          {badge && (
            <span className="mb-1.5 inline-block rounded-full bg-navy-50 px-2.5 py-0.5 text-[11px] font-semibold uppercase tracking-wide text-navy-800 dark:bg-navy-800 dark:text-amber-300">
              {badge}
            </span>
          )}
          <h1 className="text-2xl font-bold tracking-tight text-navy-900 dark:text-white">
            {title}
          </h1>
          {subtitle && (
            <p className="mt-1 max-w-3xl text-sm text-slate-600 dark:text-slate-300">{subtitle}</p>
          )}
        </div>
        {actions && <div className="flex flex-wrap items-center gap-2">{actions}</div>}
      </div>
    </div>
  );
}
