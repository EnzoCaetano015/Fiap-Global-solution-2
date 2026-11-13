import { useQuery } from "@tanstack/react-query";
import { http } from "../http";
import { apiRoutes } from "../routes";
import type {
  Indicators,
  Unit,
  UnitList,
  CatalogFilters,
  CatalogMetadata,
  CatalogQuality,
} from "../models/catalog.types";

export const catalogKeys = {
  units: (filters: CatalogFilters) => ["catalog", "units", filters] as const,
  unit: (id: string) => ["catalog", "unit", id] as const,
  indicators: ["catalog", "indicators"] as const,
  metadata: ["catalog", "metadata"] as const,
  quality: ["catalog", "quality"] as const,
};
export function useUnitsQuery(filters: CatalogFilters) {
  return useQuery({
    queryKey: catalogKeys.units(filters),
    queryFn: async ({ signal }) =>
      (
        await http.get<UnitList>(apiRoutes.catalog.units, {
          params: filters,
          signal,
        })
      ).data,
  });
}
export function useUnitQuery(id: string) {
  return useQuery({
    queryKey: catalogKeys.unit(id),
    queryFn: async ({ signal }) =>
      (await http.get<Unit>(apiRoutes.catalog.unit(id), { signal })).data,
  });
}
export function useIndicatorsQuery() {
  return useQuery({
    queryKey: catalogKeys.indicators,
    queryFn: async ({ signal }) =>
      (await http.get<Indicators>(apiRoutes.catalog.indicators, { signal }))
        .data,
  });
}

export function useMetadataQuery() {
  return useQuery({
    queryKey: catalogKeys.metadata,
    queryFn: async ({ signal }) =>
      (await http.get<CatalogMetadata>(apiRoutes.catalog.metadata, { signal }))
        .data,
  });
}

export function useQualityQuery() {
  return useQuery({
    queryKey: catalogKeys.quality,
    queryFn: async ({ signal }) =>
      (await http.get<CatalogQuality>(apiRoutes.catalog.quality, { signal }))
        .data,
  });
}
