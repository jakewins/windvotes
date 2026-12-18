// Every number on the page must come from site/data (plan 5, test checklist).
// 1. Each [data-k] span: resolve the key in site/data, format it with data-fmt, compare.
// 2. No bare digits in copy outside data-k spans, except whitelisted phrases.
// 3. Data sanity: classes sum to 1, headline > 0 at 100 %, guardrail words absent.
import fs from "node:fs";
import path from "node:path";
import { resolve, format, priceFactorOf } from "../src/js/core.js";
import { DATA_DIR, OUT_DIR, SYNTHETIC } from "./paths.mjs";

const ROOT = new URL("../", import.meta.url);
const PAGES = ["index.html"]; // en/ comes in 7d-2
const data = Object.fromEntries(
  ["sim", "market", "parks", "household", "manifest", "display"].map((f) => [
    f, JSON.parse(fs.readFileSync(path.join(DATA_DIR, `${f}.json`), "utf8"))]));

const errors = [];
const fail = (m) => errors.push(m);
// editorial pass 5 (user 2026-12-16): shown prices include VAT. The test computes the factor
// itself from display.json (rate x (1 + VAT)) and requires the page's helper to agree, so every
// price span below is verified at EUR/MWh x eur_sek x (1 + vat) / 1000.
const PF = data.display.fx.eur_sek * (1 + data.display.vat.rate);
if (priceFactorOf(data) !== PF) fail(`priceFactorOf(data) ${priceFactorOf(data)} is not eur_sek x (1 + vat) = ${PF}`);
const norm = (s) => s.replace(/[  ]/g, " ").replace(/−/g, "-");
const unescape = (s) => s.replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"')
  .replace(/&#39;/g, "'").replace(/&amp;/g, "&");

// copy that may contain digits without a data key: zone names, the "N av 10" frame, the
// "per 100 MW" unit, the TASK.md scope start year, and the percentile definitions.
// step 17: "Ringhals 1 och 2" and Svk's "snitt 3" are names, not figures
const WHITELIST = [/\bSE[1-4]\b/g, /\bDK2\b/g, /Ringhals 1 och 2/g, /\bsnitt 3\b/g, /av 10 kvartar/g, /Sedan 2014/g,
  /de 5 % lägsta och 5 % högsta/g];
// Guardrails (plan §0, review 6, lead 2026-12-14): no floor claims or SEK figures; no
// "Kontroll" (binary is not a check); the cap is the p99, not "the largest we could measure";
// mechanism wording (review-5 B4); Stora Middelgrund is no longer an uncertain-zone park;
// neutral wording about who refused (no blame). Step 12 (user decision 2026-12-14): "kr" is
// allowed only right after a household# number span (the model villa's bill); SEK/kronor stay out.
const FORBIDDEN = [/(^|\s)minst(\s|$)/i, /(^|\s)golv/i, /billigare än SE3/i, /(^|[^\p{L}\p{N}])kr(?![\p{L}])/iu, /\d\s*kr(?![\p{L}])/iu, /\bSEK\b/, /\bkron(a|an|or|orna)\b/i,
  /\bKontroll\b/, /kunnat mäta/i, /största vindmängd vi har mätt/i, /kabeln mellan SE3 och SE4/i,
  /Stora Middelgrund[^.]{0,120}osäker/i, /\bskuld/i, /skyldig/i, /sabotera/i, /\bbov(en|ar|arna)?\b/i,
  /\bblockera/i, /\bsvek/i, /\bfel beslut/i, /\bslog undan/i,
  // step 7e (user 2026-12-14): one model on the page, no cautious-vs-central dual framing
  /försiktigt räknat/i, /om sambandet håller/i, /huvudsiffran/i,
  // step 11 (review-8 H2): the proxy-based "observed range" copy is gone; DK is now controlled
  /percentil/i, /högsta uppmätta/i, /DK2\) är inte med/i,
  // step 14: the step-11 within-day sentence (backing the old low 0.010) is gone
  /inom samma dygn/i, /inte påverkar mindre än/i,
  // step 15E (user 2026-12-17): the page shows the micro-Euphemia model only; no beta-model copy
  // and no comparison with the old model
  /hålls fast/i, /per 100 MW/i, /prisskillnaden mot SE3 med ungefär/i, /Varför just den siffran/i,
  /tidigare modell/i, /gamla modellen/i, /regressionsmodell/i, /\bβ\b|beta/i];

for (const page of PAGES) {
  const html = fs.readFileSync(path.join(OUT_DIR, page), "utf8");
  const spanRe = /<span data-k="([^"]+)"(?: data-kt="[^"]*")? data-fmt="([^"]+)">([^<]*)<\/span>/g;
  let n = 0;
  for (const m of html.matchAll(spanRe)) {
    n++;
    const [, key, fmt, text] = m;
    try {
      // price formats convert EUR/MWh to kr/kWh (öre/kWh) at the recorded rate (pass 4), incl. VAT (pass 5)
      const want = norm(format(resolve(data, unescape(key)), fmt, "sv", PF));
      if (norm(unescape(text)) !== want) fail(`${page}: ${key} shows "${text}", data says "${want}"`);
    } catch (e) {
      fail(`${page}: ${key}: ${e.message}`);
    }
  }
  if ((html.match(/data-k=/g) || []).length !== n) fail(`${page}: some data-k elements are not plain spans`);
  if (n < 50) fail(`${page}: only ${n} data-k spans`);

  // step 12: "<household span> kr" is the only allowed kr; drop it before the guardrails run
  // editorial pass 4: also the display rate ("en euro kostade <span> kr")
  const krRe = /(<span data-k="(?:household#[^"]*(?:_kr|eur_sek)[^"]*|display#fx\/eur_sek)"(?: data-kt="[^"]*")? data-fmt="[^"]+">[^<]*<\/span>)(?:\s|&nbsp;|\u00a0)kr\b/g;
  // editorial pass 4: every price span in running copy carries its unit right after it (table
  // cells have it in the column header)
  const copyOnly = html.replace(/<table[\s\S]*?<\/table>/g, " ");
  for (const m of copyOnly.matchAll(/<span data-k="([^"]+)"(?: data-kt="[^"]*")? data-fmt="(krkwh|ore)">[^<]*<\/span>(?=(.{0,200}))/g)) {
    // (a lookahead, so a following price span is still matched on its own)
    const u = m[2] === "krkwh" ? "kr\\/kWh" : "öre\\/kWh";
    const unit = new RegExp(`^(?:\\s|&nbsp;)${u}`);
    // a range "<span>–<span> öre/kWh" or a pair "<span> och <span> öre/kWh" carries the unit
    // after its second number, which must be a span of the same format (review of pass 4: the
    // exemption used to accept anything after "–")
    const second = new RegExp(`^(?:–|\\s+och\\s+)<span data-k="[^"]+"(?: data-kt="[^"]*")? data-fmt="${m[2]}">[^<]*<\\/span>(?:\\s|&nbsp;)${u}`);
    if (!unit.test(m[3]) && !second.test(m[3])) fail(`${page}: ${m[1]} (${m[2]}) is not followed by its unit: "${m[3]}"`);
  }
  const nPrice = (html.match(/data-fmt="(?:krkwh|ore)"/g) || []).length;
  // 3 per day in the daily table plus the 4 in running copy (the method's threshold table, which
  // added 4 öre spans, was removed 2026-12-18)
  if (nPrice < 3 * data.sim.daily_max.n_days + 4) fail(`${page}: only ${nPrice} kr/kWh or öre/kWh spans`);
  const nKr = (html.match(krRe) || []).length;
  if (nKr < 3) fail(`${page}: expected the household bill in kr (found ${nKr} "<span> kr")`);
  // bare digits: drop non-copy parts, the checked spans, the park table (all its numbers are
  // spans; names are data), then tags.
  let text = html
    .replace(krRe, "$1")
    .replace(/<script[\s\S]*?<\/script>/g, " ")
    .replace(/<style[\s\S]*?<\/style>/g, " ")
    .replace(/<svg[\s\S]*?<\/svg>/g, " ")
    .replace(spanRe, " ")
    .replace(/<tbody>[\s\S]*?<\/tbody>/g, (t) => (t.includes("data-search") ? " " : t))
    .replace(/<[^>]+>/g, " ");
  text = norm(unescape(text));
  // editorial pass 4: prices are shown in kr/kWh (from the Riksbank rate), so "kr/kWh" is allowed
  // everywhere; any other "kr" still has to follow a household/rate span (krRe above).
  text = text.replace(/\bkr\/kWh\b/g, " ");
  // and no EUR in reader-facing copy, except the method's downloads sentence (in €/MWh) and the
  // rates "… kr per euro" (editorial pass 6 dropped "Modellen räknar i €/MWh." and the β in €/MWh)
  { const ALLOWED_EUR = [/Filerna att ladda ner har priserna i €\/MWh, utan moms\./g, /\bper euro\b/g];
    let t = text;
    for (const a of ALLOWED_EUR) t = t.replace(a, " ");
    for (const m of t.matchAll(/€|\bEUR\b|\beuro/gi)) fail(`${page}: EUR in reader copy: …${t.slice(Math.max(0, m.index - 50), m.index + 30)}…`);
    if ((text.match(/€\/MWh/g) || []).length !== 1) fail(`${page}: expected exactly the 1 allowed €/MWh mention (the downloads) in the method text`); }
  // editorial pass 5: kr/kWh and öre/kWh prices are with VAT. The page says "med moms" (chart
  // note, table caption, Vems header, method) and "utan moms" only for the €/MWh downloads.
  { const t = text.replace(/Filerna att ladda ner har priserna i €\/MWh, utan moms\./g, " ");
    if (/utan moms/i.test(t)) fail(`${page}: says "utan moms" about shown prices`);
    if ((text.match(/med moms/g) || []).length < 3) fail(`${page}: expected "med moms" in the chart note, the table caption and the Vems header`);
    if (/utan moms/i.test(html.replace(/<span[^>]*>|<\/span>/g, "").replace(/Filerna att ladda ner har priserna i €\/MWh, utan moms\./g, ""))) fail(`${page}: "utan moms" in markup or the chart`); }
  // the chart's SVG (title, desc, axis, bar labels) and the client labels carry no EUR either
  for (const m of html.matchAll(/<svg[\s\S]*?<\/svg>|<script type="application\/json" id="page-cfg">[\s\S]*?<\/script>/g)) {
    if (/€|EUR/.test(m[0])) fail(`${page}: EUR in the chart or its client labels`);
  }
  // the method's "Hösten" paragraph (user-approved 2026-12-17) says the parks would have
  // lowered the bill "med färre kronor": no figure, so it is the one allowed "kronor"
  { const t = text.replace(/hade parkerna sänkt elräkningen med färre kronor\./g, " ");
    for (const f of FORBIDDEN) if (f.test(t)) fail(`${page}: forbidden wording ${f}`); }
  for (const w of WHITELIST) text = text.replace(w, " ");
  for (const m of text.matchAll(/[^\s]*\d[^\s]*/g)) {
    const ctx = text.slice(Math.max(0, m.index - 40), m.index + 40).replace(/\s+/g, " ");
    fail(`${page}: bare number "${m[0]}" in copy: …${ctx}…`);
  }
  console.log(`${page}: ${n} data-k spans checked`);
}

// the display rate (editorial pass 4): Riksbank SEKEURPMI, dated and sourced, plausible, the
// same in display.json and manifest.json; the November bill keeps its own monthly average
{ const fx = data.display.fx;
  if (!(typeof fx.eur_sek === "number" && fx.eur_sek > 8 && fx.eur_sek < 15)) fail(`display fx.eur_sek ${fx.eur_sek} is implausible`);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(fx.date) || Number.isNaN(Date.parse(fx.date))) fail(`display fx.date ${fx.date} is not an ISO date`);
  if (Date.parse(fx.date) < Date.parse(data.sim.period.last_day_local)) fail(`display rate ${fx.date} is older than the data period`);
  if (fx.series !== "SEKEURPMI" || !/Riksbank/.test(fx.source) || !/^https:\/\/api\.riksbank\.se\//.test(fx.url)) fail("display fx lacks the Riksbank series, source or URL");
  const mf = data.manifest.fx || {};
  if (mf.eur_sek !== fx.eur_sek || mf.date !== fx.date) fail("manifest.fx differs from display.json");
  if (Math.abs(data.household.eur_sek - fx.eur_sek) < 1e-9) fail("household bill rate equals the display rate: the bill must keep its November average");
  if (format(270, "krkwh", "sv", 11.3685 * 1.25).replace(/\s/g, "") !== "3,84") fail("krkwh format is not EUR/MWh x factor / 1000");
  if (format(1.1, "ore", "sv", 11.3685 * 1.25) !== "1,6" || format(30, "ore", "sv", 11.3685 * 1.25) !== "43") fail("ore format is not EUR/MWh x factor / 10");
  if (format(-0.1, "krkwh", "sv", 11.3685 * 1.25).includes("−")) fail("krkwh shows a negative zero"); }
// the VAT (editorial pass 5): the household model's rate, sourced from Skatteverket, recorded in
// display.json and manifest.json; the bill uses the same rate
{ const v = data.display.vat || {};
  if (!(typeof v.rate === "number" && v.rate > 0 && v.rate < 0.5)) fail(`display vat.rate ${v.rate} is implausible`);
  if (v.rate !== data.household.vat) fail(`display vat ${v.rate} differs from the bill's ${data.household.vat}`);
  if (v.source_id !== "SKV-MOMS" || !/Skatteverket/.test(v.source) || !/^https:\/\/(www\.)?skatteverket\.se\//.test(v.url)) fail("display vat lacks its Skatteverket source");
  const mv = data.manifest.vat || {};
  if (mv.rate !== v.rate || mv.source_id !== v.source_id) fail("manifest.vat differs from display.json"); }
if (data.household.year !== Number(data.household.month.slice(0, 4))) fail("household.year is not the bill month's year");

// the method's "Andra beräkningar" paragraph (Energiforsk/Profu 2026:1213 vs our model on the same
// build, sim-mm run profu_se4_offshore). Its words are claims about the numbers: "en mindre andel",
// "ungefär dubbelt så mycket per kWh", "tre till fyra gånger så dyr"; the link is the report's PDF.
{ const ef = data.sim.energiforsk;
  const html = fs.readFileSync(path.join(OUT_DIR, "index.html"), "utf8");
  if (ef) {
    const t = ef.theirs, o = ef.ours;
    if (t.added_mw !== o.added_mw || t.zone !== "SE4" || o.run !== "profu_se4_offshore") fail("energiforsk: not the same build");
    if (t.years.length !== 2 || t.pct_drop.length !== 2 || t.drop_eur_mwh.length !== 2) fail("energiforsk: expected two years");
    t.years.forEach((y, i) => { const want = 100 * t.drop_eur_mwh[i] / t.reference_eur_mwh[i];
      if (Math.abs(want - t.pct_drop[i]) > 0.1) fail(`energiforsk ${y}: ${t.pct_drop[i]} % is not drop / reference (${want.toFixed(2)})`); });
    if (!(o.pct_drop > 0 && o.pct_drop < Math.min(...t.pct_drop))) fail("energiforsk: our share is not smaller than theirs (\"en mindre andel\")");
    const rd = o.drop_eur_mwh / (t.drop_eur_mwh.reduce((a, b) => a + b, 0) / 2);
    if (!(rd >= 1.5 && rd <= 2.5) || Math.abs(rd - ef.ratio_drop) > 0.02) fail(`energiforsk: drop ratio ${rd.toFixed(2)} is not "ungefär dubbelt"`);
    const rl = data.sim.baseline.mean_price_se4_eur_mwh / (t.reference_eur_mwh.reduce((a, b) => a + b, 0) / 2);
    if (!(rl >= 3 && rl <= 4)) fail(`energiforsk: price level ratio ${rl.toFixed(2)} is not "tre till fyra gånger"`);
    if (!/^https:\/\/energiforsk\.se\//.test(t.url_pdf) || !html.includes(`href="${t.url_pdf}">Energiforsk/Profu</a>`)) fail("energiforsk: the page does not link Energiforsk/Profu to the report's PDF");
    if (!html.includes('data-k="sim#energiforsk/ours/pct_drop"')) fail("energiforsk: the method lacks our model's number");
  } else if (/Energiforsk/.test(html)) fail("the page mentions Energiforsk but sim.json has no energiforsk block");
}

// data sanity
// SE3 nuclear (the method's "Hösten" paragraph): mean eSett production over the model's period,
// installed capacity hand-entered from SvK Kraftbalansen with its source
{ const nu = data.market.nuclear_se3 || {};
  if (nu.n_qh !== data.sim.period.n_qh) fail(`market.nuclear_se3 covers ${nu.n_qh} QH, the model ${data.sim.period.n_qh}`);
  if (!(nu.mean_gw > 0 && nu.mean_gw < nu.installed_gw)) fail(`market.nuclear_se3 mean ${nu.mean_gw} GW is not between 0 and the installed ${nu.installed_gw} GW`);
  if (!(nu.installed_gw > 5 && nu.installed_gw < 9) || Math.abs(nu.installed_mw / 1000 - nu.installed_gw) > 0.005) fail(`market.nuclear_se3 installed ${nu.installed_mw} MW / ${nu.installed_gw} GW is implausible or inconsistent`);
  if (!/Svenska kraftnät/.test(nu.installed_source || "") || !/^https:\/\/www\.svk\.se\//.test(nu.installed_url || "")) fail("market.nuclear_se3 lacks its SvK source or URL"); }
const c = data.market.classes;
const sum = c.both_equal + c.continent_only + c.se3_only + c.between;
if (Math.abs(sum - 1) > 0.001) fail(`market classes sum to ${sum}`);
// step 15E: one model on the page, micro-Euphemia (data/sim-mm central_combined via
// data/sim-mm-site); no beta-model blocks in what the page loads
const sim = data.sim;
const G = sim.pct_grid;
const K = G.map(String);
if (sim.model.run !== "central_combined" || !/sim-mm-site/.test(sim.model.source)) fail(`sim.json model is ${JSON.stringify(sim.model)}`);
for (const k of ["hero_central", "variants", "method_compare", "beta_sensitivity", "observed_se4_wind_max_mw", "betas", "cases", "headline", "central", "cap_table"]) if (k in sim) fail(`sim.json still carries beta-model "${k}"`);
if (/"beta|"0\.011"|"0\.016"|binary/.test(JSON.stringify(sim)) || /"beta|sensitivity/.test(JSON.stringify(data.household))) fail("sim.json or household.json still carries a beta-model value");
if (G[0] !== 0 || G[G.length - 1] !== 100 || G.some((p, i) => i && p - G[i - 1] !== sim.pct_step)) fail(`pct_grid ${G} is not 0..100 in steps of ${sim.pct_step}`);
for (const [name, obj] of [["pct", sim.pct], ["build.n_parks_at_pct", sim.build.n_parks_at_pct], ["mean_price_se4_median", sim.mean_price_se4_median],
  ["daily_max.p50", sim.daily_max.p50], ["daily_max.se3_p50", sim.daily_max.se3_p50], ["daily_max.mean_p50", sim.daily_max.mean_p50],
  ["household.electricity_cost_kr", data.household.electricity_cost_kr], ["household.saving_kr", data.household.saving_kr], ["household.whole_bill_kr", data.household.whole_bill_kr]]) {
  if (JSON.stringify(Object.keys(obj)) !== JSON.stringify(K)) fail(`${name} is not keyed by the pct grid`);
}
K.forEach((k, i) => { if (sim.pct[k] !== G[i]) fail(`sim.pct[${k}] is ${sim.pct[k]}`); });
// parks built: round-half-up(pct/100 x n) of all parks in SE3 and SE4, nested
const b = sim.build;
if (b.n_parks !== b.n_parks_se3 + b.n_parks_se4) fail("build: SE3 + SE4 parks do not add up");
if (Math.abs(b.total_gw - b.total_gw_se3 - b.total_gw_se4) > 0.011) fail("build: SE3 + SE4 GW do not add up");
G.forEach((p) => { if (b.n_parks_at_pct[p] !== Math.floor((p / 100) * b.n_parks + 0.5)) fail(`build.n_parks_at_pct[${p}] is not round-half-up of ${b.n_parks}`); });
if (b.n_parks !== data.parks.totals.n_in_model || Math.abs(b.total_gw - data.parks.totals.gw_in_model) > 0.011) fail("parks.json and sim.json disagree on the parks in the model");
if (b.n_parks_se4 !== data.parks.totals.n_in_model_se4 || b.n_parks_se3 !== data.parks.totals.n_in_model_se3) fail("parks.json and sim.json disagree on the parks per zone");
// period-mean price (median over draws): pct 0 is the actual, never rises, effect at 100 %
const mp = sim.mean_price_se4_median;
if (mp[0] !== sim.baseline.mean_price_se4_eur_mwh) fail("mean SE4 price at pct 0 is not the actual");
for (let i = 1; i < G.length; i++) if (mp[G[i]] > mp[G[i - 1]] + 1e-9) fail(`median mean SE4 price rises at pct ${G[i]}`);
if (!(mp[100] < mp[0])) fail("no effect on the mean SE4 price at 100 %");
// who refused: the groups partition the model's parks; the total is the slider's 100 % state
const br = sim.by_refuser;
const add = (k) => br.order.reduce((a, g) => a + br.groups[g][k], 0);
if (add("n_parks") !== br.all.n_parks || br.all.n_parks !== b.n_parks) fail("by_refuser groups do not partition the model's parks");
if (add("n_se3") !== b.n_parks_se3 || add("n_se4") !== b.n_parks_se4) fail("by_refuser groups do not partition the parks per zone");
if (Math.abs(add("total_gw") - br.all.total_gw) > 0.011) fail("by_refuser GW do not add up");
if (br.all.mean_price_se4_eur_mwh !== mp[100]) fail("by_refuser total mean price differs from the slider at 100 %");
for (const [g, gd] of [...br.order.map((g) => [g, br.groups[g]]), ["all", br.all]]) {
  const want = gd.mean_price_se4_eur_mwh - sim.baseline.mean_price_se4_eur_mwh;
  if (typeof gd.delta_mean_price_se4_eur_mwh !== "number" || Math.abs(gd.delta_mean_price_se4_eur_mwh - want) > 0.051) fail(`by_refuser ${g} delta ${gd.delta_mean_price_se4_eur_mwh} is not ${want.toFixed(2)}`);
  if (!(gd.delta_mean_price_se4_eur_mwh <= 0)) fail(`by_refuser ${g}: the mean price rises`);
}
for (const [k, v] of Object.entries(sim.caveat)) if (k.startsWith("share") && !(v >= 0 && v <= 1)) fail(`caveat ${k} ${v} is not a share`);
if (sim.caveat.pct_half !== 50 || sim.caveat.pct_all !== 100) fail("the caveat copy says hälften / alla: pct_half must be 50 and pct_all 100");
if (sim.period.n_qh_used + sim.period.n_qh_excluded !== sim.period.n_qh) fail("period QH used + excluded is not the period");
// review 15E L8: tie the page data back to the model extract (data/sim-mm-site/site.json)
{ const mm = JSON.parse(fs.readFileSync(new URL("../data/sim-mm-site/site.json", ROOT), "utf8"));
  const r1 = (x) => Math.round(x * 10) / 10;
  for (const g of [...br.order, "all"]) {
    const gd = g === "all" ? br.all : br.groups[g];
    if (gd.n_parks !== mm.refusers[g].n_parks || Math.abs(gd.mean_price_se4_eur_mwh - r1(mm.refusers[g].mean_price_se4_eur_mwh)) > 1e-9) fail(`by_refuser ${g} differs from data/sim-mm-site`);
  }
  for (const k of K) {
    const want = 10 * Math.round(mm.by_pct[k].nov_bill_sek_median / 10);
    if (data.household.electricity_cost_kr[k] !== want) fail(`bill at ${k} % is not data/sim-mm-site's ${want}`);
    if (Math.abs(sim.daily_max.mean_p50[k] - r1(mm.by_pct[k].mean_daily_max_se4_p50_eur_mwh)) > 0.101) fail(`mean daily max at ${k} % differs from data/sim-mm-site`);
  }
  // the user signed the model off on 2026-12-18; the banner follows sim.provisional
  if (sim.provisional !== data.manifest.any_provisional) fail("sim.provisional and manifest.any_provisional disagree"); }

// daily max: pct 0 is the actual (SE4 and SE3); the summary numbers match the arrays; days are
// the period's consecutive local days. Step 15E: per-day bars may rise slightly with pct (SE3
// wind can raise SE4 a little under flow-based market coupling, and the p50 of 50 draws is
// noisy), so the per-day check allows a small rise; the mean over days must not rise.
const dm = sim.daily_max;
{
  const D = dm.days.length;
  if (D !== dm.n_days || dm.actual_se4.length !== D || dm.actual_se3.length !== D || dm.n_qh.length !== D) fail("daily_max day arrays differ in length");
  for (const k of K) if (dm.p50[k].length !== D || dm.se3_p50[k].length !== D) fail(`daily_max at pct ${k} is not one value per day`);
  if (dm.days[0] !== sim.period.first_day_local || dm.days[D - 1] !== sim.period.last_day_local) fail("daily_max days do not span the period");
  for (let i = 1; i < D; i++) {
    if (Date.parse(dm.days[i]) - Date.parse(dm.days[i - 1]) !== 864e5) fail(`daily_max days not consecutive at ${dm.days[i]}`);
  }
  if (dm.p50[0].some((v, i) => v !== dm.actual_se4[i])) fail("daily_max SE4 p50 at pct 0 is not the actual daily max");
  if (dm.se3_p50[0].some((v, i) => v !== dm.actual_se3[i])) fail("daily_max SE3 p50 at pct 0 is not the actual SE3 daily max");
  const RISE = 2.0; // EUR/MWh
  for (let j = 1; j < G.length; j++) {
    for (let i = 0; i < D; i++) {
      if (dm.p50[G[j]][i] > dm.p50[G[j - 1]][i] + RISE) fail(`daily_max SE4 p50 rises by more than ${RISE} at pct ${G[j]}, ${dm.days[i]}`);
    }
    if (dm.mean_p50[G[j]] > dm.mean_p50[G[j - 1]] + 1e-9) fail(`mean daily max rises at pct ${G[j]}`);
  }
  const mean = (a) => a.reduce((x, y) => x + y, 0) / a.length;
  if (Math.abs(mean(dm.actual_se4) - dm.mean_actual_se4) > 0.06) fail("mean_actual_se4 does not match actual_se4");
  if (Math.max(...dm.actual_se4) !== dm.max_actual_se4) fail("max_actual_se4 does not match actual_se4");
  const sdm = ["barseback", "ringhals", "barseback_ringhals"].filter((x) => sim[x]).map((x) => sim[x].daily_max);
  const top = Math.max(...K.flatMap((k) => [...dm.p50[k], ...dm.se3_p50[k], ...sdm.flatMap((b) => [...b.p50[k], ...b.se3_p50[k]])]), ...dm.actual_se4, ...dm.actual_se3);
  if (dm.axis_max_eur_mwh !== top) fail(`axis_max_eur_mwh ${dm.axis_max_eur_mwh} is not the highest drawn value ${top} (all scenarios)`);
  for (const k of K) {
    const r = dm.p50[k];
    if (Math.abs(mean(r) - dm.mean_p50[k]) > 0.06) fail(`mean_p50 at pct ${k} does not match p50`);
    if (Math.abs(mean(dm.se3_p50[k]) - dm.mean_se3_p50[k]) > 0.06) fail(`mean_se3_p50 at pct ${k} does not match se3_p50`);
    const n = r.filter((v, i) => dm.actual_se4[i] - v >= dm.lower_by_eur_mwh - 1e-9).length;
    if (n !== dm.n_days_lower[k]) fail(`n_days_lower at pct ${k}: ${dm.n_days_lower[k]}, the arrays give ${n}`);
    const drop = mean(dm.actual_se4) - mean(r);
    if (Math.abs(drop - dm.mean_drop[k]) > 0.11) fail(`mean_drop at pct ${k}: ${dm.mean_drop[k]}, the arrays give ${drop.toFixed(2)}`);
  }
  if (dm.n_days_lower[0] !== 0 || dm.mean_drop[0] !== 0) fail("daily_max at pct 0 shows a drop");
  if (!(dm.mean_p50[100] < dm.mean_actual_se4)) fail("daily_max: no effect at pct 100");
}

// household bill: same model and K as the page, pct 0 is the actual bill, the cost never
// rises with pct, savings and the whole bill add up, kr rounded to kr_step
const hh = data.household;
const cost = hh.electricity_cost_kr;
for (let j = 1; j < G.length; j++) if (cost[G[j]] > cost[G[j - 1]]) fail(`household electricity cost rises at pct ${G[j]}`);
for (const k of K) {
  const c0 = cost[k];
  if (c0 % hh.kr_step !== 0 || hh.whole_bill_kr[k] % hh.kr_step !== 0) fail(`household kr not rounded to ${hh.kr_step} at pct ${k}`);
  if (hh.saving_kr[k] !== cost[0] - c0) fail(`household saving at pct ${k} is not actual minus cost`);
  if (Math.abs(hh.whole_bill_kr[k] - (c0 + hh.other_costs_kr)) > hh.kr_step) fail(`household whole bill at pct ${k} is not cost + other costs`);
}
if (hh.k_draws !== sim.k_draws || hh.model_run !== sim.model.run) fail("household bill is not from the page's model run");
if (!(cost[100] < cost[0])) fail("household bill: no effect at pct 100");
if (!(hh.kwh > 500 && hh.kwh < 3000)) fail(`household November kWh ${hh.kwh} is implausible for a heat-pump villa`);
if (hh.vat !== 0.25) fail("household VAT is not 25 %");

// steps 16/17: the plant toggles (sim/household `barseback`, `ringhals`, `barseback_ringhals`, each
// only after its sim-mm run). Same grid and days as the wind-only blocks; with the page's K never
// above them (per-day bars within the same RISE); mean SE4 non-increasing in pct; facts in market.json.
// A run with fewer draws (step 17, the first k build orders) is only held to that at pct 0.
{ const RUNS = { barseback: "central_combined_barseback", ringhals: "central_combined_ringhals",
                 barseback_ringhals: "central_combined_barseback_ringhals" };
  const PLANTS = { barseback: ["barseback"], ringhals: ["ringhals"], barseback_ringhals: ["barseback", "ringhals"] };
  const FACTS = { barseback: ["SE4", 1990, 2010], ringhals: ["SE3", 2015, 2021] };
  for (const [plant, [zone, y0, y1]] of Object.entries(FACTS)) {
    const mb = data.market[plant];
    if (!mb) continue;
    if (mb.zone !== zone || mb.units.length !== 2 || mb.units.reduce((a, u) => a + u.net_mw, 0) !== mb.net_mw_total) fail(`market.${plant}: zone or units do not add up`);
    for (const u of mb.units) if (!(u.shutdown_year >= y0 && u.shutdown_year <= y1) || String(u.shutdown_year) !== u.shutdown.slice(0, 4)) fail(`market.${plant} ${u.name}: shutdown year ${u.shutdown_year}`);
  }
  const mm = JSON.parse(fs.readFileSync(new URL("../data/sim-mm-site/site.json", ROOT), "utf8"));
  for (const key of Object.keys(RUNS)) {
    const sb = sim[key], hb = hh[key];
    if (!sb !== !hb) fail(`sim.json and household.json disagree on the ${key} block`);
    if (!sb) continue;
    const plants = sb.plants || [{ plant: "barseback", zone: sb.zone, net_mw_total: sb.net_mw_total }];
    if (JSON.stringify(plants.map((x) => x.plant)) !== JSON.stringify(PLANTS[key])) fail(`sim.${key} plants ${plants.map((x) => x.plant)}`);
    for (const x of plants) {
      const mb = data.market[x.plant];
      if (!mb) fail(`sim.json has ${key} but market.json lacks the ${x.plant} facts`);
      else if (x.net_mw_total !== mb.net_mw_total || x.zone !== mb.zone) fail(`sim.${key} and market.${x.plant} differ in MW or zone`);
    }
    if (sb.run !== RUNS[key] || sb.anchor !== sim.model.run) fail(`sim.${key} is run ${sb.run} on ${sb.anchor}`);
    const kd = sb.k_draws ?? sim.k_draws;
    if (!(kd >= 1 && kd <= sim.k_draws)) fail(`sim.${key} k_draws ${kd}`);
    const strict = kd === sim.k_draws;
    const bd = sb.daily_max;
    for (const [name, obj] of [[`${key}.mean_price_se4_median`, sb.mean_price_se4_median], [`${key}.daily_max.p50`, bd.p50],
      [`${key}.daily_max.se3_p50`, bd.se3_p50], [`${key}.daily_max.mean_p50`, bd.mean_p50],
      [`household.${key}.electricity_cost_kr`, hb.electricity_cost_kr], [`household.${key}.saving_kr`, hb.saving_kr], [`household.${key}.whole_bill_kr`, hb.whole_bill_kr]]) {
      if (JSON.stringify(Object.keys(obj)) !== JSON.stringify(K)) fail(`${name} is not keyed by the pct grid`);
    }
    const mean = (a) => a.reduce((x, y) => x + y, 0) / a.length;
    for (let j = 0; j < G.length; j++) {
      const k = K[j];
      const cmp = strict || j === 0;
      if (cmp && sb.mean_price_se4_median[k] > mp[k]) fail(`${key} mean SE4 above wind-only at ${k} %`);
      if (j && sb.mean_price_se4_median[k] > sb.mean_price_se4_median[K[j - 1]]) fail(`${key} median mean SE4 rises at ${k} %`);
      if (bd.p50[k].length !== dm.n_days || bd.se3_p50[k].length !== dm.n_days) fail(`${key} daily_max at ${k} % is not one value per day`);
      // a plant outside SE4 (Ringhals, SE3) can raise single SE4 days under flow-based coupling (export only warns)
      if (cmp && PLANTS[key].every((pl) => FACTS[pl][0] === "SE4")) bd.p50[k].forEach((v, i) => { if (v > dm.p50[k][i] + 2.0) fail(`${key} SE4 daily max at ${k} %, ${dm.days[i]} is more than 2 above wind-only`); });
      if (Math.abs(mean(bd.p50[k]) - bd.mean_p50[k]) > 0.06) fail(`${key} mean_p50 at ${k} % does not match p50`);
      const c0 = hb.electricity_cost_kr[k];
      if (cmp && c0 > hh.electricity_cost_kr[k]) fail(`${key} bill above wind-only at ${k} %`);
      if (c0 % hh.kr_step !== 0 || hb.whole_bill_kr[k] % hh.kr_step !== 0) fail(`${key} kr not rounded to ${hh.kr_step} at ${k} %`);
      if (hb.saving_kr[k] !== hh.electricity_cost_kr[0] - c0) fail(`${key} saving at ${k} % is not the actual bill minus the scenario bill`);
      if (Math.abs(hb.whole_bill_kr[k] - (c0 + hh.other_costs_kr)) > hh.kr_step) fail(`${key} whole bill at ${k} % is not cost + other costs`);
    }
    // tie to the model extract (not for tests/barseback-fixture.mjs's synthetic blocks)
    if (mm[key] && !SYNTHETIC) {
      for (const k of K) if (hb.electricity_cost_kr[k] !== hh.kr_step * Math.round(mm[key].by_pct[k].nov_bill_sek_median / hh.kr_step)) fail(`${key} bill at ${k} % is not data/sim-mm-site's`);
    } else if (!SYNTHETIC) fail(`sim.json has ${key} but data/sim-mm-site/site.json has not`);
  }
  // with Barsebäck on the page, Ringhals needs the both-on block too (otherwise its switch stays off)
  if (sim.ringhals && sim.barseback && !sim.barseback_ringhals) fail("sim.json has ringhals and barseback but not barseback_ringhals");
}

if (errors.length) {
  console.error(`check-numbers: ${errors.length} problem(s)\n  ` + errors.join("\n  "));
  process.exit(1);
}
console.log("check-numbers: ok");
