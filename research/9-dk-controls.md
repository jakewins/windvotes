# Step 9: does β survive DK controls?

Agent: 9-dk-controls, 2026-12-14. Revised the same day after the adversarial review
(`research/review-9-dk-controls.md`, verdict ok_with_fixes). All six required fixes are applied,
and the Q4 2021–2025 history has been added (§ History).

**Status: preliminary.** A separate review is checking whether a pooled linear β is diluted by QHs
that sit at the zero floor. This document reports numbers. It makes no final recommendation
beyond § Recommendation (provisional).

**Question.** β = −d(SE4−SE3 spread)/d(SE4 wind) is 0.0285 €/MWh per MW (review-5 B2). Is that
the effect of a marginal MW of SE4 wind, or is it "windy around the Baltic"? DK2 wind is
strongly correlated with SE4 wind, lowers the SE4 price through Øresund, and was not controlled.

**Short answer.**
- On Q4 2026 (63 days, SE4 wind proxy), controlling for Danish wind lowers β by about a third,
  to 0.016–0.019. The paired fall is robust to block length.
- **The separation between SE4 and DK2 rests mostly on October (20 days).** In November and
  December the two are too collinear to tell apart. Without October, spec (c) is 0.001
  (CI −0.018 to 0.026).
- The CI's low end is about 0 under 3-day blocks, so the DK-controlled β is only weakly
  separated from 0 in this sample.
- The history (Q4 2021–2025, actual eSett SE4 wind) is in § History. It is the gate for
  freezing any β.

## Data

`data/market/dk.pqt` (documented in `data/market/README.md`):
- Source: Energinet `ElectricityProdex5MinRealtime`, 5-min, aggregated to QH.
- Coverage: 2026-10-01 → 2026-12-14 07:00 UTC, 7125 QH. The source is missing 8 QH on the DST
  day.
- Contents:
  - DK1 and DK2 wind (offshore and onshore), solar, production and estimated load.
  - Physical flows on every border: Øresund, Kontek + KF CGS, Great Belt, Bornholm–SE4, and DK1's.
- Checks: the Øresund flow matches Nord Pool's commercial SE4↔DK2 flow at r = −0.94 at lag 0.
  The reviewer re-fetched one hour, and it matched exactly.
- **2026-10-25 is unvalidated.** It is the storm day. DK2 offshore output was curtailed to
  65–380 MW while the DK2 weather proxy was saturated, and DK2 prices were €1–4. Its Øresund
  lag check is weak at every lag.

Code and outputs:
- Regression: `tools/calibrate-headroom/calibrate_headroom.py` (`dk_analysis`).
- Results: `data/market/beta_specs.csv`.
- Bootstrap: **2000 draws** (seed 0, paired across specs), using **1-day and 3-day blocks** of
  local days.
- The baseline β and `headroom_alt.pqt` are unchanged (still 300 draws; md5 identical).

## β by specification (Q4 2026, SE4 wind proxy)

- Common sample: 6030 QH, 63 days (2026-10-12 → 12-13 CET).
- Outcome: the SE4−SE3 spread.
- Baseline controls (a): rest-of-SE wind, DE wind, DE load, SE load and hour-of-day dummies.

| spec | added controls | β (€/MWh per MW) | CI, 1-day blocks | CI, 3-day blocks | VIF | Δβ vs (a), 1-day blocks |
|---|---|---|---|---|---|---|
| (a) baseline | none | **0.0285** | 0.020–0.039 | 0.019–0.040 | 1.55 | – |
| (b) | DK2 wind | 0.0190 | 0.005–0.028 | 0.000–0.029 | 2.27 | −0.025 … −0.002 |
| **(c)** | DK1 + DK2 wind | **0.0169** | 0.004–0.026 | 0.001–0.025 | 2.29 | −0.026 … −0.004 |
| **(c-wx)** | DK1 wind + DK2 *weather proxy* | **0.0186** | 0.008–0.030 | 0.005–0.030 | 3.09 | −0.022 … −0.001 |
| (c-both) | DK1 + DK2 measured + DK2 weather proxy | 0.0228 | 0.009–0.034 | 0.005–0.033 | 3.45 | −0.021 … +0.004 |
| (d) | DK2 wind + DE price | 0.0159 | 0.002–0.027 | −0.001–0.028 | 2.29 | −0.029 … −0.004 |
| (b-wx) | DK2 weather proxy | 0.0196 | 0.007–0.032 | 0.004–0.035 | 3.09 | −0.021 … +0.000 |
| (c-dayFE) | DK1 + DK2 wind, day FE | 0.0136 | −0.001–0.027 | 0.000–0.023 | n/a | −0.030 … −0.003 |

- (c) and (c-wx) are co-primary.
- Measured DK2 wind is partly endogenous. In surplus hours DK2 offshore is curtailed, so
  measured DK2 wind falls *because* the region, including SE4, is windy and cheap. The weather
  proxy is not curtailed, but it is noisier.
- The direction of this bias is ambiguous. The two versions differ by 0.002.

### Month split and influential days (the main limitation)

| sample | partial corr(SE4 proxy, DK2 wind \| baseline controls) | (a) | (c) | (c) CI, 1-day | (c-wx) | (c-wx) CI, 1-day |
|---|---|---|---|---|---|---|
| Oct only (20 days) | **0.23** | 0.026 | 0.019 | 0.004–0.037 | 0.022 | 0.003–0.038 |
| Nov only (30 days) | 0.72 | 0.026 | 0.010 | −0.013–0.049 | 0.017 | −0.009–0.058 |
| Dec only (13 days) | 0.77 | 0.012 | −0.021 | −0.057–0.056 | −0.001 | −0.051–0.084 |
| **drop Oct** (43 days) | | 0.030 | **0.001** | −0.018–0.026 | 0.010 | −0.012–0.038 |
| drop 2026-10-25 | | 0.031 | 0.014 | 0.001–0.028 | 0.019 | 0.005–0.032 |

- The baseline (a) is stable across subsamples, at 0.026–0.030 apart from the short December.
- The DK-controlled estimate is not stable. Only in October are SE4 and DK2 wind separately
  identifiable (partial correlation 0.23 against 0.72–0.77).
- So the Q4 2026 "DK-controlled β ≈ 0.017" is in effect an October estimate. Its precision is
  overstated by the full-sample CI.
- Dropping the storm and curtailment day 2026-10-25 moves (c) to 0.014, but (c-wx) stays at
  0.019.

### Other diagnostics

- **Coefficients on the controls (€/MWh per MW):**
  - (b): DK2 wind −0.018, close to SE4's own coefficient.
  - (c): DK2 −0.008, DK1 −0.007.
  - (d): DE price +0.19 per €/MWh.
- **Other outcomes under (c), per MW of SE4 wind:**
  - SE4 price: −0.042 (CI −0.073 to −0.023).
  - SE3 price: −0.025 (CI −0.054 to −0.009).
  - SE4 net import: −0.57 MW (CI −0.75 to −0.48).
- **Shape (binned (c), effect relative to the <500 MW bin; mean bin proxy 413 MW):**

  | mean SE4 proxy (MW) | effect (€/MWh) | 95 % CI |
  |---|---|---|
  | 698 | −11.8 | −22.6 to −1.6 |
  | 1204 | −15.4 | −27.4 to −1.8 |
  | 1688 | −18.3 | −34.4 to +0.8 |
  | 2387 | −34.9 | −54.2 to −7.3 |

  The shape is **noisy, steepest at the top, and has a flat middle** (local slopes 0.041 /
  0.007 / 0.006 / 0.024 per MW). It is not "roughly linear". The linear β is a pragmatic
  average over 0.4–2.4 GW. The step 6 cap rule carries the extrapolation risk.

### Is DE price a bad control in (d)?

Partly, yes. Extra SE4 wind is exported and lowers DE and DK2 prices, and those prices then pull
the SE4 price down:
- Given the (b) controls, SE4 wind moves DE by −0.016 €/MWh per MW (CI −0.034 to +0.013).
- It moves DK2 by −0.020 (CI −0.040 to +0.008).
- The mediated part is about 0.19 × 0.016 ≈ 0.003, which equals the (b)→(d) drop.

DE price also absorbs real confounders, such as gas and CO₂ prices and hydro. So (d) is a lower
bound that removes a genuine channel. It is not a central estimate.

## Collinearity

| pair | correlation |
|---|---|
| SE4 proxy vs DK2 wind, raw | **0.72** |
| SE4 proxy vs DK2 wind, partial on baseline controls and hour | **0.57** overall; Oct 0.23, Nov 0.72, Dec 0.77 |
| SE4 proxy vs DK2 weather proxy | 0.81 |
| SE4 proxy vs DK1 wind | 0.57 |
| SE4 proxy vs DE wind | 0.49 |

- The VIF of the SE4 regressor goes from 1.55 to 2.29 for (c) and to 3.09 for (c-wx). In
  November and December it is 3.5–5.
- **Over the full sample the two are separable. In practice that separation comes from
  October.** In Nov–Dec alone they cannot be told apart: the CIs span about −0.02 to +0.05.

## "SE4-specific wind" (divergence test)

Correction of the first version:
- My earlier residual test residualised SE4 wind and the spread on *different* control sets. The
  slope I got (0.0158, "CI excludes 0") was therefore neither spec (c) nor independent evidence.
- With the same control set on both sides (Frisch–Waugh), the slope is **0.01685, exactly
  β(c)**. The tool now prints this as a check.
- **The residual test is spec (c) restated. It is not a separate test.**
- By quintile of SE4-specific wind (mean residual −358 / −144 / −22 / +81 / +442 MW), the
  adjusted spread is +4.0 / +3.8 / +0.5 / +1.2 / −9.5 €/MWh. It is flat apart from the top
  quintile.

The only quasi-independent check is the capacity-factor gap (SE4 CF minus DK2 CF, each scaled to
its own p99):

| group | QH | days | adjusted spread (€/MWh) |
|---|---|---|---|
| SE4 much windier (gap > +0.25) | 116 | 6 | −25.0 |
| similar | 4452 | 63 | −0.8 |
| DK2 much windier | 1462 | 39 | +4.3 |

- The contrast "SE4 much windier" minus "similar" is −24.2 €/MWh, with a CI of −37.7 to +25.8.
- **It has the right sign, but it is inconclusive.** SE4-only wind episodes cover only 6 days.
- The 8 days of actual Nord Pool SE4 wind give the wrong sign (the spread rises with wind).
  That sample is too short to tell us anything.

## Mechanism cross-check (review-5 B4)

B4 argues that extra SE4 injection relieves the binding SE3-internal and Småland CNECs by only
10–40 % per MW. The market refills the freed margin, so the injection has to cover the whole
"southern pull": SE4 net import plus the open export room.

Over the 5582 expensive QH:

| export room used | median pull | p90 pull | Σspread / Σpull |
|---|---|---|---|
| gated FB | 1.8 GW | – | ≈ 0.038 |
| ungated (upper bound) | 3.5 GW | 5.2 GW | ≈ 0.023 |

- A β of 0.017 implies 4.4 GW to close the median €75 spread. That is inside the range of the
  ungated pull.
- Under (c), net import still falls by 0.57 MW per MW of SE4 wind.
- **Conclusion:** B4 is consistent with (c)'s point estimate and upper half, and would fit a β
  somewhat above 0.017 better than one below it.
- B4 constrains the *average slope over multi-GW additions*: past the pull, the spread should
  close. It says nothing about the local slope at 0–2.5 GW, where the regression lives.
- A β near 0.005 implies about 15 GW to close a median spread, roughly 3× the p90 pull. That is
  implausible *as an average over large additions*. B4 is a heuristic, not a statistical bound.

## History: Q4 2021–2025 with actual SE4 wind

Data and method:
- **SE4 wind:** eSett actual SE4 wind (`se4_wind_mw` in step 8's `data/market-history/q4_<YYYY>.pqt`).
  It is not the proxy, so the proxy-error caveats do not apply here.
- **DK wind:** Energinet `dk_q4_<YYYY>.pqt` (this step).
- **2026 row:** step 8's partial `q4_2026.pqt`, 2026-10-01 → about 12-13, with `data/market/dk.pqt`.
  It includes Oct 1–11, which the Nord Pool sample lacks. The last ~2 weeks of eSett data are
  preliminary.
- **Specs:**
  - (a) = baseline controls with actual SE4 wind: rest-of-SE wind = SE wind − SE4 wind, DE wind,
    DE load, SE load, hour FE.
  - (c) = (a) + DK1 + DK2 wind.
  - The pooled runs add year fixed effects.
- **CI:** 2000 draws, blocks of 1 and 3 local days.
- **Code and output:** `tools/calibrate-headroom/history_beta.py` (`dk-history-beta`) writes
  `data/market/beta_history.csv`.

**All QH**

| sample | QH / days | mean spread (€/MWh) | corr(SE4, DK2 wind) | (a) β [CI, 1-day] | (a) CI, 3-day | (c) β [CI, 1-day] | (c) CI, 3-day |
|---|---|---|---|---|---|---|---|
| Q4 2021 | 8832 / 92 | 19.1 | 0.77 | 0.0321 [0.019, 0.047] | 0.015–0.051 | 0.0284 [0.013, 0.043] | 0.009–0.047 |
| Q4 2022 | 8832 / 92 | 2.1 | 0.77 | 0.0043 [0.001, 0.008] | 0.000–0.010 | 0.0076 [0.001, 0.015] | 0.000–0.017 |
| Q4 2023 | 8836 / 92 | 1.9 | 0.68 | 0.0033 [0.001, 0.006] | 0.001–0.006 | 0.0023 [0.001, 0.005] | 0.001–0.005 |
| Q4 2024 | 8836 / 92 | 10.3 | 0.76 | 0.0112 [0.006, 0.017] | 0.005–0.017 | 0.0092 [0.003, 0.016] | 0.003–0.016 |
| Q4 2025 | 8693 / 91 | 10.0 | 0.70 | 0.0119 [0.008, 0.016] | 0.008–0.015 | 0.0102 [0.006, 0.014] | 0.007–0.014 |
| Q4 2026 (partial, eSett) | 7091 / 74 | 70.6 | 0.67 | 0.0289 [0.019, 0.039] | 0.015–0.041 | 0.0199 [0.005, 0.034] | 0.003–0.037 |
| **pooled 2021–25** (year FE) | 44029 / 459 | 8.7 | 0.72 | **0.0122** [0.009, 0.015] | 0.009–0.017 | **0.0102** [0.007, 0.014] | 0.007–0.015 |
| pooled 2021–26 (year FE) | 51120 / 533 | 17.3 | 0.72 | 0.0132 [0.010, 0.017] | 0.009–0.017 | 0.0101 [0.006, 0.014] | 0.006–0.015 |

**Floor check: only QH whose previous-hour spread was > €0** (t − 4 QH)

| sample | QH / days | mean spread | (a) β [CI, 1-day] | (c) β [CI, 1-day] | (c) CI, 3-day |
|---|---|---|---|---|---|
| Q4 2021 | 2716 / 55 | 58.4 | 0.0426 [0.008, 0.077] | 0.0587 [0.008, 0.114] | −0.009–0.125 |
| Q4 2022 | 428 / 21 | 38.3 | 0.0156 [−0.042, 0.087] | 0.0379 [−0.033, 0.133] | −0.028–0.164 |
| Q4 2023 | 920 / 35 | 15.1 | 0.0147 [0.002, 0.033] | 0.0151 [−0.009, 0.036] | −0.002–0.037 |
| Q4 2024 | 4356 / 69 | 20.9 | 0.0147 [0.003, 0.025] | 0.0110 [−0.003, 0.023] | −0.001–0.025 |
| Q4 2025 | 7369 / 91 | 12.0 | 0.0126 [0.009, 0.016] | 0.0116 [0.007, 0.016] | 0.007–0.015 |
| Q4 2026 (partial) | 6827 / 74 | 73.2 | 0.0295 [0.020, 0.039] | 0.0201 [0.005, 0.035] | 0.004–0.037 |
| **pooled 2021–25** | 15789 / 271 | 23.3 | **0.0179** [0.013, 0.023] | **0.0156** [0.010, 0.022] | 0.009–0.022 |
| pooled 2021–26 | 22616 / 345 | 38.4 | 0.0196 [0.015, 0.024] | 0.0146 [0.008, 0.021] | 0.007–0.022 |

- **Two lags.** The previous-QH filter (t − 1) gives almost the same numbers (see the CSV).
  In the hourly-price years (Q4 2021–2024), t − 1 QH is usually in the same hour, so that
  filter nearly selects on the current outcome. That is why the previous-hour version is the
  one shown.
- **Both filters select on a lag of the outcome.** They drop QHs where SE4 already sits at the
  SE3 price, so they show the slope *where there is a spread to narrow*. Spreads are
  persistent, so this is still partly selection on the outcome and is biased in an unknown
  direction. It is a floor check, not an estimate.

What the history shows (numbers only; the floor question is with another reviewer):
- **β scales with the spread level.**
  - Years with large spreads (2021, 2026) give 0.020–0.032.
  - Years where SE4 ≈ SE3 most of the time (2022, 2023: mean spread about €2) give about 0.003.
  - 2024–25 (mean €10) give about 0.010–0.012.
  - The pooled linear β (0.010–0.012) is dominated by QHs at or near the floor. With the
    > €0 filter it rises to 0.016–0.018.
- **The DK controls lower β by 10–30 %** in 2021, 2023, 2024, 2025 and 2026. In 2022 they raise
  it. Pooled 2021–25: (a) 0.0122 → (c) 0.0102.
  - So the DK confounding is real but smaller than the one-third the Q4 2026 proxy sample
    suggested. With actual SE4 wind, Q4 2026 alone gives (a) 0.029 → (c) 0.020, a fall of 31 %.
  - The history CIs are tight, because 459 days give far more DK/SE4 divergence than October 2026
    alone. **This resolves the "identified only by October" problem in the sense that the DK
    control is now well identified.** It does not settle which year's β applies to 2026.
- **Q4 2026 with actual eSett SE4 wind** (74 days) gives (c) 0.0199 [0.005, 0.034]. That is
  close to the proxy-based (c-wx) 0.0186 and above (c) 0.0169.
- **Regimes.** 2021–Oct 2024 is NTC, and FB starts 2024-10-30. 2021–22 are the gas-crisis years.
  The DA MTU is hourly before 2025-10-01 (Q4 2021–2024). Year FE absorb level differences, but not differences
  in slope.
- **DK data gaps** are source gaps:
  - 4 QH on the DST night of 2021 and of 2022.
  - 8 QH on 2025-10-26 (DST).
  - 135 QH on 2025-11-21/22 (Energinet has no 5-min data).

## Recommendation (provisional; numbers for the lead, not a final choice)

- **Q4 2026:**
  - The DK-controlled point estimates (c) and (c-wx) are 0.017 and 0.019. The median of the
    defensible variants is about 0.016, per the reviewer.
  - The fall from 0.0285 is robust.
  - The level relies on October, and the CI reaches about 0 under 3-day blocks.
- **Low end:** if the sim uses **0.010**, it must be labelled a **judgment floor from the grid
  mechanism (B4), not a CI bound**. The data alone do not rule out values near 0. If 0.010 is
  used, report one 0.005 sensitivity alongside it.
- **High end:** the reviewer argues for about 0.028, not (c)'s 0.026. Reasons:
  - (c-wx) and (c-both) reach 0.030–0.034.
  - There is possible attenuation from proxy error.
  - South-SE3 wind is only controlled through national wind.
- **History (above):**
  - The DK-controlled β is well identified across years, but it depends strongly on the spread
    level: about 0.003 in no-spread years, about 0.010 in 2024–25, and 0.020–0.028 in the
    high-spread years 2021 and 2026.
  - Pooled linear (c) is 0.010 [0.007, 0.014]. It is 0.016 [0.010, 0.022] when only QHs with a
    previous-hour spread above €0 are kept.
  - Which of these applies to the Q4 2026 counterfactual depends on the zero-floor question,
    which a separate reviewer is examining. I make no choice here.

## Open issues / caveats

- **SE4 proxy (Q4 2026 analysis).**
  - It is calibrated on 8 December days.
  - Its floor is 363 MW (the intercept), so it overstates calm days and compresses calm-day
    variation. DK2 can then absorb SE4's calm-day signal, which biases β(c) down.
  - If part of the proxy error is classical rather than Berkson, β(c) could be up to about 25 %
    low (≈ 0.023).
  - The history section uses actual eSett SE4 wind, which removes this issue there.
- **South-SE3 wind** is controlled only through national SE wind. Dropping that control halves
  β(c) to 0.008, so its specification matters.
- **Measured DK2 wind is curtailed in surplus hours**, which makes it a partly endogenous
  control. The DK2 load estimate is also weather-driven: adding it lowers β(c) to 0.014.
- **Regional confounding is not fully removed.** Baltic and PL wind and temperature-driven SE4
  load are not controlled. Day FE gives 0.0136.
- **Extrapolation.** The data covers about 0–2.5 GW of SE4 wind. The sim adds up to 17 GW.
- **The DK data is near-real-time SCADA**, not settlement data. 2026-10-25 is unvalidated.
- **Do not use β on expensive QH only** (reviewer finding 13). It selects on the outcome.
