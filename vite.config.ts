import { resolve } from "node:path";
import { defineConfig } from "vite";

/**
 * Build the extension into dist/ so it can be loaded with "Load unpacked".
 *
 * - Each extension entry point (side panel page, service worker) is a Rollup input.
 * - Output names are fixed (no hashes) because manifest.json refers to them by path.
 * - Static files (manifest.json, _locales, icons) live in public/ and are copied as-is.
 */
export default defineConfig(({ mode }) => ({
  root: resolve(import.meta.dirname, "src"),
  publicDir: resolve(import.meta.dirname, "public"),
  base: "./",
  build: {
    outDir: resolve(import.meta.dirname, "dist"),
    emptyOutDir: true,
    target: "esnext",
    // Readable output in development builds makes reviewing and debugging easier.
    minify: mode !== "development",
    sourcemap: mode === "development" ? "inline" : false,
    // MV3 forbids remote code and inline scripts; keep every asset as a file.
    assetsInlineLimit: 0,
    modulePreload: false,
    rollupOptions: {
      input: {
        sidepanel: resolve(import.meta.dirname, "src/sidepanel/index.html"),
        "service-worker": resolve(import.meta.dirname, "src/background/service-worker.ts"),
      },
      output: {
        entryFileNames: "[name].js",
        chunkFileNames: "chunks/[name].js",
        assetFileNames: "assets/[name][extname]",
      },
    },
  },
}));
