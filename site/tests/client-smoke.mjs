// No browser in CI/sandbox: exercise the client's logic in Node instead. Step 7e: the page
// shows one model, so the slider (pct 0..100) is the only reader state. For every pct, every
// data-kt template on the page must resolve and format, and the daily chart must render
// without NaN, with one bar per day, at phone and desktop widths.
import fs from "node:fs";
import { resolve, fillKey, format, priceFactorOf } from "../src/js/core.js";
import { dailyChart } from "../src/js/charts/daily.js";

const ROOT = new URL("../", import.meta.url);
const html = fs.readFileSync(new URL("_site/index.html", ROOT), "utf8");
const sim = JSON.parse(fs.readFileSync(new URL("_site/data/sim.json", ROOT), "utf8"));
const household = JSON.parse(fs.readFileSync(new URL("_site/data/household.json", ROOT), "utf8"));
const display = JSON.parse(fs.readFileSync(new URL("_site/data/display.json", ROOT), "utf8"));
const cfg = JSON.parse(html.match(/<script type="application\/json" id="page-cfg">([\s\S]*?)<\/script>/)[1]);
const tpls = [...new Map([...html.matchAll(/data-kt="([^"]+)" data-fmt="([^"]+)"/g)]
  .map((m) => [m[1] + "|" + m[2], [m[1], m[2]]])).values()];
const data = { sim, household, display }; // what main.js fetches
const fx = priceFactorOf(data);
const D = sim.daily_max.n_days;
let n = 0;
const errors = [];
if (cfg.state.P === undefined) errors.push("page-cfg state lacks P");
let prevMean = Infinity;
// step 15E: the slider moves on the model's grid (sim.pct_grid, steps of 5)
if (!html.includes(`step="${sim.pct_step}"`)) errors.push(`slider step is not ${sim.pct_step}`);
for (const P of sim.pct_grid) {
  const state = { ...cfg.state, P };
  try {
    for (const [t, fmt] of tpls) { format(resolve(data, fillKey(t, state)), fmt, "sv", fx); n++; }
    for (const w of [280, 328, 360, 720]) {
      const svg = dailyChart(sim, { pct: P, width: w, lang: "sv", labels: cfg.labels, priceFactor: fx });
      if (/NaN|undefined|Infinity/.test(svg)) throw new Error(`NaN/undefined in svg at width ${w}`);
      // editorial pass 4: the chart is in kr/kWh
      if (/€|EUR/.test(svg) || !svg.includes("kr/kWh")) throw new Error(`chart is not in kr/kWh at width ${w}`);
      if ((svg.match(/<rect class="bar"/g) || []).length !== D) throw new Error(`not ${D} bars at width ${w}`);
      if (!new RegExp(`width="${Math.max(280, w)}"`).test(svg)) throw new Error(`svg is not ${w} px wide`);
      n++;
    }
    const m = sim.daily_max.mean_p50[P];
    if (m > prevMean) throw new Error("mean daily max rises with pct");
    prevMean = m;
  } catch (e) { errors.push(`P=${P}: ${e.message}`); }
}
if (!tpls.length) errors.push("no reactive (data-kt) elements on the page");
if (!tpls.some(([t]) => t.startsWith("sim#daily_max/p50/{P}/"))) errors.push("the daily table does not follow the slider");
if (!tpls.some(([t, f]) => t.startsWith("sim#daily_max/p50/{P}/") && f === "krkwh")) errors.push("the daily table's live column is not in kr/kWh");
if (!tpls.some(([t]) => t === "household#electricity_cost_kr/{P}")) errors.push("the bill headline does not follow the slider");
if (!tpls.some(([t]) => t === "household#saving_kr/{P}")) errors.push("the bill saving does not follow the slider");
if (!tpls.some(([t]) => t === "sim#pct/{P}")) errors.push("the slider label does not show the pct");
if (!tpls.some(([t]) => t.startsWith("sim#daily_max/se3_p50/{P}/"))) errors.push("the daily table's SE3 column does not follow the slider");
if (errors.length) { console.error("client-smoke:\n  " + errors.slice(0, 20).join("\n  ")); process.exit(1); }
console.log(`client-smoke: ok (${tpls.length} reactive keys, ${n} resolutions/renders)`);
