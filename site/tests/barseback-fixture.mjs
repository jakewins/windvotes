// Step 16: exercise the Barsebäck toggle's ON path before the real run exists. Copies site/data
// to a temporary dir, injects a SYNTHETIC barseback block derived from the wind-only values (lower
// by a constant, never above them), builds the page from it into a temporary output dir and runs
// the three tests against that. Nothing is written to site/data or site/_site; the temp dir is
// removed afterwards (KEEP=1 keeps it for debugging). Once site/data has the real block (sim-mm run central_combined_barseback),
// the main tests cover the ON path and this fixture is skipped.
import crypto from "node:crypto";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const SITE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const REPO = path.resolve(SITE, "..");
if (JSON.parse(fs.readFileSync(path.join(SITE, "data/sim.json"), "utf8")).barseback) {
  console.log("barseback-fixture: skipped, site/data has the real barseback block");
  process.exit(0);
}
// every file under site/data and site/_site, hashed, to prove the fixture leaves them untouched
const snapshot = () => {
  const h = crypto.createHash("sha256");
  for (const top of ["data", "_site"]) {
    const root = path.join(SITE, top);
    if (!fs.existsSync(root)) continue;
    for (const f of fs.readdirSync(root, { recursive: true }).sort()) {
      const p = path.join(root, f);
      if (fs.statSync(p).isFile()) h.update(`${top}/${f}\0`).update(fs.readFileSync(p)).update("\0");
    }
  }
  return h.digest("hex");
};
const before = snapshot();
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "windvotes-bb-"));
const dataDir = path.join(tmp, "data");
const outDir = path.join(tmp, "_site");
const D_EUR = 8;      // EUR/MWh lower than wind-only (synthetic)
const D_KR = 150;     // kr lower than wind-only (synthetic; a multiple of kr_step)

const r1 = (x) => Math.round(x * 10) / 10;
const mean = (a) => a.reduce((x, y) => x + y, 0) / a.length;
const lower = (v, d) => r1(Math.min(v, Math.max(v - d, -2)));   // clamped at the lowest supply step
const per = (obj, f) => Object.fromEntries(Object.entries(obj).map(([k, v]) => [k, f(v, k)]));

let code = 1;
try {
  fs.cpSync(path.join(SITE, "data"), dataDir, { recursive: true });
  const rd = (f) => JSON.parse(fs.readFileSync(path.join(dataDir, `${f}.json`), "utf8"));
  const wr = (f, o) => fs.writeFileSync(path.join(dataDir, `${f}.json`), JSON.stringify(o, null, 1) + "\n");
  const sim = rd("sim"), household = rd("household"), market = rd("market");
  const facts = JSON.parse(fs.readFileSync(path.join(REPO, "data/market/barseback.json"), "utf8"));
  // the same fields as export-site-data's build_barseback_facts
  market.barseback = {
    zone: facts.zone, net_mw_total: facts.net_mw_total, source: "data/market/barseback.json",
    units: facts.units.map((u) => ({ name: u.name, net_mw: u.net_mw, shutdown: u.shutdown,
      shutdown_year: Number(u.shutdown.slice(0, 4)), commercial_operation_year: Number(u.commercial_operation.slice(0, 4)) })),
    sources: facts.sources.map((s) => ({ source: s.source, url: s.url })),
  };
  const dm = sim.daily_max;
  const p50 = per(dm.p50, (a) => a.map((v) => lower(v, D_EUR)));
  const se3 = per(dm.se3_p50, (a) => a.map((v) => lower(v, D_EUR / 2)));
  sim.barseback = {
    run: "central_combined_barseback", anchor: sim.model.run, zone: "SE4", net_mw_total: facts.net_mw_total,
    source: "SYNTHETIC test fixture (site/tests/barseback-fixture.mjs)",
    mean_price_se4_median: per(sim.mean_price_se4_median, (v) => r1(v - D_EUR)),
    daily_max: { p50, se3_p50: se3, mean_p50: per(p50, (a) => r1(mean(a))), mean_se3_p50: per(se3, (a) => r1(mean(a))) },
  };
  const cost = per(household.electricity_cost_kr, (v) => Math.max(0, v - D_KR));
  household.barseback = {
    electricity_cost_kr: cost,
    saving_kr: per(cost, (c) => household.electricity_cost_kr[0] - c),
    whole_bill_kr: per(household.whole_bill_kr, (v) => v - D_KR),
  };
  wr("sim", sim); wr("household", household); wr("market", market);

  const env = { ...process.env, SITE_DATA_DIR: dataDir, SITE_OUT_DIR: outDir, WINDVOTES_SYNTHETIC: "1" };
  const run = (args) => spawnSync(process.execPath, args, { cwd: SITE, env, stdio: "inherit" }).status;
  const eleventy = path.join(SITE, "node_modules/@11ty/eleventy/cmd.cjs");
  console.log(`barseback-fixture: synthetic Barsebäck block in ${tmp}`);
  code = run([eleventy, "--quiet"])
    || run(["tests/check-numbers.mjs"]) || run(["tests/no-js.mjs"]) || run(["tests/client-smoke.mjs"]);
  // nothing under site/data or site/_site may change
  if (snapshot() !== before) {
    console.error("barseback-fixture: site/data or site/_site changed during the fixture run");
    code = 1;
  }
} catch (e) {
  console.error(`barseback-fixture: ${e.message}`);
  code = 1;
} finally {
  if (!process.env.KEEP) fs.rmSync(tmp, { recursive: true, force: true });
}
console.log(code === 0 ? "barseback-fixture: ok" : "barseback-fixture: FAILED");
process.exit(code);
