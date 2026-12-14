import { defineConfig } from "vite";

export default defineConfig({
  // Preserve the relative WASM URL and share Babylon classes with the MMD loader.
  optimizeDeps: { exclude: ["@babylonjs/core", "babylon-mmd"] },
});
