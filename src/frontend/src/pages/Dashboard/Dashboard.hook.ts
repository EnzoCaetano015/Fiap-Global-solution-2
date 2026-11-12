import {
  useIndicatorsQuery,
  useMetadataQuery,
} from "../../api/controllers/catalog.controller";
import { useQueryResource } from "../../lib/hooks/useQueryResource";
export function useDashboardPage() {
  const state = useQueryResource(useIndicatorsQuery());
  const metadata = useQueryResource(useMetadataQuery());
  return { ...state, metadata };
}
