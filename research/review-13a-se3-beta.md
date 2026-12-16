# Review of step 13a (SE3 wind β, and what it does to the page β)

Reviewer: adversarial review agent, 2026-12-16. Reviewed commit 9797d62 ("Add SE3 wind beta
(step 13a, unreviewed)"). Scratch code is outside the repo, in `/tmp/claude-1000/r13a/`
(`common.py`, `cons.py`, `s1.py`–`s11.py`). It has its own loader: it parses the raw eSett
EXP16 JSON for SE1–SE3 itself, and its own OLS, bootstrap, constrained least squares and IV.
It does not import `history_beta.py`. For the IV checks I fetched an Open-Meteo
historical-forecast SE3 weather proxy: 100 m wind at 9 SE3 points, the same power curve as the
SE4 proxy. That data is in the scratch dir only.

## Verdict

- **The data, the code and the reported numbers are correct.** I reproduced every number I
  checked exactly, and the guard does not drop or keep a bad day.
- **The author's reading of the SE4 side has two problems:**
  - **H1.** The page β question cannot be settled from the unconstrained c13 fit. It can be
    settled with physical constraints. Those give about **0.011**, not 0.003 and not 0.016.
  - **H2.** "SE3 wind lowers SE4 by 0.016, so SE3 parks matter as much per MW as SE4 parks" is
    not identified. 13b must not use it as a central value.
- **β_SE3SE2 = 0.015 stands.**

## Findings

| # | sev | finding | evidence | fix |
|---|---|---|---|---|
| H1 | **high** | **With SE3 wind separate, the data cannot say how much of the effect belongs to SE4 wind.** They identify one combination, roughly β_SE4 + 1.44·β_SE3 ≈ 0.0076 (year FE). Every assumption about SE3's own effect on the SE4−SE3 spread gives a different SE4 β: β_SE3 = 0 → 0.0076, −0.005 → 0.0148, −0.010 → 0.0221, −0.016 → 0.0307. **Spec (c) is the same as imposing β_SE3 = β_SE12, which is −0.0065.** That value is just outside the unconstrained 95 % CI for β_SE3, [−0.0041, +0.0095]. So 0.016 rests on a restriction the data mildly reject. 0.003 rests on a β_SE3 of +0.003, which physics rejects. Under congestion, SE3 wind lowers SE3 and so widens SE4−SE3, which means β_SE3 ≤ 0. **With only sign and order constraints** (β_SE4 ≥ β_DK2 ≥ 0 and β_SE3 ≤ 0 on the spread), β_SE4 is **0.0105 [0.0049, 0.0204]** with year FE, 0.0113 [0.0051, 0.0224] with week FE and 0.0120 [0.0050, 0.0197] with day FE. It is 0.0117 [0.000, 0.023] in 2026 alone (the year the sim runs on) and 0.024 [0.013, 0.048] in 2021–25. Weather IV gives the same answer. With SE4 wind instrumented by the SE4 Open-Meteo proxy and SE3 actual as a control, β is 0.0099 [−0.006, 0.027]. With both SE4 and SE3 instrumented, it is 0.006 [−0.010, 0.024] (year FE) and 0.012 [−0.008, 0.033] (day FE). | `s5.py`, `s9.py`, `s7.py`, `s8.py`; table below | Lead decision (see Recommendation). I did not change the page, the sim or TASK.md. |
| H2 | **high** (for 13b) | **"SE3 wind lowers SE4 by 0.016 [0.007, 0.024]" is the same weather confounding, not an effect.** In the β_SE3SE2 sample I split by the lagged SE4−SE3 state. Where SE4−SE3 was **congested** 24 h earlier, SE3 wind "lowers" SE4 by **0.023** [0.012, 0.035], more than SE3 (0.020). Where it was **coupled**, SE4 falls by 0.007 [−0.009, 0.024], less than SE3 (0.010). That is the reverse of the physics: a congested SE3→SE4 link should stop SE3 wind from reaching SE4. On the step-6 sample (spread open in 81 % of QH), SE3 wind lowers SE4 by 0.022 and SE3 by 0.019. Again SE4 responds more than SE3, which is impossible if SE3 wind causes it. Under flow-based coupling the zone-level effect is unknown in size, but a larger SE4 than SE3 response to an SE3 injection is still not plausible when an SE3→SE4 CNEC binds. | `s10.py` | **Fixed in 13a doc** (short answer and §8): withdrawn as a central value. For 13b, use a bracket for the SE4 effect of SE3 wind: from 0 (link congested) to the SE3 drop (coupled). Do not add it on top of the page's SE4 β as independent evidence. |
| M1 | medium | **2026 drives the collapse, but not through data errors and not because of flow-based coupling as such.** The 2026 OLS also gives a physically impossible pattern for SE4 wind. SE4 wind "lowers" SE3 by 0.027 and SE4 by only 0.023, although the spread is open in 96 % of the 2026 sample QH. So the 2026 split between SE4, SE3 and DK2 is not evidence that SE4 wind does nothing. Sub-samples for c13 SE4 β (spec c in brackets): NTC era 0.022 (0.018); FB era 0.001 (0.016); **FB era without 2026: 0.018** (0.020); 2026 Oct 0.018, Nov −0.004, Dec (11 days) −0.044. Dropping Dec 2026 gives 0.0085. Data checks: the SE3 2026 eSett values equal the raw JSON. Daily SE3 vs (national − SE1 − SE2 − SE4) has r 0.95, the same as other years. There are no partial-null days and no zero-wind QH. Putting the 12-12/13 SE1–SE3 values back changes nothing (0.0034). | `s1.py`–`s3.py`, `s6.py`, `s11.py` | Add one sentence to 13a §4 reading 3, or carry this table in the review (done). |
| M2 | medium | **β_SE3SE2 = 0.015 is sound, and if anything low.** I reproduce 0.0151 [0.0077, 0.0229], n 19 756 / 366. The DK2 coefficient on SE3−SE2 (0.030) is twice SE3's own. That is physically odd: SE3's own wind should matter at least as much for the SE2→SE3 cut. It points to the same southern-wind collinearity. Constrained β_SE3 ≥ β_DK2 gives 0.0168 [0.0098, 0.0252]. IV with the SE3 and SE4 weather proxies gives 0.0199 [0.0105, 0.0291] (year FE) and 0.0169 [0.0090, 0.0266] (day FE). OLS day FE gives 0.0097, and day FE constrained gives 0.0108. | `s10.py` | Keep 0.015 central. A sweep of {0.010, 0.015, 0.020} or the author's {0.010, 0.015, 0.023} are both defensible. |
| M3 | medium | **Extrapolation will set 13b's answer, not β.** Observed SE3 wind reaches 3.87 GW (p99 3.56 GW on the β sample). 13b's central of about 25 GW (17.5 GW offshore) is 2–6× that in windy hours. At 6 GW added, β·added = €90, which is more than the mean SE3−SE2 spread (€79), so `SE3_new = SE2 + max(0, …)` closes the spread almost everywhere. The size of the effect is then set by the floor, as in review-10 M2. Offshore SE3 wind (Kattegat, Baltic coast) also has different PTDFs from the onshore fleet β was estimated on. The formula itself is fine: it applies only while SE3 > SE2, and the floor holds SE2 fixed, which is conservative for SE3. | `s10.py` | 13b should report the share of QH where the floor binds and an onshore-only variant, and state that above about 4 GW total SE3 wind the result is extrapolation. |
| L1 | low | **Guard rule (c) cannot catch a single-zone dropout of SE1, SE3 or SE4.** Each is usually below 50 % of national wind, so the four-zone sum stays above the 0.5 threshold. Nothing slips through today: I found no zero-wind QH, no partial-null days, and the minimum daily SE3/residual ratio (0.29) is on a 99 MW calm day. | `s2.py`, `s3.py` | Optional: a per-zone check of zone wind against (national − other zones) on days with national > 500 MW. |
| L2 | low | **The SE4 bad-day list (12-12/13) is applied to SE1–SE3 without evidence.** Their raw values look valid (four-zone/national 0.94 with Nord Pool SE4). Nulling them costs 2 days but changes nothing (c13 0.0034 with them back). | `s3.py`, `s11.py` | Note only. |
| L3 | low | The `history_beta.py` docstring said SE1–SE3 are null on "2026-12-12..14". The nulled days are 12-12..15. | grep | **Fixed.** |
| L4 | low | The bootstrap CIs for the constrained estimators are approximate. With a parameter on the boundary, the percentile bootstrap is not exact. Read them as indicative. | – | Say so wherever they are quoted. |
| I1 | info | **c13 reproduced exactly** with my own loader. Step-6 sample 9 387 QH / 200 days (2026: 56 % of QH). Spec c 0.0161 [0.0035, 0.0279]. c13 SE4 0.0033 [−0.0109, 0.0182], 3-day [−0.0110, 0.0199]. SE3 +0.0030 [−0.0041, 0.0095], SE12 −0.0083, DK2 +0.0166. Sums: SE4+SE3 0.0063 [−0.005, 0.018], SE4+DK2 0.0199 [0.006, 0.035], **SE4+SE3+DK2 0.0229 [0.010, 0.036]**. β_SE3SE2 0.0151 [0.0077, 0.0229]. | `s4.py`, `s10.py` | – |
| I2 | info | **SE3 data are right.** The `se{1,2,3}_wind_mw` columns equal my own parse of the raw eSett JSON (MBA field checked; EICs …44P/45N/46L are the ENTSO-E SE1/SE2/SE3 codes). Units: MWh per period × 60/resolution, so ×1 for hourly data (2021–22) and ×4 for QH. The first SE3 QH of Dec 2026 is 778 MWh → 3 113 MW wind, and nuclear is 4.8 GW, which is plausible. SE3 ends 2026-12-11. 12-12/13 are nulled by the list, 12-14 by rule (c) (SE2 244 MW is a partial day) and 12-15 by rule (b) (all zeros). | `s1.py`, `s3.py` | – |
| I3 | info | **Regressions.** `beta_history.csv`: the first 196 lines are byte-identical to 9797d62~1, and the (sample, filter, spec, outcome) keys are unique (610/610). Rerunning `dk-history-beta` gives a byte-identical CSV (3 min 43 s). `export-site-data` runs with 0 warnings. Only `site/data/manifest.json` changes (the beta_history hash and git_head, which is the expected staleness). I reverted it and did not touch the site. | runs | Re-export the manifest when the site is next rebuilt. |

## Specs tested: SE4 wind β on the SE4−SE3 spread, step-6 sample

Pooled Q4 2021–2026, lag-24 spread > €30, 9 387 QH / 200 days. Controls: SE1+SE2 wind, DK1,
DK2, DE wind, DE load, SE load, hour FE. Unless noted, the fit uses year FE, 1-day blocks
and 2000 draws. β > 0 means the wind lowers the spread.

| spec | β_SE4 [95 % CI] | β_SE3 | β_DK2 |
|---|---|---|---|
| (c) rest-of-SE pooled, energy-charts (page) | 0.0161 [0.0035, 0.0279] | – | 0.0107 |
| c13 unconstrained | 0.0033 [−0.0109, 0.0182] | +0.0030 | 0.0166 |
| β_SE3 = β_SE12 (spec c on eSett) | 0.0163 [0.0040, 0.0280] | −0.0065 | 0.0107 |
| β_SE3 ≤ 0 (physics sign) = omit SE3 | 0.0076 [−0.0035, 0.0204] | 0 | 0.0147 |
| β_SE3 fixed −0.005 / −0.010 / −0.016 | 0.0148 / 0.0221 / 0.0307 | fixed | 0.012 / 0.009 / 0.005 |
| β_SE4 ≥ β_SE3 (not binding) | 0.0033 [−0.0002, 0.0182] | +0.0030 | 0.0166 |
| β_SE4 = β_SE3 | 0.0031 [−0.0009, 0.0071] | = | 0.0167 |
| β_SE4 = β_DK2 (≥ binds) | 0.0097 [0.0029, 0.0173] | +0.0013 | = |
| **β_SE4 ≥ β_DK2 ≥ 0, β_SE3 ≤ 0** | **0.0105 [0.0049, 0.0204]**, 3-day [0.0038, 0.0223] | 0 | 0.0105 |
| same, week FE | 0.0113 [0.0051, 0.0224] | −0.0027 | 0.0113 |
| same, day FE | 0.0120 [0.0050, 0.0197] | −0.0071 | 0.0120 |
| same, 2026 only | 0.0117 [0.000, 0.023] | 0 | 0 |
| same, 2021–25 | 0.0240 [0.0128, 0.0480] | −0.0085 | 0.0240 |
| same, FB era / NTC era | 0.0099 [0.000, 0.020] / 0.0265 [0.013, 0.063] | | |
| c13 unconstrained, day FE / week FE | 0.0016 / 0.0060 | | |
| IV: SE4 ← SE4 weather proxy, SE3 actual control | 0.0099 [−0.0057, 0.0272]; day FE 0.0144 | +0.0010 | |
| IV: SE4 and SE3 ← own weather proxies | 0.0057 [−0.0101, 0.0240]; day FE 0.0122 | +0.0049 | |
| IV: spec c (no SE3 split) | 0.0189 [0.0060, 0.0320]; day FE 0.0125 | – | |

**Robustly identified:** the regional sums. SE4+DK2 = 0.020 [0.006, 0.035] and
SE4+SE3+DK2 = 0.023 [0.010, 0.036], under every spec. **Not identified without assumptions:**
SE4's own share. The sign/order-constrained estimate is about 0.011 across FE choices.

## Questions from the brief

1. **Reproduced:** n 9 387 / 200, β 0.0033 [−0.0109, 0.0182], spec c 0.0161 on the same QH.
   Units, zone mapping, the end on 2026-12-11 and the nulling of 12-12..15 are all correct (I2).
2. **Physics.** Yes, +0.003 for SE3 wind on the spread is the wrong sign. Under NTC with the
   SE3→SE4 link congested, the expected value is about −(SE3's own price response), roughly
   −0.016 × the congested share. Under FB, an SE3 injection relieves cut-2 CNECs, but that
   lowers SE3 and SE4 about equally. On the cut-4 CNECs that set the SE4−SE3 spread, an SE3
   injection adds southbound flow. So FB does not make a positive value plausible, beyond
   small non-intuitive flows.
   - SE3 wind is not a bad control: it is weather and is not caused by SE4 wind.
   - The SE3 actual is a noisy, collinear proxy for the southern weather state. That state
     includes PL, LT and Baltic offshore wind, which are not in the model.
   - The coefficients in 2026 are physically impossible (M1, H2), so the unconstrained split is
     not credible. Removing omitted-variable bias would have *raised* the SE4 β, since physics
     makes β_SE3 ≤ 0 and the correlation is positive. The fall is the opposite.
3. **Constrained specs:** see the table. Sign/order constraints → 0.0105–0.012.
4. **2026:** not a data issue. Not FB as such: FB without 2026 gives 0.018. Nov–Dec 2026 drive
   it (M1).
5. **Page β:** see Recommendation.
6. **β_SE3SE2:** see M2, M3 and H2.
7. **Regressions:** see I3.

## Recommendation

**Page β.** I recommend **lowering the central to 0.011** and widening the sweep to
**{0.005, 0.011, 0.022}**. Keep 0.016 as a named sensitivity ("SE3 wind pooled with the rest
of Sweden, the step-6 spec").

Why a hostile expert should accept 0.011:
- It uses every wind control we have, including SE3.
- Its only assumptions are ones any power-system engineer grants: an SE4 MW narrows the
  SE4−SE3 spread at least as much as a DK2 MW, and SE3 wind does not narrow it.
- It is stable across year, week and day FE (0.0105, 0.0113, 0.0120) and in 2026 alone (0.0117).
- It agrees with the weather-IV estimates (0.006–0.014).
- It is the value review-10 already backed as the cautious case (0.011).

Why 0.016 should not be the central:
- It rests on SE3 wind having the same spread effect as SE1+SE2 wind (−0.0065). That is just
  outside the data's CI for β_SE3.
- SE1+SE2 wind's own coefficients are also odd: it "raises" the SE4 price by 0.007.

Why 0.003 is not the answer:
- It needs SE3 wind to narrow SE4−SE3.
- It comes from 2026 fits with impossible signs.

On the sweep:
- **Low 0.005:** the constrained lower CI, and close to the unconstrained 0.003.
- **High 0.022:** the constrained 3-day upper CI, near the 2021–25 value.

**Fallback.** If the lead keeps 0.016, the page must at least:
- say the SE4-only estimate is about zero once Swedish SE3 wind is controlled, CI [−0.011, 0.018];
- add 0.005 to the sweep;
- relabel 0.010 as "SE3-controlled, physically constrained: 0.011 [0.005, 0.020]".

**β_SE3SE2.** Keep **0.015 [0.008, 0.023]** with sweep {0.010, 0.015, 0.020–0.023}. For SE4,
13b must use a 0-to-SE3-drop bracket, not 0.016 (H2). It must also report how much of the
result comes from the floor and from extrapolation beyond 3.9 GW (M3).
