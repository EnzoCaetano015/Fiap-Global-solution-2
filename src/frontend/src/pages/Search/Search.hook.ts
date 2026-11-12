import { useCallback, useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { parseCatalogLink } from "../../lib/catalog";
import type { ChangeEvent, FormEvent } from "react";
import {
  useMetadataQuery,
  useUnitsQuery,
} from "../../api/controllers/catalog.controller";
import type { CatalogFilters, UnitType } from "../../api/models/catalog.types";
import { useQueryResource } from "../../lib/hooks/useQueryResource";

const EMPTY_DRAFT = { q: "", type: "", district: "" };
export function useSearchPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const serializedParams = searchParams.toString();
  const initial = parseCatalogLink(searchParams);
  const [draft, setDraft] = useState(EMPTY_DRAFT);
  const [filters, setFilters] = useState<CatalogFilters>({
    type: initial.type,
    district: initial.district,
    page: 1,
    page_size: 20,
  });
  useEffect(() => {
    const parsed = parseCatalogLink(new URLSearchParams(serializedParams));
    setDraft({
      q: "",
      type: parsed.type ?? "",
      district: parsed.district ?? "",
    });
    setFilters({
      type: parsed.type,
      district: parsed.district,
      page: 1,
      page_size: 20,
    });
  }, [serializedParams]);
  const metadata = useQueryResource(useMetadataQuery());
  const state = useQueryResource(useUnitsQuery(filters));
  const change = useCallback(
    (event: ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
      const { name, value } = event.currentTarget;
      setDraft((current) => ({ ...current, [name]: value }));
    },
    [],
  );
  const submit = useCallback(
    (event: FormEvent<HTMLFormElement>) => {
      event.preventDefault();
      setFilters({
        q: draft.q.trim() || undefined,
        type: (draft.type || undefined) as UnitType | undefined,
        district: draft.district || undefined,
        page: 1,
        page_size: 20,
      });
    },
    [draft],
  );
  const clear = useCallback(() => {
    setDraft(EMPTY_DRAFT);
    setFilters({ page: 1, page_size: 20 });
    setSearchParams({}, { replace: true });
  }, [setSearchParams]);
  const previous = useCallback(
    () =>
      setFilters((current) => ({
        ...current,
        page: Math.max(1, (current.page ?? 1) - 1),
      })),
    [],
  );
  const next = useCallback(
    () =>
      setFilters((current) => ({ ...current, page: (current.page ?? 1) + 1 })),
    [],
  );
  const options =
    metadata.resource.state === "ready" ? metadata.resource.data : null;
  return {
    ...state,
    draft,
    change,
    submit,
    clear,
    previous,
    next,
    metadata,
    options,
    invalidLink: initial.invalid,
    appliedDistrict: filters.district,
  };
}
