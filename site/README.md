# site/ — the windvotes page (step 7d-1, refocused on prices in step 7e)

A single static Swedish page built with Eleventy 3 and plain ES modules. The plan is
`research/7c-site-plan.md` (its "Review changes" section is binding). This is the 7d-1 scope:
the hero with the slider and chart, the coupling and effect text, the parks table,
objections, method, the no-JS fallback, and tests. The heatmap, effect chart, map, example
day, English page and CI deploy are 7d-2.

Nothing is deployed. `_site/` is a local build only.

## Build

Requires Node ≥ 22 (tested with 24.21 / npm 11.19) and uv.

    # from the repo root: data -> site/data -> site/_site
    export UV_CACHE_DIR=$TMPDIR/uv-cache
    uv run --package export-site-data export-site-data && cd site && npm run build

    cd site
    npm ci            # first time (lockfile: package-lock.json; one dev dependency)
    npm test          # check-numbers + no-js + client-smoke, on _site/
    npm run serve     # local preview at http://localhost:8080/
    npm run check:data   # re-run the export and fail if site/data changed (local only)

`npm run serve` reads `site/data` when it starts. After a new export, restart it.

In a sandbox where `~/.npm` is read-only, add `--cache $TMPDIR/npm-cache` to `npm ci`.

## Data flow

    data/sim-mm-site/site.json ─┐   (step 15E: the micro-Euphemia model, sim-mm central_combined)
    data/market/*.pqt ──────────┤
    data/wind-parks*/ ──────────┼─ tools/export-site-data ─> site/data/*.json ─> Eleventy ─> _site/
    data/vetoed-production* ────┤                            (committed)        (prerendered HTML)
    data/household/ ────────────┘

- The page reads **only** `site/data/*.json`. See `tools/export-site-data/README.md` for the
  mapping from each input.
- Every number in the copy is a token `[[file#path|fmt]]` in `src/strings/sv.json`. The build
  turns it into `<span data-k="file#path" data-fmt="fmt">…</span>`. Paths use `/` separators.
  `{P}` in a path is the slider (the client re-resolves spans with `{P}`). Per-pct blocks in
  `sim.json` and `household.json` are objects keyed by the pct (`"0"`, `"5"`, …, `"100"`).
- `src/js/core.js` (formatting, key lookup) and `src/js/charts/daily.js` (pure
  `(sim, opts) → SVG string`) run both at build time and in the browser.
- **One model (step 15E, user 2026-12-17).** The page shows the micro-Euphemia model
  (`data/sim-mm`, run `central_combined`; `sim.model`): every quarter hour, SE3 and SE4 are
  cleared on supply curves under the published Nordic flow-based grid constraints, with the
  other Nordic zones and DE/NL/PL/LT/EE responding around their actual prices. The refused
  parks of **both** zones are built along one nested random build order (K = 50 draws; 200 after the planned re-run).
  The slider is the % of all parks in the model (`sim.build`, 146 parks: 50 SE4 without
  Aurora, 96 SE3; after the 2026-12-17 rule-A clean-up and the re-run 126 = 47 SE4 + 79 SE3) on the model's grid, 0–100 in steps of 5 (`sim.pct_grid`, `pct_step`). The
  prerendered state is 100 %. The β regression model (`data/sim`) is no longer on the page;
  its data stay in the repo.
- **Centrepiece chart** (`charts/daily.js`, `sim.daily_max`): one bar per local
  (Europe/Stockholm) day; bar = that day's highest SE4 price if P % of the parks had been
  built, as the **p50 across draws of each draw's daily max**. Dotted step line = the real SE4
  daily max; thin blue line = the SE3 daily max at the same P (p50 across draws; it moves with
  the slider and equals the real SE3 daily max at 0 %). The y axis is fixed across P
  (`axis_max_eur_mwh`). Each bar has a `<title>` tooltip; the `<details>` table under the chart
  is the accessible / no-JS fallback, and its SE4 and SE3 columns follow the slider. Daily
  maxima are over the QH the model covers (2026-11-06 has 64; see data/sim-mm-site/README.md).
- **Barsebäck toggle (step 16).** A switch under the slider, "Om Barsebäck hade varit
  igång": the second reader state `S`, a key prefix (`""` wind only, `"barseback/"`), so a
  template such as `household#{S}electricity_cost_kr/{P}` reads `household.barseback…` when on.
  The hero bill, the bill detail, the chart (bars and SE3 line; `dailyChart(..., { scenario })`)
  and the day table follow it; the slider label, Vems nej? and the threshold table stay wind
  only. Copy phrases that apply only when on are `<span data-show-s="barseback/" hidden>` (the
  client toggles `hidden`). The toggle, these phrases and the method paragraph "Barsebäck." are
  rendered only when `sim.json` has `barseback` (sim-mm run `central_combined_barseback`); the
  prerender is the OFF state. The y axis covers both states.
- **Ringhals toggle (step 17).** A second switch, "Om Ringhals 1 och 2 hade varit igång". The
  two switches make one `S`: `""`, `"barseback/"`, `"ringhals/"` or `"barseback_ringhals/"`
  (both on), each a block in `sim.json` / `household.json`. A switch is rendered and enabled only
  when every scenario it can lead to is in the data (Ringhals with Barsebäck on the page needs
  `barseback_ringhals`). Copy phrases have one `<span data-show-s="…/" hidden>` per scenario,
  dropped at build time when that block is missing. Method paragraph "Ringhals 1 och 2." The
  chart phrase per scenario is `labels.sc` in page-cfg. The switches, the scenario keys and the
  rule for which switches show live in `src/js/core.js` (`PLANT_TOGGLES`, `SCENARIOS`,
  `usablePlants`), used by the template, main.js and the tests.
- **Vems nej?** (`s0b-refusers.njk`): for municipalities, courts and county boards, and the
  government, the number of parks (SE3 + SE4), GW and the change of the mean SE4 price vs the
  actual if all of that group's parks had been built (one micro-Euphemia run per group,
  `sim.by_refuser`). The total row is the slider's 100 %.
- **Prices in kr/kWh (editorial pass 4, user 2026-12-16).** Presentation only: the model,
  `site/data` and the CSV downloads stay in EUR/MWh. `data/display.json` records the rate
  (`fx`: the latest Riksbank SEKEURPMI daily rate, its date, series, source and URL), fetched by
  the export; `--no-fetch` reuses the recorded rate. `core.js` formats `krkwh` (EUR/MWh ×
  rate / 1000, two decimals) and `ore` (öre/kWh, for thresholds) take the rate as an explicit
  argument. The November bill keeps its own November-average rate.
- **Prices include VAT (editorial pass 5, user 2026-12-16).** `data/display.json` also records
  `vat` (rate 0.25 from `data/household/params.toml`, Skatteverket [SKV-MOMS]). Every kr/kWh
  and öre/kWh number, differences and thresholds included, is EUR/MWh × `eur_sek` × (1 + vat).
  The formats take ONE explicit multiplier, the price factor: `numberSpan` reads it from the
  data object (`priceFactorOf(data)`), `dailyChart` from `opts.priceFactor`. Copy says "med
  moms"; the downloads stay in €/MWh without VAT.
- "Så räknade vi" describes the model briefly, keeps the threshold table (both prices from the
  model) and one extrapolation caveat (`sim.caveat`).

## Files

    eleventy.config.js        loads site/data, registers the t/tx filters and num/daily/dailytable shortcodes
    site.config.json          repo_url (placeholder: no git remote yet), path_prefix (for 7d-2 deploy)
    data/                     generated by the export, committed
    src/index.njk             the page; sections in src/_includes/sections/
    src/strings/sv.json       all Swedish copy
    src/js/main.js            client: slider, chart re-render, table sort/filter
    src/css/site.css          palette tokens (plan §4), dark mode, layout
    tests/check-numbers.mjs   (step 15E: model sanity rewritten for the micro-Euphemia data; no
                              beta-model keys or copy)
                              every data-k matches its data (price spans at the display rate);
                              every price span in copy carries its unit; no € in reader copy
                              except the method's unit sentence and the model β; the rate is
                              recorded with date/series/source; no bare digits in copy; banned words
                              (floor claims, SEK, "Kontroll", the old cap wording, blame words,
                              Stora Middelgrund as uncertain, the dual-framing phrases, the
                              proxy "percentil"/"högsta uppmätta" copy); β 0.016 and the capped
                              comparison; wind-spread β/range sanity;
                              by_refuser sanity; daily_max: pct 0 = actual, p50 non-increasing in
                              pct, means/counts match the arrays, days span the period
    tests/no-js.mjs           prerendered daily chart (byte-equal to dailyChart at 50 %, one
                              labelled bar per day, actual line), the day table, hero numbers and
                              single model, assumption line, Vems nej?, all park rows, static a11y
    tests/client-smoke.mjs    every slider state 0..100 resolves and renders at 280–720 px, in
                              every scenario the shown switches can reach (bill with the plants
                              <= wind-only where the draws match, same y axis); a switch is on
                              the page exactly when core.js usablePlants says so
    tests/scenario-fixture.mjs   until the real runs exist: copies site/data to a temp dir, adds
                              a synthetic block for each missing scenario (barseback, ringhals,
                              barseback_ringhals; wind-only minus a constant), builds
                              into a temp dir (SITE_DATA_DIR / SITE_OUT_DIR, read by
                              eleventy.config.js and tests/paths.mjs) and runs the three tests
                              on it; site/data and _site are not touched (KEEP=1 keeps the
                              temp dir); skipped once site/data has the real block

URLs are relative (`data/…`, `js/…`), so the build works at any path prefix.

## What is provisional

- **Numbers.** Since 2026-12-14 the inputs (reviewed park TOMLs, re-run production, the
  step 6 sim with the lead's review decisions) are final, and `export-site-data --final`
  passes. The export marks provisional inputs in `site/data/manifest.json` (`provisional`,
  `warnings`), and the page shows a "Preliminära siffror" banner while anything is
  provisional. Use `--final` for a release build: it refuses provisional inputs.
- **Park names and kommun** come straight from the TOMLs. Some names are English or carry
  notes ("1st application, 2010-2016"); they need a display-name pass.
- **Swedish copy** needs a native speaker's proofreading. The keys that need it most are in
  `_todo_proofread` in `src/strings/sv.json`. The forecast-tail caveat paraphrases
  `data/weather/README.md` (QHs after the fetch run come from the latest forecast).
- **Licence** and **repo_url** are TODO (footer and `site.config.json`).
- **Before going public (plan M8):** resolve the Nord Pool redistribution question. 7d-1
  shipped no raw prices. Since step 7e, `sim.json` and `downloads/daily-max.csv` carry the
  **real daily maximum SE4 and SE3 prices** (one number per day, derived from Nord Pool
  day-ahead), which M8 must now cover too.

## Not yet tested

- In a real browser. Chrome tools were not available and headless Chromium could not start
  in the build sandbox, so the client was checked with `tests/client-smoke.mjs` (pure logic)
  and a syntax check only. Still to do by hand: slider by mouse, touch and keyboard, screen
  reader announcement, Lighthouse (performance ≥ 90, accessibility ≥ 95), axe, 200 % zoom,
  360 px width without horizontal scroll, dark mode contrast.
