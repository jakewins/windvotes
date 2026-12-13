// Client: slider, assumptions, chart re-render at real width, parks table.
// The page is fully prerendered; this only makes it interactive.
import { resolve, fillKey, format, medianDiffers } from "./core.js";
import { bandChart, bandTable } from "./charts/band.js";

const cfg = JSON.parse(document.getElementById("page-cfg").textContent);
const lang = cfg.lang;
const state = { ...cfg.state };
const labels = {
  title: cfg.labels.band_title,
  x: cfg.labels.band_x,
  th: cfg.labels.band_th,
  desc: (pct, mean, p5, p95) =>
    cfg.labels.band_desc.replace("{pct}", pct).replace("{mean}", mean).replace("{p5}", p5).replace("{p95}", p95),
};
let data = null;

function updateSpans(root = document) {
  for (const el of root.querySelectorAll("[data-kt]")) {
    const key = fillKey(el.dataset.kt, state);
    el.dataset.k = key;
    el.textContent = format(resolve(data, key), el.dataset.fmt, lang);
  }
  for (const el of root.querySelectorAll(".median-note[data-live]")) {
    el.hidden = !medianDiffers(data, el.dataset.mean, el.dataset.median, state);
  }
}

function renderChart() {
  const box = document.getElementById("band-box");
  const width = Math.min(box.parentElement.clientWidth, 720);
  box.innerHTML = bandChart(data.sim, {
    variant: state.V, caseName: state.C, beta: state.B, main: state.CAP, pct: state.P, width, lang, labels,
  });
  document.getElementById("band-table").innerHTML = bandTable(data, state, labels, lang);
}

function valueText() {
  const v = data.sim.variants[state.V];
  return `${format(state.P, "pctpt", lang)} – ${v.n_parks_at_pct[state.P]} av ${v.n_parks} parker`;
}

let raf = 0;
let liveTimer = 0;
const live = document.getElementById("reactive");

function update() {
  cancelAnimationFrame(raf);
  raf = requestAnimationFrame(() => {
    // the live region is updated only after input pauses (plan M6)
    live.setAttribute("aria-live", "off");
    updateSpans();
    renderChart();
    slider.setAttribute("aria-valuetext", valueText());
    clearTimeout(liveTimer);
    liveTimer = setTimeout(() => {
      live.setAttribute("aria-live", "polite");
      live.innerHTML = live.innerHTML; // re-announce the settled sentence
    }, 400);
  });
}

const slider = document.getElementById("pct");

async function initSlider() {
  const res = await fetch("data/sim.json");
  if (!res.ok) throw new Error(`data/sim.json: ${res.status}`);
  data = { sim: await res.json() };
  slider.setAttribute("aria-valuetext", valueText());
  slider.addEventListener("input", () => { state.P = Number(slider.value); update(); });
  for (const r of document.querySelectorAll('input[name="beta"]')) {
    r.addEventListener("change", () => { state.B = r.value; update(); });
  }
  for (const r of document.querySelectorAll('input[name="case"]')) {
    r.addEventListener("change", () => { state.C = r.value; update(); });
  }
  const uz = document.querySelector('input[name="uz"]');
  uz.addEventListener("change", () => {
    state.V = uz.checked ? cfg.variants.withUncertain : cfg.variants.withoutUncertain;
    update();
  });
  // re-render at the container width (plan H6)
  let t = 0;
  new ResizeObserver(() => { clearTimeout(t); t = setTimeout(renderChart, 150); })
    .observe(document.getElementById("band-box").parentElement);
}

// ---- parks table: sort, filter, show all ------------------------------------------------
function initTable() {
  const table = document.getElementById("park-table");
  const tbody = table.tBodies[0];
  const rows = [...tbody.rows];
  rows.forEach((r, i) => { r.dataset.i = i; });
  const showAll = document.getElementById("show-all");
  showAll.addEventListener("click", () => {
    table.classList.add("show-all");
    showAll.parentElement.hidden = true;
  });
  const filter = document.getElementById("park-filter");
  filter.addEventListener("input", () => {
    const q = filter.value.trim().toLowerCase();
    table.classList.toggle("filtering", q !== "");
    for (const r of rows) r.classList.toggle("hidden", q !== "" && !r.dataset.search.includes(q));
  });
  const ths = [...table.tHead.rows[0].cells];
  ths.forEach((th, col) => {
    if (col === ths.length - 1) return; // source links: not sortable
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = th.textContent;
    th.textContent = "";
    th.appendChild(b);
    b.addEventListener("click", () => {
      const dir = th.getAttribute("aria-sort") === "ascending" ? "descending" : "ascending";
      ths.forEach((h) => h.removeAttribute("aria-sort"));
      th.setAttribute("aria-sort", dir);
      const val = (r) => {
        const c = r.cells[col];
        if (c.dataset.sort !== undefined) return Number(c.dataset.sort);
        const n = Number(c.textContent.replace(/[^\d.,-]/g, "").replace(",", "."));
        return c.classList.contains("num") && Number.isFinite(n) ? n : c.textContent.trim().toLowerCase();
      };
      const sorted = rows.slice().sort((a, b2) => {
        const x = val(a), y = val(b2);
        const c = typeof x === "number" && typeof y === "number" ? x - y : String(x).localeCompare(String(y), "sv");
        return dir === "ascending" ? c : -c;
      });
      sorted.forEach((r, i) => { r.classList.toggle("extra", i >= 10); tbody.appendChild(r); });
    });
  });
}

// open a collapsed section when a link points into it
function openTarget() {
  const el = location.hash && document.getElementById(location.hash.slice(1));
  if (el) for (const d of el.querySelectorAll(":scope > details")) d.open = true;
}
window.addEventListener("hashchange", openTarget);
openTarget();

initTable();
initSlider().catch((e) => {
  console.error(e);
  for (const el of document.querySelectorAll(".slider-block .js-only")) el.hidden = true;
});
