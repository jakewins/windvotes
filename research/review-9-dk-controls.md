# Review of step 9 (DK controls on β)

Reviewer: agent review-9, 2026-12-14. Scope: `research/9-dk-controls.md`, `data/market/dk.pqt`,
`data/market/beta_specs.csv`, `tools/calibrate-headroom/{fetch_dk.py,calibrate_headroom.py}`
(`dk_analysis`), the README DK section and the step 9 JOURNAL entry. I tried to find errors, not to
approve. All numbers below come from my own code (in `$TMPDIR/rev9/`), run on the project's parquet
and raw caches. I did not edit any project file except this one.

## Verdict: **ok_with_fixes**

- The data is sound, and I reproduced every coefficient in `beta_specs.csv` exactly.
- The fall from 0.0285 is real. The paired Δ(c − a) excludes 0 whether the bootstrap uses 1-day,
  3-day or 1-week blocks.
- The claim that the DK-controlled β is reliably above 0 is weaker than the write-up says:
  - Nearly all the information that separates SE4 from DK2 comes from **October (20 days)**.
  - Without October, spec (c) is 0.001 [−0.018, 0.030].
  - With week-long bootstrap blocks, its CI includes 0.
- The "divergence test" is not an independent check. Done correctly, it is spec (c) again.
- A central value of about 0.016–0.017 is fine. The low end needs honest labelling. The high end
  should stay near the old central.

## Findings

| # | severity | finding | evidence | fix |
|---|---|---|---|---|
| 1 | **high** | **The DK-controlled β is identified almost entirely by October.** In Nov and Dec, SE4 and DK2 wind are too collinear to be separated. | Partial corr(SE4 proxy, DK2 wind \| baseline controls) by month: Oct **0.23**, Nov **0.72**, Dec **0.77**. Spec (c): drop Oct **0.0011** [−0.018, 0.030]; Oct only 0.019 [0.004, 0.037]; Nov only 0.010 [−0.012, 0.047]; Dec only **−0.021** [−0.058, 0.045]. First half of the days 0.021 [0.005, 0.038]; second half **−0.004** [−0.027, 0.020]. Spec (b) without Oct: −0.0001. The baseline (a) is stable without Oct (0.030), so the instability comes with the DK control. One storm day, 2026-10-25, moves β to 0.0143 when it is dropped. That is the largest jackknife influence. | State in 9-dk-controls.md and on the method page that the separation rests on about 20 October days. Make the Q4 2021–2025 re-run (rec. 4) a **gate** before finalising, not an option. Report a month-split table in `beta_specs.csv`. |
| 2 | medium | **The divergence test is not Frisch–Waugh and is not independent evidence.** | In `dk_analysis`, the SE4 proxy is residualised on {DK2, DK1, DE wind + hour}, but the spread is residualised on {DK2, DK1, DE wind, SE-other wind, DE load, SE load + hour}. The control sets differ, so the slope (0.0158) is not β(c). With identical sets I get exactly **0.01685 = β(c)**. The residual from the smaller set still correlates 0.15 with SE-other wind. The bootstrap also resamples fixed residuals instead of re-residualising in each draw. Correctly done, the test is spec (c), with spec (c)'s CI. It is not "the cleanest evidence". The quintile pattern (+2.8/+6.5/−3.3/+0.1/−6.1) is non-monotone, and its signal is all in the top quintile. | Use the same control set on both sides (or just cite spec (c)), and remove the "cleanest evidence" sentence. The CF-gap contrast (6 days, CI includes 0) is the only quasi-independent check, and it is inconclusive. Say so. |
| 3 | medium | **Measured DK2 wind is partly endogenous (curtailment), so it is a bad control in surplus hours.** | 2026-10-25: the DK2 weather proxy is saturated (about 1590 MW), the SE4 proxy is 2.7–3.2 GW and DE wind is about 45 GW. DK2 *offshore* output is only 65–380 MW (of about 990 MW max), and DK2 prices are €1–4. The regional surplus, which SE4 wind is part of, lowers measured DK2 wind. Sensitivity of (c): without that day 0.0143; without QH where DK2 < wx proxy − 400 MW 0.0149; without QH with DK2 price < €10 0.0142. DK2 weather proxy instead of measured DK2 (with DK1) 0.0186; both 0.0228. The bias direction is ambiguous, but the spread is ±0.004 around 0.017. | Add the DK2-weather-proxy version of (c) as a reported co-primary row. Mention curtailment in the caveats. Make the "(b-wx) shows the drop is not the asymmetry" argument carefully: (b-wx)'s own Δ CI is −0.021…+0.0005, which includes 0. |
| 4 | medium | **The low end of 0.010 is a judgment, and the data-driven pointers on the low side are all lower.** | Week-block CI low end −0.001. 3-day blocks 0.0006–0.0015. Day FE + week blocks −0.0002. Nov–Dec only ≈ 0. Dec only and the 8 days of actuals have the wrong sign. B4 is a heuristic that the author says is "not a bound". It *is* a reasonable consistency constraint on the **average slope over multi-GW additions**: once the injection exceeds the southern pull plus export room, the spread should close, so a linear rule that never closes it at 15 GW contradicts the physics. It says nothing about the local slope at 0–2.5 GW, where the regression lives. | Keeping 0.010 as the sim's cautious β is acceptable if it is labelled "judgment floor from the grid mechanism, not the data" on the page and in the README. Also run a single 0.005 sensitivity and report it in the method section ("with the statistical low end, the effect shrinks to …"). Do not describe 0.010 as a CI bound. |
| 5 | medium | **The CI depends on the block length, and 300 draws is too few for the tails.** | Day blocks are local (Europe/Stockholm) dates, which is correct. The seed is fixed (0), and the draws are paired across specs. With 2000 draws, the (c) low end moves between 0.0036 and 0.0051 across seeds (300 draws gave 0.0051). Blocks of 3 days give [0.0006–0.0015, 0.025], and week blocks give [−0.001, 0.023] (only about 10 clusters, so this is unreliable too). The daily-mean residual autocorrelation is low (−0.11, 0.04, 0.10 at lags 1–3), so day blocks are defensible. The day-cluster jackknife SE is 0.0051, so a normal CI is [0.007, 0.027]. | Use BOOT = 2000. Report the 3-day-block CI next to the day-block one. Write "the CI excludes 0 under day blocks; with multi-day blocks it reaches about 0". |
| 6 | medium | **"Roughly linear" overstates the binned evidence.** | Binned (c) with 1000-draw CIs, relative to <500 MW (mean 413): 698 MW −11.8 [−22.7, −1.8]; 1204 MW −15.4 [−28.2, −1.8]; 1688 MW −18.3 [−34.5, −0.1]; 2387 MW −34.9 [−55.6, −9.1]. The local slopes are 0.041, 0.007 and 0.024 per MW. The middle range, where most of the data is, is nearly flat. "0.017 from 0.4 to 2.4 GW" uses the endpoints. A quadratic term makes the linear term 0.030 [−0.005, 0.084], which is uninformative. | Describe the shape as "noisy, steepest at the top, with a flat middle". The linear β is a pragmatic average, and the cap rule carries the rest. Q4 2021–25 should also test the shape. |
| 7 | low | **Other downward biases on β(c)** are not in the write-up. | (i) **Proxy floor:** the intercept is 363 MW, so the proxy overstates calm days (Dec 6/9/13: actual 312/323/284 MW against proxy 413/473/427). In calm spells (e.g. Oct 28–31: SE4 proxy 400–510, DK2 97–284, spread €92–179), the measured DK2 series varies but the SE4 proxy is compressed. DK2 then absorbs SE4's calm-day signal. (ii) **Attenuation:** the 8 days show nearly Berkson error (corr(u, proxy) = 0 by construction; corr(u, DK2) = 0.05; coef 0.044 MW/MW), which supports the author's asymmetry point. But if part of the error is classical, the proxy's reliability conditional on the controls falls from 0.81 (a) to 0.74 (c), and β(c) would be up to about 25 % low (≈ 0.023). (iii) The south-SE3 caveat is material: dropping the SE-other wind control halves β to 0.008. That control's specification matters. | Add (i) and (ii) to the caveats. They argue against cutting the high end to 0.026. |
| 8 | low | **The DST day: source gaps are handled correctly, and the day cannot be validated.** | Raw cache: no duplicate (UTC, area) records. Minutes5DK − Minutes5UTC switches from 120 to 60 min exactly at 01:00 UTC on 10-25. The missing data is 00:00–00:55 UTC (the first local 02:xx CEST) and 22:00–22:55 UTC (local 23:xx CET). Øresund lag 0 is best on 10-24 (−0.914) and 10-26 (−0.953). On 10-25 the correlation is weak at every lag (about −0.2 at lag 0). This is the curtailment/storm day (finding 3), so a 1 h shift cannot be ruled out *on that day*. Five other 10-min gaps give n5 = 2 QH, which are kept. That is fine. | Note in the README that 10-25 DK values are unvalidated. Dropping the day is a sensitivity (0.0143). |
| 9 | low | Wording. | "(b-wx) … drop is therefore not caused by the asymmetry": (b-wx)'s Δ CI includes 0. "SE4's own effect is real (CI excludes 0)": true only under day blocks and with October (findings 1 and 5). JOURNAL "separable": only in October. | Soften the wording. |
| 10 | info | **The data spot-check passes.** | I re-fetched 2026-11-15 12:00–13:00 UTC from api.energidataservice.dk. The QH means of DK1/DK2 wind, Øresund, Bornholm and Kontek match `dk.pqt` **exactly** in all 4 QH. 5-min → QH is a mean of the 3 values with `truncate("15m")` on the interval start, and Øresund lag 0 is best overall (−0.941; ±1 QH −0.93). Signs: + means into DK (Øresund +430 MW mean against Nord Pool SE4→DK2 −510; corr −0.941). Bornholm–SE4 is small (+14 MW mean). It is correctly in DK2 and is part of Nord Pool's SE4–DK2 commercial flow (adding it leaves the corr unchanged). Kriegers Flak DK (604 MW) is in DK2 offshore (max 986 MW ≈ KF + Rødsand + small farms, which is plausible). Kontek + KF CGS = `ExchangeGermany` for DK2. | None. |
| 11 | info | **Load = production + net import is sound as a rough control.** | Ge100/Lt100 exclude wind and solar (magnitudes check out). DK2 load_est has mean 1955 MW (range 1276–2662), and DK1 has mean 3269 MW (2170–4939). It includes losses, electric boilers and PtX. It is not used in any spec. Adding it lowers β to 0.0146 (DK2) and 0.0140 (DK1 + DK2): DK load is a weather-driven confounder too. | Mention it as a sensitivity. |
| 12 | info | **Bad controls / leakage.** | DE price is partly a mediator, as the author says, and the 0.003 mediated part reproduces. SE and DE load are demand (small price response). `se_other_wind = SE actual − SE4 proxy` mechanically contains the proxy error u, but var(u) is about 189² against the SE wind variance, so this is negligible. It is a reparametrisation, not leakage: with total SE wind as the control instead, the proxy coefficient reads 0.0235 = β(c) + the SE-other coefficient, and it answers "move wind into SE4" instead of "add wind in SE4". The author's parametrisation is the right one for the counterfactual. Measured DK2 wind is the only real bad-control risk (finding 3). | None beyond finding 3. |
| 13 | info | **β on expensive QH only (0.0115) must not be used.** | `expensive` = spread > €10, which selects on the outcome. Truncation biases the slope toward 0. | None. It is not in the write-up. Recording it so nobody reaches for it. |

## Reproduction

Common sample 6030 QH / 63 days (2026-10-11 22:00 → 12-13 19:30 UTC). With 300 draws and seed 0,
I get exactly the `beta_specs.csv` numbers:

| spec | β | CI (300, seed 0) | CI (2000, seed 1) | CI week blocks |
|---|---|---|---|---|
| (a) | 0.0285 | 0.0199–0.0399 | 0.0204–0.0384 | 0.0171–0.0366 |
| (b) | 0.0190 | 0.0064–0.0290 | | |
| (c) | **0.0169** | 0.0051–0.0260 | 0.0043–0.0255 | −0.0012–0.0227 |
| (d) | 0.0159 | 0.0019–0.0275 | | |
| (b-wx) | 0.0196 | 0.0084–0.0332 | | |
| (c-dayFE) | 0.0136 | 0.0015–0.0271 | −0.0004–0.0263 | −0.0002–0.0193 |
| FWL, same controls | 0.01685 (= c) | | | |
| author's residual test | 0.0158 | | | |

Paired Δβ(c − a): day blocks [−0.026, −0.004], 3-day blocks [−0.026, −0.003], week blocks
[−0.028, −0.004]. **The fall is robust.**

## Robustness variants (spec (c) unless noted; 2000 draws, day blocks)

| variant | β | 95 % CI |
|---|---|---|
| + DK2 wind leads/lags ±1 h, ±3 h | 0.0160 | 0.0013–0.0247 |
| + SE4 proxy ±1 h (sum of t, t±1 h) | 0.0175 | n/a |
| DK1/DK2 wind as share of own load | 0.0192 | 0.0079–0.0272 |
| drop Dec | 0.0193 | 0.0070–0.0296 |
| drop Nov | 0.0177 | 0.0027–0.0286 |
| **drop Oct** | **0.0011** | −0.0177–0.0295 |
| spread capped at €100 / €150 | 0.0166 / 0.0170 | 0.0045–0.0232 / 0.0040–0.0247 |
| spread winsorised p1/p99 | 0.0171 | 0.0043–0.0255 |
| WLS, weights 1/daily residual variance | 0.0189 | 0.0047–0.0240 |
| + month dummies | 0.0173 | 0.0046–0.0267 |
| + DK2 offshore/onshore split | 0.0172 | 0.0046–0.0268 |
| + DK2 load est / + DK1 + DK2 load est | 0.0146 / 0.0140 | 0.0032–0.0235 / 0.0024–0.0239 |
| DK2 weather proxy instead of measured | 0.0186 | 0.0076–0.0287 |
| DK2 weather proxy and measured | 0.0228 | 0.0088–0.0339 |
| drop 2026-10-25 | 0.0143 | 0.0009–0.0272 |
| drop QH with DK2 price < €10 | 0.0142 | 0.0016–0.0258 |
| SE4 proxy < 1500 MW only | 0.0202 | 0.0010–0.0392 |
| SE4 proxy < 2000 MW only | 0.0157 | −0.0004–0.0290 |
| without the SE-other wind control | 0.0079 | −0.0107–0.0198 |

Across the 14 defensible variants (b, c, d, b-wx, c-dayFE, the lead/lag, cap, month, WLS,
wx-proxy, DK-load, drop-10-25 and DK2-price variants), the point estimates span **0.014–0.023**
with a median of **≈ 0.016**. Outcome transforms, weighting and leads/lags do not move it. Which
days are in the sample (October, 10-25) and how DK2 is measured do.

## On the questions asked

- **Is a central β of 0.017 well supported?** As a point estimate, yes. It sits in the middle of the
  defensible variants (median about 0.016). Its *precision* is overstated: the separation from
  DK2 is an October-only result.
- **The low end: 0.010 or 0.005?** For the sim, 0.010 is acceptable *as a labelled judgment
  floor*. B4 is a legitimate constraint on the average slope over multi-GW additions, which is what
  the linear sim rule applies β to. The statistical low end is about 0 under multi-day blocks or
  without October, so the page must not imply that data rules out small effects. Report a 0.005
  sensitivity once.
- **Day FE (0.0136) as central?** Not using it as the central is justified:
  - It discards the day-to-day wind variation (daily-mean proxy AC 0.51), which is most of the
    signal.
  - It identifies β from intraday proxy changes. The hourly-interpolated weather proxy measures
    those worst, so attenuation is larger.
  - It should still pull the central down slightly, which is why I suggest 0.016.
- **Remaining upward bias:** uncontrolled Baltic/PL wind and temperature-driven SE4 load
  (unknown size); DK2 curtailment in either direction (±0.004).
- **Remaining downward bias:**
  - The proxy floor and compression at calm (finding 7i).
  - Possible classical error (up to about 25 %).
  - South-SE3 wind lumped into national wind.
  - The day-FE and measured-vs-proxy DK2 asymmetry, partly.
- **Net:** roughly balanced, with a slight lean upward from the measurement issues. That argues
  against cutting the high end below the old central.

## Recommended β for the simulation

- **Central 0.016**: the median of the defensible variants. 0.017 is also fine; the difference is
  immaterial.
- **Low 0.010**: a judgment floor from B4, labelled as such. Also report a single 0.005 sensitivity.
- **High 0.028**:
  - It covers (b-wx) and the DK2 weather-proxy variants (point 0.019–0.023, upper 0.029–0.034).
  - It covers the attenuation correction (≈ 0.023) and the south-SE3 direction.
  - (c)'s day-block upper end, 0.026, is too tight given findings 1, 3 and 7.

Sweep **{0.010, 0.016, 0.028}**. Re-estimate on Q4 2021–2025 before freezing it (finding 1).

## Fixes required before the lead acts
1. Add the month-split / drop-October result to 9-dk-controls.md and the JOURNAL, and make the
   2021–25 re-run a gate.
2. Fix or remove the divergence-test claim: same control set, and re-residualise in each draw.
3. Use BOOT = 2000 and also report a 3-day-block CI. Soften "CI excludes 0".
4. Report the DK2-weather-proxy version of (c) alongside (c), and note curtailment on 10-25.
5. Label 0.010 as a judgment floor wherever it appears, and add the 0.005 sensitivity.
6. Correct "roughly linear" (finding 6).
