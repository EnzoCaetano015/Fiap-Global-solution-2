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
    <header className="page-heading">
      <p className="eyebrow">{eyebrow}</p>
      <h1 tabIndex={-1}>{title}</h1>
      {children ? (
        <p className="max-w-[530px] text-[1.05rem] text-muted">{children}</p>
      ) : null}
    </header>
  );
}
