// Every number on the page must come from site/data (plan 5, test checklist).
// 1. Each [data-k] span: resolve the key in site/data, format it with data-fmt, compare.
// 2. No bare digits in copy outside data-k spans, except whitelisted phrases.
// 3. Data sanity: classes sum to 1, headline > 0 at 100 %, guardrail words absent.
import fs from "node:fs";
import { resolve, format } from "../src/js/core.js";

const ROOT = new URL("../", import.meta.url);
const PAGES = ["_site/index.html"]; // en/ comes in 7d-2
const data = Object.fromEntries(
  ["sim", "market", "wind-spread", "parks", "manifest"].map((f) => [
    f, JSON.parse(fs.readFileSync(new URL(`data/${f}.json`, ROOT), "utf8"))]));

const errors = [];
const fail = (m) => errors.push(m);
const norm = (s) => s.replace(/[  ]/g, " ").replace(/−/g, "-");
const unescape = (s) => s.replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"')
  .replace(/&#39;/g, "'").replace(/&amp;/g, "&");

// copy that may contain digits without a data key: zone names, the "N av 10" frame, the
// "per 100 MW" unit, the TASK.md scope start year, and the percentile definitions.
const WHITELIST = [/\bSE[1-4]\b/g, /\bDK2\b/g, /av 10 kvartar/g, /per 100 MW/g, /Sedan 2014/g,
  /de 5 % lägsta och 5 % högsta/g, /99:e percentilen/g];
// Guardrails (plan §0, review 6, lead 2026-12-14): no floor claims or SEK figures; no
// "Kontroll" (binary is not a check); the cap is the p99, not "the largest we could measure";
// mechanism wording (review-5 B4); Stora Middelgrund is no longer an uncertain-zone park;
// neutral wording about who refused (no blame).
const FORBIDDEN = [/(^|\s)minst(\s|$)/i, /(^|\s)golv/i, /billigare än SE3/i, /(^|\s)kr[\s.]/i, /\bSEK\b/, /kronor/i,
  /\bKontroll\b/, /kunnat mäta/i, /största vindmängd vi har mätt/i, /kabeln mellan SE3 och SE4/i,
  /Stora Middelgrund[^.]{0,120}osäker/i, /\bskuld/i, /skyldig/i, /sabotera/i, /\bbov(en|ar|arna)?\b/i,
  /\bblockera/i, /\bsvek/i, /\bfel beslut/i, /\bslog undan/i];

for (const page of PAGES) {
  const html = fs.readFileSync(new URL(page, ROOT), "utf8");
  const spanRe = /<span data-k="([^"]+)"(?: data-kt="[^"]*")? data-fmt="([^"]+)">([^<]*)<\/span>/g;
  let n = 0;
  for (const m of html.matchAll(spanRe)) {
    n++;
    const [, key, fmt, text] = m;
    try {
      const want = norm(format(resolve(data, unescape(key)), fmt, "sv"));
      if (norm(unescape(text)) !== want) fail(`${page}: ${key} shows "${text}", data says "${want}"`);
    } catch (e) {
      fail(`${page}: ${key}: ${e.message}`);
    }
  }
  if ((html.match(/data-k=/g) || []).length !== n) fail(`${page}: some data-k elements are not plain spans`);
  if (n < 50) fail(`${page}: only ${n} data-k spans`);

  // bare digits: drop non-copy parts, the checked spans, the park table (all its numbers are
  // spans; names are data), then tags.
  let text = html
    .replace(/<script[\s\S]*?<\/script>/g, " ")
    .replace(/<style[\s\S]*?<\/style>/g, " ")
    .replace(/<svg[\s\S]*?<\/svg>/g, " ")
    .replace(spanRe, " ")
    .replace(/<tbody>[\s\S]*?<\/tbody>/g, (t) => (t.includes("data-search") ? " " : t))
    .replace(/<[^>]+>/g, " ");
  text = norm(unescape(text));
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

// data sanity
const c = data.market.classes;
const sum = c.both_equal + c.continent_only + c.se3_only + c.between;
if (Math.abs(sum - 1) > 0.001) fail(`market classes sum to ${sum}`);
const h = data.sim.headline;
const hr = data.sim.variants[h.variant].cases[h.case].rules;
if (!(hr[h.beta].share_removed[100] > 0)) fail("headline share removed at 100 % is not > 0");
if (h.cap_rule && !(hr[h.cap_rule].share_removed[100] > 0)) fail("capped headline at 100 % is not > 0");
// who refused: the groups partition all parks; the hero's lead is the capped (cautious) rule
const br = data.sim.by_refuser;
const nSum = br.order.reduce((a, g) => a + br.groups[g].n_parks, 0);
if (nSum !== br.all.n_parks) fail(`by_refuser groups have ${nSum} parks, all has ${br.all.n_parks}`);
for (const g of br.order) {
  const x = br.groups[g];
  if (!(x.cautious <= x.central + 1e-9)) fail(`by_refuser ${g}: cautious ${x.cautious} > central ${x.central}`);
}
if (!h.cap_rule) fail("no capped (cautious) headline rule in sim.json");
// cap table: ordered by cap level, share removed non-decreasing in the cap
const cr = (data.sim.cap_table || { rows: [] }).rows;
if (cr.length < 3) fail("cap table has fewer than 3 levels");
for (let i = 1; i < cr.length; i++) {
  if (cr[i].cap_mw <= cr[i - 1].cap_mw) fail("cap table not ordered by cap level");
  for (const k of ["removed_pct25", "removed_pct50", "removed_pct100"]) {
    if (cr[i][k] + 1e-9 < cr[i - 1][k]) fail(`cap table ${k} falls with a higher cap`);
  }
}
if (cr.filter((r) => r.is_headline).length !== 1) fail("cap table must mark exactly one headline row");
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

if (errors.length) {
  console.error(`check-numbers: ${errors.length} problem(s)\n  ` + errors.join("\n  "));
  process.exit(1);
}
console.log("check-numbers: ok");
