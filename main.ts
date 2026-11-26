import { copyFileSync, mkdirSync } from "node:fs";

const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

mkdirSync(outputDir, { recursive: true });
copyFileSync(new URL("./entry.png", import.meta.url), `${outputDir}/entry.png`);

console.log(`wrote ${outputDir}/entry.png`);
