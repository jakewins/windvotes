// The built HTML must carry the story without JS (plan 5), plus basic static a11y checks.
// Step 7e: the daily-max price chart is the only figure (heatmap, effect, map come later).
import fs from "node:fs";
import path from "node:path";
import { dailyChart } from "../src/js/charts/daily.js";
import { dailyLabels } from "../eleventy.config.js";
import { priceFactorOf } from "../src/js/core.js";
import { DATA_DIR, OUT_DIR } from "./paths.mjs";

const ROOT = new URL("../", import.meta.url);
const html = fs.readFileSync(path.join(OUT_DIR, "index.html"), "utf8");
const css = fs.readFileSync(path.join(OUT_DIR, "css/site.css"), "utf8");
const readData = (f) => JSON.parse(fs.readFileSync(path.join(DATA_DIR, `${f}.json`), "utf8"));
const parks = readData("parks");
const sim = readData("sim");
const str = JSON.parse(fs.readFileSync(new URL("src/strings/sv.json", ROOT), "utf8"));
const display = readData("display");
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
// the slider is prerendered at 50 % (user, 2026-12-17); everything below uses P0
const P0 = 50;
if (!new RegExp(`id="pct"[^>]*value="${P0}"`).test(html.replace(/\s+/g, " "))) fail(`slider is not prerendered at ${P0} %`);
// the prerendered chart is the P0 state of the shared chart code, byte for byte
const want = dailyChart(sim, { pct: P0, width: 360, lang: "sv", labels: dailyLabels(str), priceFactor: priceFactorOf({ display }) });
if (svg !== want) fail(`prerendered daily chart differs from dailyChart(sim, pct ${P0})`);
// editorial pass 4: the chart, its labels and the table are in kr/kWh
if (/€|EUR/.test(svg) || !/<text class="axis-title"[^>]*>kr\/kWh<\/text>/.test(svg)) fail("daily chart axis is not kr/kWh");
if ((svg.match(/<title>[^<]*kr\/kWh[^<]*<\/title>/g) || []).length !== dm.n_days) fail("daily chart bar labels are not in kr/kWh");
// editorial pass 5 (user): the description gives the two means in kr/kWh with VAT; the
// "cirka … öre/kWh lägre under N av M dagar" clause is dropped
if (!/<desc[^>]*>[^<]*kr\/kWh[^<]*med moms[^<]*<\/desc>/.test(svg)) fail("daily chart description is not in kr/kWh with VAT");
if (/<desc[^>]*>[^<]*(öre\/kWh|dagar)[^<]*<\/desc>/.test(svg)) fail("daily chart description still has the days-lower clause");
// the data table fallback: one row per day, the counterfactual column follows the slider
const table = (html.match(/<table class="daily">[\s\S]*?<\/table>/) || [""])[0];
if ((table.match(/data-kt="sim#\{S\}daily_max\/p50\/\{P\}\/\d+"/g) || []).length !== dm.n_days) fail("daily table lacks a live row per day");
if ((table.match(/data-k="sim#daily_max\/actual_se4\/\d+"/g) || []).length !== dm.n_days) fail("daily table lacks the actual price per day");
// step 15E: the SE3 column follows the slider too (SE3 parks are built and SE3 prices move)
if ((table.match(/data-kt="sim#\{S\}daily_max\/se3_p50\/\{P\}\/\d+"/g) || []).length !== dm.n_days) fail("daily table's SE3 column does not follow the slider");
// and the chart's SE3 line is the SE3 p50 at the prerendered pct, not the actual SE3
if (!svg.includes('<path class="se3"') || dm.se3_p50[P0].every((v, i) => v === dm.actual_se3[i])) fail("SE3 line is missing or does not move at the prerendered pct");
if ((table.match(/data-fmt="krkwh"/g) || []).length !== 3 * dm.n_days) fail("daily table cells are not all in kr/kWh");
if ((table.match(/<th scope="col" class="num">[^<]*\(kr\/kWh\)<\/th>/g) || []).length !== 3 || /€/.test(table)) fail("daily table headers are not in kr/kWh");
// review 7e L3: the table says which pct and which statistic it shows
const cap = (table.match(/<caption>([\s\S]*?)<\/caption>/) || [])[1] || "";
if (!/data-kt="sim#pct\/\{P\}"/.test(cap) || !/median/i.test(cap)) fail("daily table caption lacks the live pct or the statistic");

// headline numbers in the hero (the prerendered slider state, P0): one model, prices
const hero = html.slice(html.indexOf('<header class="hero"'), html.indexOf("</header>"));
const firstKey = (s) => (s.match(/data-k="([^"]+)"/) || [])[1];
// editorial pass 2026-12-16: the model villa's November bill is the headline, prerendered at
// P0 with the actual bill struck through (the saving is in the detail line below)
const billHero = (hero.match(/<p id="reactive"[^>]*>([\s\S]*?)<\/p>/) || [])[1] || "";
if (!/class="bill-hero"/.test(hero)) fail("hero lacks the bill headline");
if (!/<s>[\s\S]*data-k="household#electricity_cost_kr\/0"[\s\S]*<\/s>/.test(billHero)) fail("bill headline does not strike through the actual bill");
if (!billHero.includes(`data-k="household#electricity_cost_kr/${P0}"`)) fail("bill headline lacks the modelled bill");
if (firstKey(billHero) !== "household#electricity_cost_kr/0") fail(`bill headline leads with ${firstKey(billHero)}`);
const label = (hero.match(/<label id="slider-label"[^>]*>([\s\S]*?)<\/label>/) || [])[1] || "";
if (!label.includes(`data-k="sim#pct/${P0}"`)) fail("slider label lacks the live pct");
const nojs = (hero.match(/<p class="no-js-only">([\s\S]*?)<\/p>/) || [])[1] || "";
if (!nojs.includes(`data-k="sim#pct/${P0}"`)) fail("no-JS line does not say which pct the bill shows");
const detail = (hero.match(/<p class="bill-detail">([\s\S]*?)<\/p>/) || [])[1] || "";
if (!detail.includes(`data-k="household#saving_kr/${P0}"`)) fail("bill detail lacks the saving");
if (!/^Modellerad novemberräkning <span data-k="household#year" data-fmt="year">/.test(detail)) fail("bill detail does not open with the November bill and its year");
if (!/luft\/vattenvärmepump/.test(detail) || !/utan elnät och energiskatt/.test(detail) || !detail.includes('href="#method"')) fail("bill detail lacks the house, the exclusions or the method link");
if (!/html\.js \.no-js-only \{ display: none; \}/.test(css)) fail("no-JS line is shown with JS");
// editorial pass 4: a visible h3 right above the chart, labelling the figure
if (!/<h3 id="daily-h" class="fig-heading">Dygnets högsta elpris i SE4, dag för dag<\/h3>\s*<figure class="fig" aria-labelledby="daily-h">/.test(hero)) fail("the daily chart lacks its heading");
const note = (hero.match(/<p class="note">([\s\S]*?)<\/p>/) || [])[1] || "";
// the high-share caveat lives in the method section, next to the grid paragraph (user, 2026-12-17)
if (!/Färre ansökningar\.<\/strong>[^<]*mindre sannolika än de lägre/.test(html)) fail("method lacks the high-share caveat");
if (!/Elnätet\.<\/strong>/.test(html)) fail("method lacks the grid paragraph");
if (!/spotpriser i kr\/kWh, med moms/.test(note)) fail("chart note does not say the prices are spot prices in kr/kWh incl. VAT");
if (!/kr\/kWh med moms/.test(table)) fail("daily table caption does not say kr/kWh med moms");
if (/name="(beta|case|uz)"/.test(html)) fail("the assumptions panel is still on the page");
// Vems nej? block
const vems = html.slice(html.indexOf('<section id="vems"'), html.indexOf("</section>", html.indexOf('<section id="vems"')));
// editorial pass 4 (user): parks, GW and one price column, the change of the mean SE4 price in
// kr/kWh, for every group and the total; no caption, notes or bullet list
for (const g of [...sim.by_refuser.order.map((g) => `groups/${g}`), "all"]) {
  for (const k of ["n_parks", "total_gw"]) {
    if (!vems.includes(`data-k="sim#by_refuser/${g}/${k}"`)) fail(`Vems nej? lacks ${g}/${k}`);
  }
  if (!vems.includes(`data-k="sim#by_refuser/${g}/delta_mean_price_se4_eur_mwh" data-fmt="krkwh"`)) fail(`Vems nej? lacks the kr/kWh price change for ${g}`);
}
if (/by_refuser\/[^"]*\/(cautious|central|central_mean_price_se4|mean_price_se4_eur_mwh)"/.test(vems)) fail("Vems nej? still shows a removed column");
if (!/i både SE3 och SE4/.test(vems)) fail("Vems nej? intro does not say the groups span SE3 and SE4");
if (/<caption>|<ul|class="note"/.test(vems)) fail("Vems nej? still has its caption, notes or bullet list");
if ((vems.match(/<th scope="col"/g) || []).length !== 4 || !/\(kr\/kWh med moms\)<\/th>/.test(vems)) fail("Vems nej? table does not have the four columns ending in kr/kWh med moms");
// the price change is shown as a negative number (or zero)
for (const m of vems.matchAll(/data-fmt="krkwh">([^<]*)</g)) if (!/^(−|-)?0,\d\d$|^−\d+,\d\d$/.test(m[1]) || (!/^[−-]/.test(m[1]) && m[1] !== "0,00")) fail(`Vems nej? change "${m[1]}" is not negative or zero`);
// method: the unit sentence with the dated rate and the VAT (pass 5), and the downloads in €/MWh without VAT
const method = html.slice(html.indexOf('<section id="method"'), html.indexOf("</section>", html.indexOf('<section id="method"')));
if (!method.includes('data-k="display#fx/date"') || !method.includes('data-k="display#fx/eur_sek"') || !/Filerna att ladda ner har priserna i €\/MWh, utan moms\./.test(method)) fail("method lacks the dated rate or the downloads-in-€/MWh line");
if (!/priserna i kr\/kWh med <span data-k="display#vat\/rate" data-fmt="pct0">[^<]+<\/span> moms, omräknade med Riksbankens kurs den/.test(method)) fail("method does not say the kr/kWh prices include the VAT from display.json");
// step 15E: the method describes the market model (supply curves, published grid constraints,
// responding neighbours) and keeps the extrapolation caveat with its numbers
if (!/<strong>Marknaden\.<\/strong>/.test(method) || !/utbudskurva/.test(method) || !/nätgränser/.test(method) || !/svarar på ändringen/.test(method)) fail("method lacks the market-model paragraph");
if (!method.includes('data-k="sim#caveat/share_outside_validated_half"') || !method.includes('data-k="sim#caveat/share_near_zero_se4_all"')) fail("method lacks the extrapolation caveat numbers");
if (/<strong>(Effekten|Varför just den siffran)\.<\/strong>/.test(method)) fail("method still has the beta-model paragraphs");
if (!/<table class="refusers" aria-labelledby="vems-h"/.test(vems)) fail("Vems nej? table has no accessible name");
if (!/<svg class="chart daily-chart" role="img" aria-labelledby="daily-d"/.test(svg)) fail("daily chart image is not named by its description alone");
if (!method.includes('data-k="household#eur_sek"') || !/snitt för november/.test(method)) fail("method lacks the November bill's own rate");
if (/data-k="sim#(variants|hero_central|method_compare|beta_sensitivity|observed_se4_wind_max_mw)|data-k="wind-spread#|data-k="household#sensitivity/.test(html)) fail("the page still shows a beta-model number");

// step 16: the Barsebäck toggle. Rendered only when sim.json has the run; JS-only like the slider;
// the prerender is its OFF state (wind-only numbers, scenario phrases hidden). Without the run
// the page carries no trace of it.
{ const block = hero.slice(hero.indexOf('<div class="js-only">'), hero.indexOf('<p class="no-js-only">'));
  const phrases = [...html.matchAll(/<span data-show-s="([^"]*)"( hidden)?[^>]*>/g)];
  if (sim.barseback) {
    const inp = (block.match(/<input id="bb"[^>]*>/) || [""])[0];
    if (!inp) fail("the Barsebäck toggle is not inside the slider's js-only block");
    if (!/type="checkbox"/.test(inp) || !/role="switch"/.test(inp) || /\schecked\b/.test(inp) || !/\sdisabled\b/.test(inp)) fail(`the Barsebäck toggle is not an unchecked switch, disabled until the data load: ${inp}`);
    if (!/<label for="bb">Om Barsebäck hade varit igång<\/label>/.test(block)) fail("the Barsebäck toggle lacks its visible label");
    if (!billHero.includes('data-kt="household#{S}electricity_cost_kr/{P}"') || !detail.includes('data-kt="household#{S}saving_kr/{P}"')) fail("the bill does not follow the toggle");
    if (!phrases.some((m) => m[1] === "barseback/") || phrases.some((m) => !sim[m[1].replace(/\/$/, "")] || !m[2])) fail("scenario phrases are missing, for a scenario without data, or not hidden in the prerender");
    if (!/<strong>Barsebäck\.<\/strong>[^<]*<span data-k="sim#pct\/0"[\s\S]*?<span data-k="market#barseback\/net_mw_total"/.test(method)) fail("method lacks the Barsebäck paragraph with its MW");
    for (const i of [0, 1]) for (const k of ["commercial_operation_year", "shutdown_year"]) if (!method.includes(`data-k="market#barseback/units/${i}/${k}"`)) fail(`method lacks Barsebäck ${i + 1}'s ${k}`);
  } else {
    if (/id="bb"|Barsebäck/.test(html) || phrases.some((m) => /barseback/.test(m[1]))) fail("the page mentions Barsebäck or carries its scenario phrases, but sim.json has no barseback block");
  }
  // step 17: the Ringhals 1-2 toggle, the same way (with Barsebäck it needs the both-on block too)
  if (sim.ringhals && (sim.barseback_ringhals || !sim.barseback)) {
    const inp = (block.match(/<input id="rh"[^>]*>/) || [""])[0];
    if (!inp) fail("the Ringhals toggle is not inside the slider's js-only block");
    if (!/type="checkbox"/.test(inp) || !/role="switch"/.test(inp) || /\schecked\b/.test(inp) || !/\sdisabled\b/.test(inp)) fail(`the Ringhals toggle is not an unchecked switch, disabled until the data load: ${inp}`);
    if (!/<label for="rh">Om Ringhals 1 och 2 hade varit igång<\/label>/.test(block)) fail("the Ringhals toggle lacks its visible label");
    if (!phrases.some((m) => m[1] === "ringhals/") || phrases.some((m) => !m[2])) fail("Ringhals scenario phrases are missing or not hidden in the prerender");
    if (!/<strong>Ringhals 1 och 2\.<\/strong>[\s\S]*?<span data-k="market#ringhals\/net_mw_total"/.test(method)) fail("method lacks the Ringhals paragraph with its MW");
    for (const i of [0, 1]) for (const k of ["commercial_operation_year", "shutdown_year"]) if (!method.includes(`data-k="market#ringhals/units/${i}/${k}"`)) fail(`method lacks Ringhals ${i + 1}'s ${k}`);
    if (/GRID_TODO/.test(method)) fail("the Ringhals method paragraph still has a placeholder");
  } else {
    if (/id="rh"|Ringhals 1 och 2/.test(html) || phrases.some((m) => /ringhals/.test(m[1]))) fail("the page mentions Ringhals 1-2 or carries its scenario phrases, but sim.json has no usable ringhals block");
  } }

// parks table: all rows present in the HTML (hidden only by JS-dependent CSS)
const rows = count(/<tr[^>]*data-search=/g);
if (rows !== parks.parks.length) fail(`parks table has ${rows} rows, parks.json has ${parks.parks.length}`);
// step 15E: parks of both zones, with a zone column; the "in the model" count matches the model
for (const z of ["SE3", "SE4"]) if (!parks.parks.some((p) => p.bidding_zone === z)) fail(`parks table has no ${z} park`);
if ((html.match(/<td>SE[34]<\/td>/g) || []).length !== parks.parks.length) fail("parks table lacks the zone column");
const inModel = parks.parks.filter((p) => p.model_status === "yes").length;
if (inModel !== sim.build.n_parks) fail(`parks table marks ${inModel} parks as in the model, the model has ${sim.build.n_parks}`);
if (parks.parks.some((p) => p.slug === "aurora" && p.model_status !== "uz")) fail("Aurora must be marked as not in the model (uncertain zone)");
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
  if (!fs.existsSync(path.join(OUT_DIR, p))) fail(`broken local link ${p}`);
}
for (const m of html.matchAll(/href="#([^"]+)"/g)) {
  if (!ids.includes(m[1])) fail(`broken anchor #${m[1]}`);
}

if (errors.length) {
  console.error(`no-js: ${errors.length} problem(s)\n  ` + errors.join("\n  "));
  process.exit(1);
}
console.log(`no-js: ok (${rows} park rows, ${FIGURES.length} figure)`);
