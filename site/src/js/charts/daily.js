// Centrepiece chart (step 7e, user decision 2026-12-14): one bar per local day, the bar is
// that day's highest SE4 price if pct % of the refused parks had been built (p50 across the
// draws of each draw's daily max); the dotted step line is the real daily max, the thin line
// the SE3 daily max at the same pct (step 15E: SE3 moves with the slider; p50 across draws). Pure: (sim, opts) -> SVG string; the y axis is fixed across pct so
// the bars move against a stable scale. Text is laid out in real px at opts.width.
// Editorial pass 4/5: the data are EUR/MWh excl. VAT; the axis, tooltips and description are
// kr/kWh incl. VAT at opts.priceFactor (eur_sek x (1 + vat) from site/data/display.json, see
// priceFactorOf in core.js). The bars are drawn from the EUR values; only the axis ticks are
// chosen as round kr/kWh values.
import { format, escapeHtml, numberSpan } from "../core.js";

const H = 260;
const M = { top: 22, right: 8, bottom: 30, left: 42 };
const STEPS = [0.1, 0.2, 0.25, 0.5, 1, 2, 5, 10]; // kr/kWh

const AXIS_MAX_KR = 12;
const AXIS_STEP_KR = 2;

function niceMax(v) {
  const step = STEPS.find((s) => v / s <= 5) || 10;
  return { max: Math.ceil(v / step - 1e-9) * step, step };
}

function tickLabel(v, step, lang) {
  const nd = step >= 1 ? 0 : step === 0.25 ? 2 : 1;
  return new Intl.NumberFormat(lang === "sv" ? "sv-SE" : "en-GB", { minimumFractionDigits: nd, maximumFractionDigits: nd }).format(v);
}

function dayLabel(iso, lang) {
  return new Intl.DateTimeFormat(lang === "sv" ? "sv-SE" : "en-GB", { day: "numeric", month: "short", timeZone: "UTC" })
    .format(new Date(iso + "T00:00:00Z"));
}

function fill(tpl, vals) {
  return tpl.replace(/\{(\w+)\}/g, (_, k) => vals[k]);
}

// step 16/17: the scenario prefix S ("" or "<block>/", e.g. "barseback/") picks the block the bars and the SE3 line
// come from; days, the actual line and the axis (which covers both) stay sim.daily_max.
export function scenarioDailyMax(sim, S = "") {
  if (!S) return sim.daily_max;
  const b = sim[S.replace(/\/$/, "")];
  if (!b || !b.daily_max) throw new Error(`dailyChart: no scenario ${S} in sim.json`);
  return b.daily_max;
}

export function dailyChart(sim, opts) {
  const { pct, lang = "sv", labels, showSe3 = true, priceFactor: pf, scenario: S = "" } = opts;
  if (!(typeof pf === "number" && pf > 0)) throw new Error("dailyChart needs opts.priceFactor (priceFactorOf(data): display.json fx.eur_sek x (1 + vat.rate))");
  const kr = (v) => format(v, "krkwh", lang, pf);
  const dm = sim.daily_max;
  const width = Math.max(280, Math.round(opts.width || 360));
  const w = width - M.left - M.right;
  const h = H - M.top - M.bottom;
  const D = dm.days.length;
  // the axis in kr/kWh; `max` is the same top in EUR/MWh for the scale
  // fixed 0–12 kr/kWh axis in steps of 2 (user, editorial pass 2026-12-16); it grows only if
  // the data ever go above it, so no bar is cut off
  // the highest value drawn at any pct (step 15E: a bar may rise slightly above the actual)
  const topKr = (dm.axis_max_eur_mwh * pf) / 1000;
  const { max: maxKr, step } = topKr <= AXIS_MAX_KR ? { max: AXIS_MAX_KR, step: AXIS_STEP_KR } : niceMax(topKr);
  const max = (maxKr * 1000) / pf;
  const bw = w / D;
  const gap = bw >= 5 ? 1 : 0.5;
  const sx = (i) => M.left + i * bw;
  const sy = (v) => M.top + (1 - Math.max(0, v) / max) * h;
  const sc = scenarioDailyMax(sim, S);
  const bb = S ? ((labels.sc && labels.sc[S]) || labels.bb) : "";
  const bars = sc.p50[pct];
  const se3 = sc.se3_p50[pct];
  if (!bars || !se3) throw new Error(`dailyChart: no data at pct ${pct} (grid ${Object.keys(sc.p50)})`);

  const parts = [];
  for (let i = 0; i * step <= maxKr + 1e-9; i++) {
    const vk = i * step, y = sy((vk * 1000) / pf);
    parts.push(`<line class="grid" x1="${M.left}" x2="${M.left + w}" y1="${y.toFixed(1)}" y2="${y.toFixed(1)}"/>`);
    parts.push(`<text class="tick" x="${M.left - 5}" y="${(y + 4).toFixed(1)}" text-anchor="end">${escapeHtml(tickLabel(vk, step, lang))}</text>`);
  }
  parts.push(`<text class="axis-title" x="2" y="${M.top - 10}" text-anchor="start">${escapeHtml(labels.y)}</text>`);
  // x ticks: the first day and the first of each month
  dm.days.forEach((d, i) => {
    if (i !== 0 && !d.endsWith("-01")) return;
    if (i !== 0 && i * bw < 34) return; // too close to the first label
    const x = sx(i);
    parts.push(`<line class="grid" x1="${x.toFixed(1)}" x2="${x.toFixed(1)}" y1="${M.top + h}" y2="${M.top + h + 4}"/>`);
    parts.push(`<text class="tick" x="${x.toFixed(1)}" y="${M.top + h + 17}" text-anchor="start">${escapeHtml(dayLabel(d, lang))}</text>`);
  });
  // bars, each with a tooltip
  bars.forEach((v, i) => {
    const y = sy(v);
    const tip = fill(labels.bar, {
      day: dayLabel(dm.days[i], lang), v: kr(v), bb,
      actual: kr(dm.actual_se4[i]), se3: kr(se3[i]),
    });
    parts.push(`<rect class="bar" x="${(sx(i) + gap / 2).toFixed(2)}" y="${y.toFixed(1)}" width="${Math.max(0.5, bw - gap).toFixed(2)}" height="${(M.top + h - y).toFixed(1)}"><title>${escapeHtml(tip)}</title></rect>`);
  });
  const stepPath = (ys) => ys.map((v, i) => `${i ? "V" : "M" + sx(0).toFixed(1) + ","}${sy(v).toFixed(1)}H${sx(i + 1).toFixed(1)}`).join("");
  if (showSe3) {
    // a background-coloured halo keeps the thin SE3 line visible over the bars (dark mode)
    const d = stepPath(se3);
    parts.push(`<path class="se3-halo" d="${d}"/><path class="se3" d="${d}"/>`);
  }
  parts.push(`<path class="actual" d="${stepPath(dm.actual_se4)}"/>`);
  parts.push(`<line class="axis" x1="${M.left}" x2="${M.left + w}" y1="${M.top + h}" y2="${M.top + h}"/>`);

  const title = escapeHtml(labels.title);
  const desc = escapeHtml(fill(labels.desc, {
    pct: format(pct, "pctpt", lang), mean: kr(sc.mean_p50[pct]), bb,
    actual: kr(dm.mean_actual_se4),
  }));
  // the image is named by its description only: the visible h3 above (#daily-h) already names
  // the figure, and naming the image by <title> too made screen readers read the title twice
  // (review of editorial pass 4). <title> stays for the hover tooltip.
  return `<svg class="chart daily-chart" role="img" aria-labelledby="daily-d" width="${width}" height="${H}" viewBox="0 0 ${width} ${H}" xmlns="http://www.w3.org/2000/svg"><title id="daily-t">${title}</title><desc id="daily-d">${desc}</desc>${parts.join("")}</svg>`;
}

// The chart as a table (accessible fallback, and readable without JS). The counterfactual
// columns follow the slider and the scenario toggle (data-kt). `captionHtml` is an already expanded copy string (it
// carries a live pct span), so it is not escaped here.
export function dailyTable(data, state, labels, lang = "sv", captionHtml = escapeHtml(labels.title)) {
  const rows = data.sim.daily_max.days.map((_, i) =>
    `<tr><th scope="row">${numberSpan(data, `sim#daily_max/days/${i}`, "date_dm", state, lang)}</th>` +
    `<td class="num">${numberSpan(data, `sim#daily_max/actual_se4/${i}`, "krkwh", state, lang)}</td>` +
    `<td class="num">${numberSpan(data, `sim#{S}daily_max/p50/{P}/${i}`, "krkwh", state, lang)}</td>` +
    `<td class="num">${numberSpan(data, `sim#{S}daily_max/se3_p50/{P}/${i}`, "krkwh", state, lang)}</td></tr>`);
  const th = labels.th.map((c, i) => `<th scope="col"${i ? ' class="num"' : ""}>${escapeHtml(c)}</th>`).join("");
  return `<table class="daily"><caption>${captionHtml}</caption><thead><tr>${th}</tr></thead><tbody>${rows.join("")}</tbody></table>`;
}
