import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig, type Plugin } from "vite";
import { viteSingleFile } from "vite-plugin-singlefile";

const dataPath = fileURLToPath(new URL("./src/data.json", import.meta.url));

/** Stamps the page with data.json's fingerprint, the one `check.py guide` compares (guide.fingerprint). */
function dataFingerprint(): Plugin {
  return {
    name: "guide-data-fingerprint",
    transformIndexHtml(html) {
      const stamp = createHash("sha256").update(readFileSync(dataPath, "utf8")).digest("hex").slice(0, 16);
      return html.replace("</title>", `</title>\n    <meta name="guide-data" content="${stamp}">`);
    },
  };
}

export default defineConfig({
  plugins: [react(), tailwindcss(), viteSingleFile(), dataFingerprint()],
  build: {
    outDir: fileURLToPath(new URL("../../plugin/guide", import.meta.url)),
    emptyOutDir: true,
    reportCompressedSize: false,
  },
});
