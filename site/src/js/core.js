// Shared by the Eleventy build (Node) and the browser: number formatting, data-key
// resolution and copy-token expansion. Pure functions only, no DOM.
//
// A data key is "file#path/to/value": `file` is a JSON file in site/data without ".json",
// the path is "/"-separated (keys such as "0.020" contain dots). A key template may hold
// {V} variant, {C} production case, {B} beta rule, {P} pct, {CAP} cap rule; the client
// substitutes them when the reader moves the slider or changes an assumption.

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
  return tpl.replace(/\{(V|C|B|P|CAP)\}/g, (_, k) => {
    const v = state[k];
    if (v === undefined || v === null) throw new Error(`key template ${tpl} needs state.${k}`);
    return String(v);
  });
}

function nf(lang, opts) {
  return new Intl.NumberFormat(LOCALE[lang] || lang, opts);
}

const MONTH_DATE = { day: "numeric", month: "long", timeZone: "UTC" };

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
  // MW -> GW with one decimal
  gw1: (v, l) => nf(l, { minimumFractionDigits: 1, maximumFractionDigits: 1 }).format(v / 1000),
  // a beta label "0.0285" (EUR/MWh per MW) as written in the locale: "0,0285"
  beta: (v, l) => nf(l, { minimumFractionDigits: String(v).split(".")[1].length }).format(Number(v)),
  // MW, or "?" when unknown; "≈" prefix is added by the template, not here
  mw: (v, l) => (v === null || v === undefined ? "?" : nf(l, { maximumFractionDigits: 1 }).format(v)),
  sha7: (v) => String(v).slice(0, 7),
  year: (v) => (v === null || v === undefined ? "?" : String(v)),
  // ISO date -> "12 oktober 2026" / "12 oktober"
  date: (v, l) => new Intl.DateTimeFormat(LOCALE[l], { ...MONTH_DATE, year: "numeric" }).format(new Date(v + "T00:00:00Z")),
  date_dm: (v, l) => new Intl.DateTimeFormat(LOCALE[l], MONTH_DATE).format(new Date(v + "T00:00:00Z")),
};

export function format(value, fmt, lang = "sv") {
  const f = FORMATS[fmt];
  if (!f) throw new Error(`unknown format ${fmt}`);
  if (value === null || value === undefined || (typeof value === "number" && !Number.isFinite(value))) {
    if (fmt === "mw" || fmt === "year") return f(value, lang);
    throw new Error(`no value to format (${fmt})`);
  }
  return f(value, lang);
}

export function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}

// One number as a checkable span. `tpl` is the key template, kept on the element when it
// depends on the reader's choices so the client can re-resolve it.
export function numberSpan(data, tpl, fmt, state, lang = "sv") {
  const key = fillKey(tpl, state);
  const text = format(resolve(data, key), fmt, lang);
  const kt = tpl === key ? "" : ` data-kt="${escapeHtml(tpl)}"`;
  return `<span data-k="${escapeHtml(key)}"${kt} data-fmt="${fmt}">${escapeHtml(text)}</span>`;
}

// Copy strings carry numbers as [[file#path|fmt]] tokens; nothing else in copy may be a
// number (tests/check-numbers.mjs enforces it).
export function expand(str, data, state, lang = "sv") {
  // {HV} {HC} {HB} {HCAP} are the fixed headline choices and {HCV} {HCC} {HCB} the hero's
  // "om sambandet håller" choice, filled in at build time (the element then does not follow
  // the slider).
  return str.replace(/\[\[([a-z-]+#[^|\]]+)\|([a-z0-9_]+)\]\]/g, (_, tpl, fmt) =>
    numberSpan(data, fillHeadline(tpl, state), fmt, state, lang));
}

export function fillHeadline(tpl, state) {
  return tpl.replace(/\{H(V|C|B|CAP|CV|CC|CB)\}/g, (m, k) => {
    const v = state.H[k];
    if (v === undefined || v === null) throw new Error(`key template ${tpl} needs H.${k}`);
    return String(v);
  });
}

// Median note (review 6 M3): shown only where the median across draws differs from the mean
// by more than MEDIAN_GAP. `meanTpl`/`medianTpl` are key templates like those of numberSpan.
export const MEDIAN_GAP = 0.03;
export function medianDiffers(data, meanTpl, medianTpl, state) {
  const a = resolve(data, fillKey(fillHeadline(meanTpl, state), state));
  const b = resolve(data, fillKey(fillHeadline(medianTpl, state), state));
  return Math.abs(a - b) > MEDIAN_GAP;
}
