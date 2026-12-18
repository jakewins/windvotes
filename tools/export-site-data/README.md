# tools/export-site-data

Step 7d. Writes `site/data/`, the website's only data source (plan:
`research/7c-site-plan.md` section 2).

    export UV_CACHE_DIR=$TMPDIR/uv-cache
    uv run --package export-site-data export-site-data          # provisional inputs allowed
    uv run --package export-site-data export-site-data --final  # release: refuse if provisional
    uv run --package export-site-data export-site-data --no-fetch  # reuse the recorded EUR/SEK rate

## Inputs → outputs

**Step 15E (user 2026-12-17):** the page shows the micro-Euphemia model (`data/sim-mm`, run
`central_combined`), read through `data/sim-mm-site/site.json` (tools/sim-mm-site). The β
regression model (`data/sim`, `data/market/beta_history.csv`, `wind-spread.json`) is no longer
read or written; its data stay in the repo. Per-pct blocks are objects keyed by the pct on the
model's grid (`"0"`, `"5"`, …, `"100"`).

| output | from | notes |
|---|---|---|
| `sim.json` | `data/sim-mm-site/site.json` | `model` (run, source), `period` (+ `n_qh_used`, `n_qh_excluded`: the 32 QH of 2026-11-06 without flow-based data), `k_draws` (50 now; 200 after the planned re-run), `pct_grid`/`pct_step`/`pct`, `build` (parks in the model: 146 = 50 SE4 + 96 SE3 in the current K = 50 run, 126 = 47 + 79 after the 2026-12-17 rule-A clean-up (incl. the review-final-2 decision) and re-run; GW, parks built per pct = round-half-up(pct/100 × N)), `baseline` (actual means over the QH used), `mean_price_se4_median`/`mean_price_se3_median` per pct (median over draws of the period mean), `by_refuser` (one run per group over both zones; `delta_mean_price_se4_eur_mwh` from the rounded values; the export stops if a group raises the price or the total differs from the slider at 100 %), `neighbour_band` (`pct` 50, band `k_draws`; see household.json), `caveat` (share of QH-draws outside the 15C validated range at 50 %, share of QH-draws with SE4 within 0.5 €/MWh of the −2 €/MWh lowest step at 100 %), `daily_max` (per day actual SE4/SE3 daily max; per pct `p50` (SE4 bars) and `se3_p50` (SE3 line), rounded to 0.1 €; `mean_p50`, `mean_se3_p50`, `mean_drop`, `n_days_lower`, `axis_max_eur_mwh`). The export stops if pct 0 is not the actual, the mean SE4 price or the bill rises with pct, or the grid is not 0..100 in steps of 5. |
| `market.json` | `data/market/headroom.pqt`, `prices.pqt`, `se3_prodcons.pqt`, `nuclear_capacity_se3.json` | Coupling classes (sum to 1), `n_days` (Europe/Stockholm days). The heatmap (`heat`) is 7d-2. `nuclear_se3` (the method's "Hösten" paragraph): `mean_gw` = mean SE3 nuclear production over the model's period (`sim.json` `period`, end exclusive) from `data/market/se3_prodcons.pqt` `prod_nuclear_mw` (eSett), and `installed_mw`/`installed_gw` with source and URL from `data/market/nuclear_capacity_se3.json` (SvK Kraftbalansen vår 2026, Tabell 3, hand-entered). The export stops unless the period has every QH with a value and 0 < mean < installed. |
| ~~`wind-spread.json`~~ (removed in step 15E) | `data/market/beta_history.csv`, `data/market-history/q4_*.pqt` | β and its 95 % CI (1-day and 3-day blocks) from the `beta_history.csv` row that step 6's `beta_source` names (step 14: `pooled_2021_2026 / lag24_spread_gt30 / c13_cons:se4_wind`, the constrained SE3-controlled fit; `ci_approximate`), `page`/`page_per_100mw_eur` (the rounded β the simulation uses), `source` (sample, n, years), `lag24_spread_gt_eur_mwh` (parsed from the row's filter name `lag24_spread_gt<N>`; the export stops if it does not parse), and the **measured** SE4 wind range: `sample_max/p99_se4_wind_mw` on the β sample, `history_max_se4_wind_mw` over all Q4 files (eSett). `observed_se4_wind_max_mw` is step 6's extrapolation line (2000 MW). The export warns if step 6's central β is more than 0.001 from the row (as data/sim's check; 0.0105 rounds to 0.011) or outside its CI, or the sweep ends are outside the CI (1-day low end, 3-day high end). The bins are 7d-2. Reads only `outcome == "spread"` rows. Step 14: `fe_variants` (the same constrained spec with week FE and day FE; warns if more than 0.003 from the central) and `sensitivity` (step 6's `beta_sensitivity_source`, spec `c`: central, CI, n; warns unless it is within 0.001 of 0.016 and above the central). The step-10-review `within_day` block (row `c_eqdk2_dayfe`, which backed the old low β 0.010) is dropped. |
| `parks.json` | `data/wind-parks/*.toml`, `INDEX.md`, `data/vetoed-production-parks.csv` | One row per slug in INDEX ∪ TOMLs. A TOML wins over its INDEX row; a TOML that does not parse falls back to INDEX with a warning. `mw_sim` is the nameplate the production run used (so GW matches the simulation); `mw` is the TOML/INDEX figure. `in_sim` mirrors step 6 (counted, has production, zone SE4). `provisional` per park = no TOML, or no `[review]`, or verdict disputed. No map coordinates (`x`, `y`) yet: the map is 7d-2. |
| `downloads/parks.csv`, `downloads/sim-summary.csv`, `downloads/daily-max.csv` | the above (`daily-max.csv`: pct × day with actual SE4/SE3 daily max and p50/p5/p95, from `data/sim/site.json`) | derived data only |
| `display.json` | Riksbank SWEA API (`Observations/Latest/SEKEURPMI`) | Editorial pass 4: `fx` = the latest daily EUR/SEK rate (`eur_sek`, `date`, `series`, `source`, `url`, `fetched_utc`) the page uses to show EUR/MWh as kr/kWh (presentation only). Fetched with httpx (TLS verified); the export stops on an implausible value (outside 8–15) or a future date and warns if the observation is over 7 days old. `--no-fetch` reuses the rate already in `site/data/display.json` (reproducible; `npm run check:data` uses it). Also copied to `manifest.json` `fx`. Editorial pass 5: `vat` = the VAT rate added to every shown price (`rate`, `source_id` SKV-MOMS, `source`, `url`, `quote`, `from`), read from `data/household/params.toml` `vat` and its source row in `data/household/README.md` (never fetched; also in `manifest.json` `vat`). |
| `barseback` blocks (step 16) | `data/market/barseback.json`, `data/sim-mm-site/site.json` `barseback` | `market.json` `barseback` always: `zone`, `net_mw_total`, `units` (`name`, `net_mw`, `shutdown`, `shutdown_year`, `commercial_operation_year`), `sources`; the export stops unless the zone is SE4, the two units add up, 400 ≤ net ≤ gross ≤ 800 MW and 1970 < start < shutdown < 2010. Only when site.json has `barseback` (sim-mm run `central_combined_barseback`): `sim.json` `barseback` (`run`, `anchor`, `k_draws`, `plants`, `mean_price_se4_median`, `daily_max` `p50`/`se3_p50`/`mean_p50`/`mean_se3_p50`, the same shapes and rounding as the wind-only blocks) and `household.json` `barseback` (`electricity_cost_kr`, `saving_kr` = actual bill at 0 % minus the Barsebäck bill, `whole_bill_kr`; rounded to `kr_step`); `downloads/sim-summary.csv` (with a `k_draws` column) gets the run's rows and `downloads/daily-max.csv` two extra columns (`price_se4_max_p50_barseback_eur_mwh`, `price_se3_max_p50_barseback_eur_mwh`). `daily_max.axis_max_eur_mwh` then covers both scenarios. The export stops if the grid differs, the median mean SE4 rises with pct or is above the wind-only one, a day's SE4 bar is more than 2 €/MWh above the wind-only one (the RISE of check-numbers), the shown bill is above the wind-only one, or the MW/zone differ from barseback.json; it warns if the Barsebäck bill or mean daily max rises with pct. Without the block every other output is unchanged. |
| `ringhals` / `barseback_ringhals` blocks (step 17) | `data/market/ringhals12.json`, `data/sim-mm-site/site.json` `ringhals`, `barseback_ringhals` | `market.json` `ringhals` always: the same fields as `barseback` (SE3; 700 ≤ net ≤ gross ≤ 1 000 MW, shutdown before 2021) plus `grid` (`extra_supply_ptdf`, `sources`). Both come from one `build_plant_facts`. Each site.json scenario block becomes a `sim.json` / `household.json` block of the same name and shape as `barseback`, plus `k_draws` and `plants`; the CSV downloads get its rows and two columns per scenario. With fewer draws than the page's run, the comparisons with the wind-only blocks at pct > 0 (median mean SE4, the 2 €/MWh day RISE, the bill) only warn; at pct 0 they still stop the export. A day whose SE4 maximum is more than 2 €/MWh above the wind-only one only warns for a scenario with a plant outside SE4 (Ringhals, SE3: flow-based coupling can raise single SE4 days, also with Ringhals as plain SE3 supply). The export stops if a block's plants, MW or zone differ from the market facts (the grid placement is checked by sim-mm-site against the run's params). |
| `energiforsk` (2026-12-18) | `data/market/energiforsk_2026_1213.json` (hand-entered: Energiforsk rapport 2026:1213, Tabell 2–3, load-weighted SE4), `data/sim-mm-site/site.json` `energiforsk` | `sim.json` `energiforsk` for the method's "Andra beräkningar" paragraph: `theirs` (`years`, `added_mw`, `pct_drop`, `drop_eur_mwh`, `reference_eur_mwh`, `url_pdf`) and `ours` (`run`, `added_mw`, `pct_drop`, `drop_eur_mwh`), plus `ratio_drop` and `ratio_price_level`. The export stops unless the MW match and the copy's words hold: their share is above 9 % both years ("drygt" in the review), our share is below theirs ("en mindre andel"), our €/MWh drop is 1.5–2.5× theirs ("ungefär dubbelt") and the price-level ratio is 3–4 ("tre till fyra gånger"). Without the site.json block, nothing is written. |
| `manifest.json` | all inputs | sha256 per input, whether it is committed unchanged, git HEAD, provisional flags, warnings |

Uncertain-zone parks are imported from `simulate_parks_built.UNCERTAIN_ZONE` (one source of
truth).

## Checks and warnings

- Hard stop: a missing step 6 key, a wrong array length, a pct axis other than 0..100,
  market classes not summing to 1, a β sweep other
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
`neighbour_band` (15C-2 sign-off, the method's assumption sentence): `pct` (50), `bill_lower_kr_x0_25` and `bill_higher_kr_x4` = how much lower / higher the November bill at 50 % is with the neighbours' price response ×0.25 / ×4 (sim-mm runs `resp_x0.25_combined` / `resp_x4_combined`) than the central run on the same draws, from `data/sim-mm-site/site.json` `neighbour_band`, rounded to 10 kr; the export stops unless ×0.25 lowers and ×4 raises the bill (the copy says so). `sim.json` `neighbour_band` has the `pct` (for the copy's % token) and the band runs' `k_draws`. `year` (editorial pass 4) is the bill month's year, for the copy. The page fetches it next to sim.json. check-numbers allows "kr" only right
after a `household#…_kr` / `household#eur_sek` span.
