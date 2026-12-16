// Shared by the Eleventy build (Node) and the browser: number formatting, data-key
// resolution and copy-token expansion. Pure functions only, no DOM.
//
// A data key is "file#path/to/value": `file` is a JSON file in site/data without ".json",
// the path is "/"-separated (keys such as "0.020" contain dots). A key template may hold
// {V} variant, {C} production case, {B} beta rule (the page's single model, fixed) and {P}
// pct; the client substitutes {P} when the reader moves the slider.

const LOCALE = { sv: "sv-SE", en: "en-GB" };

export function resolve(data, key) {
  const [file, path] = key.split("#");
  let cur = data[file];
  if (cur === undefined) throw new Error(`unknown data file in key ${key}`);
  for (const part of path.split("/")) {
    if (cur === null || typeof cur !== "object" || !(part in cur)) {
      throw new Error(`unknown key ${key} (at "${part}")`);
    }
    cur = cur[part];
  }
  return cur;
}

export function fillKey(tpl, state) {
  return tpl.replace(/\{(V|C|B|P)\}/g, (_, k) => {
    const v = state[k];
    if (v === undefined || v === null) throw new Error(`key template ${tpl} needs state.${k}`);
    return String(v);
  });
}

function nf(lang, opts) {
  return new Intl.NumberFormat(LOCALE[lang] || lang, opts);
}

const MONTH_DATE = { day: "numeric", month: "long", timeZone: "UTC" };

// Prices (editorial pass 4, user 2026-12-16): the model and site/data are in EUR/MWh; the page
// shows kr/kWh. The rate is data (site/data/display.json fx.eur_sek, the Riksbank SEKEURPMI
// rate on a recorded date), never a constant in code. It is passed explicitly as the 4th
// argument of format() (`fx`); numberSpan() takes it from the data object it already holds
// (fxOf(data)), and dailyChart() from opts.eurSek. Why explicit and not a module-level
// setter: core.js stays pure, so the Eleventy build, the browser and the tests cannot drift
// into using different rates, and a missing rate fails loudly instead of silently using a
// stale one. Why convert at display time and not export kr/kWh values: data keys still point
// at the model's own numbers (check-numbers verifies span text = format(model value, rate)),
// and the CSV downloads stay in EUR/MWh.
export function fxOf(data) {
  const fx = data && data.display && data.display.fx && data.display.fx.eur_sek;
  if (!(typeof fx === "number" && fx > 0)) throw new Error("no EUR/SEK rate: site/data/display.json fx.eur_sek is missing");
  return fx;
}
// EUR/MWh -> kr/kWh (x rate / 1000) and -> öre/kWh (x rate / 10)
export const eurMwhToKrKwh = (v, fx) => (v * fx) / 1000;
function needFx(fx) {
  if (!(typeof fx === "number" && fx > 0)) throw new Error("price format needs the EUR/SEK rate (format's 4th argument)");
  return fx;
}
// round first so a value that rounds to zero never shows as "−0,00"
const noNegZero = (x, nd) => { const r = Math.round(x * 10 ** nd) / 10 ** nd; return r === 0 ? 0 : r; };

// All formatters take the raw value from site/data and return display text.
export const FORMATS = {
  // a share 0..1 as a whole percent: 0.908 -> "91 %"
  pct0: (v, l) => nf(l, { style: "percent", maximumFractionDigits: 0 }).format(v),
  // a model result, rounded to the nearest 5 % (plan L6): 0.382 -> "40 %"
  pct5: (v, l) => nf(l, { style: "percent", maximumFractionDigits: 0 }).format(Math.round(v * 20) / 20),
  // like pct5, but whole percent below 10 % so small effects do not show as "0 %" or "10 %"
  pct5s: (v, l) => nf(l, { style: "percent", maximumFractionDigits: 0 }).format(v < 0.095 ? v : Math.round(v * 20) / 20),
  // a number that already is a percent: 50 -> "50 %"
  pctpt: (v, l) => nf(l, { style: "percent", maximumFractionDigits: 0 }).format(v / 100),
  // a share as "N av 10": 0.908 -> "9"
  of10: (v) => String(Math.round(v * 10)),
  int: (v, l) => nf(l, { maximumFractionDigits: 0 }).format(v),
  dec1: (v, l) => nf(l, { minimumFractionDigits: 1, maximumFractionDigits: 1 }).format(v),
  dec2: (v, l) => nf(l, { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(v),
  // MW -> GW with one decimal
  gw1: (v, l) => nf(l, { minimumFractionDigits: 1, maximumFractionDigits: 1 }).format(v / 1000),
  // MW -> GW with two decimals, for a measured maximum that must not round up (2154 -> "2,15")
  gw2: (v, l) => nf(l, { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(v / 1000),
  // a beta label "0.0285" (EUR/MWh per MW) as written in the locale: "0,0285"
  beta: (v, l) => nf(l, { minimumFractionDigits: String(v).split(".")[1].length }).format(Number(v)),
  // MW, or "?" when unknown; "≈" prefix is added by the template, not here
  mw: (v, l) => (v === null || v === undefined ? "?" : nf(l, { maximumFractionDigits: 1 }).format(v)),
  sha7: (v) => String(v).slice(0, 7),
  year: (v) => (v === null || v === undefined ? "?" : String(v)),
  // ISO date -> "12 oktober 2026" / "12 oktober"
  date: (v, l) => new Intl.DateTimeFormat(LOCALE[l], { ...MONTH_DATE, year: "numeric" }).format(new Date(v + "T00:00:00Z")),
  date_dm: (v, l) => new Intl.DateTimeFormat(LOCALE[l], MONTH_DATE).format(new Date(v + "T00:00:00Z")),
  // a price or price difference in EUR/MWh shown as kr/kWh, two decimals: 270 -> "3,07";
  // a difference keeps its sign (-35.1 -> "−0,40")
  krkwh: (v, l, fx) => nf(l, { minimumFractionDigits: 2, maximumFractionDigits: 2 })
    .format(noNegZero(eurMwhToKrKwh(v, needFx(fx)), 2)),
  // a small price step in EUR/MWh shown as öre/kWh: one decimal below 10 öre, whole öre from
  // 10 (1.1 EUR/MWh -> "1,3"; 30 EUR/MWh -> "34"). Copy puts "cirka"/"ungefär" before it when
  // it states a threshold, since the threshold itself is defined in EUR/MWh.
  ore: (v, l, fx) => {
    const o = (v * needFx(fx)) / 10;
    const nd = Math.abs(o) < 9.95 ? 1 : 0;
    return nf(l, { minimumFractionDigits: nd, maximumFractionDigits: nd }).format(noNegZero(o, nd));
  },
};

// `fx` is the EUR/SEK rate; only the price formats (krkwh, ore) use it.
export const PRICE_FORMATS = { krkwh: true, ore: true };

export function format(value, fmt, lang = "sv", fx = undefined) {
  const f = FORMATS[fmt];
  if (!f) throw new Error(`unknown format ${fmt}`);
  if (value === null || value === undefined || (typeof value === "number" && !Number.isFinite(value))) {
    if (fmt === "mw" || fmt === "year") return f(value, lang);
    throw new Error(`no value to format (${fmt})`);
  }
  return f(value, lang, fx);
}

export function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}

// One number as a checkable span. `tpl` is the key template, kept on the element when it
// depends on the reader's choices so the client can re-resolve it.
export function numberSpan(data, tpl, fmt, state, lang = "sv") {
  const key = fillKey(tpl, state);
  const fx = fmt in PRICE_FORMATS ? fxOf(data) : undefined;
  const text = format(resolve(data, key), fmt, lang, fx);
  const kt = tpl === key ? "" : ` data-kt="${escapeHtml(tpl)}"`;
  return `<span data-k="${escapeHtml(key)}"${kt} data-fmt="${fmt}">${escapeHtml(text)}</span>`;
}

// Copy strings carry numbers as [[file#path|fmt]] tokens; nothing else in copy may be a
// number (tests/check-numbers.mjs enforces it).
export function expand(str, data, state, lang = "sv") {
  return str.replace(/\[\[([a-z-]+#[^|\]]+)\|([a-z0-9_]+)\]\]/g, (_, tpl, fmt) =>
    numberSpan(data, tpl, fmt, state, lang));
}
