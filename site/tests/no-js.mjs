// The built HTML must carry the story without JS (plan 5), plus basic static a11y checks.
// 7d-1 scope: the band chart is the only figure (heatmap, effect, map, day come in 7d-2).
import fs from "node:fs";

const ROOT = new URL("../", import.meta.url);
const html = fs.readFileSync(new URL("_site/index.html", ROOT), "utf8");
const css = fs.readFileSync(new URL("_site/css/site.css", ROOT), "utf8");
const parks = JSON.parse(fs.readFileSync(new URL("data/parks.json", ROOT), "utf8"));
const sim = JSON.parse(fs.readFileSync(new URL("data/sim.json", ROOT), "utf8"));
const errors = [];
const fail = (m) => errors.push(m);
const count = (re) => (html.match(re) || []).length;

// figures (7d-1: band chart only)
const FIGURES = ["band-chart"];
for (const f of FIGURES) {
  const m = html.match(new RegExp(`<svg class="chart ${f}"[\\s\\S]*?</svg>`));
  if (!m) { fail(`figure ${f} is not prerendered`); continue; }
  if (!/role="img"/.test(m[0]) || !/<title[^>]*>[^<]+<\/title>/.test(m[0]) || !/<desc[^>]*>[^<]*\d[^<]*<\/desc>/.test(m[0])) {
    fail(`figure ${f} lacks role=img, a <title>, or a <desc> with its key number`);
  }
  if (!/<path class="mean" d="M[\d.]+/.test(m[0])) fail(`figure ${f} has no data line`);
}
if (!/<table class="vh">/.test(html)) fail("band chart has no hidden data table");

// headline numbers in the hero (the prerendered slider state)
const h = sim.headline;
const heroKey = `sim#variants/${h.variant}/cases/${h.case}/rules/${h.beta}/share_removed/50`;
const hero = html.slice(html.indexOf('<header class="hero"'), html.indexOf("</header>"));
if (!hero.includes(`data-k="${heroKey}"`)) fail(`hero lacks the headline number ${heroKey}`);
if (h.cap_rule && !hero.includes(`/rules/${h.cap_rule}/share_removed/50"`)) fail("hero lacks the capped number");
if (!hero.includes("/share_qh_beyond_observed/")) fail("hero lacks the extrapolation share");
if (!/value="50"/.test(hero)) fail("slider is not prerendered at 50 %");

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
