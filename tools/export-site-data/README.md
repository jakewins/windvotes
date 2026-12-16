# tools/export-site-data

Step 7d. Writes `site/data/`, the website's only data source (plan:
`research/7c-site-plan.md` section 2).

    export UV_CACHE_DIR=$TMPDIR/uv-cache
    uv run --package export-site-data export-site-data          # provisional inputs allowed
    uv run --package export-site-data export-site-data --final  # release: refuse if provisional
    uv run --package export-site-data export-site-data --no-fetch  # reuse the recorded EUR/SEK rate

## Inputs → outputs

| output | from | notes |
|---|---|---|
| `sim.json` | `data/sim/site.json` (step 6) | Site-facing shape, built key by key. Every step 6 key goes through `req()`, which stops the export with the missing key's path. Adds a `cases` level (production low/central/high, lead decision 2026-12-13) that the plan's §2.1 did not have. Both binary rules and the previous-estimate β 0.0285 rule are dropped (lead 2026-12-14: `binary` is algebraically the β 0.0285 rule, so it is no check). Step 14 (user decision 2026-12-16): the β sweep is `0.005`/`0.011`/`0.016`/`0.022` (central `0.011`; `0.016`, the step-11 central, is the named sensitivity); the export stops unless step 6's `betas`/`beta_central`/`beta_sensitivity` match. `beta_sensitivity` (step 14): at pct 50, the page setup's median mean price and mean daily max (p50) with β 0.016 next to the page model's (from step 6's `daily_max.sensitivity`); the export stops if 0.016 does not lower the price at least as much as 0.011. Each rule carries `share_removed_median` next to the mean, and every case carries `share_qh_total_beyond_observed` (required; the page's extrapolation statistic). `capped` is step 6's `headlines.capped` (the page's setup with the cap on total actual SE4 wind, rule `0.011_cap2000` since step 14, plus `cap_mw`); the export stops unless it has the page's case and variant. `hero_central` is step 6's `headlines.central_excl`, the page's single model (step 7e). `threshold_table` comes from step 6 `threshold_sensitivity` for the page's model (`hero_central`; central production case only). `daily_max` (step 7e, user decision 2026-12-14: the page's centrepiece chart) is step 6 `daily_max` for the page's model: per local day the actual SE4 and SE3 daily max, and for pct 0..100 the p50 across draws of each draw's daily max (`p50[pct][day]`), rounded to 0.1 €; plus `mean_actual_se4`, `mean_p50[pct]` (mean over days), `n_days_lower[pct]` and `max_actual_se4`. p5/p95 stay in `data/sim` and in `downloads/daily-max.csv`. The export stops if the setup is not `hero_central`, the days do not match the period, p50 at pct 0 is not the actual, or p50 rises with pct. Step 7e review fixes: `n_days_lower` counts only days at least `lower_by_eur_mwh` (€5) below the actual, `mean_drop[pct]` is the mean drop of the daily max, and each rule carries `mean_price_se4_median` (median over draws of the period-mean price; the page shows this, M2). `by_refuser` (M3) uses the groups without the uncertain-zone park (`municipality_only`, `courts_and_county`, `government_only_excl_uncertain_zone`), with the central setup only; its total is `built_all.excl_uncertain_zone`, and the export stops unless that equals the page model at 100 %. Editorial pass 4: each group and `all` carry `delta_mean_price_se4_eur_mwh` = `central_mean_price_se4` − `baseline.mean_price_se4_eur_mwh` (from the rounded values; the export stops if any is positive). `method_compare` (L4, step 11) has the capped rule's median mean price at 50 % (`capped_mean_price_se4`, with `cap_mw`) next to the page model's, and the same at 100 % (`pct_all`, `capped_mean_price_se4_all`, `page_mean_price_se4_all`; review-11 M2). **Trim (L6):** `site/data/sim.json` carries only what the page uses (the page model's variant/case/rule, the blocks above); the full grid of the main variants goes to `downloads/sim-summary.csv`, and everything is in `data/sim`. `capped` and `cap_table` are built for the export's own checks and `method_compare`, but `page_sim()` does not write them to `site/data/sim.json` (they are in `data/sim`). `cap_table` is the cap-level sensitivity of the capped setup (step 6 `cap_levels`: 2000 and 2150 MW of total actual SE4 wind; share removed at pct 25/50/100 and the median mean price at 50 %). Not on the page. |
| `market.json` | `data/market/headroom.pqt`, `prices.pqt` | Coupling classes (sum to 1), share expensive, days without an expensive QH (Europe/Stockholm days). The heatmap (`heat`) is 7d-2. |
| `wind-spread.json` | `data/market/beta_history.csv`, `data/market-history/q4_*.pqt` | β and its 95 % CI (1-day and 3-day blocks) from the `beta_history.csv` row that step 6's `beta_source` names (step 14: `pooled_2021_2026 / lag24_spread_gt30 / c13_cons:se4_wind`, the constrained SE3-controlled fit; `ci_approximate`), `page`/`page_per_100mw_eur` (the rounded β the simulation uses), `source` (sample, n, years), `lag24_spread_gt_eur_mwh` (parsed from the row's filter name `lag24_spread_gt<N>`; the export stops if it does not parse), and the **measured** SE4 wind range: `sample_max/p99_se4_wind_mw` on the β sample, `history_max_se4_wind_mw` over all Q4 files (eSett). `observed_se4_wind_max_mw` is step 6's extrapolation line (2000 MW). The export warns if step 6's central β is more than 0.001 from the row (as data/sim's check; 0.0105 rounds to 0.011) or outside its CI, or the sweep ends are outside the CI (1-day low end, 3-day high end). The bins are 7d-2. Reads only `outcome == "spread"` rows. Step 14: `fe_variants` (the same constrained spec with week FE and day FE; warns if more than 0.003 from the central) and `sensitivity` (step 6's `beta_sensitivity_source`, spec `c`: central, CI, n; warns unless it is within 0.001 of 0.016 and above the central). The step-10-review `within_day` block (row `c_eqdk2_dayfe`, which backed the old low β 0.010) is dropped. |
| `parks.json` | `data/wind-parks/*.toml`, `INDEX.md`, `data/vetoed-production-parks.csv` | One row per slug in INDEX ∪ TOMLs. A TOML wins over its INDEX row; a TOML that does not parse falls back to INDEX with a warning. `mw_sim` is the nameplate the production run used (so GW matches the simulation); `mw` is the TOML/INDEX figure. `in_sim` mirrors step 6 (counted, has production, zone SE4). `provisional` per park = no TOML, or no `[review]`, or verdict disputed. No map coordinates (`x`, `y`) yet: the map is 7d-2. |
| `downloads/parks.csv`, `downloads/sim-summary.csv`, `downloads/daily-max.csv` | the above (`daily-max.csv`: pct × day with actual SE4/SE3 daily max and p50/p5/p95, from `data/sim/site.json`) | derived data only |
| `display.json` | Riksbank SWEA API (`Observations/Latest/SEKEURPMI`) | Editorial pass 4: `fx` = the latest daily EUR/SEK rate (`eur_sek`, `date`, `series`, `source`, `url`, `fetched_utc`) the page uses to show EUR/MWh as kr/kWh (presentation only). Fetched with httpx (TLS verified); the export stops on an implausible value (outside 8–15) or a future date and warns if the observation is over 7 days old. `--no-fetch` reuses the rate already in `site/data/display.json` (reproducible; `npm run check:data` uses it). Also copied to `manifest.json` `fx`. Editorial pass 5: `vat` = the VAT rate added to every shown price (`rate`, `source_id` SKV-MOMS, `source`, `url`, `quote`, `from`), read from `data/household/params.toml` `vat` and its source row in `data/household/README.md` (never fetched; also in `manifest.json` `vat`). |
| `manifest.json` | all inputs | sha256 per input, whether it is committed unchanged, git HEAD, provisional flags, warnings |

Uncertain-zone parks are imported from `simulate_parks_built.UNCERTAIN_ZONE` (one source of
truth).

## Checks and warnings

- Hard stop: a missing step 6 key, a wrong array length, a pct axis other than 0..100,
  market classes not summing to 1, `expensive` disagreeing with spread > 10, a β sweep other
  than 0.005/0.011/0.016/0.022 (central 0.011, sensitivity 0.016), a missing or duplicate `beta_history.csv` row.
- Warning (printed and kept in `manifest.json`): TOML nameplate ≠ production nameplate
  (step 4 needs a re-run), parks ↔ sim count or GW mismatch, market ↔ sim baseline mismatch,
  central β more than 0.0005 from `beta_history.csv`, sweep outside its CI.

## Deviation from the plan

The plan's export refused provisional inputs unless `--allow-provisional` was given. The
7d-1 brief asked for one command that always regenerates the page while inputs are still
changing, so the default now exports provisional data (and the page shows a "Preliminära
siffror" banner), and `--final` is the release guard.

Not done here (7d-2): `strip.json`, `example-day.json`, the heatmap, the wind bins, the
basemap (`--basemap`, Lantmäteriet CC0 kommun union or the Natural Earth fallback).

## household.json (step 12)

From `data/household/site.json` (tools/household-bill). The November 2026 bill of the model
SE4 heat-pump villa under the page's model (hero_central; the export stops if the setup or K
differs). Arrays over pct 0..100: `electricity_cost_kr` (median over draws, incl. VAT, rounded
to `kr_step` = 10 kr), `saving_kr` (= cost at 0 minus cost, from the rounded values),
`whole_bill_kr` (+ energy tax, grid fee and supplier fee: `other_costs_kr`). Scalars for the
method text: `kwh`, `total_kwh_year`, `household_kwh_year`, `reference_year`, `eur_sek`,
`markup_ore_kwh`, `vat`, `energy_tax_ore_kwh`, `grid_*`, `supplier_fee_kr_month`,
`balance_temp_c`. Step 14: `sensitivity` = the bill at pct 50 with the named sensitivity β
0.016 (`electricity_cost_kr`, `saving_kr`; the export stops unless household-bill's
`sensitivity_setup` is the page model with β 0.016 and its cost is never above the page model's).
`year` (editorial pass 4) is the bill month's year, for the copy. The page fetches it next to sim.json. check-numbers allows "kr" only right
after a `household#…_kr` / `household#eur_sek` span.
