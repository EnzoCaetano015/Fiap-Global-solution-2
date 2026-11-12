import { useMetadataQuery } from "../../api/controllers/catalog.controller";
import { useQueryResource } from "../../lib/hooks/useQueryResource";
export function useHomePage() {
  return useQueryResource(useMetadataQuery());
}
