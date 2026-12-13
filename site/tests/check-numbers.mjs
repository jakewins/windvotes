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
// "per 100 MW" unit, the TASK.md scope start year, and the percentile definition.
const WHITELIST = [/\bSE[1-4]\b/g, /\bDK2\b/g, /av 10 kvartar/g, /per 100 MW/g, /Sedan 2014/g,
  /de 5 % lägsta och 5 % högsta/g];
const FORBIDDEN = [/(^|\s)minst(\s|$)/i, /(^|\s)golv/i, /billigare än SE3/i, /(^|\s)kr[\s.]/i, /\bSEK\b/, /kronor/i];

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
