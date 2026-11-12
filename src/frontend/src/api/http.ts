import axios from "axios";

export class HttpError extends Error {
  constructor(
    public readonly status: number | null,
    public readonly reason: string | null = null,
  ) {
    super(status === null ? "Falha de conexão" : `HTTP ${status}`);
  }
}
export const http = axios.create({
  baseURL: (
    import.meta.env.VITE_API_URL ?? "http://localhost:8000/api/v1"
  ).replace(/\/$/, ""),
  timeout: 10000,
});
http.interceptors.response.use(
  (response) => response,
  (error: unknown) => {
    if (axios.isCancel(error)) return Promise.reject(error);
    const status = axios.isAxiosError(error)
      ? (error.response?.status ?? null)
      : null;
    const body: unknown = axios.isAxiosError(error)
      ? error.response?.data
      : null;
    const reason =
      body &&
      typeof body === "object" &&
      "reason" in body &&
      typeof body.reason === "string"
        ? body.reason
        : null;
    return Promise.reject(new HttpError(status, reason));
  },
);
