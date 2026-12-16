// The built HTML must carry the story without JS (plan 5), plus basic static a11y checks.
// Step 7e: the daily-max price chart is the only figure (heatmap, effect, map come later).
import fs from "node:fs";
import { dailyChart } from "../src/js/charts/daily.js";
import { dailyLabels } from "../eleventy.config.js";

const ROOT = new URL("../", import.meta.url);
const html = fs.readFileSync(new URL("_site/index.html", ROOT), "utf8");
const css = fs.readFileSync(new URL("_site/css/site.css", ROOT), "utf8");
const parks = JSON.parse(fs.readFileSync(new URL("data/parks.json", ROOT), "utf8"));
const sim = JSON.parse(fs.readFileSync(new URL("data/sim.json", ROOT), "utf8"));
const str = JSON.parse(fs.readFileSync(new URL("src/strings/sv.json", ROOT), "utf8"));
const errors = [];
const fail = (m) => errors.push(m);
const count = (re) => (html.match(re) || []).length;

// figures (step 7e: the daily-max chart is the only figure)
const FIGURES = ["daily-chart"];
const dm = sim.daily_max;
for (const f of FIGURES) {
  const m = html.match(new RegExp(`<svg class="chart ${f}"[\\s\\S]*?</svg>`));
  if (!m) { fail(`figure ${f} is not prerendered`); continue; }
  if (!/role="img"/.test(m[0]) || !/<title[^>]*>[^<]+<\/title>/.test(m[0]) || !/<desc[^>]*>[^<]*\d[^<]*<\/desc>/.test(m[0])) {
    fail(`figure ${f} lacks role=img, a <title>, or a <desc> with its key number`);
  }
}
const svg = (html.match(/<svg class="chart daily-chart"[\s\S]*?<\/svg>/) || [""])[0];
if ((svg.match(/<rect class="bar"/g) || []).length !== dm.n_days) fail(`daily chart does not have ${dm.n_days} bars`);
if ((svg.match(/<rect class="bar"[^>]*><title>[^<]+<\/title><\/rect>/g) || []).length !== dm.n_days) fail("daily chart bars lack their labels");
if (!/<path class="actual" d="M[\d.]+/.test(svg)) fail("daily chart has no actual-price line");
// the prerendered chart is the 50 % state of the shared chart code, byte for byte
const want = dailyChart(sim, { pct: 50, width: 360, lang: "sv", labels: dailyLabels(str) });
if (svg !== want) fail("prerendered daily chart differs from dailyChart(sim, pct 50)");
// the data table fallback: one row per day, the counterfactual column follows the slider
const table = (html.match(/<table class="daily">[\s\S]*?<\/table>/) || [""])[0];
if ((table.match(/data-kt="sim#daily_max\/p50\/\{P\}\/\d+"/g) || []).length !== dm.n_days) fail("daily table lacks a live row per day");
if ((table.match(/data-k="sim#daily_max\/actual_se4\/\d+"/g) || []).length !== dm.n_days) fail("daily table lacks the actual price per day");
// review 7e L3: the table says which pct and which statistic it shows
const cap = (table.match(/<caption>([\s\S]*?)<\/caption>/) || [])[1] || "";
if (!/data-kt="sim#pct\/\{P\}"/.test(cap) || !/median/i.test(cap)) fail("daily table caption lacks the live pct or the statistic");

// headline numbers in the hero (the prerendered slider state, 50 %): one model, prices
const hero = html.slice(html.indexOf('<header class="hero"'), html.indexOf("</header>"));
const firstKey = (s) => (s.match(/data-k="([^"]+)"/) || [])[1];
// editorial pass 2026-12-16: the model villa's November bill is the headline, prerendered at
// 50 % with the actual bill struck through (the saving is in the detail line below)
const billHero = (hero.match(/<p id="reactive"[^>]*>([\s\S]*?)<\/p>/) || [])[1] || "";
if (!/class="bill-hero"/.test(hero)) fail("hero lacks the bill headline");
if (!/<s>[\s\S]*data-k="household#electricity_cost_kr\/0"[\s\S]*<\/s>/.test(billHero)) fail("bill headline does not strike through the actual bill");
if (!billHero.includes('data-k="household#electricity_cost_kr/50"')) fail("bill headline lacks the modelled bill");
if (firstKey(billHero) !== "household#electricity_cost_kr/0") fail(`bill headline leads with ${firstKey(billHero)}`);
const label = (hero.match(/<label id="slider-label"[^>]*>([\s\S]*?)<\/label>/) || [])[1] || "";
if (!label.includes('data-k="sim#pct/50"')) fail("slider label lacks the live pct");
const nojs = (hero.match(/<p class="no-js-only">([\s\S]*?)<\/p>/) || [])[1] || "";
if (!nojs.includes('data-k="sim#pct/50"')) fail("no-JS line does not say which pct the bill shows");
const detail = (hero.match(/<p class="bill-detail">([\s\S]*?)<\/p>/) || [])[1] || "";
if (!detail.includes('data-k="household#saving_kr/50"')) fail("bill detail lacks the saving");
if (!/luft\/vattenvärmepump/.test(detail) || !/utan elnät och energiskatt/.test(detail) || !detail.includes('href="#method"')) fail("bill detail lacks the house, the exclusions or the method link");
if (!/html\.js \.no-js-only \{ display: none; \}/.test(css)) fail("no-JS line is shown with JS");
const hc = sim.hero_central;
// editorial pass 2026-12-16: the 2 GW assumption is one sentence at the end of the chart note
const note = (hero.match(/<p class="note">([\s\S]*?)<\/p>/) || [])[1] || "";
if (!note.includes('data-k="sim#observed_se4_wind_max_mw"') || !/förutsätter/.test(note)) fail("chart note lacks the 2 GW assumption");
if (hero.includes("/share_qh_beyond_observed/")) fail("hero uses the added-alone extrapolation share (review 6 M1)");
for (const k of [...hero.matchAll(/data-k="sim#variants\/([^/]+)\/cases\/([^/]+)\/(?:rules\/([^/]+)\/)?/g)]) {
  if (k[1] !== hc.variant || k[2] !== hc.case || (k[3] && k[3] !== hc.beta)) fail(`hero shows another model: ${k[0]}`);
}
if (/name="(beta|case|uz)"/.test(html)) fail("the assumptions panel is still on the page");
// Vems nej? block
const vems = html.slice(html.indexOf('<section id="vems"'), html.indexOf("</section>", html.indexOf('<section id="vems"')));
for (const g of sim.by_refuser.order) {
  for (const k of ["n_parks", "total_gw", "central", "central_mean_price_se4"]) {
    if (!vems.includes(`data-k="sim#by_refuser/groups/${g}/${k}"`)) fail(`Vems nej? lacks ${g}/${k}`);
  }
}
if (/by_refuser\/[^"]*\/cautious"/.test(vems)) fail("Vems nej? still shows the cautious figure");
if (!/Försvarsmakten/.test(vems) || !/kommunala vetot/.test(vems)) fail("Vems nej? must name Försvarsmakten and the kommunala vetot");
if (!/value="50"/.test(hero)) fail("slider is not prerendered at 50 %");
if (/rules\/[^/]+\/mean_price_se4\//.test(html)) fail("the page shows a mean-over-draws price (use the median)");
if (!vems.includes('href="#method"') || !vems.includes(`data-k="sim#variants/${hc.variant}/cases/${hc.case}/share_qh_total_beyond_observed/100"`)) fail("Vems nej? lacks the 2 GW extrapolation caveat (review-11 M2)");
if (!/Aurora inte med/.test(vems)) fail("Vems nej? must say Aurora is left out, like the slider");

// parks table: all rows present in the HTML (hidden only by JS-dependent CSS)
const rows = count(/<tr[^>]*data-search=/g);
if (rows !== parks.parks.length) fail(`parks table has ${rows} rows, parks.json has ${parks.parks.length}`);
if (!/html\.js table\.parks:not\(\.show-all\) tr\.extra/.test(css)) fail("extra rows are hidden without JS");
if (!/html:not\(\.js\) \.js-only \{ display: none; \}/.test(css)) fail("JS-only controls are not hidden without JS");

// no broken values
for (const bad of ["undefined", "NaN", "[object Object]", "[[", "]]"]) {
  const body = html.replace(/<script type="application\/json"[\s\S]*?<\/script>/, "");
  if (body.includes(bad)) fail(`HTML contains "${bad}"`);
}

// static a11y basics
if (!/<html lang="sv">/.test(html)) fail("missing lang");
if (count(/<h1[ >]/g) !== 1) fail("need exactly one h1");
if (!/<meta name="viewport" content="width=device-width, initial-scale=1">/.test(html)) fail("viewport meta");
const ids = [...html.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1]);
const dup = ids.filter((x, i) => ids.indexOf(x) !== i);
if (dup.length) fail(`duplicate ids: ${[...new Set(dup)].join(", ")}`);
for (const m of html.matchAll(/<input([^>]*)>/g)) {
  const a = m[1];
  const id = (a.match(/id="([^"]+)"/) || [])[1];
  const wrapped = /type="(radio|checkbox)"/.test(a); // these sit inside <label class="opt">
  if (!wrapped && !(id && html.includes(`for="${id}"`))) fail(`input without label: <input${a}>`);
}
for (const m of html.matchAll(/<a\s[^>]*>([\s\S]*?)<\/a>/g)) {
  if (!m[1].replace(/<[^>]+>/g, "").trim()) fail(`link without text: ${m[0].slice(0, 80)}`);
}
for (const m of html.matchAll(/<table[\s\S]*?<\/table>/g)) {
  if (!/<caption>/.test(m[0]) && !/<th scope="col">/.test(m[0])) fail("table without caption or column headers");
}
if (!/aria-live="polite"/.test(html)) fail("no live region for the slider result");
if (!/:focus-visible/.test(css)) fail("no visible focus style");
if (!/prefers-color-scheme: dark/.test(css)) fail("no dark mode");

// local links and downloads resolve
for (const m of html.matchAll(/(?:href|src)="([^"#:]+)"/g)) {
  const p = m[1];
  if (!fs.existsSync(new URL(`_site/${p}`, ROOT))) fail(`broken local link ${p}`);
}
for (const m of html.matchAll(/href="#([^"]+)"/g)) {
  if (!ids.includes(m[1])) fail(`broken anchor #${m[1]}`);
}

if (errors.length) {
  console.error(`no-js: ${errors.length} problem(s)\n  ` + errors.join("\n  "));
  process.exit(1);
}
console.log(`no-js: ok (${rows} park rows, ${FIGURES.length} figure)`);
