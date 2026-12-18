// Eleventy 3 config. Every number on the page comes from site/data/*.json (written by
// tools/export-site-data) through the shared helpers in src/js/core.js, so the prerendered
// HTML and the client use the same formatting and the same data keys.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { expand, numberSpan, escapeHtml, format, priceFactorOf, SCENARIOS, scenarioKey, usablePlants } from "./src/js/core.js";
import { dailyChart, dailyTable } from "./src/js/charts/daily.js";

// display.json (editorial pass 4/5): the EUR/SEK rate and the VAT for showing prices in kr/kWh incl. VAT
const DATA_FILES = ["sim", "market", "parks", "household", "manifest", "display"];
const LANGS = ["sv"]; // en comes in 7d-2
// tests/scenario-fixture.mjs builds from a temporary data dir into a temporary output dir
// (synthetic data must never reach site/data or site/_site)
const SITE_DIR = path.dirname(fileURLToPath(import.meta.url));
export const DATA_DIR = path.resolve(SITE_DIR, process.env.SITE_DATA_DIR || "data");
const OUT_DIR = path.resolve(SITE_DIR, process.env.SITE_OUT_DIR || "_site");

function readJson(p) {
  return JSON.parse(fs.readFileSync(new URL(p, import.meta.url), "utf8"));
}

export function loadData(dir = DATA_DIR) {
  return Object.fromEntries(DATA_FILES.map((f) => [f, JSON.parse(fs.readFileSync(path.join(dir, `${f}.json`), "utf8"))]));
}

// Step 15E: the page shows one model (micro-Euphemia, sim.model); only the slider (P, the %
// of all refused parks in SE3 and SE4 built, on sim.pct_grid) changes. The prerendered state is
// 50 % (user, 2026-12-17).
// Step 16: S is the scenario prefix, "" = wind only; the prerender is the toggle's OFF state.
export function initialState(sim) {
  if (!sim.pct_grid.includes(50)) throw new Error("sim.pct_grid lacks 50");
  return { P: 50, S: "" };
}

// the chart's phrase per scenario the data have (copy key "daily_" + its switch ids, e.g. daily_bbrh)
export function dailyLabels(str, sim) {
  return { title: str.daily_title, y: str.daily_y, desc: str.daily_desc, bar: str.daily_bar, th: str.daily_th,
    sc: Object.fromEntries(SCENARIOS.filter(([S]) => sim[scenarioKey(S)]).map(([S, ids]) => [S, str[`daily_${ids.join("")}`]])) };
}

// the plant switches the page shows (core.js usablePlants on the data's blocks)
export const toggles = (data) => usablePlants((k) => Boolean(data.sim[k] && data.household[k]));

// scenario phrases (<span data-show-s="barseback/" hidden>…</span> in copy) are dropped when the
// data have no block for their scenario, so the page carries no text for a missing toggle
export function dropScenarioPhrases(html, data) {
  return html.replace(/<span data-show-s="([^"]*)" hidden[^>]*>[^<]*<\/span>/g,
    (m, S) => (data.sim[scenarioKey(S)] ? m : ""));
}

export default function (eleventyConfig) {
  const data = loadData();
  const config = readJson("./site.config.json");
  const strings = Object.fromEntries(LANGS.map((l) => [l, readJson(`./src/strings/${l}.json`)]));
  const state0 = initialState(data.sim);

  eleventyConfig.addGlobalData("d", data);
  eleventyConfig.addGlobalData("cfg", config);
  eleventyConfig.addGlobalData("str", strings.sv);
  eleventyConfig.addGlobalData("state0", state0);
  eleventyConfig.addGlobalData("labels0", dailyLabels(strings.sv, data.sim));
  eleventyConfig.addGlobalData("toggles", toggles(data));

  // {{ "key" | t }}: a copy string with its number tokens expanded to checkable spans.
  eleventyConfig.addFilter("t", (key, lang = "sv") => {
    const s = strings[lang][key];
    if (typeof s !== "string") throw new Error(`no string ${lang}.${key}`);
    return dropScenarioPhrases(expand(s, data, state0, lang), data);
  });
  // {{ someString | tx }}: the same for strings taken from arrays (objections, method).
  eleventyConfig.addFilter("tx", (s, lang = "sv") => dropScenarioPhrases(expand(s, data, state0, lang), data));
  eleventyConfig.addFilter("json", (v) => JSON.stringify(v).replace(/</g, "\\u003c"));
  // {% num "parks#parks/3/mw_sim", "mw" %}
  eleventyConfig.addShortcode("num", (key, fmt, lang = "sv") => numberSpan(data, key, fmt, state0, lang));
  eleventyConfig.addShortcode("fmt", (v, fmt, lang = "sv") => escapeHtml(format(v, fmt, lang, priceFactorOf(data))));
  // shortcodes without arguments may receive a non-string first argument: default to sv
  const langOf = (arg) => (typeof arg === "string" && arg in strings ? arg : "sv");
  eleventyConfig.addShortcode("daily", (arg) => {
    const lang = langOf(arg);
    const svg = dailyChart(data.sim, { pct: state0.P, width: 360, lang, labels: dailyLabels(strings[lang], data.sim), priceFactor: priceFactorOf(data) });
    return `<div class="chart-box" id="daily-box">${svg}</div>`;
  });
  eleventyConfig.addShortcode("dailytable", (arg) => {
    const lang = langOf(arg);
    return dailyTable(data, state0, dailyLabels(strings[lang], data.sim), lang,
      dropScenarioPhrases(expand(strings[lang].daily_table_caption, data, state0, lang), data));
  });

  eleventyConfig.addPassthroughCopy({ [path.relative(process.cwd(), DATA_DIR) || "."]: "data" });
  eleventyConfig.addPassthroughCopy({ "src/js": "js" });
  eleventyConfig.addPassthroughCopy({ "src/css": "css" });
  eleventyConfig.addWatchTarget(DATA_DIR);
  eleventyConfig.addWatchTarget("./src/strings/");

  return {
    dir: { input: "src", output: path.relative(process.cwd(), OUT_DIR), includes: "_includes", data: "_data" },
    templateFormats: ["njk"],
    htmlTemplateEngine: "njk",
  };
}
