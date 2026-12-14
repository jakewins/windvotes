# Step 10: does SE4 wind lower the SE3 price too?

Agent: step 10 (SE3 response), 2026-12-14. Branch `step-10-se3-response`, not merged.
**Status: unreviewed.** This is exploratory. The page and its data are unchanged.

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
- But the size of the change depends on how SE3 is allowed to move. A version that follows the
  grid mechanism (SE3 falls only with the MW left after the spread is closed) gives −5.1 % and
  −1.5 % at 50 %. The daily max is then inside the 1–2 % band.
- **Recommendation (lead and user decide): do not put `se3_moves` on the page now.** The effect
  is large, but it rests on a β that one year produces, on a price level that is more exposed to
  confounding, and on a rule that lets SE3 fall while the SE3→SE4 link is still congested. Keep
  the spread-only page model. Add a caveat that SE3 would probably fall too, so the page is
  conservative on this point. If the lead wants SE3 to move, use `se3_after_close` in the method
  section, not `se3_moves` in the hero.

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

What this means:
- The SE3 response is a 2026 result. Before 2026, the SE3 level barely moves with SE4 wind in
  the high-spread state. 2026 has 57 % of the QHs in the pooled sample, so it dominates the
  pooled β_SE3.
- Within a day (day FE), SE4 wind still goes with a lower SE3 price (0.016). The spread effect
  almost disappears within a day (0.002). That is a finding about the **spread** β too: most of
  its identification comes from differences between days. It is reported here and was not
  followed up (open issue).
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
    closed, `max(0, added − spread⁺/0.016)`. While the SE3→SE4 link is congested (spread > 0),
    an extra MW in SE4 should lower the SE4 price and leave SE3 alone. SE3 should start to
    fall only once the two zones are coupled.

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
3. **The rule does not follow the mechanism.** While the spread is positive, the SE3→SE4 link is
   congested. Extra SE4 wind then lowers SE4, not SE3. In the regression both happen together,
   because the high-spread sample mixes congested and uncongested QHs. Applied per QH from the
   first MW, β_SE3 double counts. `se3_after_close` respects the mechanism, and it shrinks the
   effect by a factor of about 5 at 50 %.
4. **The SE2 floor does much of the work.** It binds in half of the cells. SE3 is on average
   €95 above SE2 in this period, so the floor allows large falls. Whether south-Swedish wind
   would relieve the SE2→SE3 cut that much is a flow-based question that this regression cannot
   answer.
5. **The direction is safe.** SE3 moving can only lower SE4 (checked), so the spread-only page is
   conservative on this point. One caveat sentence covers it honestly.

Suggested caveat (for a later step, if the lead agrees): "Modellen håller SE3-priset fast. I
verkligheten hade mer vind i SE4 troligen sänkt SE3-priset något också, så sänkningen i SE4 är
snarare underskattad än överskattad."

## Open issues

- The SE3 level β is not robust (see § 5). It needs an adversarial review before any use.
- Day FE remove most of the **spread** β on the central sample (0.0164 → 0.0019; β_SE3 0.016
  survives). This is outside step 10's scope, but it matters for the page's β. It was not in
  the step 11 review.
- Southern-SE3 wind is not a control. A control from eSett (MBA SE3 wind) is possible, since
  eSett has SE3 actuals under the same CC0 licence.
- TTF gas is not controlled (no free, licensed source found). The week FE partly cover it.
- SE2 and SE3 prices carry the energy-charts "private and internal use" label, and the Nord Pool
  M8 question applies. If an SE3 line that moves is ever shown, it is derived from SE2/SE3
  prices.
- Export: `export_site_data.py` now filters `outcome == "spread"` when it reads
  `beta_history.csv` (otherwise the new rows would give 3 matches). It was checked by calling
  `build_wind_spread`, which matches the committed `site/data/wind-spread.json` exactly. The
  site export was **not** re-run, so `site/data/manifest.json` still has the old
  beta_history.csv hash until the next export.
