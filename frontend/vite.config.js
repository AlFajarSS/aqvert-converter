import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Saat development, request /api diteruskan ke backend Python (port 8000)
const codespaces = Boolean(process.env.CODESPACES);   // GitHub Codespaces butuh host terbuka

export default defineConfig({
  base: process.env.VITE_BASE || "/",                  // untuk GitHub Pages: /nama-repo/
  plugins: [react()],
  server: {
    port: 5173,
    strictPort: true,
    ...(codespaces ? { host: true, allowedHosts: true } : {}),
    proxy: { "/api": "http://127.0.0.1:8000" },
  },
});
