import type { ServiceRecommendation } from "../../api/models/recommendations.types";
export interface ServiceRecommendationProps {
  item: ServiceRecommendation;
  district: string | null;
}
