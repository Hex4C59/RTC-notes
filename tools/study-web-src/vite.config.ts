import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  base: "/",
  plugins: [react()],
  build: {
    outDir: "../study-web/dist",
    emptyOutDir: true,
    chunkSizeWarningLimit: 1200,
  },
});
