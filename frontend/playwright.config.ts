import { defineConfig } from "@playwright/test";

const hostedDashboard = process.env.HIDDEN_DASHBOARD_URL;

export default defineConfig({
  testDir: "./e2e",
  timeout: 90000,
  use: {
    baseURL: hostedDashboard ?? "http://127.0.0.1:5173",
    channel: process.platform === "win32" ? "msedge" : undefined,
    viewport: { width: 1440, height: 900 },
  },
  webServer: hostedDashboard ? undefined : {
    command: "npm run dev -- --host 127.0.0.1 --port 5173 --strictPort",
    url: "http://127.0.0.1:5173",
    reuseExistingServer: true,
  },
  outputDir: "../artifacts/playwright",
});
