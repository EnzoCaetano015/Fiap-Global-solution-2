import type { ReactNode } from "react";
interface StatCardProps {
  label: string;
  value: ReactNode;
  detail?: string;
}
export function StatCard({ label, value, detail }: StatCardProps) {
  return (
    <article className="min-w-0 rounded-lg border border-line bg-surface p-6">
      <h2 className="text-sm font-normal">{label}</h2>
      <p className="mb-2 text-3xl font-semibold text-ink">{value}</p>
      {detail ? <p className="mb-0 text-xs">{detail}</p> : null}
    </article>
  );
}
