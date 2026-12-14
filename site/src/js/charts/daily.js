// Centrepiece chart (step 7e, user decision 2026-12-14): one bar per local day, the bar is
// that day's highest SE4 price if pct % of the refused parks had been built (p50 across the
// draws of each draw's daily max); the dotted step line is the real daily max, the thin line
// the real SE3 daily max. Pure: (sim, opts) -> SVG string; the y axis is fixed across pct so
// the bars move against a stable scale. Text is laid out in real px at opts.width.
import { format, escapeHtml, numberSpan } from "../core.js";

const H = 260;
const M = { top: 22, right: 8, bottom: 30, left: 42 };
const STEPS = [25, 50, 100, 200, 250, 500, 1000];

function niceMax(v) {
  const step = STEPS.find((s) => v / s <= 5) || 1000;
  return { max: Math.ceil(v / step) * step, step };
}

function dayLabel(iso, lang) {
  return new Intl.DateTimeFormat(lang === "sv" ? "sv-SE" : "en-GB", { day: "numeric", month: "short", timeZone: "UTC" })
    .format(new Date(iso + "T00:00:00Z"));
}

function fill(tpl, vals) {
  return tpl.replace(/\{(\w+)\}/g, (_, k) => vals[k]);
}

export function dailyChart(sim, opts) {
  const { pct, lang = "sv", labels, showSe3 = true } = opts;
  const dm = sim.daily_max;
  const width = Math.max(280, Math.round(opts.width || 360));
  const w = width - M.left - M.right;
  const h = H - M.top - M.bottom;
  const D = dm.days.length;
  const { max, step } = niceMax(dm.max_actual_se4);
  const bw = w / D;
  const gap = bw >= 5 ? 1 : 0.5;
  const sx = (i) => M.left + i * bw;
  const sy = (v) => M.top + (1 - Math.max(0, v) / max) * h;
  const bars = dm.p50[pct];

  const parts = [];
  for (let v = 0; v <= max + 1e-9; v += step) {
    parts.push(`<line class="grid" x1="${M.left}" x2="${M.left + w}" y1="${sy(v).toFixed(1)}" y2="${sy(v).toFixed(1)}"/>`);
    parts.push(`<text class="tick" x="${M.left - 5}" y="${(sy(v) + 4).toFixed(1)}" text-anchor="end">${escapeHtml(format(v, "int", lang))}</text>`);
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
      day: dayLabel(dm.days[i], lang), v: format(v, "int", lang),
      actual: format(dm.actual_se4[i], "int", lang), se3: format(dm.actual_se3[i], "int", lang),
    });
    parts.push(`<rect class="bar" x="${(sx(i) + gap / 2).toFixed(2)}" y="${y.toFixed(1)}" width="${Math.max(0.5, bw - gap).toFixed(2)}" height="${(M.top + h - y).toFixed(1)}"><title>${escapeHtml(tip)}</title></rect>`);
  });
  const stepPath = (ys) => ys.map((v, i) => `${i ? "V" : "M" + sx(0).toFixed(1) + ","}${sy(v).toFixed(1)}H${sx(i + 1).toFixed(1)}`).join("");
  if (showSe3) {
    // a background-coloured halo keeps the thin SE3 line visible over the bars (dark mode)
    const d = stepPath(dm.actual_se3);
    parts.push(`<path class="se3-halo" d="${d}"/><path class="se3" d="${d}"/>`);
  }
  parts.push(`<path class="actual" d="${stepPath(dm.actual_se4)}"/>`);
  parts.push(`<line class="axis" x1="${M.left}" x2="${M.left + w}" y1="${M.top + h}" y2="${M.top + h}"/>`);

  const title = escapeHtml(labels.title);
  const desc = escapeHtml(fill(labels.desc, {
    pct: format(pct, "pctpt", lang), mean: format(dm.mean_p50[pct], "int", lang),
    actual: format(dm.mean_actual_se4, "int", lang), n: format(dm.n_days_lower[pct], "int", lang),
    thr: format(dm.lower_by_eur_mwh, "int", lang),
    days: format(D, "int", lang),
  }));
  return `<svg class="chart daily-chart" role="img" aria-labelledby="daily-t daily-d" width="${width}" height="${H}" viewBox="0 0 ${width} ${H}" xmlns="http://www.w3.org/2000/svg"><title id="daily-t">${title}</title><desc id="daily-d">${desc}</desc>${parts.join("")}</svg>`;
}

// The chart as a table (accessible fallback, and readable without JS). The counterfactual
// column follows the slider (data-kt). `captionHtml` is an already expanded copy string (it
// carries a live pct span), so it is not escaped here.
export function dailyTable(data, state, labels, lang = "sv", captionHtml = escapeHtml(labels.title)) {
  const rows = data.sim.daily_max.days.map((_, i) =>
    `<tr><th scope="row">${numberSpan(data, `sim#daily_max/days/${i}`, "date_dm", state, lang)}</th>` +
    `<td class="num">${numberSpan(data, `sim#daily_max/actual_se4/${i}`, "int", state, lang)}</td>` +
    `<td class="num">${numberSpan(data, `sim#daily_max/p50/{P}/${i}`, "int", state, lang)}</td>` +
    `<td class="num">${numberSpan(data, `sim#daily_max/actual_se3/${i}`, "int", state, lang)}</td></tr>`);
  const th = labels.th.map((c, i) => `<th scope="col"${i ? ' class="num"' : ""}>${escapeHtml(c)}</th>`).join("");
  return `<table class="daily"><caption>${captionHtml}</caption><thead><tr>${th}</tr></thead><tbody>${rows.join("")}</tbody></table>`;
}
