// Slider result chart (plan 4.6): x = % of refused parks built, y = % of expensive QH
// that would not have been expensive. Pure: (sim, opts) -> SVG string. Text is laid out in
// real px at opts.width (plan review H6); the build prerenders at 360.
import { format, escapeHtml, numberSpan } from "../core.js";

const H = 240;
const M = { top: 14, right: 14, bottom: 40, left: 44 };

function pathOf(xs, ys, sx, sy) {
  return xs.map((x, i) => `${i ? "L" : "M"}${sx(x).toFixed(1)},${sy(ys[i]).toFixed(1)}`).join("");
}

export function bandChart(sim, opts) {
  // `main` (default: beta) is the rule drawn as the mean line with its band; when it differs
  // from `beta` (the capped headline rule), the reader's beta is drawn dashed.
  const { variant, caseName, beta, pct, lang = "sv", labels } = opts;
  const main = opts.main || beta;
  const width = Math.max(280, Math.round(opts.width || 360));
  const w = width - M.left - M.right;
  const h = H - M.top - M.bottom;
  const sx = (p) => M.left + (p / 100) * w;
  const sy = (s) => M.top + (1 - s) * h;
  const cs = sim.variants[variant].cases[caseName];
  const r = cs.rules[main];
  const xs = sim.pct;

  const band =
    pathOf(xs, r.share_removed_p95, sx, sy) +
    xs.slice().reverse().map((x, i) => `L${sx(x).toFixed(1)},${sy(r.share_removed_p5[xs.length - 1 - i]).toFixed(1)}`).join("") + "Z";

  const parts = [];
  // grid + y labels
  for (const s of [0, 0.25, 0.5, 0.75, 1]) {
    parts.push(`<line class="grid" x1="${M.left}" x2="${M.left + w}" y1="${sy(s)}" y2="${sy(s)}"/>`);
    parts.push(`<text class="tick" x="${M.left - 6}" y="${sy(s) + 4}" text-anchor="end">${escapeHtml(format(s, "pct0", lang))}</text>`);
  }
  for (const p of [0, 25, 50, 75, 100]) {
    parts.push(`<text class="tick" x="${sx(p)}" y="${M.top + h + 16}" text-anchor="${p === 0 ? "start" : p === 100 ? "end" : "middle"}">${escapeHtml(format(p, "pctpt", lang))}</text>`);
  }
  parts.push(`<text class="axis-title" x="${M.left + w / 2}" y="${H - 4}" text-anchor="middle">${escapeHtml(labels.x)}</text>`);
  // other betas: thin grey context lines
  for (const b of sim.betas) {
    if (b === beta && b !== main) continue;
    if (b !== main) parts.push(`<path class="other" d="${pathOf(xs, cs.rules[b].share_removed, sx, sy)}"/>`);
  }
  parts.push(`<path class="band" d="${band}"/>`);
  if (main !== beta) {
    parts.push(`<path class="alt" d="${pathOf(xs, cs.rules[beta].share_removed, sx, sy)}"/>`);
  }
  parts.push(`<path class="mean" d="${pathOf(xs, r.share_removed, sx, sy)}"/>`);
  // cursor at the slider value
  const v = r.share_removed[pct];
  const cx = sx(pct), cy = sy(v);
  parts.push(`<line class="cursor" x1="${cx}" x2="${cx}" y1="${M.top}" y2="${M.top + h}"/>`);
  parts.push(`<circle class="dot" cx="${cx}" cy="${cy}" r="5"/>`);
  const lbl = format(v, "pct5", lang);
  const anchor = pct > 70 ? "end" : "start";
  const lx = cx + (anchor === "end" ? -9 : 9);
  parts.push(`<text class="value" x="${lx}" y="${Math.max(M.top + 12, cy - 9)}" text-anchor="${anchor}">${escapeHtml(lbl)}</text>`);

  const title = escapeHtml(labels.title);
  const desc = escapeHtml(labels.desc(format(pct, "pctpt", lang), lbl,
    format(r.share_removed_p5[pct], "pct5", lang), format(r.share_removed_p95[pct], "pct5", lang)));
  return `<svg class="chart band-chart" role="img" aria-labelledby="band-t band-d" width="${width}" height="${H}" viewBox="0 0 ${width} ${H}" xmlns="http://www.w3.org/2000/svg"><title id="band-t">${title}</title><desc id="band-d">${desc}</desc>${parts.join("")}</svg>`;
}

// Visually hidden data table for screen readers (and the no-JS number test).
export function bandTable(data, state, labels, lang = "sv") {
  const rows = [0, 25, 50, 75, 100].map((p) => {
    const s = { ...state, P: p };
    const base = `sim#variants/{V}/cases/{C}/rules/${state.CAP ? "{CAP}" : "{B}"}/`;
    return `<tr><th scope="row">${numberSpan(data, "sim#pct/{P}", "pctpt", s, lang)}</th>` +
      `<td>${numberSpan(data, base + "share_removed/{P}", "pct5", s, lang)}</td>` +
      `<td>${numberSpan(data, base + "share_removed_p5/{P}", "pct5", s, lang)}–${numberSpan(data, base + "share_removed_p95/{P}", "pct5", s, lang)}</td></tr>`;
  });
  return `<table class="vh"><caption>${escapeHtml(labels.title)}</caption><thead><tr><th scope="col">${escapeHtml(labels.th[0])}</th><th scope="col">${escapeHtml(labels.th[1])}</th><th scope="col">${escapeHtml(labels.th[2])}</th></tr></thead><tbody>${rows.join("")}</tbody></table>`;
}
