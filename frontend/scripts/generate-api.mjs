import { execFileSync } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

import openapiTS, { astToString } from "openapi-typescript";

const scriptDir = dirname(fileURLToPath(import.meta.url));
const frontendDir = resolve(scriptDir, "..");
const repoRoot = resolve(frontendDir, "..");
const python = process.env.PYTHON || (process.platform === "win32" ? "python" : "python3");

const schemaJson = execFileSync(
  python,
  [resolve(repoRoot, "scripts", "export_openapi.py")],
  { encoding: "utf8" },
);
const ast = await openapiTS(JSON.parse(schemaJson));
const outputPath = resolve(frontendDir, "src", "api", "schema.d.ts");
mkdirSync(dirname(outputPath), { recursive: true });
writeFileSync(outputPath, astToString(ast), "utf8");
console.log(`Generated ${outputPath}`);
