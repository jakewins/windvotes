// Client: slider, chart re-render at real width, parks table.
// The page is fully prerendered; this only makes it interactive. One model (step 15E:
// micro-Euphemia), so the slider (P, % of all refused parks in SE3 and SE4, on sim.pct_grid) and
// the plant toggles (S, steps 16/17: "", "barseback/", "ringhals/" or "barseback_ringhals/", each
// only when sim.json has that block) are the reader state.
import { resolve, fillKey, format, priceFactorOf } from "./core.js";
import { dailyChart } from "./charts/daily.js";

const cfg = JSON.parse(document.getElementById("page-cfg").textContent);
const lang = cfg.lang;
const state = { ...cfg.state };
const labels = cfg.labels;
let data = null;

function updateSpans(root = document) {
  for (const el of root.querySelectorAll("[data-kt]")) {
    const key = fillKey(el.dataset.kt, state);
    el.dataset.k = key;
    el.textContent = format(resolve(data, key), el.dataset.fmt, lang, priceFactorOf(data));
  }
}

// scenario phrases in the copy (data-show-s): shown only in their scenario
function updatePhrases(root = document) {
  for (const el of root.querySelectorAll("[data-show-s]")) el.hidden = el.dataset.showS !== state.S;
}

function renderChart() {
  const box = document.getElementById("daily-box");
  const width = Math.min(box.parentElement.clientWidth, 720);
  box.innerHTML = dailyChart(data.sim, { pct: state.P, scenario: state.S, width, lang, labels, priceFactor: priceFactorOf(data) });
}

function valueText() {
  const b = data.sim.build;
  return `${format(state.P, "pctpt", lang)} – ${b.n_parks_at_pct[state.P]} av ${b.n_parks} parker`;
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
    updatePhrases();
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
  // sim.json drives the chart and the price numbers; household.json the bill line (step 12);
  // display.json the EUR/SEK rate and VAT for kr/kWh incl. VAT (editorial passes 4/5)
  const [sim, household, display] = await Promise.all(["sim", "household", "display"].map(async (f) => {
    const res = await fetch(`data/${f}.json`);
    if (!res.ok) throw new Error(`data/${f}.json: ${res.status}`);
    return res.json();
  }));
  data = { sim, household, display };
  slider.setAttribute("aria-valuetext", valueText());
  // the model grid is in steps of sim.pct_step; snap in case a browser yields an off-grid value
  const snap = (v) => {
    const g = data.sim.pct_grid;
    return g.reduce((a, b) => (Math.abs(b - v) < Math.abs(a - v) ? b : a), g[0]);
  };
  slider.addEventListener("input", () => { state.P = snap(Number(slider.value)); update(); });
  // step 16/17: the plant toggles (Barsebäck, Ringhals 1-2); the prerender is the OFF state.
  // S is the scenario key of the switches that are on ("barseback_ringhals/" for both); a
  // switch is usable only when every scenario it can lead to is in the data
  const sw = [["bb", "barseback"], ["rh", "ringhals"]]
    .map(([id, plant]) => [document.getElementById(id), plant]).filter(([el]) => el);
  const keyOf = (plants) => (plants.length ? plants.join("_") + "/" : "");
  const has = (S) => !S || Boolean(data.sim[S.slice(0, -1)] && data.household[S.slice(0, -1)]);
  const reachable = (plant) => sw.every(([, other]) => other === plant
    || (has(keyOf([plant])) && has(keyOf(sw.map(([, p]) => p).filter((p) => p === plant || p === other)))));
  const onToggle = () => {
    state.S = keyOf(sw.filter(([el]) => el.checked && !el.disabled).map(([, plant]) => plant));
    update();
  };
  for (const [el, plant] of sw) {
    if (!reachable(plant)) {
      el.closest(".toggle").hidden = true;
      el.checked = false;
      continue;
    }
    // prerendered disabled (OFF) until the data are here; a restored checked state is honoured
    el.addEventListener("change", onToggle);
    el.disabled = false;
  }
  if (sw.some(([el]) => el.checked && !el.disabled)) onToggle();
  // re-render at the container width (plan H6)
  let t = 0;
  new ResizeObserver(() => { clearTimeout(t); t = setTimeout(renderChart, 150); })
    .observe(document.getElementById("daily-box").parentElement);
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
