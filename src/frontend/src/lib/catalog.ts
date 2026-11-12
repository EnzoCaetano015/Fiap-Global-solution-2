import type { UnitType } from "../api/models/catalog.types";

export function typeLabel(value: UnitType | string): string {
  return value === "CENTRO_POP" ? "Centro POP" : value;
}
export function formatDate(value: string | null): string {
  if (!value) return "Não informado";
  const [year, month, day] = value.split("-");
  return `${day}/${month}/${year}`;
}

export function catalogLink(type: UnitType, district?: string | null): string {
  const params = new URLSearchParams({ type });
  if (district) params.set("district", district);
  return `/buscar?${params}`;
}

export function parseCatalogLink(params: URLSearchParams) {
  const rawType = params.get("type");
  const rawDistrict = params.get("district");
  const validType =
    rawType === "CRAS" || rawType === "CREAS" || rawType === "CENTRO_POP";
  const district = rawDistrict?.trim();
  const validDistrict = !!district && district.length <= 100;
  return {
    type: validType ? (rawType as UnitType) : undefined,
    district: validDistrict ? district : undefined,
    invalid:
      (rawType !== null && !validType) ||
      (rawDistrict !== null && !validDistrict),
  };
}
