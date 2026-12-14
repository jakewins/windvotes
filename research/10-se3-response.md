# Step 10: does SE4 wind lower the SE3 price too?

Agent: step 10 (SE3 response), 2026-12-14. Branch `step-10-se3-response`, not merged.
**Status: reviewed** (`research/review-10-se3-and-dayfe.md`: every number reproduced; fixes
H1, M1, M2, M3 and L2 applied here). Exploratory: the page stays spread-only (lead decision,
JOURNAL "lead: step 10 outcome and day-FE check"); it only gains a sentence that holding SE3
fixed is conservative.

**Question.** The page holds SE3 fixed: `SE4_new = SE3 + max(0, spread − β·added)`, β = 0.016.
In history, more SE4 wind also goes with a lower SE3 price. The user asked us to fit
β_SE3 (the SE3 price change per MW of SE4 wind), let SE3 fall in the simulation with SE2 as a
floor, and apply a keep/revert test. The test is: if, at 50 % built under the page model, the
mean SE4 price and the mean of the daily maxima differ by only about 1–2 %, do not merge.

**Short answer.**
- β_SE3 on the page's sample and spec is **0.032 €/MWh per MW [0.016, 0.048]**. That is twice
  β_spread. β_SE4 = β_SE3 + β_spread = 0.049 holds exactly.
- **The β_SE3 estimate is fragile.** It comes almost entirely from Q4 2026. On pooled
  2021–2025 it is 0.004 [−0.019, 0.028]. Leave out 2026 and it is 0.004; leave out any other year
  and it stays 0.033–0.039. With day fixed effects it is 0.016.
- With `se3_moves` (β_SE3 = 0.032 from the first MW) the page model at 50 % built changes a lot:
  the mean SE4 price is **−28 %** (179.6 → 128.9 €/MWh) and the mean daily max is **−19 %**
  (268.4 → 216.3 €/MWh). That is far outside the 1–2 % band. **By the user's rule the change
  matters, so it does not trigger "do not merge".**
- The size depends on how SE3 is allowed to move, and the data cannot say how. `se3_after_close`
  (SE3 falls only with the MW left after the spread is closed) is NTC logic and a lower bound:
  −5.1 % and −1.5 % at 50 %. Under flow-based coupling SE3 can fall earlier, by an unknown
  amount. `se3_moves` is the upper bound. The bracket at 50 % is −5 % to −28 % on the mean, on a
  β_SE3 we do not trust.
- **β_SE3 fails a sanity check (review-10 H1).** In the same regression SE3 falls 0.032 per MW
  of SE4 wind but only 0.005 per MW of rest-of-Sweden wind, which includes SE3's own wind. SE4
  wind reaches SE3 only through the SE3–SE4 link, so it cannot plausibly move SE3 7× more. The
  coefficient picks up southern weather.
- **Decision (lead, after review): `se3_moves` and `se3_after_close` stay off the page.** The
  page keeps spread-only, with one sentence that holding SE3 fixed is conservative. That
  sentence rests on physics (extra supply weakly lowers coupled prices), not on β_SE3.

## 1. β for SE3, SE4 and the spread

Code: `tools/calibrate-headroom/history_beta.py` (`dk-history-beta`). Output:
`data/market/beta_history.csv`, with a new column `outcome` (spread | se3 | se4) and a new
column `mean_outcome_eur_mwh`. The 64 old spread rows are unchanged (checked with
`DataFrame.equals` against the committed file).

Method: the same as the page's β. The regressors are actual SE4 wind (eSett, with Nord Pool on
2026-12-12..13), rest-of-SE wind, DE wind, DE load, SE load, DK1 and DK2 wind, and hour FE. The
sample is the QHs whose spread 24 h earlier was > €30, pooled Q4 2021–2026, with year FE. The
bootstrap uses 2000 draws with 1-day and 3-day blocks of local days, seed 0. Only the outcome
changes. The three outcomes share the design matrix and the bootstrap draws. OLS is linear in
y, so β_SE4 = β_SE3 + β_spread holds exactly, for the point estimate and in every draw. The
script stops if it does not (max |diff| < 1e-9). The sign convention is as before: β > 0 means
more SE4 wind lowers that price.

### Central sample (pooled 2021–2026, lag-24 spread > €30, 9536 QH / 202 days)

| spec | outcome | β €/MWh per MW | 95 % CI, 1-day blocks | 95 % CI, 3-day blocks |
|---|---|---|---|---|
| (c) year FE | spread | **0.0164** | 0.0043 – 0.0279 | 0.0017 – 0.0299 |
| (c) year FE | SE3 | **0.0322** | 0.0157 – 0.0482 | 0.0122 – 0.0495 |
| (c) year FE | SE4 | **0.0485** | 0.0284 – 0.0692 | 0.0256 – 0.0683 |
| (c_weekfe) year-week FE | spread | 0.0128 | −0.0010 – 0.0239 | −0.0048 – 0.0269 |
| (c_weekfe) year-week FE | SE3 | 0.0300 | 0.0171 – 0.0412 | 0.0170 – 0.0399 |
| (c_weekfe) year-week FE | SE4 | 0.0428 | 0.0255 – 0.0566 | 0.0230 – 0.0563 |
| (c_de) + DE price (mediator) | spread | 0.0158 | 0.0040 – 0.0269 | 0.0014 – 0.0289 |
| (c_de) + DE price (mediator) | SE3 | 0.0304 | 0.0159 – 0.0444 | 0.0125 – 0.0468 |
| (c_de) + DE price (mediator) | SE4 | 0.0462 | 0.0295 – 0.0634 | 0.0276 – 0.0637 |

Check: 0.0164 + 0.0322 = 0.0486 ≈ 0.0485 (the difference is CSV rounding; it is exact in the
script).

- **Week FE** absorb slow confounders of price levels: gas, coal and CO2 prices, the hydro
  balance and cold spells at weekly frequency. β_SE3 hardly moves (0.032 → 0.030). The spread β
  falls to 0.013, and its CI now includes 0.
- **DE price** (c_de) is partly a **mediator**: SE4 wind also lowers the DE price (step 9), so
  controlling for it removes part of the effect we want. It is a lower-bound check, not a
  central estimate. β_SE3 falls only a little (0.030).
- **TTF gas** was not added. We found no free source with a clear redistribution licence and
  automated access. The week FE cover gas at weekly frequency, and the DE price covers it within
  the week.

### Other samples (spec c unless noted)

| sample | n QH / days | β_spread | β_SE3 [1-day CI] | β_SE4 |
|---|---|---|---|---|
| pooled 2021–2025, lag-24 > €30 | 4108 / 130 | 0.0179 | **0.0043** [−0.0192, 0.0284] | 0.0222 |
| same, year-week FE | 4108 / 130 | 0.0143 | 0.0192 [−0.0052, 0.0377] | 0.0335 |
| 2026 only, lag-24 > €30 | 5428 / 72 | 0.0164 | **0.0490** [0.0283, 0.0666] | 0.0654 |
| pooled 2021–2026, all QH | 51120 / 533 | 0.0105 | 0.0075 [−0.0004, 0.0158] | 0.0180 |
| pooled 2021–2025, all QH | 44029 / 459 | 0.0102 | 0.0007 [−0.0084, 0.0090] | 0.0110 |

Per year, lag-24 > €30, β_SE3 is: 2021 0.021, 2022 0.106 (10 days), 2023 0.007 (15 days),
2024 −0.032 (23 days), 2025 0.014, 2026 0.049. Every CI before 2026 includes 0. All rows are in
`beta_history.csv`.

Diagnostics on the central sample (point estimates from a scratch run; not in the CSV):

| variant | β_spread | β_SE3 | β_SE4 |
|---|---|---|---|
| all years (central) | 0.0164 | 0.0322 | 0.0485 |
| drop 2021 / 2022 / 2023 / 2024 / 2025 | 0.015–0.018 | 0.033–0.039 | 0.047–0.055 |
| **drop 2026** | 0.0179 | **0.0043** | 0.0222 |
| drop Oct 2026 | 0.0143 | 0.0232 | 0.0375 |
| 2026 Oct only / Nov–Dec only | 0.027 / 0.010 | 0.038 / 0.036 | 0.065 / 0.045 |
| **day fixed effects** (instead of year FE) | **0.0019** | **0.0156** | 0.0175 |
| coefficient on rest-of-SE wind, same regression (spec c) | −0.0068 | **0.0048** | |

What this means:
- The SE3 response is a 2026 result. Before 2026, the SE3 level barely moves with SE4 wind in
  the high-spread state. 2026 has 57 % of the QHs in the pooled sample, so it dominates the
  pooled β_SE3.
- Day FE and the **spread** β (review-10 Part B): the fall from 0.016 to 0.002 is mostly an
  attribution problem between SE4 and DK2 wind inside the day, not a between-day artefact.
  - Under day FE the DK2 coefficient rises from 0.010 to 0.0215, and the SE4 + DK2 sum is
    stable (0.027 → 0.023). Without the DK2 control, day FE gives 0.010.
  - The effect peaks on the same day (leads and lags of ±24/48 h are small), so it is not a
    slow "windy week".
  - With β_SE4 = β_DK2 imposed (an MW in SE4 should move the SE4–SE3 spread at least as much as
    an MW in DK2): year FE **0.0137** [0.0071, 0.0204], day FE **0.0111** [0.0044, 0.0183]
    (3-day blocks [0.0045, 0.0182]). Day FE alone: 0.0019 [−0.0116, 0.0162]. These three are
    new spread rows in `beta_history.csv` (specs `c_eqdk2`, `c_eqdk2_dayfe`, `c_dayfe`).
  - Lead decision: 0.016 stays central; the cautious 0.010 is now data-backed (the within-day
    estimate with equal SE4 and DK2 effects); the page says that within a day SE4's own effect
    cannot be separated from Danish wind and may be smaller.
  - The remaining concern: in 2026 alone even the restricted day-FE estimate is 0.006
    [−0.002, 0.013], and 2026 is the year the simulation runs on.
- corr(SE4 wind, rest-of-SE wind) is 0.47 on this sample. The rest-of-SE control is national,
  so it is mostly SE1/SE2 wind. Wind in southern SE3 moves with SE4 wind and is not controlled.
  That biases β_SE3 upwards: it may pick up "windy in southern Sweden" and not "more SE4 wind".

## 2. SE2 prices (the floor)

`data/market/prices.pqt` already has `price_se2_eur_mwh`. It comes from the step 5 Nord Pool
request (`deliveryArea=SE2,SE3,SE4,…`), so no new fetch was needed. Coverage is
**2026-10-12 00:00 → 2026-12-14 24:00 CET, 6148 / 6148 QH, no nulls**, which is the simulation
period. A cross-check against energy-charts `/price?bzn=SE2` for the same period gave identical
values in every QH (max abs diff 0.0). The download was kept out of the repo.

Licence: energy-charts labels SE2 "for private and internal use only" (the same as SE3 and LT).
Nord Pool redistribution is the open M8 question. SE2 is used only as a floor inside the
simulation, and no SE2 value is published.

In this period SE3 is on average €95 above SE2, with a median of €85. SE3 is below SE2 by more
than €0.001 in 213 QH and equal to it in 33 QH.

## 3. Simulation rule `se3_moves`

Code: `tools/simulate-parks-built/simulate_parks_built.py`, method 8 in `data/sim/README.md`.

```
d3      = min(β_SE3 · added, max(0, SE3 − SE2))       # SE3 drop, ≥ 0
SE3_new = SE3 − d3                                     # = max(min(SE2, SE3), SE3 − β_SE3·added)
SE4_new = SE4 − min(spread⁺, β·added) − d3            # = SE3_new + max(0, spread − β·added) if spread > 0
```

- The floor is `min(SE2, SE3)` and not `SE2`. With a plain SE2 floor, pct = 0 would *raise*
  SE3 in the 213 QH where SE3 < SE2.
- Where spread ≤ 0 (SE4 at or below SE3), SE4 moves down with SE3, and the spread stays as it
  was.
- The SE4 − SE3 spread is the same as under the spread-only rule, so the share of expensive QHs
  removed is identical (checked).
- Checks (all pass, in the run log): pct = 0 reproduces the actual SE4 price and the SE4 and
  SE3 daily maxima bit for bit. SE4_new ≥ SE3_new where spread > 0. SE3_new ≥ min(SE2, SE3).
  SE4_new ≤ the spread-only SE4 in every (draw, QH) (max diff 0). Each draw's daily max is
  ≤ spread-only and does not rise with subset size.
- For `se3_moves`, the SE2 floor binds in 49.8 % of (draw, QH) cells over the two setups.
- Parameters: β_spread = 0.016 (central), β_SE3 = 0.032 (central, checked against the CSV
  within 0.001). Run for central production × {excl_uncertain_zone (the page), all}, all pct,
  K = 2000, on the same draws as the page.
- Two sensitivities use the same code:
  - `se3_moves_b016`: β_SE3 = 0.016. This is about the CI low end (0.0157) and the day-FE
    estimate (0.0156).
  - `se3_after_close`: β_SE3 = 0.032, but SE3 falls only with the MW left after the spread is
    closed, `max(0, added − spread⁺/0.016)`. This is NTC logic and a lower bound: under
    flow-based coupling SE3 can fall before the spread closes (§ 5, review-10 M1).
- **What sets the size (review-10 M2).** `se3_moves` applies β_SE3 linearly with **no cap**,
  far beyond the observed ~2 GW of SE4 wind, and the SE2 floor holds **SE2 fixed** while SE3
  falls up to €95 to meet it (it binds in 48 % of cells at 50 %, excl. Aurora). So the floor
  and the extrapolation, not the data, set how large the effect is.

Outputs (new files only):
- `data/sim/se3_moves.csv`: per (case, variant, pct, rule). Columns: mean SE4 and SE3 price
  (mean and median over draws), the mean of the daily max SE4 and SE3 (p50 across draws per
  day, then the mean over days, which is the page's statistic), and the share removed.
- `data/sim/daily_max_se3moves.pqt`: per (rule, pct, day). Columns: the SE4 daily max p5/p50/p95
  and the **SE3 daily max p5/p50/p95**, which is the moving SE3 line for the chart.

Existing outputs are unchanged. `summary.csv` and `site.json` are byte-identical,
`summary.pqt` and `daily_max.pqt` are frame-identical, and all 101 `pct_*.pqt` files equal the
main repo's. Only the generated `data/sim/README.md` changed: method 8, the file list, the
table and the run log. Runtime was 591 s.

## 4. Keep/revert test

Page model: central production, excl. Aurora, β_spread 0.016, uncapped. "Mean SE4" is the median
over draws of each draw's period-mean price. "Daily max" is the mean over days of the p50 daily
max. The actual values are 211.5 (mean) and 301.0 (daily max).

| built | rule | mean SE4 €/MWh | Δ vs spread-only | mean daily max SE4 €/MWh | Δ vs spread-only | mean SE3 €/MWh |
|---|---|---|---|---|---|---|
| 25 % | spread-only (page) | 193.1 | – | 283.0 | – | 139.4 |
| 25 % | **se3_moves** | 160.8 | **−32.3 (−16.7 %)** | 252.8 | **−30.2 (−10.7 %)** | 107.1 |
| 25 % | se3_moves_b016 | 175.8 | −17.3 (−9.0 %) | 266.9 | −16.1 (−5.7 %) | 122.1 |
| 25 % | se3_after_close | 191.1 | −2.0 (−1.0 %) | 282.2 | −0.8 (−0.3 %) | 137.5 |
| 50 % | spread-only (page) | 179.6 | – | 268.4 | – | 139.4 |
| 50 % | **se3_moves** | 128.9 | **−50.7 (−28.2 %)** | 216.3 | **−52.1 (−19.4 %)** | 88.7 |
| 50 % | se3_moves_b016 | 147.7 | −31.9 (−17.8 %) | 237.7 | −30.7 (−11.4 %) | 107.5 |
| 50 % | se3_after_close | 170.4 | −9.2 (−5.1 %) | 264.3 | −4.1 (−1.5 %) | 130.2 |
| 100 % | spread-only (page) | 164.7 | – | 249.2 | – | 139.4 |
| 100 % | **se3_moves** | 97.5 | **−67.3 (−40.8 %)** | 177.7 | **−71.5 (−28.7 %)** | 72.2 |
| 100 % | se3_moves_b016 | 113.3 | −51.4 (−31.2 %) | 195.9 | −53.3 (−21.4 %) | 88.0 |
| 100 % | se3_after_close | 133.6 | −31.1 (−18.9 %) | 225.6 | −23.6 (−9.5 %) | 108.3 |

The same comparison with Aurora included (variant `all`) is in `data/sim/README.md`. At 50 %,
`se3_moves` gives −37.6 % and −27.5 %.

**Test result.** The user's rule ("both differ by only ~1–2 % → do not merge") is **not
triggered** for `se3_moves`. Both metrics move by far more than 2 % at every level.
`se3_after_close` is borderline: the daily max (−1.5 %) is inside the band, and the mean
(−5.1 %) is not.

## 5. Why I still advise against wiring `se3_moves` in

1. **One year drives it.** β_SE3 is 0.004 on 2021–2025 and 0.049 on 2026. A page that claims
   "SE3 would also have been about €50 cheaper" would rest on one autumn.
2. **Levels are more confounded than the spread.** Southern SE3 wind is not controlled and moves
   with SE4 wind (r 0.47 against national rest-of-SE wind). Week FE do not remove it, because
   it is weather within the week.
3. **β_SE3 fails a physical sanity check (review-10 H1, the main reason).** In spec (c) on the
   central sample, SE3 falls 0.0322 €/MWh per MW of SE4 wind but only 0.0048 per MW of
   rest-of-Sweden wind (with day FE: 0.0156 against 0.0054). Rest-of-SE wind includes SE3's own
   wind, and SE4 wind can reach the SE3 price only through the SE3–SE4 link. It cannot
   plausibly move SE3 several times more than wind inside SE3/SE2/SE1. The SE4 coefficient picks
   up a southern weather state: uncontrolled south-SE3 wind and regional weather. Before any
   SE3-moves sensitivity is used again, eSett SE3 wind should be added as its own control.
4. **Neither rule is the mechanism (review-10 M1).** The argument "while the SE3→SE4 link is
   congested, extra SE4 wind lowers SE4, not SE3" is NTC reasoning. Under flow-based coupling
   (since 2024-10-29) an SE4 injection changes flows on every CNEC through its PTDFs, including
   the SE2→SE3 lines. SE3 is on average €95 above SE2 here, so those constraints bind most of the
   time, and an SE4 injection can relieve them and lower SE3 before the SE4–SE3 spread closes.
   `se3_after_close` is therefore an NTC-style **lower bound**, and `se3_moves` the **upper
   bound** given β_SE3. How much SE3 really moves would need the PTDF split, which the repo does
   not have (no CNEC shadow prices or flows). At 50 % the bracket is −5 % to −28 % on the mean
   SE4 price.
5. **The floor and the extrapolation set the size, not the data (review-10 M2).** The SE2 floor
   holds SE2 fixed while SE3 falls up to €95 to meet it; once they meet, the zones couple and
   more wind would lower SE2 too, which the model ignores. The floor binds in 48 % of
   (draw, QH) cells at 50 % (excl. Aurora). β_SE3 is also applied linearly, with no cap, to
   several GW beyond the observed ~2 GW (the spread rule has a capped comparison; this one does
   not).
6. **The direction is safe.** SE3 moving can only lower SE4 (checked), so the spread-only page is
   conservative on this point. One caveat sentence covers it honestly.

Page caveat (added in the review-fix commit, method section, key `method.se3_fixed` in
sv.json): holding SE3 fixed is conservative; in the data SE4 wind also goes with a lower SE3
price, but that estimate is too uncertain to use.

## Open issues

- The SE3 level β is not robust and fails the H1 sanity check (§ 5). Do not use it without an
  eSett SE3 wind control.
- Day FE and the spread β: resolved by review-10 Part B and the lead (§ 1). The new spread rows
  `c_dayfe`, `c_eqdk2`, `c_eqdk2_dayfe` are in `beta_history.csv`. Open: in 2026 alone the
  restricted day-FE estimate is 0.006 [−0.002, 0.013].
- Southern-SE3 wind is not a control. A control from eSett (MBA SE3 wind) is possible, since
  eSett has SE3 actuals under the same CC0 licence.
- TTF gas is not controlled (no free, licensed source found). The week FE partly cover it.
- SE2 and SE3 prices carry the energy-charts "private and internal use" label, and the Nord Pool
  M8 question applies. If an SE3 line that moves is ever shown, it is derived from SE2/SE3
  prices.
- Export: `export_site_data.py` now filters `outcome == "spread"` when it reads
  `beta_history.csv` (otherwise the new rows would give 3 matches). It was checked by calling
  `build_wind_spread`, which matches the committed `site/data/wind-spread.json` exactly. The
  export was re-run in the review-fix commit (`--final`), so the manifest has the new hash.
