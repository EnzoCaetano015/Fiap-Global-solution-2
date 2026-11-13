import type { ReactNode } from "react";
interface StatCardProps {
  label: string;
  value: ReactNode;
  detail?: string;
}
export function StatCard({ label, value, detail }: StatCardProps) {
  return (
    <article className="stat-card">
      <h2 className="text-sm font-normal">{label}</h2>
      <p className="stat-value">{value}</p>
      {detail ? <p className="mb-0 text-xs">{detail}</p> : null}
    </article>
  );
}
