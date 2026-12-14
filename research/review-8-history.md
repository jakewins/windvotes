# Review of step 8 (Q4 2021–2025 history, β with actual SE4 wind)

Reviewer: agent 8-review, 2026-12-14. Scope: `data/market-history/`, `tools/fetch-market-history/`,
`research/8-history-notes.md` and the step 8 JOURNAL entry, checked against
`research/review-5-market.md` and the baseline spec in `tools/calibrate-headroom/calibrate_headroom.py`.
I wrote my own loaders and estimators (scripts in `$TMPDIR/rev8/`, not in the repo). The only input
they share with the author is the raw files. I also fetched DK1/DK2 wind for Q4 2021–2025 from Energinet
(`ElectricityProdex5MinRealtime`, the same dataset as step 9) into the scratch folder. Nothing in the repo
was changed except this file.

## Verdict: **ok_with_fixes**

- The data plumbing is correct. I could not find a units, timezone, DST, duplication or shift error in
  2021–2025, and every β in the notes reproduces to 4 decimals.
- The interpretation needs fixing:
  1. The last two days of 2026 eSett are missing data written as zeros, not "preliminary" data.
  2. "β tracks the spread level" is **only partly** a floor artefact. Conditioning on a predetermined
     high-spread state gives a β that is stable across years.
  3. With DK controls and actual wind, every high-spread-state β is about 0.016–0.020, not 0.0285.
  4. The 2026 "convex knee" does not survive controls.
  5. The page's "observed range" text is wrong: it calls a proxy value "measured".

## Findings

| # | sev | finding | evidence | fix |
|---|---|---|---|---|
| H1 | **high** | **eSett 2026-12-12 and 12-13 are missing data, not preliminary data.** 12-13 is 96 QH of exactly 0 wind and 0 *total production*. 12-12 is 131 MW mean against Nord Pool's 815 MW. The "eSett reads 11% lower than Nord Pool" result comes entirely from these two days. On 12-06…12-11, eSett is **8% higher** than Nord Pool (813 vs 755 MW daily mean; r 0.90–0.99 per day). The README's coverage figure (0.8044, "to 2026-12-13 22:45") and the 2026 "min 0" are wrong for the same reason. | Per-day comparison of `q4_2026.pqt` with `data/market/se4_prodcons.pqt`. `se4_prod_total_mw == 0` on 96 QH, all on 12-13, and 0 QH in any other year. | In `build_esett`, null out days where `total` is 0 or below some share of normal (or drop the last N days before the run date). Rewrite the "preliminary −11%" text. Impact on β is small: step-5 sample 0.0265 → **0.0258** [0.015, 0.037] without those days; full 2026 0.0289 → 0.0291. |
| H2 | **high** | **The page's observed-range text is factually wrong.** `sv.json` (s2, method, hero_assume, objection) says β was measured up to "cirka 2,5 GW … ungefär 99:e percentilen av uppmätt SE4-vind; högsta uppmätta 3,2 GW". The 2.5 GW and 3.2 GW values are **proxy** values. Measured SE4 wind on the β sample has p99 **1.77 GW** and a maximum of **1.94 GW**. No QH in six Q4s exceeds **2.154 GW**. | On the step-5 sample: proxy q99/q99.9/max = 2440/3159/3159 MW, actual = 1774/1880/1940. Of the 217 QH with proxy > 2000 MW, actual averages 1657 MW (max 1940). Of the 55 QH with proxy > 2500 MW, actual averages 1718 MW. | Owned by 7e/lead: re-base the cap and the copy (see "Cap" below). Remove "uppmätt" wherever the number is a proxy. |
| H3 | **high** | **β with actual wind and DK controls is much lower than the page's 0.0285.** This combines step 8 (actual wind) with step 9's spec (c). On the step-5 sample (Oct 12 – Dec 11, clean eSett), +DK1+DK2 wind gives **0.0127 [−0.001, 0.025]**, against step 9's 0.0169 with the proxy. The full 2026 sample (Oct 1 – Dec 11) gives **0.0202 [0.004, 0.036]**. The 11 extra days move the estimate by 0.008, so 2026 alone is fragile. | `s4_dk.py`. corr(SE4 wind, DK2 wind) is 0.67–0.77 in every year. The DK control lowers β in every year except 2022. | Do not keep 0.0285 as the central β. See the recommendation. |
| M1 | medium | **"β depends on the spread level" is partly a floor artefact and partly a real state effect.** The notes attribute all of it to the floor. Evidence that part of it is real: 2025 has only 15% censored QH, yet its OLS (0.0120), Tobit (0.0135) and spread>0 subset (0.0130) all agree at about 0.013, half of 2026. Conditioning on a **predetermined** high-spread state (same QH yesterday > €30) gives a β that is stable across years (Q3 below). | Q3 tables | Rewrite the "History does not give a stable β" paragraph. History does give a stable β **conditional on state**, and that conditional β is what the sim needs. |
| M2 | medium | **The 2026 "convex, knee at ~1.5 GW" finding is not robust.** Piecewise-linear slopes (knots 1.0 and 1.5 GW) for 2026: base <1 GW 0.025, 1–1.5 GW 0.037, >1.5 GW 0.042 [−0.036, 0.092]. Adding DK and day FE gives >1.5 GW **0.011 [−0.047, 0.050]**. All 19 QH ≥ 2 GW fall on **one day, 2026-10-09**, which is outside the step-5 sample. The QH above 1.5 GW come from 22 days. | `s5_lin.py` | Downgrade to "no detectable departure from linearity in 2026; the top bin is one day". |
| M3 | medium | **The 2021–25 concavity is real and not only the floor**, and it matters for extrapolation. The slope above 1.5 GW is about 0 or negative in every check: pooled+FE+DK OLS −0.006 [−0.014, −0.000]; restricted to yesterday's spread > €10, −0.018 [−0.041, 0.004]; Tobit −0.036; 2025 alone (15% censored) OLS −0.009 [−0.020, 0.001]. The notes say "this is the floor, not a threshold", but the Tobit and the low-censoring year say it is not only the floor. | `s5_lin.py` | State it. History gives **no** support for the per-MW effect continuing above ~1.5–2 GW of total SE4 wind, which argues for a cap at the observed actual range. |
| M4 | medium | **The proxy is also the base wind in the sim's cap rule** (`room = cap − proxy`), and it is used for the `share_qh_total_beyond_observed` flags. The proxy's high tail is about 1.2 GW too high, so both are mis-based. | `simulate_parks_built.py` L293, L380–382 | Use eSett for the base wind, with Nord Pool `prod_wind_mw` for 12-12/13 (and the proxy only for 12-14, which neither source covers). |
| L1 | low | The README treats energy-charts `public_power`/`cbet`/`cbpf` as having an unclear licence ("check before republishing"). The API description settles it: "Unless stated otherwise, the data provided by the Energy-Charts API is licensed under the CC BY 4.0 license. Proper attribution to Energy-Charts.info as the source is required." (`https://api.energy-charts.info/openapi.json`, `info.description`, "Data License") | – | Replace the hedge with that quote. |
| L2 | low | The notes give "p99 is 1842 MW for Oct–Dec 2026". On the β (step-5) sample it is 1774 MW. 1842/1845 is Oct 1 – Dec 11 and includes Oct 9. | – | Say which sample. |
| L3 | low | Q4 2023 eSett is 15-min from Oct 1, but 34% of its hours have four identical QH values (hourly data split evenly). ×4 is still right, because hourly sums match Mimer exactly, but `se4_wind_native_resolution_min = 15` over-states the information content. | – | Note it in the README. |
| I1 | info | **Units, verified.** The eSett Open Data production page says "This page displays aggregated production per MBA and production unit type … The values are in MWh." (opendata.esett.com JS bundle chunk 338). Summing the 4 QH (MWh) per hour equals Mimer hourly kWh/1000: r = 1.00000, MAE 0.0 MW in 2023/2024, 0.04 in 2022 and 1.4 in 2021 (hourly eSett). So ×4 for 15-min values and ×1 for hourly values is correct. | `s1_data.py` | – |
| I2 | info | **Time handling, verified.** Mimer is fixed CET: r = 1.0000, against 0.990 if read as UTC. eSett `timestamp`/`timestampUTC` offsets are +1/+2 h, consistent with local time. Every year has 8836 unique QH, one 100-QH day (the October DST day: 2021-10-31, 2022-10-30, 2023-10-29, 2024-10-27, 2025-10-26, 2026-10-25) and all other days 96 QH. Hourly→QH expansion: every QH equals the raw value of its hour (max diff 0.0) for SE3/SE4 prices and eSett wind in every year. No duplicates, no shifts. A lag scan against Nord Pool peaks at lag 0 to +4 QH with a flat profile, so no shift is visible. | – | – |
| I3 | info | **Regimes, verified.** In the data, the first FB QH is 2024-10-29 23:00Z (= 10-30 00:00 CET): 2788 NTC + 6048 FB QH. The raw SE4 price step changes from 60 to 15 min at exactly 2025-09-30 22:00Z (= 10-01 00:00 CEST), and 99.9% of 2025 hours then have varying QH prices. Both dates match the public go-live announcements. | – | – |
| I4 | info | **Prices, verified.** Over the 6148 QH of 2026 overlap, energy-charts equals Nord Pool exactly for SE3/SE4/DE/LT/PL (max diff 0.0) and to 3e-5 for DK2. | – | – |
| I5 | info | **Licences, verified.** eSett: "All data is provided in accordance with the Creative Commons CC Zero License" (linked to creativecommons.org/publicdomain/zero/1.0/), on the opendata.esett.com main page (rendered from JS chunk 338). energy-charts `/price`: SE4, DK2, DE-LU and PL are "licensed as CC BY 4.0 from Bundesnetzagentur \| SMARD.de". For the other zones (**SE3, LT**) the data is "for private and internal use only. The utilization of any data whether in its raw or derived form, for external or commercial purposes is expressly prohibited" (`/price` endpoint description in the same openapi.json). The README states this correctly. Any published spread therefore still needs SE3 from a source with a usable licence (M8). | – | – |

## Q2 — reproduction

All of the author's numbers reproduce exactly from my own code, using the same spec as `calibrate_headroom`
(OLS of spread on SE4 wind, rest-of-SE wind, DE wind, DE load, SE load, local-hour dummies; 300 day-block
draws, seed 0):

| sample | author | mine |
|---|---|---|
| 2021 / 22 / 23 / 24 / 25 | 0.0321 / 0.0043 / 0.0033 / 0.0112 / 0.0120 | identical, CIs identical |
| 2026 (to 12-13) | 0.0289 | 0.0289. Clean (to 12-11): 0.0291 [0.019, 0.040] |
| pooled 21–25 FE / 23–25 FE | 0.0122 / 0.0094 | identical |
| step-5 sample, proxy / eSett | 0.0285 / 0.0265 | identical. Clean days: 0.0274 / **0.0258** |

## Q3 — is the year-to-year variation a floor artefact?

Share of QH at the floor (|spread| ≤ €0.01): 2021 69%, 2022 95%, 2023 90%, 2024 31% (plus 20% negative
under FB), 2025 6% (plus 10% negative), 2026 2%.

**(a) Selection on the outcome** (biased toward 0 by truncation; shown only as a bound):

| | all | spread > 0 | spread > 10 |
|---|---|---|---|
| 2021 | 0.032 | 0.039 | 0.035 |
| 2022 | 0.004 | 0.007 (CI ±0.06) | 0.004 (CI ±0.13) |
| 2023 | 0.003 | 0.013 | 0.008 |
| 2024 | 0.011 | 0.016 | 0.013 |
| 2025 | 0.012 | 0.013 | 0.013 |
| 2026 | 0.029 | 0.030 | 0.025 |

**(b) Tobit, left-censored at 0** (per year, 100 day-block draws):

| | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| β | 0.114 [0.077, 0.152] | 0.071 [0.012, 0.200] | 0.047 [0.030, 0.075] | 0.013 [0.001, 0.022] | 0.0135 [0.010, 0.018] | 0.029 [0.017, 0.040] |
| σ | 61 | 101 | 38 | 35 | 12 | 37 |

The Tobit reverses the ordering for the heavily censored years (2021–23). There, though, it is identified
almost only from P(uncensored) and a normal σ inflated by price spikes, so I do not trust those values as
levels. In 2024–2026 censoring is light and Tobit ≈ OLS. **The 2025 vs 2026 gap (0.013 vs 0.029) is
therefore not a floor effect.**

**(c) Conditioning on a predetermined state** (spread in the same QH 24 h earlier, known before the
auction; OLS, 200 draws):

| state | 2021 | 2024 | 2025 | 2026 | pooled 21–25 FE | pooled 21–26 FE |
|---|---|---|---|---|---|---|
| yesterday ≤ €1 | 0.023 | 0.010 | 0.011 | – | 0.009 | 0.009 |
| €1–10 | – | 0.005 | 0.010 | – | 0.009 | 0.009 |
| €10–30 | 0.017 | 0.010 | 0.008 | 0.019 | 0.011 | 0.012 |
| **> €30** | **0.043** | **0.034** | **0.023** | **0.028** | **0.026 [0.016, 0.040]** | **0.027 [0.019, 0.036]** |

Previous-day mean spread > €30 gives the same pattern: pooled 21–25 0.034, 2026 0.032. The same > €30
state **with DK1+DK2 wind controls**:
- 21–25: **0.018** [0.002, 0.035]
- 2026: **0.016** [−0.001, 0.033]
- pooled 21–26 FE: **0.016** [0.005, 0.028]

(yesterday > €10, pooled 21–26 +DK: 0.012 [0.004, 0.022])

**Answer.** "β depends on the spread level" is real, but it is a state effect rather than (only) the floor.

1. In 2022/23, the near-zero β is mechanical: the spread is at 0 in 90–95% of QH.
2. Beyond that, the per-MW effect really is smaller when SE4 is in a low-spread state, even when it is not
   at the floor (2025).
3. Conditional on a 2026-like state (yesterday > €30), β is **stable across 2021, 2024, 2025 and 2026**:
   0.023–0.043 without DK, about 0.016–0.018 with DK.

The pooled-all-states 0.012 is the wrong object for the sim. A state-conditional estimate is the right one,
and history then *confirms* the 2026 level instead of contradicting it.

## Q4 — proxy vs actual, and the cap

Confirmed: the proxy over-states the high tail. Its median matches actual (596 vs 609 MW), but p99 is
2440 vs 1774 and the max is 3159 vs 1940. The 2.5 GW cap is roughly the *proxy's* p99. Under actual wind:

| | p99 | max |
|---|---|---|
| β sample (Oct 12 – Dec 11 2026) | 1774 | 1940 |
| all of Q4 2026 | 1845 | 2112 (Oct 9) |
| six Q4s | ≤ 1941 | 2154 (2025) |

With the cap rule re-based (eSett base wind; Nord Pool for 12-12/13):

| base wind | cap | mean room | QH where base wind already exceeds the cap |
|---|---|---|---|
| proxy | 2500 | 1727 MW | 0.9% |
| actual | 2000 | 1271 MW | 0 |

## Q5 — linearity

See M2 and M3. The 2026 "knee" is one day. The historical flattening above ~1.5 GW survives controls,
state conditioning and Tobit. Neither supports extrapolating a constant β to several GW of added wind. The
data are consistent with a constant β up to about 1.5 GW of total SE4 wind and give no information (2026)
or a fading effect (history) beyond it.

## Recommendation for the simulation (lead decides)

**β**
- **Wind series:** eSett actual (CC0), with days whose `total` is 0 or incomplete nulled. Use Nord Pool
  `prod_wind_mw` for the last days that eSett lacks.
- **Spec:** step 9 (c), i.e. baseline + DK1 + DK2 wind, with hour FE.
- **Conditioning:** QH whose spread 24 h earlier was > €30. That is the 2026-like state, and it is
  predetermined.
- **Sample:** pooled Q4 2021–2026 with year FE. This adds history where it is informative and drops
  floor-bound states.
- **Central β ≈ 0.016** [0.005, 0.028]. Cross-checks:
  - 2026 alone +DK: 0.013 (Oct 12 – Dec 11) to 0.020 (Oct 1 – Dec 11)
  - previous-day mean > €30, +DK: 0.021
  - step 9's 0.017
- **Sweep:** {0.010, 0.016, 0.022}.
- 0.0285 has no support once DK is controlled. Note the state effect: as added wind pulls a QH into
  low-spread territory, the historical β there is about 0.009–0.012. A constant β therefore errs toward
  overstating the reduction near the floor.

**Observed-range cap**
- **2.0 GW of total SE4 wind**, measured as eSett actual base wind plus added wind. This is the β sample's
  maximum (1.94 GW), rounded up. 2.15 GW, the six-Q4 maximum, is an upper sensitivity.
- Drop the 2.5 GW and 3.16 GW cases: both are proxy artefacts.
- Page copy: "upp till cirka 1,9–2,0 GW vind i SE4 (högsta uppmätta 1,94 GW under perioden; 2,15 GW under
  sex höstar)".
- Re-run `share_qh_total_beyond_observed` with actual base wind. It will rise.

## Scripts (scratch, not committed)

`$TMPDIR/rev8/` (`/tmp/claude-1000/rev8/`):
- `s1_data.py`: raw-file checks
- `s2_beta.py`: reproduction
- `s3a/s3b/s3c.py`: floor, Tobit, conditional
- `s4_dk.py`: DK controls, with Energinet downloads in `dl/dk/`
- `s5_lin.py`: splines
- `s6_cap.py`, `s7.py`
