import { defineConfig } from "vite";
export default defineConfig(({ mode }) => ({
  base: mode === "recorded" ? "./" : "/",
  build: {
    rollupOptions: {
      output: { manualChunks: { charts: ["recharts"] } },
    },
  },
  server: {
    proxy: {
      "/api": "http://127.0.0.1:8000",
      "/health": "http://127.0.0.1:8000",
    },
  },
}));
