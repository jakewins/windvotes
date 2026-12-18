// No browser in CI/sandbox: exercise the client's logic in Node instead. Step 7e: the page
// shows one model, so the slider (pct 0..100) is the only reader state. For every pct, every
// data-kt template on the page must resolve and format, and the daily chart must render
// without NaN, with one bar per day, at phone and desktop widths. Step 16: the same at both
// states of the Barsebäck toggle (S) when sim.json has the run; otherwise the toggle is absent.
import fs from "node:fs";
import path from "node:path";
import { resolve, fillKey, format, priceFactorOf } from "../src/js/core.js";
import { dailyChart } from "../src/js/charts/daily.js";
import { OUT_DIR } from "./paths.mjs";

const html = fs.readFileSync(path.join(OUT_DIR, "index.html"), "utf8");
// what main.js fetches: the data copied into the built site
const readOut = (f) => JSON.parse(fs.readFileSync(path.join(OUT_DIR, "data", `${f}.json`), "utf8"));
const sim = readOut("sim");
const household = readOut("household");
const display = readOut("display");
const cfg = JSON.parse(html.match(/<script type="application\/json" id="page-cfg">([\s\S]*?)<\/script>/)[1]);
const tpls = [...new Map([...html.matchAll(/data-kt="([^"]+)" data-fmt="([^"]+)"/g)]
  .map((m) => [m[1] + "|" + m[2], [m[1], m[2]]])).values()];
const data = { sim, household, display }; // what main.js fetches
const fx = priceFactorOf(data);
const D = sim.daily_max.n_days;
let n = 0;
const errors = [];
if (cfg.state.P === undefined) errors.push("page-cfg state lacks P");
if (cfg.state.S !== "") errors.push("page-cfg state S is not the wind-only scenario");
// step 16: the toggle is on the page exactly when the data have the run (main.js also hides it
// if the fetched data lack it)
// step 17: likewise the Ringhals 1-2 toggle (and, with Barsebäck, the both-on block)
const blk = (S) => (S ? sim[S.slice(0, -1)] : sim);
const hasS = (k) => Boolean(sim[k] && household[k]);
const hasBB = hasS("barseback");
const hasRH = hasS("ringhals") && (hasS("barseback_ringhals") || !sim.barseback);
if (/id="bb"/.test(html) !== hasBB) errors.push(`Barsebäck toggle ${hasBB ? "missing" : "shown without the run's data"}`);
if (/id="rh"/.test(html) !== hasRH) errors.push(`Ringhals toggle ${hasRH ? "missing" : "shown without the runs' data"}`);
const scenarios = ["", ...["barseback", "ringhals", "barseback_ringhals"].filter(hasS).map((k) => k + "/")];
for (const m of html.matchAll(/data-show-s="([^"]*)"/g)) if (!scenarios.includes(m[1])) errors.push(`scenario phrase for unknown scenario "${m[1]}"`);
for (const S of scenarios.slice(1)) if (!cfg.labels.sc || !cfg.labels.sc[S]) errors.push(`page-cfg labels lack the chart phrase for ${S}`);
if (hasBB && !cfg.labels.bb) errors.push("page-cfg labels lack the Barsebäck chart phrase");
// step 15E: the slider moves on the model's grid (sim.pct_grid, steps of 5)
if (!html.includes(`step="${sim.pct_step}"`)) errors.push(`slider step is not ${sim.pct_step}`);
for (const S of scenarios) {
let prevMean = Infinity;
for (const P of sim.pct_grid) {
  const state = { ...cfg.state, P, S };
  try {
    for (const [t, fmt] of tpls) { format(resolve(data, fillKey(t, state)), fmt, "sv", fx); n++; }
    for (const w of [280, 328, 360, 720]) {
      const svg = dailyChart(sim, { pct: P, scenario: S, width: w, lang: "sv", labels: cfg.labels, priceFactor: fx });
      if (/NaN|undefined|Infinity/.test(svg)) throw new Error(`NaN/undefined in svg at width ${w}`);
      // editorial pass 4: the chart is in kr/kWh
      if (/€|EUR/.test(svg) || !svg.includes("kr/kWh")) throw new Error(`chart is not in kr/kWh at width ${w}`);
      if ((svg.match(/<rect class="bar"/g) || []).length !== D) throw new Error(`not ${D} bars at width ${w}`);
      if (!new RegExp(`width="${Math.max(280, w)}"`).test(svg)) throw new Error(`svg is not ${w} px wide`);
      // the bar heights come from the scenario's block; the axis does not jump on the toggle
      const want = blk(S).daily_max.p50[P];
      if (S && !svg.includes(cfg.labels.sc[S])) throw new Error(`chart description does not name the scenario ${S}`);
      if (!S && Object.values(cfg.labels.sc || {}).some((x) => x && svg.includes(x))) throw new Error("wind-only chart names a plant");
      if (want.length !== D) throw new Error("scenario block is not one value per day");
      if (S) {
        const ticks = (s) => [...s.matchAll(/<text class="tick"[^>]*>([^<]*)</g)].map((m) => m[1]).join("|");
        const base = dailyChart(sim, { pct: P, width: w, lang: "sv", labels: cfg.labels, priceFactor: fx });
        if (ticks(svg) !== ticks(base)) throw new Error("y axis differs between the two toggle states");
      }
      n++;
    }
    if (S) {
      const bill = (pre) => resolve(data, fillKey(`household#${pre}electricity_cost_kr/{P}`, state));
      // a scenario with fewer draws than the page's run (step 17) may sit above wind-only at pct > 0
      const sameK = (blk(S).k_draws ?? sim.k_draws) === sim.k_draws;
      if ((sameK || P === 0) && !(bill("{S}") <= bill(""))) throw new Error(`bill with ${S} ${bill("{S}")} kr is above the wind-only ${bill("")} kr`);
      if (resolve(data, fillKey("household#{S}saving_kr/{P}", state)) !== household.electricity_cost_kr[0] - bill("{S}")) throw new Error(`${S} saving is not against the actual bill`);
    }
    const m = blk(S).daily_max.mean_p50[P];
    if (!S && m > prevMean) throw new Error("mean daily max rises with pct");
    prevMean = m;
  } catch (e) { errors.push(`S="${S}" P=${P}: ${e.message}`); }
}
}
if (!tpls.length) errors.push("no reactive (data-kt) elements on the page");
if (!tpls.some(([t]) => t.startsWith("sim#{S}daily_max/p50/{P}/"))) errors.push("the daily table does not follow the slider and the toggle");
if (!tpls.some(([t, f]) => t.startsWith("sim#{S}daily_max/p50/{P}/") && f === "krkwh")) errors.push("the daily table's live column is not in kr/kWh");
if (!tpls.some(([t]) => t === "household#{S}electricity_cost_kr/{P}")) errors.push("the bill headline does not follow the slider and the toggle");
if (!tpls.some(([t]) => t === "household#{S}saving_kr/{P}")) errors.push("the bill saving does not follow the slider and the toggle");
if (!tpls.some(([t]) => t === "sim#pct/{P}")) errors.push("the slider label does not show the pct");
if (!tpls.some(([t]) => t.startsWith("sim#{S}daily_max/se3_p50/{P}/"))) errors.push("the daily table's SE3 column does not follow the slider and the toggle");
// the slider label and the refuser table stay wind-only
if (tpls.some(([t]) => t.includes("{S}") && /^sim#(pct|build|by_refuser)\//.test(t))) errors.push("a wind-only value follows the toggle");
if (errors.length) { console.error("client-smoke:\n  " + errors.slice(0, 20).join("\n  ")); process.exit(1); }
console.log(`client-smoke: ok (${tpls.length} reactive keys, ${scenarios.length} toggle state(s), ${n} resolutions/renders)`);
