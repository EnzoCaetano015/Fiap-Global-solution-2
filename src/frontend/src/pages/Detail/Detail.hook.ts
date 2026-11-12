import { useParams } from "react-router-dom";
import { useUnitQuery } from "../../api/controllers/catalog.controller";
import { useQueryResource } from "../../lib/hooks/useQueryResource";
export function useDetailPage() {
  const { id } = useParams();
  const state = useQueryResource(useUnitQuery(id ?? ""));
  const missing =
    state.resource.state === "error" &&
    (state.resource.status === 404 || state.resource.status === 422);
  return { ...state, missing };
}
