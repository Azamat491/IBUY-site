import { resolve } from "node:path";
import { defineConfig } from "vite";

// Сборка кладёт файлы с постоянными именами в static/dist/.
// Django подключает их через {% static 'dist/main.js' %}; хеши для кеша
// добавляет ManifestStaticFilesStorage при collectstatic.
export default defineConfig({
  base: "/static/dist/",
  build: {
    outDir: resolve(__dirname, "../static/dist"),
    emptyOutDir: true,
    sourcemap: false,
    rollupOptions: {
      input: resolve(__dirname, "src/main.js"),
      output: {
        entryFileNames: "main.js",
        chunkFileNames: "chunks/[name].js",
        assetFileNames: (info) => (info.names?.[0]?.endsWith(".css") ? "main.css" : "assets/[name][extname]"),
      },
    },
  },
});
