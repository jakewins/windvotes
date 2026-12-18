# data/sim-mm-site — page-facing extract of the micro-Euphemia Monte Carlo

Step 15E. Everything the public page needs from the structural model, in one file `site.json`:
the `central_combined` run of `data/sim-mm/` (method: `data/sim-mm/README.md`) passed through at
full precision (rounded to 4 decimals), plus new "vems nej" runs that clear each refuser group's
parks with micro-Euphemia. The page export (`tools/export-site-data`) rounds for display.

Made by `tools/sim-mm-site/sim_mm_site.py`:

    PYTHONPATH=tools/sim-mm .venv/bin/python tools/sim-mm-site/sim_mm_site.py [--rerun]

Runtime: about 13 min with the refuser clearing (30 740 points, `micro-euphemia-batch -j 8`,
about 12 min), about 1 min when `work/refusers_out.pqt` is reused (loading the
`central_combined` cube). The refuser points are re-cleared only if they changed, the output is
missing, or `--rerun` is given. The script stops on any failed check.

Inputs (read only): `data/sim-mm/summary.pqt` and `daily_max.pqt` (rows `run ==
"central_combined"`; sha256 in `provenance.sources`), `data/sim-mm/work/out_central_combined.pqt`
(the cleared cube, for checks), `data/wind-parks/*.toml` and
`data/wind-parks-se3/*.toml` (`[rejection] decided_by`), and `sim_mm.load_inputs()` /
`sim_mm.bill_weights()` (QH grid, actual prices, production, household load and bill parameters).

## Units and definitions

- Prices: EUR/MWh, day-ahead spot, **excl. VAT**. Bill: SEK, **incl. VAT** (25 %), spot part plus
  supplier markup only (`household_bill.electricity_cost_sek`: Σ load × (spot × EUR/SEK + markup)
  × 1.25); energy tax, grid fees and fixed fees are not in it (they do not change).
- Period: 6148 QH, 2026-10-11 22:00 UTC to 2026-12-14 23:00 UTC (end exclusive).
- **Excluded QH**: the 32 QH of 2026-11-06 (local) where JAO has no flow-based data
  (`status = no_fb_data`). Every price statistic is over the other **6116 QH**. In the November
  bill these 32 QH keep the actual price.
- **Anchoring**: counterfactual price = actual + (model(scenario) − model(baseline)) per QH and
  zone, so the baseline reproduces the actual prices exactly.
- **Median over draws**: K random nested build orders (`provenance.k_draws`; 100 in the current
  file, from the 2026-12-17 overnight re-run) over all N parks of the model (126 in the current
  file: 47 SE4 + 79 SE3, 29.29 GW, after the 2026-12-17 rule-A clean-up); at pct, the first
  round-half-up(pct/100 × N) parks of each order are built. Period means are means over draws of
  each draw's mean over the 6116 QH (`_median` = median over draws).
- **Daily max**: per draw, the max of the anchored price over the local day's used QH
  (Europe/Stockholm); then p5 / p50 / p95 over the draws. 2026-11-06 uses its 64 used QH; the
  actual max over all 96 QH of that day is the same (checked).

## Keys of `site.json`

- `run`: `"central_combined"`. `pct_grid`: [0, 5, …, 100].
- `by_pct["<pct>"]` (from `summary.pqt`): `n_parks` (= round-half-up(pct/100 × N)),
  `n_parks_se3_mean`, `n_parks_se4_mean`, `built_gw_se3_mean`, `built_gw_se4_mean` (nameplate GW,
  mean over draws), `added_mw_se3_mean`, `added_mw_se4_mean` (MW of production, mean over draws and
  QH), `mean_price_se4_eur_mwh`, `mean_price_se3_eur_mwh` (mean over draws),
  `mean_price_se4_median_eur_mwh`, `mean_price_se3_median_eur_mwh` (median over draws),
  `mean_daily_max_se4_p50_eur_mwh`, `mean_daily_max_se3_p50_eur_mwh` (mean over days of the p50
  daily max), `nov_bill_sek_median`, `nov_bill_sek_p5`, `nov_bill_sek_p95`,
  `share_qhdraw_near_floor_se4/_se3` (share of
  QH × draws with the zone price within 0.5 of the −2 EUR/MWh floor),
  `share_points_outside_validated` (added SE3 > 5.5 GW or SE4 > 3.8 GW, outside the 15C validated
  range). Shares are fractions 0–1.
- `baseline`: actual means over the 6116 used QH (`mean_price_se4_eur_mwh`,
  `mean_price_se3_eur_mwh`, `n_qh_used`, `n_qh_excluded`), and over all 6148 QH
  (`full_grid_mean_price_se4/se3_eur_mwh`, `full_grid_n_qh`); `period_utc` [start, end exclusive].
- `refusers.<group>` for `municipality` (decided_by municipality), `courts_and_county`
  (county_board, court), `government` (government), `all` (all N): each group's parks all built
  (one deterministic point per QH, no draws). `decided_by`, `n_parks`, `n_se3`, `n_se4`,
  `total_gw`, `gw_se3`, `gw_se4` (nameplate GW), `mean_price_se4/se3_eur_mwh` (anchored, mean over
  the 6116 QH), `delta_mean_price_se4/se3_eur_mwh` (that minus the actual mean over the same QH),
  `nov_bill_sek` and `nov_bill_delta_sek` (vs the actual bill). The group effects do not add up to
  `all` (the price response is not linear; the floor is hit sooner with more wind).
- `neighbour_band` (15C-2 sign-off: the page's method sentence on the neighbours' price response):
  `source`, `definition`, `k_draws_x0.25`, `k_draws_x4` (20 each), and `by_pct["25"|"50"|"100"]` with
  `bill_sek_<x>` (the band run's `nov_bill_sek_median` from `summary.pqt`, runs
  `resp_x0.25_combined` / `resp_x4_combined`), `central_same_draws_sek_<x>` (the central run's
  bill median over the **same first k_draws draws**, from the cube: all combined runs share one
  seeded build order) and `bill_delta_sek_<x>` (band minus central, same draws). The script stops
  if a band run's pct-100 park counts / GW differ from the central run's (a band run made on an
  older park list must be re-run first).
- `barseback` (optional; step 16, the page's Barsebäck toggle; present only when
  `summary.pqt` has run `central_combined_barseback`): `run`, `anchor` (`central_combined`),
  `params`, `zone`, `net_mw_total` (from `data/market/barseback.json`), `source`, `by_pct` (same
  keys as `by_pct` above except `n_parks`; anchored on the actual system, so `by_pct["0"]` is
  Barsebäck alone), and `daily_max` with `p50_se4`, `p50_se3`, `p5_se4`, `p95_se4` (same days).
  The script stops unless the run has the same pct grid, `k_draws` and build orders (parks, GW,
  added MW per pct) as `central_combined` and its mean SE4 is at or below `central_combined`'s at
  every pct. The refuser table stays wind-only.
- `ringhals`, `barseback_ringhals` (optional; step 17, the page's Ringhals toggle alone and with
  Barsebäck; runs `central_combined_ringhals` / `central_combined_barseback_ringhals`): the same
  shape as `barseback`, plus `k_draws` and `plants` (per plant `plant`, `zone`, `net_mw_total`,
  `source`); every scenario block now has these two (a site.json written before step 17 has
  the Barsebäck plant's `zone`, `net_mw_total`, `source` at the top instead, which
  tools/export-site-data still reads). A run
  with fewer draws than `central_combined` uses its first `k_draws` build orders: the build-order
  means and the "at or below `central_combined`" check then apply at pct 0 only (other pcts are
  medians over other draws).
- `daily_max`: `tz`, `statistic`, `days` (ISO local dates, 64), `n_qh` (QH used per day),
  `actual_se4`, `actual_se3`, and dicts keyed by pct string of per-day lists: `p50_se4`,
  `p50_se3`, `p5_se4`, `p95_se4`.
- `bill`: `month`, `kwh` (the villa's November load), `actual_sek`, `eur_sek`,
  `markup_ore_kwh`, `vat` (from `data/household/params.toml` `[bill]`).
- `parks`: counts and nameplate GW per zone and total; `slugs_se4`, `slugs_se3`: lists of
  `{slug, nameplate_mw, decided_by, group}` for the parks in the model (SE4: data/sim's
  `excl_uncertain_zone`, 47 parks, Aurora excluded; SE3: the 79 `counted` parks).
- `provenance`: `run`, `k_draws`, `repo_commit` (`git rev-parse HEAD` at generation),
  `micro_euphemia_commit` (last commit touching `tools/micro-euphemia`), `sources` (files read, with
  sha256), `generated`, `checks` (the lines below).

## Checks (the script stops if one fails)

- Refuser groups partition the model's parks (126 in the current file, read from the inputs) by
  `decided_by`; their n and GW sum to the total.
- Neighbour band: the central bill median at pct 50 recomputed from the cube = `summary.pqt` (1e-6);
  band runs on the same park list as the central run (pct-100 park counts and GW, 1e-9).
- The refuser runs use the same 6116 QH as `central_combined` (all excluded QH on 2026-11-06).
- Refuser baseline model prices = `central_combined` pct 0 (SE3 and SE4, 1e-6); refuser `all` =
  `central_combined` pct 100 draw 0 (1e-6); anchored `all` mean SE4 = `summary.pqt` pct 100 (1e-6).
- pct 0: bill median = actual bill; mean SE4/SE3 = actual means; daily max p50 = actual.
- Daily-max days consecutive; 2026-11-06 full-day (96 QH) actual max = 64-QH max.
- No refuser group raising mean SE4 is recorded as a WARNING line, not a stop.

## work/

- `refusers_points.pqt`: the 5 × 6148 points (`pct` = group index: 0 baseline, 1 municipality,
  2 courts_and_county, 3 government, 4 all; `draw` = 0).
- `refusers_prices.pqt`: the cleared points' prices and status with a `group` column (what
  `site.json` uses; committed).
- `refusers_out.pqt`: full `micro-euphemia-batch` output (about 67 MB, gitignored, rebuilt by the
  script).

## `energiforsk` (2026-12-18)

Optional. It is present when `data/sim-mm/profu_se4_offshore.json` exists (sim-mm run
`profu_se4_offshore`; see data/sim-mm/README.md).
- `run`, `source`, `zone`, `profile`.
- `by_capacity` (`"650"`, `"1300"`): `nameplate_mw`, `added_mw_se4_mean`,
  `delta_mean_price_se4_eur_mwh`, `share_drop_mean_price_se4`,
  `share_drop_loadweighted_price_se4`, `delta_mean_price_se3_eur_mwh`.

The script stops if the run's QH set or baseline differs from the page's run, or if its
micro-Euphemia code hash differs from the current one. No other key changes.
