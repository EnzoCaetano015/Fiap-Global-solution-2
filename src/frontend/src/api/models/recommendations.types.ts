import type { UnitType } from "./catalog.types";
export interface RecommendationRequest {
  need: string;
  district?: string | null;
}
export interface ServiceRecommendation {
  type: UnitType;
  title: string;
  description: string;
  score: number;
  reasons: string[];
  matched_terms: string[];
  sources: string[];
  available_unit_count: number;
}
export interface RecommendationResponse {
  status: "available";
  outcome: "matched" | "multiple_matches" | "no_match" | "no_units";
  message: string;
  profile_version: string;
  items: ServiceRecommendation[];
}
export interface RecommendationUnavailable {
  status: "unavailable";
  reason: "catalog_not_loaded" | "profiles_unavailable";
  message: string;
}
