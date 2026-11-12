```typescript
import axios from "axios";

export class HttpError extends Error {
  constructor(public readonly status: number | null) {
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
    return Promise.reject(new HttpError(status));
  },
);
```
