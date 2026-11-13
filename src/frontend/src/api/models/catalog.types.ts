export type UnitType = "CRAS" | "CREAS" | "CENTRO_POP";
export interface Unit {
  id: number;
  name: string;
  type: UnitType;
  description: string | null;
  address: string | null;
  district: string | null;
  phone: string | null;
  email: string | null;
  opening_hours: string | null;
  latitude: number | null;
  longitude: number | null;
  source_url: string;
  verified_on: string | null;
}
export interface CatalogStatus {
  status: "not_loaded" | "loaded";
  message: string;
}
export interface UnitList extends CatalogStatus {
  items: Unit[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}
export interface Indicators extends CatalogStatus {
  total_units: number | null;
  by_type: Record<string, number>;
  by_district: Record<string, number>;
  missing_district_count: number | null;
}

export interface CatalogFilters {
  q?: string;
  type?: UnitType;
  district?: string;
  page?: number;
  page_size?: number;
}
export interface CatalogSource {
  id: number;
  url: string;
  collected_on: string;
  notes: string | null;
}
export interface CatalogMetadata extends CatalogStatus {
  loaded_on: string | null;
  collected_on: string | null;
  total_units: number | null;
  types: UnitType[];
  districts: string[];
  sources: CatalogSource[];
}

export interface FieldCompleteness {
  present_count: number;
  missing_count: number;
  completeness: number | null;
}
export interface QualityGroup {
  key: string;
  label: string;
  source_url: string | null;
  total_units: number;
  fields: Record<string, FieldCompleteness>;
  oldest_verified_on: string | null;
  newest_verified_on: string | null;
  unknown_verified_on_count: number;
}
export interface CatalogQuality extends CatalogStatus {
  as_of: string;
  total_units: number | null;
  summary: QualityGroup | null;
  by_type: QualityGroup[];
  by_source: QualityGroup[];
}
