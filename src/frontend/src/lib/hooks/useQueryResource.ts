import { useCallback } from "react";
import type { UseQueryResult } from "@tanstack/react-query";
import { HttpError } from "../../api/http";

export type Resource<T> =
  | { state: "loading" }
  | { state: "error"; status: number | null }
  | { state: "ready"; data: T };
export function useQueryResource<T>(query: UseQueryResult<T, Error>) {
  const { refetch } = query;
  const retry = useCallback(() => {
    void refetch();
  }, [refetch]);
  const resource: Resource<T> = query.isPending
    ? { state: "loading" }
    : query.isError
      ? {
          state: "error",
          status: query.error instanceof HttpError ? query.error.status : null,
        }
      : { state: "ready", data: query.data };
  return { resource, retry, pending: query.isFetching };
}
