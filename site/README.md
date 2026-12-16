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

    data/sim/site.json ─┐
    data/market/*.pqt ──┤
    data/wind-parks/ ───┼─ tools/export-site-data ─> site/data/*.json ─> Eleventy ─> _site/
    data/vetoed-production* ┘                         (committed)        (prerendered HTML)

- The page reads **only** `site/data/*.json`. See `tools/export-site-data/README.md` for the
  mapping from each input.
- Every number in the copy is a token `[[file#path|fmt]]` in `src/strings/sv.json`. The build
  turns it into `<span data-k="file#path" data-fmt="fmt">…</span>`. Paths use `/` separators.
  `{V}/{C}/{B}` in a path are the page's single model (fixed) and `{P}` the slider (the client
  re-resolves spans with `{P}`).
- `src/js/core.js` (formatting, key lookup) and `src/js/charts/daily.js` (pure
  `(sim, opts) → SVG string`) run both at build time and in the browser.
- **One model, prices (step 7e, user decision 2026-12-14).** The page shows only the
  "optimistic" model, `sim.hero_central` (step 6 `headlines.central_excl`): central production,
  without Aurora, β 0.016, uncapped (step 11, user decision 2026-12-14; was 0.0285). The
  cautious-vs-central dual presentation, the
  "Ändra antaganden" panel (β, production, Aurora), the share-removed band chart and the cap
  table are gone from the page (the data stays in `sim.json`). The prerendered state is 50 %.
- **Centrepiece chart** (`charts/daily.js`, `sim.daily_max`): one bar per local
  (Europe/Stockholm) day; bar = that day's highest SE4 price if P % of the parks had been
  built, as the **p50 across draws of each draw's daily max** (not the daily max of per-QH
  medians; see `data/sim/README.md` method 7). Dotted step line = the real SE4 daily max; thin
  blue line = the real SE3 daily max (the model lets SE4 at best reach SE3 per QH, so bars
  rarely go below it). The y axis is fixed across P. Each bar has a `<title>` tooltip; the
  `<details>` table under the chart ("Visa siffrorna per dag") is the accessible / no-JS
  fallback and follows the slider. Hero: the mean over days of the bars at 50 % vs the real
  mean daily max, one line on who refused, and one line (near the chart) saying the result
  assumes the wind effect continues above ~2.0 GW of SE4 wind (`sim.observed_se4_wind_max_mw`;
  measured SE4 wind has peaked at 2.15 GW in six Q4s, `wind-spread.history_max_se4_wind_mw`),
  with the share of QH where actual + added wind exceeds it, linking to "Så räknade vi". A
  fuller method section comes later.
- **β and the observed range (step 11).** `wind-spread.json` carries β 0.0164 [0.004, 0.028]
  from `data/market/beta_history.csv` (spec c with DK1/DK2 wind, eSett actual SE4 wind, QHs
  whose spread 24 h earlier was > €30, pooled Q4 2021–2026) and the measured SE4 wind range.
  The proxy-based 2.5 / 3.2 GW figures and the "99:e percentilen … högsta uppmätta" copy are
  gone (review-8 H2); `check-numbers` bans them. "Så räknade vi" has one capped comparison:
  the same model with the effect counted only up to 2.0 GW of total SE4 wind
  (`sim.method_compare`).
- **Vems nej?** (`s0b-refusers.njk`): for municipalities, courts and county boards, and the
  government, the number of parks, GW and the change of the mean SE4 price vs the actual
  (`delta_mean_price_se4_eur_mwh`, shown in kr/kWh) if all of that group's parks had been
  built, with the page's model, from `sim.by_refuser`. Editorial pass 4 removed the caption,
  the "dyra kvartar" column, the bullet list and the closing note (user decision).
- **Prices in kr/kWh (editorial pass 4, user 2026-12-16).** Presentation only: the model,
  `site/data` and the CSV downloads stay in EUR/MWh. `data/display.json` records the rate
  (`fx`: the latest Riksbank SEKEURPMI daily rate, its date, series, source and URL), fetched by
  the export; `--no-fetch` reuses the recorded rate. `core.js` formats `krkwh` (EUR/MWh ×
  rate / 1000, two decimals) and `ore` (öre/kWh, for thresholds and the β per 100 MW) take the
  rate as an explicit argument. The November bill keeps its own November-average rate.
- **Prices include VAT (editorial pass 5, user 2026-12-16).** `data/display.json` also records
  `vat` (rate 0.25 from `data/household/params.toml`, Skatteverket [SKV-MOMS]). Every kr/kWh
  and öre/kWh number, differences and thresholds included, is EUR/MWh × `eur_sek` × (1 + vat).
  The formats take ONE explicit multiplier, the price factor: `numberSpan` reads it from the
  data object (`priceFactorOf(data)`), `dailyChart` from `opts.priceFactor`. Copy says "med
  moms"; the downloads stay in €/MWh without VAT.
- "Så räknade vi" keeps the threshold table, now for the page's model.

## Files

    eleventy.config.js        loads site/data, registers the t/tx filters and num/daily/dailytable shortcodes
    site.config.json          repo_url (placeholder: no git remote yet), path_prefix (for 7d-2 deploy)
    data/                     generated by the export, committed
    src/index.njk             the page; sections in src/_includes/sections/
    src/strings/sv.json       all Swedish copy
    src/js/main.js            client: slider, chart re-render, table sort/filter
    src/css/site.css          palette tokens (plan §4), dark mode, layout
    tests/check-numbers.mjs   every data-k matches its data (price spans at the display rate);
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
    tests/client-smoke.mjs    every slider state 0..100 resolves and renders at 280–720 px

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
