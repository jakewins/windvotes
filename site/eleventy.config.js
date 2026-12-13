// Eleventy 3 config. Every number on the page comes from site/data/*.json (written by
// tools/export-site-data) through the shared helpers in src/js/core.js, so the prerendered
// HTML and the client use the same formatting and the same data keys.
import fs from "node:fs";
import { expand, numberSpan, escapeHtml, format, medianDiffers } from "./src/js/core.js";
import { bandChart, bandTable } from "./src/js/charts/band.js";

const DATA_FILES = ["sim", "market", "wind-spread", "parks", "manifest"];
const LANGS = ["sv"]; // en comes in 7d-2

function readJson(p) {
  return JSON.parse(fs.readFileSync(new URL(p, import.meta.url), "utf8"));
}

export function loadData() {
  return Object.fromEntries(DATA_FILES.map((f) => [f, readJson(`./data/${f}.json`)]));
}

export function initialState(sim) {
  const h = sim.headline;
  const hc = sim.hero_central;
  const H = { V: h.variant, C: h.case, B: h.beta, CAP: h.cap_rule, CV: hc.variant, CC: hc.case, CB: hc.beta };
  return { V: h.variant, C: h.case, B: h.beta, P: 50, CAP: h.cap_rule, H };
}

export function bandLabels(str) {
  return {
    title: str.band_title,
    x: str.band_x,
    th: str.band_th,
    desc: (pct, mean, p5, p95) =>
      str.band_desc.replace("{pct}", pct).replace("{mean}", mean).replace("{p5}", p5).replace("{p95}", p95),
  };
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
  // {% mednote "key", meanTpl, medianTpl %}: the copy string `key` in a span that is hidden
  // unless the median across draws differs from the mean by more than MEDIAN_GAP (review 6
  // M3). Templates with {P} etc. follow the slider (data-live); {H..} ones are fixed.
  eleventyConfig.addShortcode("mednote", (key, meanTpl, medianTpl, lang = "sv") => {
    const show = medianDiffers(data, meanTpl, medianTpl, state0);
    const live = /\{(V|C|B|P|CAP)\}/.test(meanTpl + medianTpl) ? " data-live" : "";
    return `<span class="median-note" data-mean="${escapeHtml(meanTpl)}" data-median="${escapeHtml(medianTpl)}"${live}${show ? "" : " hidden"}>${expand(strings[lang][key], data, state0, lang)}</span>`;
  });
  eleventyConfig.addShortcode("fmt", (v, fmt, lang = "sv") => escapeHtml(format(v, fmt, lang)));
  eleventyConfig.addShortcode("band", (arg) => {
    const lang = typeof arg === "string" && arg in strings ? arg : "sv";
    const labels = bandLabels(strings[lang]);
    const svg = bandChart(data.sim, {
      variant: state0.V, caseName: state0.C, beta: state0.B, main: state0.CAP, pct: state0.P, width: 360, lang, labels,
    });
    return `<div class="chart-box" id="band-box">${svg}</div><div id="band-table">${bandTable(data, state0, labels, lang)}</div>`;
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
