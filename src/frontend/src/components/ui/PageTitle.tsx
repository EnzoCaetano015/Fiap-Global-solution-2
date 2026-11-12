import type { ReactNode } from "react";
export function PageTitle({
  eyebrow,
  title,
  children,
}: {
  eyebrow: string;
  title: string;
  children?: ReactNode;
}) {
  return (
    <header className="mb-8 pt-10 md:pt-14">
      <p className="mb-6 text-[0.71rem] font-bold uppercase tracking-[0.14em] text-muted">
        {eyebrow}
      </p>
      <h1 tabIndex={-1}>{title}</h1>
      {children ? (
        <p className="max-w-[530px] text-[1.05rem] text-muted">{children}</p>
      ) : null}
    </header>
  );
}
