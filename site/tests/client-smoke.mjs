// No browser in CI/sandbox: exercise the client's logic in Node instead. For every reader
// state the client can reach (variant x production case x beta x pct), every data-kt template
// on the page must resolve and format, and the band chart must render without NaN.
import fs from "node:fs";
import { resolve, fillKey, format, medianDiffers } from "../src/js/core.js";
import { bandChart, bandTable } from "../src/js/charts/band.js";

const ROOT = new URL("../", import.meta.url);
const html = fs.readFileSync(new URL("_site/index.html", ROOT), "utf8");
const sim = JSON.parse(fs.readFileSync(new URL("_site/data/sim.json", ROOT), "utf8"));
const cfg = JSON.parse(html.match(/<script type="application\/json" id="page-cfg">([\s\S]*?)<\/script>/)[1]);
const tpls = [...new Map([...html.matchAll(/data-kt="([^"]+)" data-fmt="([^"]+)"/g)]
  .map((m) => [m[1] + "|" + m[2], [m[1], m[2]]])).values()];
const gates = [...html.matchAll(/<span class="median-note" data-mean="([^"]+)" data-median="([^"]+)" data-live/g)].map((m) => [m[1], m[2]]);
const labels = { title: "t", x: "x", th: ["a", "b", "c"], desc: (...a) => a.join(" ") };
const data = { sim };
let n = 0;
const errors = [];
for (const V of Object.values(cfg.variants)) for (const C of sim.cases) for (const B of sim.betas) {
  for (let P = 0; P <= 100; P++) {
    const state = { V, C, B, P, CAP: cfg.state.CAP };
    try {
      for (const [t, fmt] of tpls) { format(resolve(data, fillKey(t, state)), fmt, "sv"); n++; }
      for (const [a, b] of gates) { medianDiffers(data, a, b, state); n++; }
      for (const w of [280, 360, 720]) {
        const svg = bandChart(sim, { variant: V, caseName: C, beta: B, main: cfg.state.CAP, pct: P, width: w, lang: "sv", labels });
        if (/NaN|undefined/.test(svg)) throw new Error("NaN/undefined in svg");
      }
      const t = bandTable(data, state, labels, "sv");
      if (/NaN|undefined/.test(t)) throw new Error("NaN/undefined in table");
    } catch (e) { errors.push(`${V}/${C}/${B}/${P}: ${e.message}`); }
  }
}
if (!tpls.length) errors.push("no reactive (data-kt) elements on the page");
if (gates.length < 2) errors.push("expected live median notes under the big numbers");
if (errors.length) { console.error("client-smoke:\n  " + errors.slice(0, 20).join("\n  ")); process.exit(1); }
console.log(`client-smoke: ok (${tpls.length} reactive keys, ${n} resolutions)`);
