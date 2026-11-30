import { defineConfig } from "vite";

// The build lands inside the Python package so the desktop shell can load it from disk.
export default defineConfig({
  base: "./",
  build: {
    outDir: "../ableton_vcs/web",
    emptyOutDir: true,
  },
  server: {
    port: 5173,
    strictPort: true,
  },
});
