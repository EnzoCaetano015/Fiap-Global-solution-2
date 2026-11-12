import type { ReactNode } from "react";
export function Notice({
  title,
  children,
}: {
  title: string;
  children: ReactNode;
}) {
  return (
    <section
      className="mt-9 flex items-start gap-4 rounded-md bg-panel p-6 [&_h2]:mb-2 [&_h2]:text-base [&_p]:m-0 [&_p]:text-sm"
      aria-label={title}
    >
      <span
        className="h-[22px] w-[22px] shrink-0 rounded-full border border-muted text-center font-serif leading-5"
        aria-hidden="true"
      >
        i
      </span>
      <div>
        <h2>{title}</h2>
        <p>{children}</p>
      </div>
    </section>
  );
}
