# Step 8 — β on Q4 2021–2025 with actual SE4 wind

Agent: 8-history, 2026-12-14. Status: reviewed (`research/review-8-history.md`,
ok_with_fixes). The H1, L2, M2 and M3 fixes are applied below; changes are marked
"(review fix)".

Data: `data/market-history/q4_<YYYY>.pqt` (see its README). Every number below is printed by
`uv run --package fetch-market-history analyze-market-history`, except those explicitly
attributed to review-8 (the reviewer's own scripts), and two runs gave identical
output. The analysis script also prints validation tables, which are summarised in the
README.

## What changed vs step 5

- **Actual SE4 wind now exists for every Q4 since 2021.** It is eSett EXP16 settled
  production for MBA SE4, CC0.
  - It equals SvK Mimer's settled SN4 wind for Q4 2021–2024 (r = 1.0000, MAE 0.0–1.4 MW).
  - eSett publishes 15-min values as MWh per QH. The build converts them to MW (×4).
    Without that, 2023+ wind would be 4× too small.
- energy-charts DA prices equal Nord Pool exactly on all 6148 QH of the step-5 sample.
- The proxy is no longer needed. For comparison it is re-calibrated per year against eSett
  (full-quarter fit, r 0.85–0.93, RMSE 172–276 MW), instead of step 5's 8-day fit.

## Specification

Unchanged from `tools/calibrate-headroom`: OLS of `price_se4_minus_se3_eur_mwh` on
- SE4 wind
- rest-of-Sweden wind (`se_wind_mw − SE4 wind`)
- DE wind
- DE load
- SE load
- local hour-of-day dummies

The 95% CI comes from a day-block bootstrap (300 draws, seed 0). The pooled models add
year dummies. β = −slope, so positive means the spread narrows, in €/MWh per MW. DK2 wind
is not controlled, the same as in step 5; step 9 is adding it.

## Context per year

| Q4 | mean SE4 € | mean SE3 € | mean spread € | expensive QH % | SE4 wind min / p50 / p90 / p99 / max MW | mean SE4 wind MW | DA MTU |
|---|---|---|---|---|---|---|---|
| 2021 | 126.8 | 107.8 | 19.1 | 26.5 | 1 / 535 / 1211 / 1492 / 1576 | 602 | 60 |
| 2022 | 148.9 | 146.7 | 2.1 | 3.3 | 1 / 622 / 1295 / 1612 / 1757 | 648 | 60 |
| 2023 | 58.3 | 56.5 | 1.9 | 3.8 | 7 / 726 / 1707 / 1941 / 2010 | 824 | 60 |
| 2024 | 53.0 | 42.7 | 10.3 | 24.8 | 4 / 707 / 1593 / 1929 / 2025 | 767 | 60 |
| 2025 | 65.8 | 55.9 | 9.9 | 33.0 | 1 / 600 / 1509 / 1922 / 2154 | 711 | 15 |
| 2026 (prices Oct 1 – Dec 14; eSett wind Oct 1 – Dec 11) | 197.4 | 127.7 | 69.8 | 88.0 | 10 / 645 / 1462 / 1845 / 2112 | 749 | 15 |

**Observed SE4 wind range.** The highest QH in six Q4s is **2154 MW** (2025). The p99 is
1.49–1.94 GW. Q4 2026 has never had a spread level like this: mean €70 against at most €19
before, and 88% expensive QH against at most 33%.

## β estimates

| sample | β actual (eSett) | 95% CI | β proxy (per-year fit) | 95% CI | QH | days |
|---|---|---|---|---|---|---|
| Q4 2021 | 0.0321 | 0.0199–0.0463 | 0.0209 | 0.0119–0.0323 | 8836 | 92 |
| Q4 2022 | 0.0043 | 0.0007–0.0078 | 0.0041 | 0.0010–0.0082 | 8836 | 92 |
| Q4 2023 | 0.0033 | 0.0015–0.0056 | 0.0028 | 0.0013–0.0048 | 8836 | 92 |
| Q4 2024 | 0.0112 | 0.0053–0.0161 | 0.0044 | −0.0006–0.0092 | 8836 | 92 |
| Q4 2025 | 0.0120 | 0.0074–0.0163 | 0.0090 | 0.0057–0.0137 | 8836 | 92 |
| Q4 2026 (Oct 1 – Dec 11) | 0.0291 | 0.0187–0.0396 | 0.0339 | 0.0251–0.0471 | 6915 | 72 |
| pooled 2021–2025, year FE | **0.0122** | 0.0094–0.0153 | 0.0087 | 0.0065–0.0111 | 44180 | 460 |
| pooled 2023–2025, year FE (no gas-crisis years) | 0.0094 | 0.0067–0.0116 | 0.0064 | 0.0042–0.0088 | 26508 | 276 |
| NTC only (2021-10-01 … 2024-10-29), year FE | 0.0114 | 0.0075–0.0164 | 0.0081 | 0.0053–0.0122 | 29296 | 305 |
| flow-based only (2024-10-30 … 2025), year FE | 0.0130 | 0.0099–0.0166 | 0.0083 | 0.0050–0.0119 | 14884 | 155 |
| Q4 2024 NTC part (Oct 1–29) | 0.0118 | 0.0015–0.0239 | 0.0101 | 0.0008–0.0253 | 2788 | 29 |
| Q4 2024 FB part (Oct 30–Dec 31) | 0.0109 | 0.0016–0.0176 | 0.0024 | −0.0042–0.0083 | 6048 | 63 |

**The step-5 sample with actual wind.** This uses the step-5 QH (2026-10-12 … 12-11), minus
12-12 and 12-13, where eSett data are missing (review fix H1). That leaves 5859 QH / 61 days.
The step-5 proxy is taken from `data/market/headroom_alt.pqt`. The published 0.0285 used all
63 days.

| SE4 wind series | β | 95% CI |
|---|---|---|
| step-5 proxy (8-day calibration), same 61 days | 0.0274 | 0.0190–0.0370 |
| eSett actual | **0.0258** | **0.0149–0.0367** |

On that sample, the proxy and eSett correlate at r = 0.852. Mean proxy is 790 MW against
735 MW actual. **p99 is 2443 MW proxy against 1774 MW actual, and max is 3159 MW against
1940 MW.**

Reading:
- **On the 2026 sample, actual wind gives a similar β without DK controls.**
  - It is 0.0258: 6% below the proxy on the same days, and 9% below the published 0.0285.
  - The CI is wider, and its lower end (0.015) is below the "cautious" 0.020.
  - The review (H3) finds that adding DK1+DK2 wind lowers it to about 0.013–0.020.
- **History does not give a stable β.** It ranges from 0.003 to 0.032 €/MWh per MW and
  follows the spread level:
  - 2022 and 2023, mean spread about €2: β 0.003–0.004
  - 2024 and 2025, about €10: β 0.011–0.012
  - 2021, €19: β 0.032
  - 2026, €70: β 0.029

  In 2022/23 this is mechanical: the spread is at 0 in 90–95% of QH. Review M1 shows the
  rest is a real state effect, not only the floor:
  - 2025 is only lightly censored, yet its OLS, Tobit and spread>0 estimates all give about
    0.013.
  - Conditioning on a predetermined high-spread state (the same QH 24 h earlier > €30)
    gives a β that is similar across 2021, 2024, 2025 and 2026: 0.023–0.043, pooled
    0.026. With DK controls it is about 0.016.

  These numbers come from the reviewer's scripts and are not reproduced by this tool. The
  pooled all-state 0.0122 mixes states and is not the object the sim needs.
- The proxy β is mostly lower than the actual β: 2021, 2024, 2025 and pooled (0.0087 vs
  0.0122). This is consistent with attenuation from proxy error. 2026 is the exception
  (0.0335 vs 0.0289).

## NTC vs flow-based

This is a pooled 2021–2025 model with year FE and a separate SE4-wind slope under FB.

| | NTC β | FB β | FB − NTC | share of bootstrap draws with FB > NTC |
|---|---|---|---|---|
| actual | 0.0119 [0.0080, 0.0160] | 0.0126 [0.0094, 0.0165] | 0.0006 [−0.0045, 0.0060] | 0.63 |
| proxy | 0.0084 [0.0051, 0.0123] | 0.0091 [0.0058, 0.0129] | 0.0007 [−0.0039, 0.0065] | 0.65 |

Within Q4 2024 alone, the two regimes give 0.0118 (NTC, 29 days) and 0.0109 (FB, 63 days),
with overlapping CIs.

**No difference between the regimes is detectable.** The test is weak: the FB period is
only 155 days, the regime is confounded with year and spread level, and the CI of the
difference (±0.005) is about 40% of β itself.

## Linearity: binned spread vs actual SE4 wind

The bins are the same as review-5 B1, using actual SE4 wind. The class definitions match
fetch_market:
- SE4≈SE3: |SE4−SE3| ≤ €1
- SE4≈continent: within €1 of DK2, DE-LU or LT, and not SE4≈SE3
- intermediate: everything else
- expensive: spread > €10

These tables are unconditional; DE wind rises with SE4 wind.

**Q4 2021**

| SE4 wind (MW) | QH | SE4≈SE3 % | intermediate % | SE4≈continent % | expensive % | median spread € | mean DE wind MW |
|---|---|---|---|---|---|---|---|
| <500 | 4120 | 50.6 | 2 | 48 | 45 | 0.2 | 11647 |
| 500–750 | 1560 | 78.7 | 1 | 21 | 16 | 0.0 | 16541 |
| 750–1000 | 1328 | 84.9 | 1 | 14 | 11 | 0.0 | 18587 |
| 1000–1250 | 1124 | 91.1 | 0 | 9 | 7 | 0.0 | 22756 |
| 1250–1500 | 624 | 98.1 | 0 | 2 | 2 | 0.0 | 27960 |
| 1500–1750 | 80 | 100.0 | 0 | 0 | 0 | 0.0 | 28251 |

**Q4 2022**

| SE4 wind (MW) | QH | SE4≈SE3 % | intermediate % | SE4≈continent % | expensive % | median spread € | mean DE wind MW |
|---|---|---|---|---|---|---|---|
| <500 | 3780 | 92.9 | 2 | 5 | 5 | 0.0 | 10985 |
| 500–750 | 1532 | 97.4 | 1 | 2 | 2 | 0.0 | 17405 |
| 750–1000 | 1572 | 94.7 | 0 | 5 | 3 | 0.0 | 18884 |
| 1000–1250 | 936 | 99.6 | 0 | 0 | 0 | 0.0 | 21317 |
| 1250–1500 | 724 | 100.0 | 0 | 0 | 0 | 0.0 | 20405 |
| 1500–1750 | 284 | 95.8 | 0 | 4 | 3 | 0.0 | 24627 |
| 1750–2000 | 8 | 100.0 | 0 | 0 | 0 | 0.0 | 32513 |

**Q4 2023**

| SE4 wind (MW) | QH | SE4≈SE3 % | intermediate % | SE4≈continent % | expensive % | median spread € | mean DE wind MW |
|---|---|---|---|---|---|---|---|
| <500 | 3160 | 85.3 | 4 | 11 | 7 | 0.0 | 15536 |
| 500–750 | 1373 | 88.6 | 2 | 9 | 6 | 0.0 | 22298 |
| 750–1000 | 1213 | 96.2 | 0 | 3 | 1 | 0.0 | 23663 |
| 1000–1250 | 843 | 96.9 | 0 | 3 | 2 | 0.0 | 24521 |
| 1250–1500 | 806 | 99.8 | 0 | 0 | 0 | 0.0 | 27720 |
| 1500–1750 | 678 | 100.0 | 0 | 0 | 0 | 0.0 | 32047 |
| 1750–2000 | 760 | 99.5 | 0 | 1 | 0 | 0.0 | 32573 |
| 2000–2250 | 3 | 100.0 | 0 | 0 | 0 | 0.0 | 19696 |

**Q4 2024** (NTC to Oct 29, FB from Oct 30)

| SE4 wind (MW) | QH | SE4≈SE3 % | intermediate % | SE4≈continent % | expensive % | median spread € | mean DE wind MW |
|---|---|---|---|---|---|---|---|
| <500 | 3605 | 39.9 | 46 | 14 | 46 | 5.5 | 11700 |
| 500–750 | 1018 | 49.0 | 35 | 16 | 28 | 0.4 | 16706 |
| 750–1000 | 1152 | 59.0 | 29 | 12 | 11 | 0.0 | 18390 |
| 1000–1250 | 1036 | 67.1 | 22 | 11 | 7 | 0.0 | 20300 |
| 1250–1500 | 860 | 65.2 | 26 | 8 | 2 | 0.0 | 23143 |
| 1500–1750 | 619 | 72.5 | 14 | 14 | 5 | 0.0 | 29693 |
| 1750–2000 | 538 | 82.9 | 6 | 11 | 1 | 0.0 | 31099 |
| 2000–2250 | 8 | 100.0 | 0 | 0 | 0 | −0.2 | 31386 |

**Q4 2025**

| SE4 wind (MW) | QH | SE4≈SE3 % | intermediate % | SE4≈continent % | expensive % | median spread € | mean DE wind MW |
|---|---|---|---|---|---|---|---|
| <500 | 3843 | 17.2 | 58 | 25 | 46 | 9.4 | 15914 |
| 500–750 | 1386 | 24.5 | 51 | 25 | 35 | 6.8 | 21195 |
| 750–1000 | 922 | 32.5 | 50 | 17 | 27 | 4.5 | 22754 |
| 1000–1250 | 1013 | 30.1 | 52 | 18 | 16 | 2.5 | 24735 |
| 1250–1500 | 764 | 30.9 | 50 | 19 | 12 | 1.8 | 24581 |
| 1500–1750 | 604 | 34.1 | 44 | 22 | 14 | 1.8 | 25272 |
| 1750–2000 | 261 | 38.3 | 30 | 32 | 21 | 2.0 | 28277 |
| 2000–2250 | 43 | 46.5 | 16 | 37 | 42 | 1.3 | 32886 |

**Q4 2026 (Oct 1 – Dec 11, actual wind)**

| SE4 wind (MW) | QH | SE4≈SE3 % | intermediate % | SE4≈continent % | expensive % | median spread € | mean DE wind MW |
|---|---|---|---|---|---|---|---|
| <500 | 2700 | 3.1 | 75 | 22 | 91 | 83.4 | 14660 |
| 500–750 | 1193 | 2.2 | 74 | 24 | 90 | 73.7 | 16636 |
| 750–1000 | 728 | 4.4 | 76 | 20 | 92 | 72.1 | 18671 |
| 1000–1250 | 873 | 4.6 | 73 | 23 | 91 | 69.8 | 21954 |
| 1250–1500 | 848 | 9.1 | 65 | 26 | 85 | 61.9 | 22493 |
| 1500–1750 | 409 | 15.9 | 71 | 13 | 72 | 36.1 | 29105 |
| 1750–2000 | 146 | 42.5 | 57 | 1 | 53 | 11.6 | 34168 |
| 2000–2250 | 19 | 100.0 | 0 | 0 | 0 | 0.0 | 33568 |

### Binned regression with controls (review-5 B2 style)

The spread effect of each actual-SE4-wind bin is measured relative to the <500 MW bin, with
the same controls and hour dummies. Each cell shows the effect in €/MWh, the number of QH,
the mean wind in the bin, and the effect per MW above the <500 bin's mean.

| sample | 500–1000 | 1000–1500 | 1500–2000 | ≥2000 |
|---|---|---|---|---|
| 2021 | −19.9 (n=2888, w̄=731, −0.040/MW) | −23.7 (n=1748, w̄=1209, −0.024/MW) | −30.6 (n=80, w̄=1540, −0.024/MW) | – |
| 2022 | −2.7 (3104, 748, −0.005) | −4.3 (1660, 1231, −0.004) | −5.2 (292, 1587, −0.004) | – |
| 2023 | −1.5 (2586, 737, −0.003) | −3.1 (1649, 1243, −0.003) | −3.5 (1438, 1751, −0.002) | −7.8 (3, 2007, −0.005) |
| 2024 | −10.8 (2170, 756, −0.020) | −14.8 (1896, 1237, −0.015) | −10.3 (1157, 1725, −0.007) | −5.4 (8, 2016, −0.003) |
| 2025 | −6.5 (2308, 720, −0.013) | −14.3 (1777, 1230, −0.014) | −16.0 (865, 1679, −0.011) | −13.0 (43, 2061, −0.007) |
| 2026 | −11.5 (1921, 718, −0.025) | −24.2 (1721, 1246, −0.025) | −41.9 (555, 1663, −0.030) | −84.2 (19, 2063, −0.047) |
| pooled 2021–2025, year FE | −9.1 (13056, 739, −0.018) | −13.8 (8730, 1230, −0.014) | −12.2 (3832, 1710, −0.008) | −8.8 (54, 2051, −0.005) |

**Linearity finding (review fix M2/M3).**

**2021–2025: the effect flattens above about 1.5 GW of total SE4 wind, and this is real.**
- The binned per-MW effect falls as wind rises. In 2024 the 1.5–2 GW bin is no lower than
  the 1–1.5 GW bin.
- The first draft blamed this only on the `max(0, ·)` floor: the median spread is €0.0
  from 500 MW upward in 2021–2023 and from 750 MW in 2024. Review-8 M3 shows it is not
  only the floor. The β-slope above 1.5 GW is about 0 or negative in every check:
  - pooled + year FE + DK controls: −0.006 [−0.014, −0.000]
  - QH with spread 24 h earlier > €10: −0.018 [−0.041, 0.004]
  - Tobit: −0.036
  - 2025 alone, only 15% censored: −0.009 [−0.020, 0.001]

  These are the reviewer's piecewise-linear estimates, not computed by this tool.
- So history gives **no support for the per-MW effect continuing above ~1.5–2 GW** of total
  SE4 wind.

**2026: no detectable departure from linearity.** The first draft's "convex, knee at
~1.5 GW" does not survive controls.
- The binned table still shows the raw pattern: the per-MW effect is −0.025 up to about
  1.25 GW, then −0.030 at a mean of 1.66 GW and −0.047 at 2.06 GW. The SE4≈SE3 share goes
  9% → 16% → 43% → 100%.
- **All 19 QH ≥ 2 GW fall on one day, 2026-10-09,** which is outside the step-5 sample. The
  574 QH ≥ 1.5 GW come from 22 days. Both counts were checked here.
- Review-8 M2 fits piecewise-linear slopes (knots 1.0 and 1.5 GW):
  - The >1.5 GW slope is 0.042 [−0.036, 0.092].
  - With DK controls and day FE it is 0.011 [−0.047, 0.050].
  - DE wind also rises from 22 to 34 GW across the top bins.

**Net:** the data are consistent with a constant β up to about 1.5 GW of total SE4 wind. Above
that they give no information (2026) or a fading effect (2021–2025). That argues for capping
the effect at the observed **actual** range rather than extrapolating a constant β.

## Consequences for the model (for the lead; not applied)

1. **β on the step-5 sample with actual wind: 0.0258 [0.015, 0.037]** (61 days; without DK
   controls). With DK1+DK2 wind, review-8 H3 gets 0.013 (step-5 sample) to 0.020 (Oct 1 –
   Dec 11), and the review recommends a central β of about 0.016.
2. **The "observed range" in step 6 comes from the proxy, which over-states high wind.**
   - `OBSERVED_SE4_WIND_MAX_MW = 2500` (sim cap) and the 3160 MW sensitivity are both above
     the highest actual SE4 wind in six Q4s (2154 MW).
   - On the β (step-5) sample, actual max is 1940 MW and p99 is **1774 MW** (proxy: 3159 and
     2443).
   - Over all of Oct 1 – Dec 11 2026, actual p99 is 1845 MW and max is 2112 MW (Oct 9).
   - The cap rule's room is `cap − proxy` per QH, and the proxy mean is 55 MW above actual
     on the β sample.
   - With actual wind, the cap at "the observed maximum" would be about 1.94–2.15 GW. The
     extrapolation shares (`share_qh_total_beyond_observed`) would rise.
3. Unconditional historical β varies by year. Conditional on a 2026-like state (spread
   24 h earlier > €30), review-8 Q3 finds it stable across 2021, 2024, 2025 and 2026.
4. The NTC and flow-based regimes give indistinguishable β in the pooled data.

## Open issues

- **eSett 2026-12-12 and 12-13 were missing data written as numbers** (12-13 all zeros, and
  12-12 incomplete). They are now nulled by a guard in `build_esett`; see the README.
  - On the clean overlap days (12-06…11), eSett is 8% above Nord Pool, with r = 0.977.
  - Early eSett publications can still be revised (Mimer's preliminary Oct 2025 values
    were 8% low).
- The flow columns are not Nord Pool DA flows (see the README). SE4–SE3 and SE4–DK2 flows
  are missing. ENTSO-E with a token would fill them.
- The energy-charts licence strings forbid external use of SE3 and LT prices. Not
  resolved.
- Fleet growth: the SE4 wind max rose about 37% from 2021 to 2025. A per-year β is per MW,
  not per share of the fleet.
