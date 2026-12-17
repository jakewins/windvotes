// Eleventy 3 config. Every number on the page comes from site/data/*.json (written by
// tools/export-site-data) through the shared helpers in src/js/core.js, so the prerendered
// HTML and the client use the same formatting and the same data keys.
import fs from "node:fs";
import { expand, numberSpan, escapeHtml, format, priceFactorOf } from "./src/js/core.js";
import { dailyChart, dailyTable } from "./src/js/charts/daily.js";

// display.json (editorial pass 4/5): the EUR/SEK rate and the VAT for showing prices in kr/kWh incl. VAT
const DATA_FILES = ["sim", "market", "parks", "household", "manifest", "display"];
const LANGS = ["sv"]; // en comes in 7d-2

function readJson(p) {
  return JSON.parse(fs.readFileSync(new URL(p, import.meta.url), "utf8"));
}

export function loadData() {
  return Object.fromEntries(DATA_FILES.map((f) => [f, readJson(`./data/${f}.json`)]));
}

// Step 15E: the page shows one model (micro-Euphemia, sim.model); only the slider (P, the %
// of all refused parks in SE3 and SE4 built, on sim.pct_grid) changes. The prerendered state is
// 100 % (user, editorial pass 2026-12-16).
export function initialState(sim) {
  if (!sim.pct_grid.includes(100)) throw new Error("sim.pct_grid lacks 100");
  return { P: 100 };
}

export function dailyLabels(str) {
  return { title: str.daily_title, y: str.daily_y, desc: str.daily_desc, bar: str.daily_bar, th: str.daily_th };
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

  // {{ "key" | t }}: a copy string with its number tokens expanded to checkable spans.
  eleventyConfig.addFilter("t", (key, lang = "sv") => {
    const s = strings[lang][key];
    if (typeof s !== "string") throw new Error(`no string ${lang}.${key}`);
    return expand(s, data, state0, lang);
  });
  // {{ someString | tx }}: the same for strings taken from arrays (objections, method).
  eleventyConfig.addFilter("tx", (s, lang = "sv") => expand(s, data, state0, lang));
  eleventyConfig.addFilter("json", (v) => JSON.stringify(v).replace(/</g, "\\u003c"));
  // {% num "parks#parks/3/mw_sim", "mw" %}
  eleventyConfig.addShortcode("num", (key, fmt, lang = "sv") => numberSpan(data, key, fmt, state0, lang));
  eleventyConfig.addShortcode("fmt", (v, fmt, lang = "sv") => escapeHtml(format(v, fmt, lang, priceFactorOf(data))));
  // shortcodes without arguments may receive a non-string first argument: default to sv
  const langOf = (arg) => (typeof arg === "string" && arg in strings ? arg : "sv");
  eleventyConfig.addShortcode("daily", (arg) => {
    const lang = langOf(arg);
    const svg = dailyChart(data.sim, { pct: state0.P, width: 360, lang, labels: dailyLabels(strings[lang]), priceFactor: priceFactorOf(data) });
    return `<div class="chart-box" id="daily-box">${svg}</div>`;
  });
  eleventyConfig.addShortcode("dailytable", (arg) => {
    const lang = langOf(arg);
    return dailyTable(data, state0, dailyLabels(strings[lang]), lang,
      expand(strings[lang].daily_table_caption, data, state0, lang));
  });

  eleventyConfig.addPassthroughCopy({ data: "data" });
  eleventyConfig.addPassthroughCopy({ "src/js": "js" });
  eleventyConfig.addPassthroughCopy({ "src/css": "css" });
  eleventyConfig.addWatchTarget("./data/");
  eleventyConfig.addWatchTarget("./src/strings/");

  return {
    dir: { input: "src", output: "_site", includes: "_includes", data: "_data" },
    templateFormats: ["njk"],
    htmlTemplateEngine: "njk",
  };
}
