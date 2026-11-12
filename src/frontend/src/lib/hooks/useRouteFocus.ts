import { useEffect, useRef } from "react";
import { useLocation } from "react-router-dom";
export function useRouteFocus() {
  const { pathname } = useLocation();
  const previous = useRef(pathname);
  useEffect(() => {
    if (previous.current !== pathname)
      document.querySelector<HTMLElement>("h1")?.focus();
    previous.current = pathname;
  }, [pathname]);
}
