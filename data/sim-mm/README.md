# data/sim-mm — micro-Euphemia Monte Carlo: SE3 + SE4 prices if N % of the refused parks had been built

Step 15D in TASK.md. An alternative path to `data/sim/` (the β regression model that the page
uses). Instead of the rule `SE4_new = SE3 + max(0, spread − β·added_MW)`, every QH is re-cleared
with the micro-Euphemia flow-based model of step 15C (`tools/micro-euphemia`), with the added wind
as a supply shift in SE3 and SE4. **Since step 15E (user 2026-12-17) this is the page's model:**
the page reads run `central_combined` through `data/sim-mm-site/site.json` (`tools/sim-mm-site`,
then `tools/export-site-data`); the neighbour-response sentence in the method also reads
`resp_x0.25_combined` / `resp_x4_combined`. `data/sim/` (the β model) is unchanged and no longer
on the page; sim-mm still uses its SE4 park set and build orders. Comparison report:
`research/15d-comparison.md`.

Made by `tools/sim-mm/sim_mm.py`:

    uv run --package sim-mm sim-mm points              # writes work/points_<run>.pqt
    uv run --package sim-mm sim-mm run <run>           # micro-euphemia-batch -j 16 on one run
    uv run --package sim-mm sim-mm aggregate           # writes this folder from work/out_<run>.pqt

(In the agent sandbox `uv run` cannot lock its cache; the runs used `.venv/bin/python
tools/sim-mm/sim_mm.py ...` with `PYTHONPATH=tools/sim-mm`, which is the same code.) The point
and cleared-point files in `work/` are several GB and gitignored; everything is deterministic
(seeded), so they can be rebuilt. Runtime of the overnight run: see "Runs" below.

**Current state (2026-12-17 overnight re-run, commit e0bc06e):** 126 parks (47 SE4 + 79 SE3,
rule A), micro-Euphemia after the shadow-price noise fix (15C "Current model"), K = 100 for
`central_combined` and `central_combined_barseback`, K = 20 for the two neighbour-band runs. The
other runs in `RUNS` were not re-run and are not in the aggregates (see "Runs").

## Inputs

- QH grid, actual prices, SE4 parks and their production: exactly data/sim's
  (`household_bill.sim_inputs()`, i.e. `simulate_parks_built`'s own joins and filters):
  6148 QH, 2026-10-11 22:00 UTC to 2026-12-14 23:00 UTC (end exclusive), keyed on the UTC QH
  start. SE4 park set = data/sim's `excl_uncertain_zone` (47 parks, 7 offshore, 11.08 GW;
  **Aurora excluded**, as the page central).
- SE3 parks: the 79 parks with `counted = true` in `data/vetoed-production-se3-parks.csv`
  (`overlap.counted` and `in_scope`, after the 2026-12-17 rule-A clean-up; 69 onshore + 10
  offshore, 18.21 GW; `checks.txt`). Sylen, Gävle Öst and the lake park Vänerhavet are not
  counted (15A lead decision, pending sign-off) and so are out. Production from
  `data/vetoed-production-se3.pqt` (same keys as the SE4 file; SE4 calibration `LEVEL_CAL`,
  15A central, conservative: it under-predicts the built SE3 fleet by about 22 %).
- Production case **central** for both zones: onshore × 1, offshore × 1.171
  (`simulate_parks_built.PRODUCTION_CASES`). (The K = 50 run counted the lake park Vänerhavet,
  `kind = offshore`, with the offshore factor; review-15d-points L4. It is out of the rule-A list.)
- Market model: `tools/micro-euphemia` at commit 9fd43b9 (15C round 3 plus the shadow-price noise
  fix and `extra_supply`; the K = 50 run used fe5f64d, before the fix), `ModelParams()` defaults:
  15B supply curves with price-responsive demand (pending sign-off), JAO Nordic flow-based domain
  per QH, responsive neighbours, Konti-Skan / SwePol re-cleared per QH (`hourly_blocks="free"`,
  pending sign-off), added wind bid at −2 EUR/MWh and curtailable there.
- November bill: `data/household/load.pqt` (`load_kwh`, the central air-to-water villa) and
  `data/household/params.toml` `[bill]`, through `household_bill.electricity_cost_sek`
  (Σ load × (spot × EUR/SEK + markup) × 1.25). Not reinvented.

## Method

1. **Build orders (draws).** Same convention as data/sim method 3: a draw is a random permutation
   of the park list; at pct the first m = round-half-up(pct/100 · n) parks are built, so subsets
   are nested across pct (each draw is monotone in pct; common random numbers).
   - `combined` runs: **one** permutation over the combined list of 126 parks (the 47 SE4 parks in
     data/sim's order, then the 79 SE3 parks by slug), `numpy.random.default_rng([20261217, 0])`.
     So pct is the share of *all* 126 parks; the number of SE4 parks built varies by draw (mean
     23.3 at 50 %, `n_parks_se4_mean`; review-15d-points M1). The park list hash is in `checks.txt`.
   - `se4_only` runs: **data/sim's own build orders** for `excl_uncertain_zone`
     (`default_rng([20261213, 1])`), the first K of its 2000. `aggregate` checks that all 2000 of
     them reproduce `data/sim/summary.pqt`'s mean SE4 price at every pct (difference 0).
   - `se3_only`: SE3 parks only, `default_rng([20261217, 1])` (decomposition / cross effects).
2. **Added MW per QH** = Σ central production of the drawn parks, SE3 parks to SE3 and SE4 parks
   to SE4. `aggregate` re-derives every point's MW from the build orders and stops unless they
   equal the cleared file's pass-through columns exactly.
3. **Clearing.** Each (QH, added_mw_se3, added_mw_se4) point is cleared by
   `micro-euphemia-batch` (exact region-caching engine = `clear_qh`). pct 0 is one point per QH.
4. **Exclusion.** The 32 QH of 2026-11-06 with no JAO net positions (`status = no_fb_data`) are
   excluded from every mm statistic **and** from the β statistics computed here (6116 QH used).
   In the November bill they keep the actual price under both models (32 of 2880 November QH).
5. **Anchoring.** The counterfactual price is `actual + (model(pct, draw) − model(0))` per QH and
   zone, so pct 0 reproduces the actual prices exactly, as data/sim does. The model's own baseline
   error is small (mean +0.09 SE3 / +0.12 SE4 EUR/MWh, |max| SE4 0.66, 15B step grid; `checks.txt`);
   `mean_price_*_raw_model_eur_mwh` in the summary are the unanchored model means (they differ by
   about 0.1 EUR/MWh). Anchoring can put a price slightly below the −2 floor (down
   to −2.66 EUR/MWh) where the model's baseline is above actual; harmless for means
   (review-15d-aggregate L3).
6. **β on the same draws.** For every run, the page rule (β 0.011, uncapped, SE3 fixed) is applied to
   the same draws' added SE4 MW, on the same 6116 QH; in the 32 excluded QH it also keeps the
   actual price (bill, `pct_NNN.pqt`). This is the apples-to-apples comparison; the
   published data/sim numbers (K = 2000, 6148 QH) are shown next to it for reference only. Using
   the first 50 of 2000 draws shifted the β mean by about 1–2 EUR/MWh (K = 50 run;
   review-15d-points M2).
7. **Statistics** (as data/sim): per QH quantiles across draws; period means are means over draws
   of each draw's period mean (median, p5, p95 also given); **daily max** = per draw the max over
   the local day's QH (Europe/Stockholm), then p5 / p50 / p95 over draws (not the max of per-QH
   medians); "expensive" = SE4 − SE3 > 10 EUR/MWh (strict), with **both** prices from the model
   (SE3 moves too), share removed = 1 − n_after / n_before (QH that become expensive count
   against it; their number is `n_newly_expensive_mean`). Because mm's SE3 moves, this is not β's
   definition; `share_expensive_qh_removed_vs_actual_se3` uses β's (mm SE4 vs actual SE3)
   (review-15d-aggregate M2). November bill per draw, median over draws. Daily max on
   2026-11-06 is over its 64 QH with FB data (published data/sim uses all 96; negligible).
9. **SE3 add-on** (`analysis.md`, review-15d-aggregate M1): for each combined draw, the SE4-only
   cube of the same QH is interpolated at the draw's own SE4 MW (valid: with no SE3 wind the SE4
   price depends only on SE4 MW); the remaining drop is attributed to the SE3 parks (counted after
   the SE4 parks).
8. **Flags.** `near_floor_*`: the zone price is within 0.5 EUR/MWh of the −2 EUR/MWh floor (the
   15B price-taking floor and the added-wind bid; such prices rest on 15B's turndown assumption).
   `curtailed_*`: added wind curtailed > 1 MW. `displaced_floor_*`: existing floor-price supply
   backed down or added wind curtailed > 1 MW. `outside_validated`: added SE3 > 5.5 GW or SE4 >
   3.8 GW (the 15C validated range). `se4_up_1eur`: SE4 above actual + 1 EUR/MWh (SE3 wind raising
   SE4, a legitimate flow-based effect, 15C review 2). `spill/lol`: the −500 / +4000 guards.

## Runs

`RUNS` in `sim_mm.py`. Central runs on the 21-level grid 0, 5, …, 100 (`Run.k` = 50; the current
files use K = 100 for `central_combined` and `central_combined_barseback`, 12.3 M points each);
sensitivity runs K = 20 on 0, 10, 25, 50, 75, 100 (0.62 M points each). K is `Run.k` by default;
`sim-mm points --k K <run>...` overrides it for the named runs and writes
`work/points_<run>.k.json`, which `run`/`aggregate`/`analyse`/`tools/sim-mm-site` read (a run's K
is set once, at `points`).

**Overnight re-run, 2026-12-17** (after the rule-A clean-up and the shadow-price noise fix; JOURNAL
2026-12-17): `points --k 100 central_combined central_combined_barseback`, then at `-j 16`
`central_combined` 2 h 55 min, `central_combined_barseback` 2 h 38 min, `resp_x0.25_combined` +
`resp_x4_combined` (K = 20) 24 min together; all exit 0, same micro-Euphemia source hash. These
four runs are the aggregates. The other runs (`central_se4_only`, `se3_only`, `se3fit_combined`,
`ksfixed_*`, `resp_*_se4_only`) were made on the old 146-park list before the fix and were not
re-run; their `out_<run>.runtime.json` are moved to `work/stale-pre-ruleA`, so `aggregate` skips
them, and they are not in `tables.md` / `analysis.md`
(their K = 50 / K = 20 results are in `research/15d-comparison.md`, historical). Run status and
checks: `checks.txt`.
Results: `tables.md`, `analysis.md` (both generated).

**Barsebäck run (step 16, the page's toggle).** `central_combined_barseback` = `central_combined`
(same seeded build orders, so give both the same `--k`) plus Barsebäck 1+2 as a constant SE4
supply block of 1 200 MW net in every QH (`data/market/barseback.json`; 100 % availability, the
user's "fully working" plant), bid at −2 EUR/MWh like 15B's existing nuclear
(`--param extra_supply=SE4:1200:-2`; micro-Euphemia `ModelParams.extra_supply`). It is
**anchored on `central_combined`'s pct 0** (`Run.anchor`; `summary.pqt` column `anchor`): price =
actual + (model with Barsebäck at pct − model without Barsebäck at 0), so its pct 0 is the effect
of Barsebäck alone and its pct-0 bill is not the actual bill. `aggregate` therefore needs
`central_combined` finished first, and `analyse` skips the run. The flags (`near_floor`,
`displaced_floor`) count the block as floor supply. Guards: `run` records the run's params and a hash of the
micro-Euphemia source in `work/out_<run>.runtime.json`; `aggregate` stops unless the anchored run
and its anchor were cleared with the same code and with the params in `RUNS` (so a changed
`barseback.json` forces a re-run), and adds the anchor to a named run list. The β columns of the
anchored run are NaN (β has no Barsebäck).

**Ringhals runs (step 17, the page's Ringhals toggle).** `central_combined_ringhals` =
`central_combined` plus Ringhals 1+2 as a constant SE3 supply block of 1 733 MW net in every QH,
bid at −2 EUR/MWh, placed in the grid on SE4's side of Snitt 3
(`--param extra_supply=SE3:1733:-2 --param "extra_supply_ptdf=SE3:SVK_SNITT_3 (ÖST>VÄST)@SE4;SE3:SVK_SNITT_3 (SE3)@SE4"`;
`data/market/ringhals12.json`). `central_combined_barseback_ringhals` has both plants. Both are
anchored on `central_combined` like the Barsebäck run. Their `Run.k` is 20 (the user's "a handful
of runs"): `points` makes draw d's build order from the same seed for any K, so they use the first
20 of `central_combined`'s orders; give them `--k 100` to match the page's run exactly.

## Files

| file | content |
|---|---|
| `summary.pqt`, `summary.csv` | one row per (run, pct): draws, QH used/excluded, parks and GW built per zone (mean over draws), added MW mean/max per zone, period means (mm anchored, mm raw, β same draws), expensive share removed (mm, β), mean daily max p50 (mm SE4, β SE4, mm SE3), flag shares, November bill (mm median/p5/p95, β median, actual), baseline error |
| `pct_NNN.pqt` | one row per (run, QH) at that pct: actual prices, `price_se4/se3_p5/p50/mean/p95_eur_mwh` (mm, anchored), `price_se4_beta_p50_eur_mwh` (β same draws), `share_draws_expensive(_beta)`, `added_mw_se3/se4_median`, flag shares, `qh_ok` (false = excluded QH; its prices are the actual). Float32, prices rounded to 0.01 |
| `daily_max.pqt` | one row per (run, pct, local day): `n_qh` (QH used), actual SE4/SE3 daily max, mm SE4 daily max p5/p50/p95, mm SE3 daily max p50, β SE4 daily max p50 (same draws) |
| `tables.md` | generated comparison tables |
| `analysis.md` | generated diagnostics: where the SE4 drop comes from (floor, validated range), drop per added GW, matched SE3 add-on, SE4 rises, peak days |
| `checks.txt` | park sets, park-list hash, per-run status counts and checks |
| `work/` | gitignored: `points_<run>.pqt` (inputs), `out_<run>.pqt` (every cleared point, all 15C output columns), logs |

## Energiforsk/Profu comparison (`profu_se4_offshore`, 2026-12-18)

A like-for-like check against Energiforsk rapport 2026:1213 (Profu; review:
`research/review-energiforsk.md`; their figures: `data/market/energiforsk_2026_1213.json`).
**It is not a build-order run.** Generic offshore wind of 650 and 1 300 MW nameplate is added in
SE4 only, with nothing in SE3. The profile is Profu's: observed DK2 offshore wind
(`data/market/dk.pqt` `dk2_wind_offshore_mw`, Energinet), divided by its maximum in the period
(986 MW), so CF 0.435.
- Interior gaps are interpolated.
- The file ends 2026-12-14 07:00 UTC, so the last 63 QH carry its last value.
- The model is `ModelParams()` defaults, the same as `central_combined`. The change is anchored
  as everywhere: model(capacity) − model(0), over the 6 116 QH with FB data.

    PYTHONPATH=tools/sim-mm .venv/bin/python tools/sim-mm/sim_mm.py points profu_se4_offshore
    PYTHONPATH=tools/sim-mm .venv/bin/python tools/sim-mm/sim_mm.py run profu_se4_offshore -j 6
    PYTHONPATH=tools/sim-mm .venv/bin/python tools/sim-mm/sim_mm.py compare

`compare` writes `profu_se4_offshore.json`: per capacity, the mean added MW, the SE4 and SE3
change, the share of the mean and of the load-weighted SE4 price (eSett SE4 consumption), the
value factor, the share exported (ΔNP) and the share curtailed. `aggregate` skips the run
(`CUBE_BUILDS`). The 18 444 points took 288 s at `-j 6`.

Results (SE4 mean 211.2 €/MWh):
- 650 MW: −5.7 €/MWh, −2.7 %.
- 1 300 MW: −11.6 €/MWh, −5.5 %. Load-weighted −5.1 %.

Profu's numbers for the same build are −5.1 / −6.2 €/MWh, −9.4 / −9.5 %, for 2024 / 2025.
`tools/sim-mm-site` passes the block to `site.json` `energiforsk`, and the method's "Andra
beräkningar" paragraph uses it.
