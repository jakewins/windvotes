// Every number on the page must come from site/data (plan 5, test checklist).
// 1. Each [data-k] span: resolve the key in site/data, format it with data-fmt, compare.
// 2. No bare digits in copy outside data-k spans, except whitelisted phrases.
// 3. Data sanity: classes sum to 1, headline > 0 at 100 %, guardrail words absent.
import fs from "node:fs";
import { resolve, format, priceFactorOf } from "../src/js/core.js";

const ROOT = new URL("../", import.meta.url);
const PAGES = ["_site/index.html"]; // en/ comes in 7d-2
const data = Object.fromEntries(
  ["sim", "market", "wind-spread", "parks", "household", "manifest", "display"].map((f) => [
    f, JSON.parse(fs.readFileSync(new URL(`data/${f}.json`, ROOT), "utf8"))]));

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
const WHITELIST = [/\bSE[1-4]\b/g, /\bDK2\b/g, /av 10 kvartar/g, /per 100 MW/g, /Sedan 2014/g,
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
  /inom samma dygn/i, /inte påverkar mindre än/i];

for (const page of PAGES) {
  const html = fs.readFileSync(new URL(page, ROOT), "utf8");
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
  if (nPrice < 3 * data.sim.daily_max.n_days + 10) fail(`${page}: only ${nPrice} kr/kWh or öre/kWh spans`);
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
  // and no EUR in reader-facing copy, except the method's unit sentence (the model and the
  // downloads are in €/MWh) and the model's β in €/MWh per MW
  { const ALLOWED_EUR = [/Modellen räknar i €\/MWh\./g, /Filerna att ladda ner har priserna i €\/MWh, utan moms\./g,
      /\(i modellen\s+€\/MWh per MW\)/g, /\ben euro\b/g, /\bper euro\b/g, /\beuron\b/g];
    let t = text;
    for (const a of ALLOWED_EUR) t = t.replace(a, " ");
    for (const m of t.matchAll(/€|\bEUR\b|\beuro/gi)) fail(`${page}: EUR in reader copy: …${t.slice(Math.max(0, m.index - 50), m.index + 30)}…`);
    if ((text.match(/€\/MWh/g) || []).length !== 3) fail(`${page}: expected exactly the 3 allowed €/MWh mentions in the method text`); }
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
  for (const f of FORBIDDEN) if (f.test(text)) fail(`${page}: forbidden wording ${f}`);
  if (/varje dag/i.test(text) && data.market.n_days_without_expensive !== 0) {
    fail(`${page}: says "varje dag" but ${data.market.n_days_without_expensive} day(s) had no expensive QH`);
  }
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

// data sanity
const c = data.market.classes;
const sum = c.both_equal + c.continent_only + c.se3_only + c.between;
if (Math.abs(sum - 1) > 0.001) fail(`market classes sum to ${sum}`);
// the page's single model (hero_central); sim.json carries only that model (review 7e L6)
const hm = data.sim.hero_central;
const pr = data.sim.variants[hm.variant].cases[hm.case].rules[hm.beta];
if (!(pr.share_removed[100] > 0)) fail("page model share removed at 100 % is not > 0");
const nv = Object.keys(data.sim.variants).length;
if (nv !== 1 || Object.keys(data.sim.variants[hm.variant].cases).length !== 1
    || Object.keys(data.sim.variants[hm.variant].cases[hm.case].rules).length !== 1) fail("sim.json carries more than the page model");
for (const k of ["headline", "central", "cap_table", "betas", "cases"]) if (k in data.sim) fail(`sim.json still carries unused "${k}"`);
for (let i = 1; i <= 100; i++) {
  if (pr.mean_price_se4_median[i] > pr.mean_price_se4_median[i - 1] + 1e-9) fail(`page-model median mean price rises at pct ${i}`);
}
// who refused (review 7e M3): the groups partition the page's park set, and the total row is
// the page's own 100 % state
const br = data.sim.by_refuser;
if (br.variant !== hm.variant) fail(`by_refuser is on ${br.variant}, the page model on ${hm.variant}`);
const nSum = br.order.reduce((a, g) => a + br.groups[g].n_parks, 0);
if (nSum !== br.all.n_parks) fail(`by_refuser groups have ${nSum} parks, all has ${br.all.n_parks}`);
if (br.all.n_parks !== data.sim.variants[hm.variant].n_parks) fail("by_refuser total is not the page's park set");
if (br.all.central !== pr.share_removed[100]) fail("by_refuser total share removed differs from the slider at 100 %");
if (br.all.central_mean_price_se4 !== pr.mean_price_se4_median[100]) fail("by_refuser total mean price differs from the slider at 100 %");
for (const g of br.order) if ("cautious" in br.groups[g]) fail(`by_refuser ${g} still carries the cautious figure`);
// editorial pass 4: the Vems column is the change of the mean SE4 price vs the actual, per group
// and all; never a rise; the total's change is the slider's 100 % against the actual
for (const [g, gd] of [...br.order.map((g) => [g, br.groups[g]]), ["all", br.all]]) {
  const want = gd.central_mean_price_se4 - data.sim.baseline.mean_price_se4_eur_mwh;
  if (typeof gd.delta_mean_price_se4_eur_mwh !== "number" || Math.abs(gd.delta_mean_price_se4_eur_mwh - want) > 0.051) fail(`by_refuser ${g} delta ${gd.delta_mean_price_se4_eur_mwh} is not ${want.toFixed(2)}`);
  if (!(gd.delta_mean_price_se4_eur_mwh <= 0)) fail(`by_refuser ${g}: the mean price rises`);
}
// method comparison (review 7e L4, step 11): the capped rule lowers the price less than the
// uncapped page model, and its cap is the page's extrapolation line
const mc = data.sim.method_compare;
if (!(mc.capped_mean_price_se4 > mc.page_mean_price_se4 && mc.capped_mean_price_se4 < data.sim.baseline.mean_price_se4_eur_mwh)) fail("method_compare is not between the page model and the actual");
if (mc.page_mean_price_se4 !== pr.mean_price_se4_median[mc.pct]) fail("method_compare page price differs from the page model");
// review-11 M2: the capped figure with all parks built, next to the page model at 100 %
if (!(mc.capped_mean_price_se4_all > mc.page_mean_price_se4_all && mc.capped_mean_price_se4_all < data.sim.baseline.mean_price_se4_eur_mwh)) fail("method_compare (all built) is not between the page model and the actual");
if (mc.page_mean_price_se4_all !== pr.mean_price_se4_median[mc.pct_all] || mc.pct_all !== 100) fail("method_compare all-built page price differs from the page model at 100 %");
if (mc.cap_mw !== data.sim.observed_se4_wind_max_mw) fail(`method_compare cap ${mc.cap_mw} MW is not the observed line ${data.sim.observed_se4_wind_max_mw} MW`);
if (hm.beta !== "0.011") fail(`page model beta is ${hm.beta}, the decided central beta is 0.011 (step 14)`);
// beta and the measured wind range (step 11, step 14): beta from history, CI around it, ranges ordered
const ws = data["wind-spread"];
if (Math.abs(ws.beta.central - Number(hm.beta)) > 0.001) fail(`wind-spread beta ${ws.beta.central} is not the page model's ${hm.beta}`);
if (!(ws.beta.ci95[0] < ws.beta.central && ws.beta.central < ws.beta.ci95[1])) fail("wind-spread beta is outside its CI");
// step 14: the page states the simulation's rounded beta; it must be the page model's and lie inside the estimate's CI
if (ws.beta.page !== hm.beta) fail(`wind-spread beta.page ${ws.beta.page} is not the page model's ${hm.beta}`);
if (Math.abs(ws.beta.page_per_100mw_eur - Number(hm.beta) * 100) > 1e-9) fail("wind-spread page_per_100mw_eur is not 100 x the page beta");
if (!(ws.beta.ci95[0] < Number(hm.beta) && Number(hm.beta) < ws.beta.ci95[1])) fail("the page beta is outside the estimate's CI");
if (Math.abs(ws.beta.per_100mw_eur_ci95[0] - ws.beta.ci95[0] * 100) > 0.006 || Math.abs(ws.beta.per_100mw_eur_ci95[1] - ws.beta.ci95[1] * 100) > 0.006) fail("wind-spread per-100-MW CI is not 100 x the CI");
// step 14: week/day-FE variants of the constrained spec stay close to the central ("nästan densamma")
for (const [k, fv] of Object.entries(ws.fe_variants || {})) if (Math.abs(fv.central - ws.beta.central) > 0.003) fail(`wind-spread ${k}-FE beta ${fv.central} is not close to ${ws.beta.central}`);
if (Object.keys(ws.fe_variants || {}).length !== 2) fail("wind-spread lacks the week/day-FE variants");
// step 14 review: 0.0105 rounds to 0.010 at three decimals, so the page's 0.011 is backed by the FE
// variants (0.0105-0.0120): it must lie within the range of the year/week/day-FE estimates
const feAll = [ws.beta.central, ...Object.values(ws.fe_variants || {}).map((f) => f.central)];
if (!(Number(hm.beta) >= Math.min(...feAll) - 0.0005 && Number(hm.beta) <= Math.max(...feAll) + 0.0005)) fail(`page beta ${hm.beta} is outside the year/week/day-FE range ${Math.min(...feAll)}-${Math.max(...feAll)}`);
// step 14 review: the CI runs from about half to nearly double the page beta (the method text
// calls it "en grov uppskattning"; the objections section that quoted the ratio is gone)
{ const lo = ws.beta.ci95[0] / Number(hm.beta), hi = ws.beta.ci95[1] / Number(hm.beta);
  if (!(lo >= 0.35 && lo <= 0.6 && hi >= 1.7 && hi < 2.0)) fail(`CI/page beta ${lo.toFixed(2)}-${hi.toFixed(2)} does not match "ungefär hälften till nästan det dubbla"`); }
if (ws.beta.ci_approximate !== true) fail("the constrained beta's CI must be flagged approximate (the copy says ungefärlig)");
// step 14: the named sensitivity 0.016 is above the page beta (and is its own row's estimate), and
// gives lower prices and a lower bill at the quoted pct, which the copy calls "hälften"
const bsn = data.sim.beta_sensitivity, hsn = data.household.sensitivity;
if (!(ws.sensitivity && ws.sensitivity.beta === bsn.beta && hsn.beta === bsn.beta)) fail("beta sensitivity labels differ between wind-spread, sim and household");
if (!(Number(bsn.beta) > Number(hm.beta) && Math.abs(ws.sensitivity.central - Number(bsn.beta)) <= 0.001 && ws.sensitivity.central > ws.beta.central)) fail("beta sensitivity is not above the page beta or not its row's rounded estimate");
if (Math.abs(ws.sensitivity.per_100mw_eur - Number(bsn.beta) * 100) > 1e-9) fail("sensitivity per_100mw_eur is not 100 x its beta");
if (bsn.pct !== 50 || hsn.pct !== 50) fail("the copy says hälften: the beta sensitivity must be quoted at 50 %");
if (bsn.page_mean_price_se4_median !== pr.mean_price_se4_median[bsn.pct] || bsn.page_daily_max_mean_p50 !== data.sim.daily_max.mean_p50[bsn.pct]) fail("beta sensitivity page figures differ from the page model");
if (!(bsn.mean_price_se4_median < bsn.page_mean_price_se4_median && bsn.daily_max_mean_p50 < bsn.page_daily_max_mean_p50)) fail("beta 0.016 does not give lower prices than the page model");
if (!(hsn.electricity_cost_kr < data.household.electricity_cost_kr[hsn.pct] && hsn.electricity_cost_kr % data.household.kr_step === 0)) fail("beta 0.016 bill is not below the page model's or not rounded");
if (hsn.saving_kr !== data.household.electricity_cost_kr[0] - hsn.electricity_cost_kr) fail("beta sensitivity saving is not actual minus cost");
if (ws.observed_se4_wind_max_mw !== data.sim.observed_se4_wind_max_mw) fail("wind-spread and sim disagree on the observed line");
if (!(ws.sample_max_se4_wind_mw <= ws.history_max_se4_wind_mw && ws.history_max_se4_wind_mw < 2500)) fail("measured SE4 wind range is implausible (proxy values?)");
if (JSON.stringify(data.sim).includes('"binary')) fail("sim.json still carries the binary cross-check");
for (const [v, vd] of Object.entries(data.sim.variants)) {
  for (const [cn, cd] of Object.entries(vd.cases)) {
    for (const [b, r] of Object.entries(cd.rules)) {
      for (let i = 1; i < r.share_removed.length; i++) {
        if (r.share_removed[i] + 1e-9 < r.share_removed[i - 1]) fail(`${v}/${cn}/${b}: share removed falls at pct ${i}`);
      }
    }
  }
}

// daily max (step 7e): the page's single model; pct 0 is the actual; p50 non-increasing in
// pct; the summary numbers match the arrays; days are the period's consecutive local days
const dm = data.sim.daily_max;
const hc = data.sim.hero_central;
if (!dm) fail("sim.json has no daily_max");
else {
  if (dm.case !== hc.case || dm.variant !== hc.variant || dm.beta !== hc.beta) fail(`daily_max is ${dm.case}/${dm.variant}/${dm.beta}, not hero_central`);
  const D = dm.days.length;
  if (D !== dm.n_days || dm.actual_se4.length !== D || dm.actual_se3.length !== D || dm.n_qh.length !== D) fail("daily_max day arrays differ in length");
  if (dm.p50.length !== 101 || dm.p50.some((r) => r.length !== D)) fail("daily_max p50 is not 101 x days");
  if (dm.days[0] !== data.sim.period.first_day_local || dm.days[D - 1] !== data.sim.period.last_day_local) fail("daily_max days do not span the period");
  for (let i = 1; i < D; i++) {
    if (Date.parse(dm.days[i]) - Date.parse(dm.days[i - 1]) !== 864e5) fail(`daily_max days not consecutive at ${dm.days[i]}`);
  }
  if (dm.p50[0].some((v, i) => v !== dm.actual_se4[i])) fail("daily_max p50 at pct 0 is not the actual daily max");
  for (let p = 1; p <= 100; p++) {
    for (let i = 0; i < D; i++) if (dm.p50[p][i] > dm.p50[p - 1][i]) fail(`daily_max p50 rises at pct ${p}, ${dm.days[i]}`);
  }
  const mean = (a) => a.reduce((x, y) => x + y, 0) / a.length;
  if (Math.abs(mean(dm.actual_se4) - dm.mean_actual_se4) > 0.06) fail("mean_actual_se4 does not match actual_se4");
  if (Math.max(...dm.actual_se4) !== dm.max_actual_se4) fail("max_actual_se4 does not match actual_se4");
  dm.p50.forEach((r, p) => {
    if (Math.abs(mean(r) - dm.mean_p50[p]) > 0.06) fail(`mean_p50 at pct ${p} does not match p50`);
    // review 7e M1: a day counts as lower only if the bar is >= lower_by_eur_mwh below
    const n = r.filter((v, i) => dm.actual_se4[i] - v >= dm.lower_by_eur_mwh - 1e-9).length;
    if (n !== dm.n_days_lower[p]) fail(`n_days_lower at pct ${p}: ${dm.n_days_lower[p]}, the arrays give ${n}`);
    const drop = mean(dm.actual_se4) - mean(r);
    if (Math.abs(drop - dm.mean_drop[p]) > 0.11) fail(`mean_drop at pct ${p}: ${dm.mean_drop[p]}, the arrays give ${drop.toFixed(2)}`);
  });
  if (!(dm.lower_by_eur_mwh >= 1)) fail("daily_max.lower_by_eur_mwh must be a real threshold (>= 1 EUR/MWh)");
  if (dm.n_days_lower[0] !== 0 || dm.mean_drop[0] !== 0) fail("daily_max at pct 0 shows a drop");
  // review 7e L5: the copy says bars are "sällan" below the SE3 line
  const cells = dm.p50.flatMap((r) => r.map((v, i) => v < dm.actual_se3[i]));
  const share = cells.filter(Boolean).length / cells.length;
  if (share > 0.05) fail(`bars are below the SE3 daily max in ${(share * 100).toFixed(1)} % of (pct, day) cells; the copy says "sällan"`);
  if (!(dm.mean_p50[100] < dm.mean_actual_se4)) fail("daily_max: no effect at pct 100");
}

// household bill (step 12): same model and K as the page, pct 0 is the actual bill, the cost
// never rises with pct, savings and the whole bill add up, kr rounded to kr_step
const hh = data.household;
const cost = hh.electricity_cost_kr;
if (cost.length !== 101 || hh.saving_kr.length !== 101 || hh.whole_bill_kr.length !== 101) fail("household arrays are not 0..100");
for (let i = 1; i <= 100; i++) if (cost[i] > cost[i - 1]) fail(`household electricity cost rises at pct ${i}`);
cost.forEach((c, i) => {
  if (c % hh.kr_step !== 0 || hh.whole_bill_kr[i] % hh.kr_step !== 0) fail(`household kr not rounded to ${hh.kr_step} at pct ${i}`);
  if (hh.saving_kr[i] !== cost[0] - c) fail(`household saving at pct ${i} is not actual minus cost`);
  if (Math.abs(hh.whole_bill_kr[i] - (c + hh.other_costs_kr)) > hh.kr_step) fail(`household whole bill at pct ${i} is not cost + other costs`);
});
if (!(cost[100] < cost[0])) fail("household bill: no effect at pct 100");
if (!(hh.kwh > 500 && hh.kwh < 3000)) fail(`household November kWh ${hh.kwh} is implausible for a heat-pump villa`);
if (hh.vat !== 0.25) fail("household VAT is not 25 %");

if (errors.length) {
  console.error(`check-numbers: ${errors.length} problem(s)\n  ` + errors.join("\n  "));
  process.exit(1);
}
console.log("check-numbers: ok");
