import {
  useIndicatorsQuery,
  useMetadataQuery,
  useQualityQuery,
} from "../../api/controllers/catalog.controller";
import { useQueryResource } from "../../lib/hooks/useQueryResource";
export function useDashboardPage() {
  const state = useQueryResource(useIndicatorsQuery());
  const metadata = useQueryResource(useMetadataQuery());
  const quality = useQueryResource(useQualityQuery());
  return { ...state, metadata, quality };
}
