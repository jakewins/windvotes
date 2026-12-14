# Review of step 10 (SE3 response) and of the day-FE result for β_spread

Reviewer: adversarial review agent, 2026-12-14. Reviewed: branch `step-10-se3-response`, commit
ef9dbb4 (worktree `.claude/worktrees/agent-a063c92a8fc78c24c`), against main d0cef24.
Scratch code (not in the repo): `/tmp/claude-1000/r10/` (`common.py`, `s1.py`–`s8.py`, `a2.py`,
`a3.py`). It uses an independent loader and OLS on the same inputs, and it does not import
`history_beta.py`. For the simulation check, `a2.py` imports the sim module only for
`read_parks` and the constants, and it implements the rules itself.

## Verdict

- **Part A.** The step 10 numbers are correct. I reproduced every β and every keep/revert
  figure exactly, and the branch leaves main's outputs unchanged. I agree with the
  recommendation not to put `se3_moves` on the page, and I add a stronger reason than the
  author gives (H1). One of the author's arguments is wrong under flow-based coupling (M1).
  `se3_after_close` is NTC logic, not "the mechanism", so it should not be shown either. Merge
  the branch as exploratory work after the fixes below. The page should keep spread-only.
- **Part B.** The collapse of β_spread to 0.002 under day FE is **mostly an attribution
  problem between SE4 wind and DK2 wind inside the day**. It does not show that the regional
  wind effect is a between-day artefact. Under day FE, the DK2 coefficient rises from 0.010 to
  0.0215, and the SE4 + DK2 sum stays put (0.027 → 0.023). Assume, as the physics suggests,
  that an MW in SE4 moves the SE4–SE3 spread at least as much as an MW in DK2. Then the day-FE
  estimate is **0.011 [0.004, 0.018]**. β_spread = 0.016 stays defensible as the central value.
  The cautious 0.010 now has data behind it. The SE4-only CI must be described as reaching
  about 0 under within-day identification.

## Findings

| # | Severity | Finding | Evidence | Fix |
|---|---|---|---|---|
| H1 | **high** (for any use of β_SE3) | **β_SE3 = 0.032 fails a physical sanity check.** In the same regression, SE3 falls 0.032 €/MWh per MW of **SE4** wind, but only 0.0048 per MW of **rest-of-SE** wind. Rest-of-SE wind includes SE3's own wind. SE4 wind can reach the SE3 price only through the SE3–SE4 link, so it cannot plausibly move SE3 7× more than wind inside SE3/SE2/SE1. The SE4 wind coefficient is picking up a southern weather state: uncontrolled south-SE3 wind and regional weather. | `a3.py`, spec (c), pooled 2021–26, lag24 > €30: se3 outcome se4_wind +0.0322, seo +0.0048, dk2 −0.0032. With day FE: se4 +0.0156, seo +0.0054. | Add this to §5 of 10-se3-response.md as the main reason. Do not use β_SE3 = 0.032 anywhere on the page. If an SE3-moves sensitivity is ever wanted, first add eSett SE3 wind as its own control and re-estimate. |
| M1 | medium | **"While SE3→SE4 is congested, extra SE4 wind lowers SE4, not SE3" is NTC reasoning. It does not hold under flow-based coupling (since 2024-10-29).** Under FB, an SE4 injection changes flows on every CNEC through its PTDFs, including cut-2 (SE2→SE3) lines. In this period SE3 is on average €95 above SE2, so cut-2 constraints are binding most of the time. An SE4 injection then relieves both, and SE3 can fall before the SE4–SE3 spread closes. So `se3_after_close` is an NTC-style lower bound, `se3_moves` is an upper bound given β_SE3, and neither one is "the mechanism". | Market design. The data cannot estimate the PTDF split: there are no CNEC shadow prices or flows in the repo. | Reword point 3 of §5 and the "follows the grid mechanism" phrasing in the short answer: "`se3_after_close` is the NTC logic; under FB, SE3 can move earlier, and by how much is unknown." Do not offer `se3_after_close` for the method section as the principled variant. Give the bracket instead: at 50 %, SE4 mean −5 % to −28 %, on a β_SE3 we do not trust. |
| M2 | medium | **The SE2 floor is not a real constraint, so `se3_moves` is not "safe".** `min(SE2, SE3)` is right for keeping pct = 0 exact (213 QH have SE3 < SE2). But SE2 is held fixed while SE3 falls by up to €95 to meet it. Once SE3 reaches SE2, the zones couple, and further wind would lower SE2 as well. The model ignores that, and it also applies β_SE3 linearly to several GW beyond the observed 2 GW, with no cap (the spread has one). The floor binds in 48 % of (draw, QH) cells at 50 % (excl. Aurora). The size of the effect is therefore set by the floor and the extrapolation, not by data. | `a2.py`: floor binds in 48.4 % of cells at 50 %, excl_uncertain_zone. The author's 49.8 % covers both setups and all pct; it is consistent. | Say in §3 and §5 that `se3_moves` extrapolates β_SE3 with no cap, and that the floor holds SE2 fixed. |
| M3 | medium | **The step 10 note understates what day FE does to β_spread, and misreads it.** "Most of its identification comes from differences between days" is half right. The day-FE collapse is driven by the DK2 control, not by the loss of between-day variance. Without the DK2 control, day FE gives 0.010. See Part B. | Part B tables | Replace the sentence. Point to this review. |
| L1 | low | The SE3 caveat sentence for the page ("I verkligheten hade mer vind i SE4 troligen sänkt SE3-priset något också, så sänkningen i SE4 är snarare underskattad än överskattad.") is fine in direction: extra supply weakly lowers coupled prices. But "snarare underskattad" should not lean on β_SE3. | H1 | Keep the sentence. Cite physics, not the regression. |
| L2 | low | `data/sim/README.md` describes `daily_max_se3moves.pqt` as "for rule se3_moves". It holds all three SE3 rules (column `rule`). | `write_se3_moves` loops over every rule with b3 ≠ 0. | Fix the file-table text. |
| L3 | low | `site/data/manifest.json` still has the old `beta_history.csv` hash (the author says so). If the branch merges, the next export will flag it. | – | Re-run `export-site-data` on merge. |
| I1 | info | **β reproduced.** With my own loader (eSett SE4 wind + Nord Pool 12-12/13, DK1/DK2, controls, hour + year FE, lag24 > €30): n = 9536 QH / 202 days. β_spread **0.01636**, β_SE3 **0.03217**, β_SE4 **0.04854**. β_SE4 − β_SE3 − β_spread = 2e-16. Day-block CIs match the CSV to 4 decimals (0.0043–0.0279, 0.0157–0.0482). Drop 2026: 0.0179 / **0.0043** / 0.0222. | `s1.py`, `s2.py` | – |
| I2 | info | **Keep/revert numbers reproduced exactly** from prices.pqt, vetoed-production.pqt and the same build orders (seed [20261213, vi], K 2000), with my own implementation of the rules. Excl. Aurora, 50 %: spread-only 179.6 / 268.4; se3_moves 128.9 (−28.2 %) / 216.3 (−19.4 %); b016 147.7 / 237.7; after_close 170.4 (−5.1 %) / 264.3 (−1.5 %). The 25 %, 100 % and `all` rows also match. 98 % of the extra drop is in QHs with spread > 0 (97 % of QHs), so the effect comes almost entirely from letting SE3 fall while the link is congested. | `a2.py` | – |
| I3 | info | **Main's outputs are unchanged.** `summary.csv`, `site.json`, `summary.pqt`, `daily_max.pqt`, `site/data/wind-spread.json` and `manifest.json` are byte-identical to the main working tree (sha256). All 101 `pct_*.pqt` files are byte-identical. The 64 old rows of `beta_history.csv` equal main's (`DataFrame.equals`). The 32 new spread rows are specs c_weekfe and c_de only, so (sample, filter, spec, outcome) stays unique. The export's `outcome == "spread"` filter is correct. | `cmp`, sha256 | – |

## Part B: β_spread with day fixed effects

Sample throughout: pooled Q4 2021–2026, lag-24 spread > €30, spec (c) (SE4 wind, rest-of-SE,
DE wind, DE load, SE load, DK1, DK2, hour FE), 9536 QH / 202 days, unless noted. The
bootstrap uses 2000 draws over local days, seed 0. Since the FE are nested in days, the
within transform is exact per draw.

### B1. How much SE4 wind variation survives day FE?

SE4 wind residualised on the other controls plus hour and year FE. "Between" is the share of
that variance in the day means.

| sample | between-day share (resid. wind) | within-day sd | total sd | raw wind between share | resid. spread between share |
|---|---|---|---|---|---|
| pooled | 0.61 | 177 MW | 284 MW | 0.80 | 0.51 |
| 2021 | 0.45 | 140 | 190 | 0.77 | 0.59 |
| 2022 (10 days) | 0.82 | 140 | 333 | 0.87 | 0.76 |
| 2023 (15 days) | 0.93 | 111 | 410 | 0.94 | 0.73 |
| 2024 | 0.67 | 140 | 244 | 0.84 | 0.46 |
| 2025 | 0.75 | 175 | 351 | 0.91 | 0.78 |
| 2026 | 0.56 | 197 | 297 | 0.74 | 0.44 |

Under day FE (with the controls also demeaned within the day), the identifying sd is 169 MW
against 284 MW under year FE, which keeps **36 % of the variance**. That is not "only noise
left": 36 % of 9536 QH is a usable amount. The CI widens only about 1.2×, because day FE
also remove half of the spread variance. 2022 and 2023 contribute almost nothing within the
day.

### B2. The FE ladder (spread β, pooled)

| FE | β | 95 % CI, 1-day blocks | 95 % CI, 3-day blocks | groups |
|---|---|---|---|---|
| year (page) | **0.0164** | 0.0043 – 0.0279 | 0.0017 – 0.0299 | 6 |
| year-week | 0.0128 | −0.0010 – 0.0239 | −0.0048 – 0.0269 | 55 |
| 3 consecutive sample days | 0.0071 | −0.0080 – 0.0195 | −0.0085 – 0.0237 | 68 |
| 2 consecutive sample days | 0.0048 | −0.0121 – 0.0196 | −0.0126 – 0.0251 | 101 |
| **day** | **0.0019** | **−0.0116 – 0.0162** | **−0.0140 – 0.0201** | 202 |
| half-day (local 00–11 / 12–23) | −0.0094 | −0.0243 – 0.0054 | −0.0277 – 0.0094 | 336 |
| 6-h blocks | −0.0025 | −0.0173 – 0.0114 | −0.0186 – 0.0131 | 576 |
| 3-h blocks | −0.0017 | −0.0147 – 0.0102 | −0.0151 – 0.0118 | 990 |

- The day-FE CI includes both 0 and 0.016.
- A paired bootstrap of β(year FE) − β(day FE) gives **0.0144 [0.0028, 0.0267]**,
  P(diff ≤ 0) = 0.011. So within and between differ, at about the 2 % level.
- The between-day estimator (day means, year FE) gives 0.0179 [0.0045, 0.0305] unweighted and
  0.0266 [0.0112, 0.0437] QH-weighted.

### B3. Per year (spread β, 1-day blocks)

| year | year/none FE | day FE | half-day FE | 6-h FE |
|---|---|---|---|---|
| 2021 | 0.0327 [−0.008, 0.077] | 0.0050 [−0.043, 0.046] | −0.0078 | −0.0001 |
| 2022 (10 d) | −0.0047 | 0.0032 | 0.0020 | 0.0071 |
| 2023 (15 d) | −0.0003 | 0.0058 | 0.0470 | 0.0682 |
| 2024 | 0.0163 [−0.025, 0.058] | 0.0114 [−0.042, 0.067] | −0.0098 | 0.0281 |
| 2025 | 0.0229 [0.001, 0.047] | 0.0127 [−0.001, 0.029] | 0.0119 | 0.0066 |
| 2026 | 0.0164 [−0.001, 0.033] | **−0.0014** [−0.019, 0.018] | −0.0159 | −0.0072 |
| pooled 2021–25 | 0.0179 [0.002, 0.035] | 0.0089 [−0.011, 0.030] | 0.0065 | 0.0100 |

- The day-FE collapse is mainly a **2026** feature. In 2021–25, about half the effect survives
  day FE.
- **Step 9's 0.0136** came from a different sample: 2026 only, all QH, with the weather proxy
  as SE4 wind. On 2026 all QH with actual wind, day FE gives 0.0104 [−0.005, 0.023]. The
  lag24 > €30 filter on 2026 is what takes it to about 0.
- Pooled all-QH: year FE 0.0105, day FE 0.0047 [0.0016, 0.0081]. That CI excludes 0.

### B4. Why it collapses: SE4 versus DK2 inside the day

Spec (c), each coefficient as β (+ means more wind lowers the spread):

| FE | SE4 | DK2 | DK1 | rest-of-SE | SE4 + DK2 [CI] |
|---|---|---|---|---|---|
| year | 0.0164 | 0.0102 | 0.0048 | −0.0068 | 0.0266 [0.013, 0.040] |
| day | 0.0019 | **0.0215** [0.007, 0.037] | 0.0056 | −0.0064 | 0.0234 [0.010, 0.039] |

| day FE, control set | β_SE4 |
|---|---|
| no controls | 0.0117 |
| all controls | 0.0019 |
| all except DK2 | **0.0101** |
| all except any other single control | −0.006 (without rest-of-SE) to 0.003 |

- Within a day, SE4 and DK2 wind correlate 0.55 (same fronts, hours apart). The regression
  puts the regional effect on DK2. The combined effect does not change.
- The DK2 > SE4 ordering is physically backwards for the SE4–SE3 spread. An SE4 injection
  relieves the SE3→SE4 constraint directly. DK2 wind acts on it only through the SE4→DK2 pull.
- Impose β_SE4 = β_DK2, which is conservative for SE4:

| sample | year FE | day FE | half-day FE |
|---|---|---|---|
| pooled | 0.0137 [0.007, 0.020] | **0.0111 [0.004, 0.018]** | 0.0013 [−0.006, 0.009] |
| 2021–25 | 0.0214 [0.012, 0.031] | 0.0216 [0.008, 0.036] | 0.0158 [0.006, 0.027] |
| 2026 | 0.0128 [0.004, 0.022] | 0.0062 [−0.002, 0.013] | −0.0043 [−0.015, 0.005] |

- Before 2026, the regional effect is the same within the day, and even within half-days.
  In 2026 (FB, 15-min MTU) within-day variation does not show it. That is the remaining
  concern, and 2026 is the year the simulation runs on.

### B5. Timing, leads and lags, outcome dynamics

**Daily shifts (year FE, one shifted wind series at a time).**

| wind at | −48 h | −24 h | 0 | +24 h | +48 h |
|---|---|---|---|---|---|
| β | 0.0025 | 0.0090 | **0.0162** | 0.0054 | 0.0073 |

- Jointly, the coefficients are 0.001 / 0.008 / **0.014** / 0.001 / 0.007.
- The effect is **specific to the same day**, not to a multi-day "windy week". That argues
  against slow weather-regime confounding.
- On a 3-day block bootstrap, the D+1 daily-mean lead is 0.0097 [−0.003, 0.019]. It is not
  significant, but it is not zero either.

**Hourly shifts (−12 h … +12 h).**

- Under year FE, β is flat at 0.013–0.020 at every shift. The regression gives no special
  weight to the same hour.
- Under day FE, the profile is U-shaped: about 0 at 0 to +6 h, and about 0.01 at ±12 h. At
  ±12 h, the shifted series brings in neighbouring days, so this is between-day variation
  leaking back in.
- Hourly lead/lag sets (±1, 3, 6 h) are too collinear to read term by term. The sum of all
  terms is 0.025 [0.011, 0.039] under year FE and 0.014 [−0.008, 0.037] under day FE.
- None of this clearly shows leads (future wind) driving the spread.

**Outcome dynamics.**

- Day FE + hour×year, hour×month or hour×weekday FE: 0.002–0.006. The day-FE result is not
  caused by a fixed diurnal spread shape.
- Replacing QH wind with the hourly mean or a 3-h centred mean: day FE 0.002–0.003. It is
  not QH noise, and not the coarse hourly prices in 2021–24.

### B6. Weather-model counterfactual (IV with the Open-Meteo forecast proxy)

IV of actual SE4 wind on `se4_wind_proxy_cf`, a weather-model input that is independent of
measurement and curtailment:

| FE | IV β | first stage |
|---|---|---|
| year | 0.0194 [0.007, 0.032] | 1876 MW/cf |
| day | 0.0129 [−0.003, 0.029] | 1674 |
| half-day | 0.0031 [−0.016, 0.019] | 1599 |
| 6-h | 0.0006 [−0.021, 0.021] | 1356 |

- With weather-driven variation only, day FE give 0.013, not 0.002. Part of the OLS collapse
  is attenuation from the non-weather part of within-day actual wind (forecast error versus
  the DA bid, and local noise).
- Below a day, even the IV has nothing left.

### B7. Conclusion on β_spread

- **0.016 is still defensible as the central value.** The day-FE result does not show
  "windy days are cheap days" for the SE4 + DK2 regional effect: that effect is the same
  within and between days. Nor does the effect spread over multiple days: it peaks on the same
  day. What day FE show is that the data cannot separate SE4 wind from DK2 wind inside a day.
  The physical ordering (SE4 ≥ DK2) and the weather IV both bring the day-FE number back to
  0.011–0.013.
- **The low side is weaker than the page's CI [0.004, 0.028] suggests.**
  - SE4's own coefficient with day FE is 0.002 [−0.012, 0.016].
  - With half-day or 6-h FE it is about 0 or below.
  - In 2026 alone, even the restricted day-FE estimate is 0.006 [−0.002, 0.013].
- **The CI should therefore be described as reaching about 0.** Do not cut the central, but:
  - Keep **β = 0.016** as the central value.
  - Re-label the cautious **0.010**. It is no longer only a "judgment floor from the grid
    mechanism". It is now also "the within-day estimate, assuming Danish and Swedish wind
    affect the spread equally: 0.011 [0.004, 0.018]".
  - Keep the 0.005 sensitivity, and state that with the strictest test (only hours within the
    same day compared) the SE4-only estimate is about zero.
  - If the lead wants one number that a hostile reader cannot attack on this point, 0.013
    (the mean of the restricted year-FE and day-FE estimates) is the most defensible
    downward revision. That cuts the spread reduction per MW by about 20 %. I do not think it
    is required.
- **Suggested page wording** (method section, Swedish to be proofread): "Effekten per MW är
  osäker. När vi bara jämför timmar inom samma dygn går det inte att skilja vind i SE4 från
  vind i Östdanmark, och då kan vi inte utesluta att SE4-vinden ensam har nästan ingen
  effekt. Den sammanlagda effekten av vind i SE4 och Östdanmark är däremot lika stor inom
  dygnet som mellan dygn. Antar vi att en MW i SE4 påverkar minst lika mycket som en MW i
  Östdanmark blir effekten ungefär 0,011 €/MWh per MW, vilket är vårt försiktiga fall."

## Recommendation

1. **β_spread.** Keep 0.016 central. Widen the described uncertainty so the SE4-only CI reaches
   about 0. Back the cautious 0.010 with the restricted day-FE estimate. Add the B7 wording to
   the method section. Add a `c_dayfe` row and a restricted (SE4 + DK2) row to
   `beta_history.csv`, so that these numbers are reproducible in the repo.
2. **Step 10.** Merge as exploratory (outputs are separate and verified) after:
   - adding H1 to §5;
   - rewording the FB mechanism claim (M1);
   - noting that the floor and the uncapped extrapolation set the size (M2);
   - replacing the day-FE sentence (M3);
   - fixing the README text (L2).

   Do not put `se3_moves` or `se3_after_close` on the page. Use only the one-sentence caveat
   that holding SE3 fixed is conservative.
