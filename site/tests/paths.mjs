// Where the tests read site/data and the built page. tests/barseback-fixture.mjs points them at a
// temporary copy with a synthetic Barsebäck block (SITE_DATA_DIR, SITE_OUT_DIR, WINDVOTES_SYNTHETIC).
import path from "node:path";
import { fileURLToPath } from "node:url";

const SITE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
export const DATA_DIR = path.resolve(SITE, process.env.SITE_DATA_DIR || "data");
export const OUT_DIR = path.resolve(SITE, process.env.SITE_OUT_DIR || "_site");
export const SYNTHETIC = process.env.WINDVOTES_SYNTHETIC === "1";
