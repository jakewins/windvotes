# Step 13a: how much does SE3 wind move prices?

Agent: step 13a author, 2026-12-16. **Status: reviewed** (research/review-13a-se3-beta.md; the
review's corrections are marked "Review:" below). Part of step 13 (SE3 scoping, TASK.md).
Code: `tools/fetch-market-history/fetch_market_history.py --se-zones` (data) and
`tools/calibrate-headroom/history_beta.py` (`dk-history-beta`, function `step13a_rows`). Output:
rows appended to `data/market/beta_history.csv` (the 195 earlier rows are byte-identical, checked
with `cmp` on the first 196 lines). Nothing in the sim, the page or the site changed.

## Short answer

- **β_SE3SE2 (per MW of SE3 wind, on the SE3−SE2 spread) = 0.015 €/MWh per MW, 95 % CI
  [0.008, 0.023]** (1-day blocks; 3-day blocks [0.008, 0.022]). Pooled Q4 2021–2026, QHs whose
  SE3−SE2 spread 24 h earlier was > €30, year FE, 19 756 QH / 366 days. It is stable: €10
  threshold 0.014, leave-one-year-out 0.012–0.017, week FE 0.015, day FE 0.010, all QH 0.011.
- The SE3−SE2 response is almost all **SE3 falling**: SE3 wind lowers SE3 by 0.016 per MW and SE2
  by only 0.001. **SE4 falls by about the same as SE3 (0.016)**; the SE4−SE3 spread does not move
  (−0.000). For 13b, SE3 wind therefore lowers the SE4 price (the page's area) per MW by roughly as
  much as SE4 wind does under the page's β of 0.016.
  **Review (H2): this SE4 number is not identified.** SE3 wind "lowers SE4" by 0.023 when
  SE4−SE3 was congested the day before and by only 0.007 when it was coupled, which is
  physically backwards. It is the same southern-weather confounding as the page-β problem.
  For 13b, bound the SE4 effect of SE3 wind between 0 (NTC, link congested) and the SE3 drop.
  Do not use the SE3 drop as the central SE4 effect.
- **Sanity check (review-10 H1) passes on point estimates.** Per MW, SE3 wind moves the SE3 price
  more than SE4 wind does in every pooled sample (0.016–0.019 vs −0.002–0.012). The difference is
  significant only on all QH (0.018 [0.005, 0.032]). It fails in the point estimate in Q4 2026
  alone (−0.006, CI ±0.03).
- **β_SE3 for SE4 wind shrinks: 0.031 → 0.012 [−0.006, 0.030]** with SE3 wind controlled (step-6
  sample). The step-10 0.032 was largely SE3 wind.
- ⚠ **FLAG: the page's β_spread does not survive the SE3 control.** On the same 9 387 QH, spec (c)
  gives 0.016 [0.004, 0.028]; adding SE3 wind (c13) gives **0.003 [−0.011, 0.018]** (3-day
  [−0.011, 0.020]). The CI still contains 0.016 and 0.010. The drop comes from Q4 2026: leave 2026
  out and it is 0.024 [0.000, 0.049]; leave any other year out and it is −0.001…0.004. The page
  is **not** changed here. This needs a lead/user decision (see §5).
- **Observed SE3 wind range:** max 3 870 MW (Q4 2026); per-year max 2 833 → 3 870 MW, p99 2 630 →
  3 660 MW, mean 1 184 → 1 700 MW (Q4 2021 → Q4 2026). On the β_SE3SE2 sample, max 3 870 MW and
  p99 3 558 MW.

## 1. Data

**eSett SE1, SE2, SE3 actual wind.** `fetch-market-history --se-zones --years 2021 … 2026` adds
`data/market-history/se_zones_q4_<YYYY>.pqt` (same 8 836-QH grid as `q4_<YYYY>.pqt`, which is not
touched). Source: eSett open data EXP16 per MBA (CC0), the same endpoint and MWh→MW conversion as
SE4. Columns: `se{1,2,3}_wind_mw`, `se{1,2,3}_prod_total_mw`, `se3_wind_native_resolution_min`,
`price_se2_eur_mwh`. SE3 has no `windOffshore` values; `wind` + `windOffshore` is used as for SE4.

**Day guard (kept and extended).** Per zone, a local day is nulled if (a) it is in the reviewed
`ESETT_BAD_DAYS` (2026-12-12, -13; applied to every zone), (b) the zone has ≥ 4 QH with total
production exactly 0, or (c) SE1+SE2+SE3+SE4 eSett wind is < 50 % of energy-charts national wind
(day means, national > 500 MW). In 2021–2026 the four-zone/national day ratio is 0.62–1.22
(median ≈ 1.0), so (c) only catches missing zones. Hits: 2026-12-12/13 (list), 2026-12-14 (rule c,
SE2/SE3), 2026-12-15 (rule b, all). An earlier draft rule that compared each zone with its average
share of national wind was dropped: zone shares vary a lot with weather (it nulled 15+ valid days).
Coverage: 1.0 for 2021–2025; 0.78 for 2026 (`se_zones_coverage.json`).

**Validation.** Per year, SE1+SE2+SE3+SE4 eSett wind vs energy-charts national wind: mean ratio
0.98–1.04, r 0.986–0.992. The energy-charts SE2 price equals Nord Pool `prices.pqt` SE2 in all
6 148 overlapping QH of 2026 (max abs diff 0.0).

**SE2 prices and licences.** The repo had SE2 only for Q4 2026 (Nord Pool, `data/market/prices.pqt`).
History comes from energy-charts `/price?bzn=SE2`, whose `license_info` is "for private and internal
use only … EPEX SPOT SE" (stored in `licence_info.json`), like SE3 and LT. The SE2 prices and the
SE3−SE2 spread are used internally only; nothing derived from them is published. The β values
are statistics, but if the page ever shows SE2/SE3 price levels, the licence question (Nord Pool
licence pending, plan M8) applies. eSett wind is CC0.

## 2. Method

As the page's β (`history_beta.py`): OLS with hour-of-day FE and year FE (pooled), day-block
bootstrap (2000 draws, seed 0, 1-day and 3-day blocks of local days), pooled Q4 2021–2026.

- **Spec c13 regressors:** SE4 wind, SE3 wind, SE1+SE2 wind (all eSett), DK1, DK2 wind (Energinet),
  DE wind, DE load, SE load (energy-charts).
- **Outcomes** (same design and draws): SE2, SE3, SE4 prices, the SE4−SE3 spread (`spread`) and the
  SE3−SE2 spread (`se3_minus_se2`). The identities SE4 = SE3 + spread and SE3 − SE2 = se3_minus_se2
  are checked on the estimates (the script stops if |diff| > 1e-9).
- **Sign:** β = −coefficient, so β > 0 means more of that wind lowers the outcome.
- **Filters:** `lag24_se3se2_gt30` / `_gt10` (SE3−SE2 spread in the same QH 24 h earlier > €30 /
  > €10; analogue of step 6), `all`, and the step-6 `lag24_spread_gt30` (SE4−SE3).
- **CSV labels:** spec `c13:<regressor>` (one row per coefficient), `c13_weekfe:`, `c13_dayfe:`,
  `c13_restpooled:se4_wind` (SE1+SE2+SE3 eSett as one rest-of-SE regressor, i.e. spec (c) on eSett
  data), `c13_nose3:se4_wind` (SE1+SE2 separate, SE3 omitted), `c_13asample` (spec (c) refitted on
  the c13 sample), `c13:se3_minus_se4_wind` (paired difference from the same draws). Samples
  `pooled_2021_2026`, `pooled_2021_2026_excl_<Y>` (leave-one-year-out), and single years.
- **Sample change:** SE1–SE3 eSett is null on 2026-12-12/13, where step 6 used Nord Pool SE4 wind,
  so the step-6 sample is 9 387 QH / 200 days here (was 9 536 / 202). Spec (c) on this sample
  gives the same β (0.0161 vs 0.0164), so the sample change does not matter.
- **Correlations** (SE3−SE2 > €30 sample): SE4–SE3 wind 0.76, SE4–DK2 0.75, SE3–DK2 0.49,
  SE3–SE1+SE2 0.46, SE4–SE1+SE2 0.23.

## 3. 13a(a): the SE3−SE2 spread

β on `se3_minus_se2`, spec c13, pooled 2021–2026 (€/MWh per MW; CI 1-day blocks, then 3-day):

| filter | n QH / days | mean SE3−SE2 | **SE3 wind** | SE4 wind | SE1+SE2 wind | DK2 wind |
|---|---|---|---|---|---|---|
| lag24 SE3−SE2 > €30 | 19 756 / 366 | 79.1 | **0.0151** [0.0077, 0.0229] / [0.0078, 0.0221] | 0.0010 [−0.017, 0.018] | −0.0096 [−0.012, −0.007] | 0.0303 [0.012, 0.049] |
| lag24 SE3−SE2 > €10 | 25 466 / 410 | 67.4 | 0.0140 [0.0082, 0.0208] / [0.0073, 0.0206] | −0.0005 | −0.0082 | 0.0289 |
| all QH | 50 928 / 531 | 41.0 | 0.0109 [0.0066, 0.0154] / [0.0062, 0.0154] | 0.0035 | −0.0071 | 0.0244 |
| step-6 sample (SE4−SE3 > €30) | 9 387 / 200 | 76.5 | 0.0185 [0.0104, 0.0281] | 0.0041 | −0.0118 | 0.0197 |

Robustness of the SE3-wind β (filter > €30):

| variant | β [1-day CI] |
|---|---|
| year FE (central) | 0.0151 [0.0077, 0.0229] |
| year-week FE | 0.0154 [0.0068, 0.0241] |
| day FE | 0.0097 [0.0027, 0.0169] |
| leave out 2021 / 2022 / 2023 / 2024 / 2025 / 2026 | 0.0127 / 0.0162 / 0.0154 / 0.0167 / 0.0155 / 0.0120 |
| single year 2021 / 2022 / 2023 / 2024 / 2025 / 2026 | 0.0187 / 0.0020 / −0.0062 / 0.0107 / 0.0171 / 0.0179 |

The single years 2022 and 2023 have few high-spread QH (2 272 / 1 436) and wide CIs (±0.03).

Where the SE3−SE2 effect lands (filter > €30, SE3 wind): SE3 **0.0161** [0.0080, 0.0241], SE2 0.0010
[−0.006, 0.008], SE4 **0.0159** [0.0072, 0.0242], SE4−SE3 spread −0.0002 [−0.004, 0.004].
Physically consistent: when the SE2→SE3 cut binds, extra SE3 wind stays south of it. SE3 and SE4
fall together, so the SE3–SE4 link is not the binding constraint for this wind. The other
coefficients also make sense: SE1+SE2 wind lowers SE2 (0.013) far more than SE3 (0.004), so it
*widens* SE3−SE2 (−0.0096). DK2 wind lowers SE3 more than SE2 (0.030 on SE3−SE2), which fits
DK2–SE4–SE3 coupling.

## 4. 13a(b): SE3 price and SE4−SE3 spread on the step-6 sample

Step-6 sample (lag24 SE4−SE3 > €30), 9 387 QH / 200 days, pooled, year FE. β for **SE4 wind**:

| spec | rest-of-SE regressors | SE3 price | **SE4−SE3 spread** | SE4 price |
|---|---|---|---|---|
| (c) on this sample (`c_13asample`) | national − SE4 (energy-charts) | 0.0314 [0.015, 0.047] | **0.0161** [0.0035, 0.0279] | 0.0476 |
| `c13_restpooled` | SE1+SE2+SE3 eSett, one coefficient | 0.0333 [0.017, 0.049] | 0.0163 [0.0040, 0.0280] | – |
| `c13_nose3` | SE1+SE2 eSett, SE3 omitted | 0.0403 [0.025, 0.055] | 0.0076 [−0.004, 0.019] | – |
| **c13** | SE1+SE2 and SE3 separate | **0.0124** [−0.006, 0.030] | **0.0033** [−0.0109, 0.0182]; 3-day [−0.011, 0.020] | 0.0157 [−0.005, 0.037] |
| c13, year-week FE | | 0.0091 | 0.0060 [−0.010, 0.021] | – |
| c13, day FE | | 0.0066 | 0.0016 [−0.012, 0.017] | – |

c13 other coefficients on the spread: SE3 wind +0.0030 [−0.004, 0.010], SE1+SE2 −0.0083
[−0.010, −0.006], DK1 +0.0032, DK2 **+0.0166** [0.003, 0.030].

Leave-one-year-out and per year, c13, SE4 wind:

| | spread β | SE3 β |
|---|---|---|
| excl 2021 / 2022 / 2023 / 2024 / 2025 | −0.0006 / 0.0036 / 0.0044 / 0.0012 / 0.0016 | 0.012 / 0.013 / 0.014 / 0.019 / 0.012 |
| **excl 2026** (= pooled 2021–2025) | **0.0235** [0.0001, 0.0488] | −0.008 [−0.040, 0.020] |
| year 2021 / 2024 / 2025 / 2026 | 0.033 / 0.037 / 0.009 / **−0.004** [−0.021, 0.014] | 0.020 / −0.089 / −0.010 / 0.027 |

(2022 and 2023 have 10 and 15 days in this sample; their β are noise.)

**Reading.**
1. **β_SE3 for SE4 wind shrinks from 0.031 to 0.012**, with a CI that includes 0. Review-10 H1
   was right: most of the step-10 0.032 was SE3's own wind. SE3 wind itself lowers SE3 by 0.019.
2. **β_spread changes materially: 0.016 → 0.003.** Two separate steps move it. Splitting
   rest-of-SE into SE1+SE2 and SE3 is the first; the two parts act in opposite directions on the
   spread (SE1+SE2 −0.008, SE3 +0.003). Pooling them into one coefficient, as spec (c) does, keeps
   0.016. Separating SE1+SE2 alone takes it to 0.008. Adding SE3 wind takes it to 0.003.
3. The fall is a **Q4 2026 effect**. 2026 is 56 % of the QH. In 2021–2025, with SE3 controlled,
   β_spread is 0.024 (higher than step 6's pooled 2021–2025 0.018). In 2026 alone it is −0.004,
   against 0.016 under spec (c). In 2026, SE3 wind and SE4 wind move together (both southern
   weather), and the regression gives the effect to SE3 wind and DK2 wind.
4. **Collinearity.** SE4 wind correlates 0.76 with SE3 wind and 0.73 with DK2 wind. The c13 CI for
   SE4 is wide (±0.015) and contains both 0 and 0.016. The sum SE4 + SE3 on the spread is 0.006, and
   SE4 + DK2 is 0.020 (spec c: 0.027). The data cannot say which of three correlated southern wind
   series "owns" the spread effect.
5. **Physics check on the SE3-wind spread coefficient.** Under congestion SE3→SE4, more SE3 wind
   lowers SE3, not SE4, so it should *widen* SE4−SE3 (β ≤ 0). The estimate is +0.003 [−0.004,
   0.010] on the step-6 sample and +0.007 in 2026 alone: the wrong sign, though not significant.
   That suggests SE3 wind is still partly a proxy for southern weather / SE4 conditions, which would
   bias the SE4 coefficient *down* in c13. Under flow-based coupling (since 2024-10-30) an SE3
   injection in south-west SE3 can relieve CNECs that limit flows into SE4, so a small positive
   value is not impossible. The data here cannot separate the two explanations.

## 5. ⚠ Flag for the lead: the page's β

The page uses β = 0.016 (spec c, row `pooled_2021_2026 / lag24_spread_gt30 / c`). With SE3 wind
as its own control, the same sample gives 0.003 [−0.011, 0.018]; day FE 0.002, week FE 0.006;
pooled 2021–2025 0.024. **I did not change the page, the sim or β.** Points for the decision:
- The CI still contains 0.016 and the low sweep value 0.010. What changed is that the central
  estimate now depends on how rest-of-SE wind is specified. Pooled rest-of-SE gives 0.016; split
  rest-of-SE gives 0.003–0.008.
- Review-10 Part B found the same pattern with DK2 under day FE: SE4 wind loses its share to a
  correlated neighbour, and the neighbour + SE4 sum stays put. Here SE4 + DK2 = 0.020 and
  SE4 + SE3 = 0.006.
- One option is the review-10 approach: impose a physically motivated ordering, for example
  β_SE4 ≥ β_DK2 ≥ 0 on the spread and β_SE3 ≤ 0 on the spread. That would bring the estimate back
  toward the sum. I did not do this; it is a modelling choice for the lead.

## 6. 13a(c): sanity check (review-10 H1)

β on the **SE3 price**, spec c13, pooled. "diff" = β(SE3 wind) − β(SE4 wind) from the same draws.

| sample | SE3 wind | SE4 wind | diff [1-day CI] | holds? |
|---|---|---|---|---|
| lag24 SE3−SE2 > €30 | 0.0161 [0.008, 0.024] | 0.0024 [−0.016, 0.021] | 0.0137 [−0.010, 0.038] | yes (point) |
| lag24 SE3−SE2 > €10 | 0.0154 | 0.0003 | 0.0151 [−0.004, 0.036] | yes (point) |
| all QH | 0.0157 [0.011, 0.021] | −0.0022 | **0.0179 [0.005, 0.032]** | yes, significant |
| step-6 sample | 0.0193 [0.012, 0.028] | 0.0124 [−0.006, 0.030] | 0.0069 [−0.016, 0.032] | yes (point) |
| step-6, week FE / day FE | 0.0237 / 0.0129 | 0.0091 / 0.0066 | 0.0146 / 0.0064 | yes (point) |
| 2026 only, > €30 / step-6 | 0.0188 / 0.0203 | 0.0273 / 0.0265 | −0.0085 / −0.0062 (CI ±0.03) | **no** (point) |

The check holds in every pooled spec. Before (step 10, spec c), it failed 0.005 vs 0.032. It is
statistically clear only on all QH, and it fails in the point estimate in Q4 2026 alone, which is
the year that also drives the β_spread drop.

## 7. 13a(d): stability and extrapolation range

- Leave-one-year-out (tables above): β_SE3SE2 0.012–0.017. β_SE3-for-SE3-wind 0.013–0.019. β_spread
  for SE4 wind −0.001…0.004, except **0.024 without 2026**.
- SE3 wind (eSett), Q4 per year:

| Q4 | mean MW | p99 MW | max MW | share of QH with SE3−SE2 > €30 |
|---|---|---|---|---|
| 2021 | 1 184 | 2 630 | 2 833 | 0.55 |
| 2022 | 1 127 | 2 928 | 2 985 | 0.26 |
| 2023 | 1 240 | 3 177 | 3 337 | 0.16 |
| 2024 | 1 525 | 3 362 | 3 514 | 0.30 |
| 2025 | 1 449 | 3 596 | 3 780 | 0.39 |
| 2026 (to 12-11) | 1 700 | 3 660 | 3 870 | 0.75 |

β is identified on SE3 wind up to about 3.9 GW, and the SE3 fleet output grew over the
period (max +37 %, mean +44 %). Adding refused SE3 parks on top of actual SE3 wind goes beyond the observed range in windy
hours. A linear β beyond about 3.9 GW total SE3 wind is extrapolation, as with the SE4 2.0 GW cap.

## 8. Recommendation for 13b

- **β_SE3SE2 = 0.015 €/MWh per MW of SE3 wind, 95 % CI [0.008, 0.023]** (row
  `pooled_2021_2026 / lag24_se3se2_gt30 / c13:se3_wind / se3_minus_se2`). Suggested sweep
  {0.010, 0.015, 0.023}: low = day FE 0.0097 and all-QH 0.011, high = upper CI.
- Apply it like the page rule, in QHs where SE3−SE2 is open:
  `SE3_new = SE2 + max(0, (SE3 − SE2) − β·added_SE3_MW)`. Once the spread closes, SE3 and SE2
  couple and further wind lowers both, more slowly. That part is not estimated here; SE1+SE2 wind
  lowers SE2 by 0.012–0.013 per MW, which could serve as a rough guide.
- **SE4:** SE3 wind lowers SE4 by about the same as SE3 (0.016 [0.007, 0.024]; SE4−SE3 spread
  response ≈ 0). The simple proxy for 13b is that SE4 falls by the same € as SE3, while SE3−SE2 is
  open. Per MW this is about the page's SE4-wind β, so SE3 parks matter for SE4 prices per MW about
  as much as SE4 parks do. That holds only while SE3 sits above SE2, which was 75 % of Q4 2026 QHs.
  **Review (H2): withdrawn as a central value.** The 0.016 SE4 response is not identified: in this
  sample it is 0.023 when SE4−SE3 was congested 24 h earlier and 0.007 when it was coupled, which
  is the reverse of the physics. Use a bracket for 13b: SE4 falls by 0 (link congested, NTC) up
  to the SE3 drop (fully coupled). Do not add this to SE4 parks' own β as if it were separate
  evidence.
- Do not use 0.032 (step 10) for anything. The SE3-controlled β_SE3 for SE4 wind is 0.012
  [−0.006, 0.030].

## 9. Caveats

- **Flow-based coupling since 2024-10-30.** The spreads are sums of CNEC shadow prices, and a wind
  MW's effect depends on its location (PTDFs), not just its zone. β pools the NTC years
  (2021–Oct 2024) and the FB period with one coefficient and year FE. Q4 2026 (FB) is the
  largest year and behaves differently for SE4 (β_spread −0.004 with SE3 controlled).
- **SE2 coupling.** SE3−SE2 opens when cut 2 binds. Refused SE3 wind would not reach SE2 then. But
  SE1+SE2 wind (which widens SE3−SE2) is held fixed, and so is northern hydro, which is the
  marginal supply in SE2 and responds to prices over weeks. Hydro scheduling can absorb part of
  extra SE3 wind over days, so a QH-level β can overstate the effect of sustained additions. Day
  FE (0.010) is closer to the within-day response; year FE (0.015) includes between-day weather
  states.
- **Hydro and slow confounders.** The reservoir balance and gas prices are absorbed only at year
  (or week, in the FE variant) level. β_SE3SE2 is stable under week FE.
- **Collinearity** of southern wind series (SE4/SE3 0.76, SE4/DK2 0.75): coefficients are
  individually fragile, and their sums are better determined. β_SE3SE2 is robust because SE4
  wind has no SE3−SE2 effect of its own (0.001).
- **Selection on a lagged state** (> €30 24 h earlier) as in step 6. It is known before the
  auction, but β applies to "high-spread states", not to every QH.
- **eSett 2026 is preliminary** and nulled on 2026-12-12…15. SE3 wind 2026 covers to 2026-12-11.
- **Licence:** SE2/SE3 prices from energy-charts are "private and internal use only"; internal
  analysis only (§1).
