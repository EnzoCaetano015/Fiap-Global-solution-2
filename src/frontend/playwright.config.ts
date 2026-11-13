import { defineConfig, devices } from "@playwright/test";
import path from "node:path";
const python =
  process.env.E2E_PYTHON ??
  path.resolve(
    "../backend/.venv",
    process.platform === "win32" ? "Scripts/python.exe" : "bin/python",
  );
const apiPort = Number(process.env.E2E_API_PORT ?? 8000);
const webPort = Number(process.env.E2E_WEB_PORT ?? 5173);
const apiBase = `http://127.0.0.1:${apiPort}`;
const webBase = `http://127.0.0.1:${webPort}`;
export default defineConfig({
  testDir: "./tests",
  fullyParallel: true,
  use: { baseURL: webBase, trace: "retain-on-failure" },
  projects: [
    { name: "desktop", use: { ...devices["Desktop Chrome"] } },
    { name: "mobile", use: { ...devices["Pixel 7"] } },
  ],
  webServer: [
    {
      command: `"${python}" -m app.cli import-catalog && "${python}" -m uvicorn app.main:app --host 127.0.0.1 --port ${apiPort} --no-access-log`,
      url: `${apiBase}/api/v1/health`,
      env: {
        FRONTEND_ORIGIN: webBase,
        DATABASE_URL: "sqlite:///./e2e.db",
        PYTHONPATH: path.resolve("../backend"),
        PYTHONUTF8: "1",
      },
      reuseExistingServer: false,
    },
    {
      command: `npm run dev -- --port ${webPort} --strictPort`,
      url: webBase,
      env: { VITE_API_URL: `${apiBase}/api/v1` },
      reuseExistingServer: false,
    },
  ],
});
