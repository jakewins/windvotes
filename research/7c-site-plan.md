# 7c — Site scaffolding plan

Agent: 7c-plan, 2026-12-13. Status: **reviewed** (agent 7c-review, 2026-12-13,
`research/review-7c-plan.md`). The review edits are applied in place, and the "Review changes"
section at the end lists them. Builds on `research/7a-explainers.md` and
`research/7b-argument-path.md`. Section 0 lists where it departs from them.

## 0. Narrative changes since 7b (binding for 7d)

- **Step 1.** SE4 is more than €10 above SE3 in ~91 % of QHs (5582/6148, Oct 12–Dec 14). SE4
  matches the continent in only ~28 % of QHs (`coupled_to_continent` 27.5 %). So drop the
  "SE4 pays the German price" story.
- **Step 2.** New framing: *SE4 sits between SE3 and the continent because the lines from
  the north are full.* "Full kabel" is still fine as a phrase. Don't say SE4 "takes the
  German price".
- **Step 3.** New framing: *local production pulls SE4 toward SE3, steadily: about €3/MWh
  per 100 MW* (β = 0.0285 €/MWh per MW, 95 % CI 0.020–0.040, review-5 B2). There is no
  threshold and no "X GW would have been enough" line. Remove `headroom_mw`, "behövdes"
  and the ×0.7/×1.3 sweep everywhere.
- **Guardrails.** Never call any number "a floor" or "minst". The **headline** uses
  β = 0.020 with variant `excl_uncertain_zone` (which drops Aurora and Stora Middelgrund).
  Wording: "med den lägre skattningen av effekten, ungefär X %". Use "försiktigt räknat" only
  for the non-extrapolating `0.020_cap` figure, if step 6 provides it (review H1). The
  central β and variant `all` are shown as alternatives, not as the headline.
- **Extrapolation.** β was measured over 0–2.5 GW of SE4 wind, and the counted fleet goes
  beyond that in most QHs. At high pct the SE3 floor makes β nearly irrelevant, so the result
  rests on the linear extrapolation.
  - The hero sentence itself carries the extrapolation, through the capped figure or
    `share_qh_beyond_observed`. It does not wait until below the slider.
  - Step 6's field counts the *added MW alone* beyond 2.5 GW. Word it exactly that way:
    "tillskottet ensamt var större än den största vindmängd vi har sett effekten av".
- **Mechanism wording (review M12).** "Ledningarna norrifrån går för fullt" is OK. Never write
  "kabeln mellan SE3 och SE4 är full": the binding constraints are SE3-internal and Småland
  lines (review-5 B4).
- **No "every day" claims (review B1).** 2026-10-24 had 0 expensive QHs.

## 1. Framework: Eleventy 3 + vanilla ES modules (no client bundler)

- Eleventy reads JSON at build time (`_data`), so every number and every default chart is
  **prerendered** into static HTML/SVG, and the core story works without JS.
- Charts are pure functions `(data, opts) → svgString`. The same module runs in Eleventy
  shortcodes (Node) and in the browser on slider input, so there is no duplicate logic.
- The output is plain static files for GitHub Pages. There is one dev dependency
  (`@11ty/eleventy`), no framework runtime, and an estimated JS payload under 25 KB.
- `sv` at `/` and `en` at `/en/` come from one template plus string tables. That is easy for
  an agent to build and for a human to edit.
- Rejected:
  - **Astro.** It works, but it is heavier than we need.
  - **Observable Framework.** Its runtime is large and i18n is awkward.
  - **Vite+vanilla.** No prerender.
  - **Plain HTML.** The numbers would be hand-copied and would drift.

## 2. Data contract

The site reads **only** `site/data/*.json`. All of it is written by
`tools/export-site-data` (a uv workspace member). It is committed so that reviewers see the
number diffs. Numbers are rounded in the export (prices 1 dp, MW 0 dp, shares 3 dp).

CI does **not** re-run the export (review H7): `data/raw/` is gitignored, and the basemap
inputs live there. Instead:
- CI checks `site/data/manifest.json`. Every listed input that is committed must match its
  recorded sha256, and the recorded commit must be an ancestor of HEAD.
- The full `export → git diff --exit-code site/data` runs locally as `npm run check:data`.
- `basemap.svg` is generated only by `export-site-data --basemap` and committed.

### 2.1 `sim.json` — site-facing shape, **built by the export** from `data/sim/site.json`

`sim.json` is **not a copy** of step 6's file (review B2). Its shape is below. The export maps
step 6's keys explicitly and hard-fails if any source key is missing. If step 6 changes, fix
the mapping in the export, never in the site JS.

```jsonc
{
  "schema_version": 1, "provisional": false,             // ← site.provisional
  "period": {"start_utc": "…", "end_utc": "…", "n_qh": 6148},   // ← baseline.period_*_utc, n_qh
  "expensive_threshold_eur_mwh": 10,                     // ← expensive_spread_eur_mwh
  "k_draws": 500, "observed_se4_wind_max_mw": 2500,      // ← same names
  "pct": [0, 1, …, 100],                                 // ← pct (length P)
  "betas": ["0.020", "0.0285", "0.040"],                 // export config; must exist in rules
  "beta_cautious": "0.020",                              // ← cautious_beta
  "beta_central": "0.0285",                              // export config
  "headline": {"variant": "excl_uncertain_zone", "beta": "0.020",
               "cap_rule": "0.020_cap" | null},          // null until step 6 adds it (review H1)
  "baseline": {"n_expensive_qh": 5582, "share_expensive_qh": 0.908,   // ← baseline.n_expensive, share_expensive
               "mean_price_se4_eur_mwh": …, "mean_price_se3_eur_mwh": …,  // ← mean_price_se4/se3
               "mean_spread_eur_mwh": …},                // ← mean_spread
  "variants": { "<variant>": {
      "n_parks": …, "total_gw": …,                       // ← same names
      "n_parks_at_pct": [P], "mean_gw": [P],             // ← same names (nameplate of the drawn subsets)
      "mean_added_mw": [P],                              // ← same; beta-independent
      "share_qh_beyond_observed": [P],                   // ← same; beta-independent, ADDED MW ALONE > 2.5 GW
      "share_qh_total_beyond_observed": [P] | null,      // ← if step 6 adds it (proxy + added > 2.5 GW)
      "rules": { "<beta>|binary|0.020_cap": {            // binary_step5 is DROPPED (rejected method)
          "share_removed": [P], "share_removed_p5": [P], "share_removed_p95": [P],
          "mean_price_se4": [P], "mean_price_se4_p5": [P], "mean_price_se4_p95": [P] }}}},
  "threshold_table": [ {"threshold_eur_mwh": 5|10|20, "share_expensive_qh": …,
                        "removed_pct50": … | null, "removed_pct100": …} ]   // review M7
}
```

`threshold_table` is a static table for "Så räknade vi", using the headline variant and the
cautious β. Preferred source: step 6 `--thresholds 5,10,20`. Fallback: the export imports
`reduction()` from `simulate_parks_built` (no re-implementation) and computes only pct = 100,
which is deterministic.

### 2.2 `market.json` — baseline stats for steps 1–2 (from `data/market/headroom.pqt`, `prices.pqt`)

```jsonc
{ "period": {...},
  "classes": {   // mutually exclusive, each a share of all QHs; sums to 1 (test it)
    "both_equal": 0.029, "continent_only": 0.246, "se3_only": 0.006, "between": 0.719 },
  "share_same_as_continent": 0.275,   // = both_equal + continent_only; step 5 coupled_to_continent (DK2/DE/LT, PL excluded)
  "share_expensive_qh": 0.908, "n_days": 64, "n_days_without_expensive": 1,
  "heat": { "dates": ["2026-10-12", …], "hours": 24,            // Europe/Stockholm local clock hours (review M2)
            "spread_class": "…"   // one digit per cell, row-major date×hour, hourly MEAN spread:
                                  // 0 = ≤10 (not expensive), 1 = 10–50, 2 = 50–100, 3 = >100 €/MWh, "-" = no data
} }
```

- The heatmap cell is the hourly mean of the QHs in that local clock hour. On the DST day
  (2026-10-25), hour 02 averages 8 QHs.
- The heatmap starts at the first day with data. Missing days are not drawn as hatched rows;
  the caption states the date range.
- Never say "CET" on the page. Say "svensk tid".

### 2.3 `strip.json` — slider recolouring (lazy-loaded on first slider input)

From `data/sim/pct_NNN.pqt` (`share_draws_expensive`). There is one string per
variant × beta × pct in {0, 10, …, 100}. Each string has one char per date×hour cell: `0`–`9`
is round(9 × mean over the hour's QHs of `share_draws_expensive`), and `-` means missing.
This comes to about 66 strings × 1.5 k chars ≈ 100 KB raw, ~25 KB gzipped.

The pct = 0 string, d₀, is the baseline share of the hour's QHs that are expensive (review M3).
A cell at slider value p is drawn as:
- `--se4` for d_p/9 (still expensive),
- `--wind` for (d₀ − d_p)/9 (removed),
- `--muted` for the rest.

Draw it as a 3-segment mini-bar, or as the mixed fill.

```jsonc
{ "pct": [0,10,…,100], "cells": {"<variant>": {"<beta>": ["…", …]}} }
```

### 2.4 `example-day.json` — one local (Europe/Stockholm) day

There is **no hard-coded default** (review B3: the old default 2026-12-12 did not satisfy the
old rule, which picks 2026-12-10, and that rule was itself limited to 8 December days).

**Pick rule:**
1. For **every** study day (Europe/Stockholm), compute the share of that day's expensive QHs
   removed at 100 % built, using the headline variant and β (deterministic).
2. Pick the day closest to the **median** of those daily shares. On a tie, take the day with
   more baseline expensive QHs.
3. Days with fewer than 24 expensive QHs are excluded from the pick, but they are kept in
   the rank strip.

`--example-day` overrides the rule. The export then sets `rule = "manual"`, and the page says
"vald för hand".

The page shows `daily_share_removed` as a dot strip with the chosen day highlighted ("en typisk
dag: hälften av dagarna såg bättre ut, hälften sämre").

```jsonc
{ "date_local": "…", "rule": "median_daily_removed" | "manual", "reason_sv": "…", "reason_en": "…",
  "start_utc": "…", "step_s": 900, "n": 96,
  "price_eur_mwh": {"se3": [n], "se4": [n], "dk2": [n], "de_lu": [n]},
  "net_import_se4_mw": [n],
  "refused_mw": {"<variant>": {"onshore": [n], "offshore": [n]}},     // 100 % built
  "spread_new_eur_mwh": {"<variant>": {"<beta>": [n]}},              // 100 % built, deterministic
  "daily_share_removed": {"dates": [D], "values": [D]},             // headline variant/beta, all days
  "summary": {"mean_se4": …, "mean_se3": …, "n_expensive": …,
              "n_expensive_100pct": {"<variant>": {"<beta>": …}}} }
```

`se4_wind_actual_mw` is dropped: it forced the December-only restriction, and no step needs it.
**Before deploy (review M8):** the raw Nord Pool price arrays are redistribution. Clear the
terms or switch the source before publishing.

### 2.5 `wind-spread.json` — step 3 (from `headroom_alt.pqt` `se4_wind_proxy_mw` + `headroom.pqt`)

```jsonc
{ "bins": [{"lo_mw": 0, "hi_mw": 500, "n_qh": 2350, "median_spread": 91, "p25": …, "p75": …,
            "share_expensive": 0.93, "share_equal_se3": 0.017}, …],   // edges as review-5 B1
  "beta": {"central": 0.0285, "ci95": [0.020, 0.040], "per_100mw_eur": 2.85},
  "observed_se4_wind_max_mw": 2500,      // ← sim.json, ONE constant site-wide (review M11)
  "bins_are": "raw" | "partial_residual",
  "method_sv": "…", "method_en": "…" }
```

Recompute the bins from data. Fail the export if raw bins differ from review-5 B1 by more than
1 QH or €1.

**Review H2:** raw bins are confounded by German wind (DE wind rises from about 10 to 38 GW
across them). The chart's **claim is the β line with its CI band**. The bins are faint context,
captioned "rådata – när det blåser i SE4 blåser det ofta i Tyskland också; linjen är skattad med
hänsyn till det". If `calibrate-headroom` can emit partial-residual bins, use those, with
`bins_are = "partial_residual"`.

### 2.6 `parks.json` — map and list

The source is `data/wind-parks/*.toml`. Until 2b is complete, fall back to INDEX.md rows and
set `provisional: true` per park. `mean_mw_q4` comes from `data/vetoed-production-parks.csv`.

```jsonc
{ "provisional": true,
  "totals": {"rows": 61, "counted": 53, "turbines_counted": 1945,
             "gw_counted": …, "gw_counted_excl_uncertain_zone": …,
             "by_refuser": {"municipality": {"n": …, "turbines": …, "gw": …}, "state": {…}, "court_county": {…}}},
  "parks": [{ "slug": "triton", "name": "Triton", "kind": "offshore", "kommun": "Ystad", "lan": "Skåne",
    "lat": 55.15, "lon": 13.8, "precision_km": 10, "x": 312.4, "y": 401.2,   // SVG coords, projected in export
    "mw": 1400, "mw_is_estimate": false, "turbines": 129,
    "refused_by": "government", "refuser_group": "state",   // municipality | state | court_county | unknown
    "decision_body": "…", "year": 2024, "grounds": "defence", "stage": "application",
    "counted": true, "site_group": "south-skane-eez", "uncertain_zone": false,
    "mean_mw_q4": 584, "source_url": "…", "source_title": "…",
    "toml_url": "https://github.com/<owner>/windvotes/blob/main/data/wind-parks/triton.toml" }] }
```

### 2.7 `basemap.svg` — static map of southern Sweden (no tiles, no map library)

The export draws it with shapely, using an equirectangular projection scaled by cos(56.5°)
over lon 11.0–18.0 and lat 54.6–58.0, in a 600×560 viewBox.

- **Land.** Natural Earth 1:10m countries (public domain): SE, DK and DE coast, Bornholm, Öland.
- **Län.** Natural Earth admin-1 boundaries.
- **SE4 outline (review M4).**
  - **Not** electricitymaps-contrib: it is AGPL-3.0 (checked 2026-12-13) and its geometries
    have mixed provenance.
  - Union the kommun polygons from Lantmäteriet's open administrative-boundary data, which
    is published as CC0. Verify the licence at download and record the URL and licence in
    `tools/export-site-data/README.md`.
  - The kommuner are listed in `tools/export-site-data/se4_kommuner.csv` (`kommun, kod,
    split, source`). Kommuner the border cuts through (Gislaved, Gnosjö, Sävsjö, Vetlanda,
    per 2a) have `split = true` and are assigned by the majority of their VBK SE4 projects.
  - Draw the SE4 border as a **dashed** line, captioned "gränsen är ungefärlig; parkernas
    elområde kommer från Länsstyrelsens Vindbrukskollen, inte från kartan".
  - **Fallback** if the licence check fails: no SE4 polygon, only län outlines and a text
    label.
- **Labels.** SE3, SE4, DK2, DE, and the larger towns.

The file is simplified to under 60 KB and inlined into the HTML. It is generated once with
`--basemap` (inputs live in gitignored `data/raw/`) and committed. CI never regenerates it.

### 2.8 Downloads (served as-is)

- `downloads/parks.csv`
- `downloads/sim-summary.csv` (variant, beta, pct, mean, p5, p95, price, gw)
- `downloads/example-day.csv`: **derived columns only** (refused MW, spread change) until the
  Nord Pool terms are cleared. Raw prices link to the source (review M8).

Each is linked from the "Källa / Ladda ner" strip under its chart.

### Export script

```
uv run --package export-site-data export-site-data [--example-day YYYY-MM-DD] [--allow-provisional]
```

The script is `tools/export-site-data/export_site_data.py` (polars, shapely, tomllib). Its
dependencies are `polars`, `pyarrow` and `shapely`. It writes the files above plus
`site/data/manifest.json`, which records each input file's path and sha256 and the git
commit. Without `--allow-provisional` it refuses to build if `sim.json` or `parks.json` is
provisional, so a provisional build can't ship by accident.

`repo_url` and `path_prefix` live in one `site/site.config.json`, which both the export (for
`toml_url`) and Eleventy read (review L2).

## 3. Page structure (single page; result first; one idea per section)

Rewritten by the 7c review (H3, H4). The result goes in the hero, and the guess mechanic is
**cut from the MVP**. Four sections are open by default, with about 600 words of prose.
Everything else is collapsed in `<details>`.

Every number is a `<span data-k="file#json.path" data-fmt="pct0">`. It is prerendered and then
tested (§5). This includes the constants in the copy: β per 100 MW, 2.5 GW, €10, the dates,
and the park counts. Each figure ends with a **source strip**: "Källa: Nord Pool day-ahead,
{period} · Ladda ner · Så räknade vi ↓".

| # | Section (sv heading) | Open? | Visual | Data |
|---|---|---|---|---|
| 0 | Hero: "Dyrare än SE3 i 9 av 10 kvartar" | open | Result sentence, big number, slider (prerendered at 50 %), "{n} av {N} parker, i snitt {gw} GW", band chart (§4.6). "Ändra antaganden" is collapsed inside the hero: a β radio (lägre 0,020 / central 0,0285 / högre 0,040) and the checkbox "räkna med Aurora och Stora Middelgrund". | sim, strip |
| 1 | Dyrare än SE3 | open | Heatmap (§4.1) with a "Faktiskt / Med {pct} % byggda" toggle synced to the slider, plus one "mittemellan" sentence (no class bar). | market, strip |
| 2 | Egen el drar mot SE3 | open | β line with CI over the faint raw bins, and an observed-range marker (§4.3). | wind-spread |
| 3 | De stoppade parkerna | open | Map plus a table (10 rows + "Visa alla {n}"), and totals with and without the uncertain-zone parks (§4.4). | parks, basemap |
| 4 | En typisk dag | collapsed | One 2-panel figure: prices, then refused MW + spread before/after at 100 % built. Plus the rank dot strip (§4.5). | example-day |
| 5 | Invändningar | collapsed | Q&A `<details>` list | static copy |
| 6 | Så räknade vi | collapsed | Plain method and extrapolation. The threshold table (5/10/20 €, static). The binary cross-check number. The caveats from TASK.md. The weather-forecast tail. Links to repo files, data, and the SVT primer. | sim.threshold_table, manifest |
| 7 | Footer | — | Repo, licence, contact, sv/en toggle (with hreflang), data date | manifest |

**Above the fold at 360×640:** H1, the result sentence, the big number and the slider. The
band chart comes right after. Time to payoff is about 10 s. The open evidence chain takes
about 2 min, and the page takes 6–8 min with every section expanded.

**Build phasing (review L9):**
- **7d-1:** the export, hero/slider/band, the parks table, no-JS, and tests. This alone is a
  shippable page.
- **7d-2:** the heatmap with the strip, the bins, the map, the example day, en, and CI.

**Copy placeholders (sv; translate to en in `strings/en.json`):**

- **Hero sentence, with the cap rule:** "Om hälften av de stoppade parkerna hade byggts, hade
  ungefär **{cap} %** av de dyra kvartarna i SE4 inte varit dyra, om effekten slutar vid den
  största vindmängd vi har kunnat mäta. Om den fortsätter lika: **{mean} %**. Räknat med den
  lägre skattningen av effekten, som om parkerna fanns, med vädret och priserna
  {period_from}–{period_to}."
- **Hero sentence, without the cap rule:** "… hade ungefär **{mean} %** av de dyra kvartarna
  i SE4 inte varit dyra, räknat med den lägre skattningen av effekten. I {beyond} av kvartarna
  var tillskottet ensamt större än den största vindmängd vi har sett effekten av, så siffran
  bygger på att sambandet håller även där."
- **S0 reactive (under the slider):** "Om **{pct} %** av de stoppade parkerna hade byggts
  ({n} av {N}, i snitt {gw} GW), hade **{mean} %** av de dyra kvartarna inte varit dyra.
  Beroende på vilka parker som byggts: {p5}–{p95} %. Med den centrala skattningen: {mean_central} %."
- **S0 mean price line:** "Medelpris SE4: {price0} → {priceP} €/MWh (SE3: {se3}, oförändrat
  i modellen)."
- **S1:** "Mellan {period_from} och {period_to} var elen i SE4 mer än {thr} €/MWh dyrare än i SE3
  under {share_expensive} av alla kvartar. SE3 och SE4 påverkas av samma gaspris i Europa, så
  skillnaden uppstår i elnätet i södra Sverige. SE4 ligger oftast mittemellan: bara i
  {same_as_continent} av kvartarna hade SE4 samma pris som Danmark, Tyskland eller Litauen.
  Ledningarna norrifrån går för fullt, så resten köps söderifrån."
- **S2:** "När SE4 själv producerade mer el sjönk skillnaden mot SE3. Det skedde jämnt, inte
  i ett hopp: ungefär {per100} €/MWh per 100 MW vindkraft (osäkerhet: {lo}–{hi} €). Det är ett
  samband i data, inte ett experiment. Vi har bara sett upp till cirka {observed} GW vind i SE4."
- **S3:** the totals sentence as in 7b, with {gw_counted} (headline variant) and "{gw_all} GW
  om man räknar med två parker där det är osäkert om de hade anslutits i SE4". Say
  "stoppades" or "fick nej", never "veto" for government refusals.
- **S4:** "Den {date} (en typisk dag: hälften av dagarna såg bättre ut, hälften sämre) hade
  de stoppade parkerna, om alla utom de två osäkra byggts, producerat {mean_gw} GW i snitt.
  Skillnaden mot SE3 hade krympt från {spread} till {spread_new} €/MWh."

**Invändningar** (each one an honest answer, conceding where it applies):

- Det är gaspriset.
- Bygg ledningar i stället (yes, that works too).
- De hade inte varit byggda 2026.
- Ni har valt parkerna. Answer: the draws are random, but from a list we compiled. The list
  is open, and every park links to its source.
- Det blåser inte när det är dyrt (QH-level wind).
- Fler vindkraftverk sänker även SE3/DE-priset (second-order effects; SE3 is held fixed).
- Effekten är uppmätt under 2,5 GW (extrapolation; the cap figure).
- **SE4 hade inte kunnat ta emot 5–10 GW extra** (grid connection, local network,
  curtailment). Concede: the model assumes it could. That is why we show the capped figure.
- **Det är ett samband, inte ett experiment** (β is a regression with controls; DK2 wind is
  not controlled, and the direction of that bias is unknown).
- Vetot hade goda skäl (we don't judge them).

**Predict-then-reveal: cut from the MVP** (review H3).
- It sat behind 5 sections, withheld the result from the hero, and defaulted to 0, which a
  hostile reader reads as anchoring.
- v2 option: an optional "Gissa först" link in the hero. It must never hide the number from
  readers who skip it.

## 4. Visual and interaction spec

**Palette.** Okabe-Ito based, CVD-safe, defined as CSS tokens with a dark-mode override via
`prefers-color-scheme`.

| token | light | dark | use |
|---|---|---|---|
| `--se4` | #D55E00 | #F0884A | SE4, "dyr kvart" |
| `--se3` | #0072B2 | #56B4E9 | SE3 |
| `--cont` | #6B6B6B | #A0A0A0 | DK2/DE (dashed) |
| `--wind` | #009E73 | #3CC9A0 | refused production, "försvunnen dyr kvart" |
| `--muted` | #E6E6E6 | #2E2E2E | not expensive / grid |
| heat 0–3 | #F2F2F2, #F8B98B, #E8833F, #B34700 | 7d sets explicit hex; adjacent classes ≥ 3:1 on #1B1B1B (review L3) | spread classes (≤10 / 10–50 / 50–100 / >100) |

Text contrast is at least 4.5:1. Chart text uses `currentColor`. Never encode by colour
alone: lines get direct labels, and SE3 vs SE4 also differ in stroke width (SE4 3 px).

**Charts.** All are inline SVG. Each has `role="img"`, a `<title>` and a `<desc>` with the key
number, plus a visually hidden data table.

**Chart width (review H6).** Chart functions take `opts.width` and lay out text in real px.
- The build prerenders at width 360 (mobile-first).
- The client re-renders at the container width on load and on resize (ResizeObserver,
  debounced 150 ms).
- Without JS, figures keep `max-width: 540px`, so the 360-unit text never shrinks below
  about 12 px.
- Do not rely on `viewBox` scaling for text-bearing charts.

1. **Heatmap.**
   - y = date: the first day with data at the top, one row per day, 4 px rows on mobile and
     6 px at ≥640. There are no hatched missing rows; the caption gives the range.
   - x = hour 00–23, svensk tid. Month ticks on y.
   - It carries a legend, since the colour classes have no direct labels.
   - With the "Med {pct} % byggda" toggle, cells use 3 colours: still expensive (`--se4`),
     removed (`--wind`), not expensive (`--muted`), mixed per §2.3 using d₀ and d_p.
2. **Price lines** (inside the collapsed S4 "En typisk dag"). x = 00–24 svensk tid, y = €/MWh
   from 0. SE4, SE3, DK2 and DE are labelled at the right end. A shaded band between SE3 and
   SE4 is labelled "skillnaden". The class bar is dropped (review M1).
3. **Effect chart** (review H2).
   - Foreground: the β line with its CI band, drawn as the drop in spread vs added SE4 wind,
     and annotated "≈ {per100} €/MWh per 100 MW".
   - Background, faint: the raw median-spread bins with p25–p75 whiskers, captioned as raw
     and confounded.
   - A dashed line at 10 €/MWh, labelled "gräns för dyr".
   - A shaded marker at `observed_se4_wind_max_mw`: "hit har vi mätt".
4. **Map.** The basemap SVG plus circles, area ∝ MW (√ scale). MW-unknown parks get a fixed
   small dot with a "?" in the list. Fill = refuser group (municipality `--se4`, state
   `--se3`, court/county `--cont`). Uncounted parks are a hollow ring. Uncertain-zone parks
   have a dashed ring.
   - **Tap/click** selects the **nearest park within 22 px** of the pointer, so small
     clustered dots still work. It fills a details card *below* the map (name, kommun, MW,
     refuser, year, grounds, source link, TOML link). There are no hover-only tooltips.
   - **Keyboard and screen readers use the table, not the SVG** (review M5). The circles are
     `aria-hidden` and not focusable. Selecting a table row highlights its dot and fills the
     card.
   - **List.** A `<table>` of all parks (prerendered, sortable by column buttons) with a
     "Sök kommun/park" filter input (JS only). Show the first 10 rows, then a "Visa alla {n}"
     button. Without JS, all rows are shown.
5. **Example day** (collapsed S4; one figure with 3 panels sharing x).
   - Prices.
   - Stacked area of onshore and offshore refused MW (`--wind`, two tints), with a band at
     0–`observed_se4_wind_max_mw` labelled "hit har vi mätt effekten".
   - Spread actual (`--se4`) vs "med parkerna, alla utom de två osäkra" (`--wind` line, β-CI
     band), and the 10 € line.
   - Under the figure: a 1-row dot strip of `daily_share_removed`, with the chosen day ringed.
6. **Slider result.**
   - **Slider.** Native `<input type=range>` 0–100, step 1, with tick labels at 0/25/50/75/100
     and a 44 px touch target.
   - **ARIA (review M6).** `aria-valuetext="{pct} % – {n} av {N} parker"`. The reactive
     sentence lives in an `aria-live="polite"` region, updated 400 ms after input stops.
   - **Big number.** The mean, with p5–p95 in smaller text labelled "beroende på vilka
     parker". All numbers in the slider block are rounded to the nearest 5 % by the same
     formatter (review L6). If `cap_rule` exists, the capped value is shown as the second
     big number.
   - **Band chart.** x = % built, y = % expensive QH removed. It draws:
     - the p5–p95 band and mean line for the selected β/variant,
     - the other βs as thin grey lines,
     - the cap rule as a dashed line, if present,
     - a vertical cursor at the slider value.

     There is no guess marker (the guess is cut).
   - **Updates.** The SVG is rebuilt on `input`, throttled with rAF. Heatmap colours update
     to the nearest 10 % step, lazy-loading `strip.json` on first use.

**Layout.** Mobile-first, single column with a 16 px gutter. Text max 40rem, figures max
56rem. Breakpoints at 640 px (larger cells and labels) and 1024 px (map and list side by
side). There is no scrollytelling, sticky graphics or scrolljacking. The system font stack
needs no web fonts. Formatting uses `Intl.NumberFormat(lang)` (sv: `91 %`, decimal comma),
on the server and in the client alike.

## 5. Repo layout, build, deploy, tests

```
site/
  package.json            # devDeps: @11ty/eleventy; scripts: build, serve, test
  eleventy.config.js      # pathPrefix "/windvotes/", passthrough data/, js/, css/
  data/                   # GENERATED by export-site-data, committed
  src/
    _data/site.js         # loads ../data/*.json
    _data/strings.js      # loads strings/{sv,en}.json
    _includes/base.njk, sections/s0-hero.njk … s7-footer.njk
    index.njk  en/index.njk   # lang = sv / en, same sections
    strings/sv.json en.json
    js/main.js format.js slider.js map.js
    js/charts/heatmap.js effect.js day.js band.js   # pure (data, {width,…}) → svg string
    css/site.css
  site.config.json        # repo_url, path_prefix (read by export and Eleventy)
  tests/check-numbers.mjs  no-js.mjs
tools/export-site-data/ (pyproject.toml, export_site_data.py, se4_kommuner.csv, README.md)
.github/workflows/pages.yml
```

**Commands.**

```
uv run --package export-site-data export-site-data
cd site && npm ci && npm run build     # → site/_site (gitignored)
npm run serve                          # local preview
npm test                               # check-numbers + no-js on _site
npm run check:data                     # local only: re-run export, git diff --exit-code site/data
```

**Deploy.** `pages.yml` runs on push to `main`, in this order:
1. `node tests/check-manifest.mjs`: the sha256 of each committed input matches
   `manifest.json`. There is no Python in CI (review H7).
2. Node 22 `npm ci && npm run build && npm test`.
3. `actions/upload-pages-artifact` (`site/_site`), then `actions/deploy-pages`.

**Blocking before going public (review M8):** resolve the Nord Pool redistribution question.
The example-day JSON holds raw prices. Until the terms are cleared, downloads hold derived
columns only.

**Test checklist.**

- [ ] `check-numbers.mjs`: for every `[data-k]` in both languages, resolve the key in
      `site/data`, format it with `data-fmt`, and compare it to the text. Fail on mismatch or
      an unknown key. There must be no bare digits in copy outside `data-k`, apart from
      whitelisted years and dates. Normalise U+00A0/U+202F spaces and the U+2212 minus that
      `Intl` emits for sv (review L1).
- [ ] `sim.json` at the headline β/variant: the 100 % mean is > 0, and the prerendered 50 %
      value matches.
- [ ] `market.json` classes sum to 1 ± 0.001. No copy says "varje dag" unless
      `n_days_without_expensive == 0` (review B1).
- [ ] `example-day.json` `rule` is `median_daily_removed`, or the page shows "vald för hand".
- [ ] `no-js.mjs`: the built HTML contains all 5 SVG figures (band, heatmap, effect, map, day),
      the parks table with all rows,
      the headline numbers, and no `undefined` or `NaN`.
- [ ] Manual: with JS disabled, the page still reads top to bottom.
- [ ] Lighthouse (mobile): performance ≥ 90 and accessibility ≥ 95. Total transfer < 300 KB
      before `strip.json`.
- [ ] Accessibility: axe has no serious issues; the slider and map work by keyboard; visible
      focus; `lang` attributes; check at 200 % zoom; contrast in light and dark.
- [ ] 360 px width with no horizontal scroll; tap targets ≥ 44 px.
- [ ] Swedish copy is proofread by a native speaker. Check terms against SVT (kvart, elområde,
      full kabel). No "minst", "golv", "billigare än SE3" or SEK-per-household figures.
- [ ] Every figure has a source strip, and every download link resolves.
- [ ] en page parity: the same `data-k` set as sv.

## 6. Open questions (answered by the 7c review)

1. **`share_qh_beyond_observed`.** Step 6 already emits it per variant (lead decision). The
   export computes the `strip.json` hourly aggregates from `pct_*.pqt`.
   - Request to step 6: also emit `share_qh_total_beyond_observed` (proxy + added > 2.5 GW)
     and a `0.020_cap` rule.
2. **Threshold.** A static table (lead decision), in `sim.json.threshold_table` (§2.1).
3. **SE4 polygon.** Not electricitymaps (AGPL-3.0). Use a Lantmäteriet CC0 kommun union,
   with the fallback in §2.7.
4. **Example day.** The old rule was not fair and was not followed. It is replaced by the
   median-outcome rule with a visible rank strip (§2.4).

Still open:
- The Nord Pool terms (lead).
- Partial-residual bins from `calibrate-headroom` (optional).
- Whether step 6 adds `0.020_cap`.

## Review changes

These were applied by agent 7c-review on 2026-12-13. Finding numbers refer to
`research/review-7c-plan.md`.

- **B1.** Dropped the hero claim "varje dag i höstas", which was false: 2026-10-24 had 0
  expensive QHs. The new H1 is "Dyrare än SE3 i 9 av 10 kvartar". A test now blocks
  "every day" copy (§0, §3, §5).
- **B2.** §2.1 is now the site-facing shape *built* by the export, with a key-by-key mapping
  from step 6's actual `site.json`.
  - `share_qh_beyond_observed` and `mean_added_mw` are per variant.
  - `binary_step5` is dropped.
  - `threshold_table` is added.
- **B3.** New example-day rule: median daily share removed over all days, plus a visible rank
  strip. There is no hard-coded 2026-12-12, and actual SE4 wind is no longer used (§2.4).
- **H1.** The hero carries the extrapolation. "Försiktigt" is reserved for the capped rule.
  Step 6 is asked for `0.020_cap` and `share_qh_total_beyond_observed` (§0, §2.1, §3).
- **H2.** The effect chart's claim is now the β line with its CI. The raw bins are faint
  context with a confounding caption (§2.5, §4.3).
- **H3/H4.** The result goes in the hero and the guess mechanic is cut. There are 4 open
  sections and 3 collapsed, about 600 words, and payoff takes about 10 s (§3).
- **H5.** The reactive sentence shows {n} of {N} parks and the mean GW. The p5–p95 range is
  labelled as park-draw variance, and the central β is a separate line (§3, §4.6).
- **H6.** Charts render at real width: 360 prerendered, re-rendered at the container width on
  the client (§4).
- **H7.** CI checks the manifest hashes instead of re-running the export. The basemap is
  generated once (§2, §2.7, §5).
- **M1.** The class bar is dropped, along with its 103 % copy (§2.2, §3).
- **M2.** The heatmap uses Europe/Stockholm time, 4 classes (≤10 merged), no hatched rows
  (§2.2, §4.1).
- **M3.** Fixed the strip recolour using the pct = 0 baseline string (§2.3).
- **M4.** No electricitymaps geometry (AGPL-3.0). Use a Lantmäteriet CC0 kommun union, with
  split kommuner flagged and a fallback (§2.7).
- **M5.** Map taps go to the nearest park. The table is the keyboard interface, and it shows
  10 rows plus "Visa alla" (§4.4).
- **M6.** Short `aria-valuetext`, plus a debounced live region (§4.6).
- **M7.** The threshold table now has a defined data source (§2.1).
- **M8.** Downloads hold only derived data until the Nord Pool terms are cleared. This blocks
  deploy (§2.4, §2.8, §5).
- **M9.** Added the objections "SE4 hade inte kunnat ta emot 5–10 GW" and "samband, inte
  experiment" (§3).
- **M10.** Dates are explicit, through `data-k`, instead of "i höstas" (§3).
- **M11.** One observed-range constant, `observed_se4_wind_max_mw` (§2.5).
- **M12.** Mechanism wording rules (§0, §3).
- **L1–L9.** `Intl` normalisation in tests, `site.config.json`, explicit dark heat hex,
  example-day labelling, consistent GW variant, 5 % rounding, hreflang, the forecast-tail
  note, and 7d-1/7d-2 phasing.
