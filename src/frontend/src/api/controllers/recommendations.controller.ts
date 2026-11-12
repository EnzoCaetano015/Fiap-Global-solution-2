import { useMutation } from "@tanstack/react-query";
import { http, HttpError } from "../http";
import { apiRoutes } from "../routes";
import type {
  RecommendationRequest,
  RecommendationResponse,
} from "../models/recommendations.types";

interface RecommendationSubmission {
  payload: RecommendationRequest;
  signal: AbortSignal;
}
export function useRecommendationMutation() {
  return useMutation<
    RecommendationResponse,
    HttpError,
    RecommendationSubmission
  >({
    mutationKey: ["recommendations", "service-type"],
    retry: false,
    gcTime: 0,
    mutationFn: async ({ payload, signal }) =>
      (
        await http.post<RecommendationResponse>(
          apiRoutes.recommendations,
          payload,
          { signal },
        )
      ).data,
  });
}
