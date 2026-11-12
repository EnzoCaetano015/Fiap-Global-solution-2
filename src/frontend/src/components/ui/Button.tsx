import { forwardRef } from "react";
import type { ButtonHTMLAttributes } from "react";
import { cn } from "../../lib/utils";
type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary";
  pending?: boolean;
};
export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  function Button(
    {
      variant = "primary",
      pending = false,
      disabled,
      className,
      children,
      ...props
    },
    ref,
  ) {
    return (
      <button
        {...props}
        ref={ref}
        aria-busy={pending || undefined}
        disabled={disabled || pending}
        className={cn(
          "button-primary disabled:cursor-wait disabled:opacity-60",
          variant === "secondary" &&
            "bg-transparent text-forest hover:bg-panel",
          className,
        )}
      >
        {children}
      </button>
    );
  },
);
