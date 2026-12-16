# Review 15B: SE3/SE4 supply curves (adversarial)

Reviewer: hostile-expert agent (Nordic power-market economics and econometrics), 2026-12-16.
Object: commit 06d5ccb, `data/supply-curves/*`, `tools/supply-curves/*.py`,
`research/15b-supply-curves.md`. All numbers below were computed by the reviewer, either with an
independent clearing implementation or by importing `curves_lib` in memory. Scratch scripts are in
`$TMPDIR/rv/` and are not committed. Nothing in `data/supply-curves/` was rewritten.

## Verdict

- **Interface: usable.** `curves.pqt` meets the spec. With observed NP, an independent step
  solver reproduces the observed price in every QH except for two small artefacts (L1, L2).
- **Slope near the observed point in SE3 and in the bulk of SE4: defensible to about ×2–2.5,**
  which is the precision the authors themselves claim. The supply slopes hold up when own-zone
  wind is orthogonalised against the instruments and when temperature controls are added.
- **The SE4 curve below and far above the observed point, and the peak-QH claims: not
  defensible as written.**
  - SE4 has a median of only 139 MW of downward flexibility before the curve drops vertically to
    −5 EUR/MWh (H1).
  - At the peaks, the slope is extrapolated and depends on tuning. The out-of-sample test does
    worse than persistence in exactly that regime. The data also show that the network still
    absorbs 63–81 % of marginal SE4 wind at high prices (H2).
- **Before 15C relies on the curves:** fix H1, restate H2, report robust first-stage statistics
  (M1, M2), and add temperature controls to the DR estimate (M3).

## Findings

### High

**H1. SE4's downward flexibility is a ~140 MW sliver that ends in a cliff to the floor.**

Evidence, from `diagnostics.pqt` (fixed NP, central curve with DR):
- Median `target − supply_at_floor` in SE4 is 139 MW (p10 29 MW). In SE3 it is 664 MW.
- Removing 250 MW of residual demand takes SE4 to −5 EUR/MWh in **43 %** of QHs. Removing
  500 MW does so in **84 %**, and 1 000 MW in **100 %**.
- In QHs with p > 300 EUR/MWh, removing 500 MW from the supply-only curve hits the floor in **93 %**.
- At the 2026-12-04 peak, the supply-only curve goes from 746 to −5 EUR/MWh with −500 MW. My step
  solver on `curves.pqt` gives 746 / 610 / 410 / −5 at 0 / −100 / −250 / −500 MW. With the
  ×0.5 variant all three peaks hit the floor at −500 MW.
- The README says "Below about −1 000 MW the local flexible range is exhausted." That is true
  only with DR, and only at the three peaks.

So below the observed point, which the brief names as the region that matters most, the SE4 curve
is mostly set by an un-estimated bound: `lo`, the ±7-day minimum of metered output, and then a
vertical drop to P_FLOOR.
- The demonstrated minimum is not the physical minimum. It ignores CHP turn-down to minimum
  stable load, electric boilers in district heating at low prices (DR is spread uniformly, so
  0.64 MW per EUR/MWh in SE4), and wind self-curtailment.
- In 15C, any surplus that stays in SE4 beyond ~150 MW will be priced by this assumption.

Fix:
1. Extend the curve below `lo` with an explicit, sourced low-price block: CHP minimum stable
   generation from fleet.csv, and DH electric-boiler capacity at 0–40 EUR/MWh.
2. Put wind at ~0 EUR/MWh as elastic curtailment instead of a vertical drop to −5.
3. Ship a variant with `lo` set to the 60-day minimum.
4. Report the share of QHs and of counterfactual MWh that land on the floor, both here and as a
   required 15C output.

**H2. The peak-QH conclusion ("250–500 MW less residual demand takes SE4 to the SE3 level"; "a
few hundred MW of local wind would have broken the peak; linear β would need ~30 GW") is
overstated.**

Evidence:
1. *Extrapolated shape.*
   - SE4 has 97 QHs above 500 EUR/MWh, on 4 days, and 59 QHs above the top knot (574.75). The
     peaks (595–746) sit on the open-ended top segment.
   - Refitting `estimate()` with other tuning gives a top-segment slope (thermal + hydro, after
     λ) from **0.32 to 1.30 MW per EUR/MWh**. Inputs: SMOOTH ∈ {0, 0.01, 0.1, 1, 10} and knot
     sets of 5, 9 or 10 quantiles (adding a 99.5 % knot).
   - The published value is 0.73, so the range is a factor of 4.
2. *Shipped variants alone span a factor of 2–6.* MW at fixed NP needed to reach the SE3 price,
   from my own step solver on the shipped files:

   | QH (local) | x0.5 DR / no DR | central DR / no DR | x2 DR / no DR |
   |---|---|---|---|
   | 2026-12-04 16:45 | 230 / 126 | 356 / 251 | 584 / 479 |
   | 2026-11-09 17:15 | 178 / 91 | 269 / 182 | 451 / 364 |
   | 2026-11-10 08:30 | 197 / 78 | 275 / 156 | 432 / 313 |

   The 2SLS CI for SE4 thermal, [0.49, 1.72] around 1.09, alone spans ×0.45 to ×1.6.
3. *Out-of-sample, the curve fails in exactly this regime* (`validation.csv`, SE4, p_obs > 300,
   24 h):
   - Central: MAE 174 (DA mode) and 127 (oracle), against 87 for persistence.
   - The regression of the observed on the predicted price change gives b = 0.16–0.25. The
     predicted changes are 4–6× too large, or are pure noise.
   - The ×2 (flatter) variant does better (MAE 128 / 103), but still not as well as persistence.
4. *There is no evidence that the network boxes SE4 in at high prices.* I regressed NP and price
   on SE4 wind with interactions, keeping the same FE:
   - QHs with SE4 − SE3 > 100: dNP/dW = 0.71 (day FE) or 0.77 (week FE).
   - QHs with p4 > 300: dNP/dW = 0.63 (day FE) or 0.81 (week FE).
   - Low-price QHs: 0.75 (day FE) or 0.83–0.85 (week FE).
   - These subsamples are selected on outcomes, so read them as descriptive.
   - At the headline peak (2026-12-04 16:45), SE4 = 745.8, DK2 = 744.7 and DE = 742.0. A
     marginal SE4 MW most plausibly flows south at that price. The fixed-NP premise is
     contradicted by the very QH used to illustrate it.
5. "0.73 MW per EUR/MWh including DR" at the peaks is really supply only. DR is zero above
   p_max = 570 (the p99 price), and all three peak prices are above 570.

Fix:
- Remove the "~30 GW" comparison and the "few hundred MW would have broken the peak" sentence
  from the summary.
- State the peak result as a range: about 80–600 MW at fixed NP across slope, tuning and DR
  variants. Make it explicitly conditional on 15C finding NP fixed, and note that observed
  dNP/dW at high prices is 0.63–0.81.
- Add a knot at the 99.5 % quantile, or cap the open-ended top slope with a cost-based check:
  Karlshamn B3 SRMC is about 210–260 EUR/MWh, so above that the thermal response is mostly
  commitment, not marginal cost.

### Medium

**M1. Instrument strength is overstated.**

- The reported first-stage F of 169 (SE3) and 261 (SE4) is the homoskedastic, iid formula on
  15-min data with strong serial correlation.
- A day-clustered Wald F of the instruments on demeaned price is **12.6 (SE3, 3 instruments) and
  14.7 (SE4, 4 instruments)**.
- These values pass Stock–Yogo 10 % relative bias but are below the ~23 that
  Montiel Olea–Pflueger require for a 10 % worst-case bias.
- The day-block bootstrap CIs are fine. The F statistic in the text is not.

Fix: report the cluster-robust or effective F, and give LIML or Anderson–Rubin intervals next to
2SLS.

**M2. The over-identification test rejects in SE4.**

- Day-clustered Hansen J for SE4 thermal is 11.8 (df 3, p ≈ 0.008). For SE4 flex it is 10.7
  (p ≈ 0.013). SE3 passes (J = 0.7 for flex).
- Just-identified SE4 thermal slopes: SE1+SE2 wind 5.12, DK 1.40, DE 1.09, SE3 wind 0.90.
- The text describes the instruments as differing "by up to ±25 %". For SE4 the spread is a
  factor of 5, and the test rejects.

Fix: drop SE1+SE2 wind from the SE4 set (the authors already call it weak), report J, and
re-estimate.

**M3. Exclusion through weather and heat demand: the supply slopes survive, the DR does not.**

I added hourly 2 m temperature as a control, with linear, quadratic and temperature×hour terms.
- Source: Open-Meteo Historical Weather API, `archive-api.open-meteo.com/v1/archive`.
  Locations: Stockholm, Göteborg and Örebro for SE3; Malmö and Växjö for SE4. Accessed
  2026-12-16; Open-Meteo data are CC BY 4.0.
- Supply 2SLS moves only a little. SE3 flex goes from 5.45 to 5.53. SE4 flex goes from 1.26 to
  1.16–1.18.
- Demand 2SLS moves a lot: **SE3 from −4.01 to −4.96, SE4 from −0.64 to −1.03**. Within-day
  temperature raises consumption by about 148 MW/°C in SE3 and 54 MW/°C in SE4, and wind is
  correlated with temperature. The DR estimate is therefore biased toward zero.
- The instruments predict temperature only weakly after FE (clustered F 2.8 / 1.7), which is
  reassuring for the supply side.
- A second exclusion channel is not tested: the instruments are *metered* wind, which includes
  forecast error. That error triggers Nordic balancing activations in SE3 hydro without moving
  the DA price, which would bias the supply slope upward.

Fix: add temperature controls, mainly for DR. Use DA wind forecasts (ENTSO-E 14.1.D, Energinet)
as instruments instead of metered wind, or as a robustness check.

**M4. The "structural consistency" checks are real but weaker than presented.**

- Not circular for the slope. Own-zone wind has R² 0.18 (SE3) and 0.35 (SE4) on the
  instruments after FE. Using only the part orthogonal to the instruments, the own-wind IV slope
  is still 5.31 (SE3) and 1.30 (SE4). That is a genuine overid-type check.
- But the "curve mean local slope" side is the outside-wind 2SLS by construction, through λ, so
  the check compares two IV estimates. Both share the weather and balancing threats in M3.
- The price-response check depends on the FE choice:
  - SE3, week FE: structural −0.017 against observed −0.044, too small by 2.6×.
  - SE4, day FE: structural −0.079 against observed −0.048, outside the observed CI
    [−0.067, −0.031].
- So "matched in SE3, bracketed in SE4" is too strong.

Fix: say "consistent within about ×2.5 depending on FE", and present both FE rows in the summary.

**M5. The β reconciliation is arithmetically incomplete.**

- −0.53 × (1 − dNP/dW − dr/dW) = −0.53 × (1 − 0.738 − 0.114) ≈ −0.079, against the observed
  −0.048.
- So the network and the DA adjustment explain ×6.7. The remaining ×1.65 is a misfit of the
  curve, not something "the curve's own slope accounts for".
- The second step checks out in Q4 2026 with day + hour FE: dp4/dW4 = −0.049, dp3/dW4 = −0.042,
  spread −0.007. So "SE4 wind also lowers SE3" holds.

Fix: rewrite the paragraph with this decomposition and drop the 30 GW framing (see H2).

**M6. The case for DR as central is not specific to DR.**

- Every variant in `validation.csv` has b < 1, and in SE4 the ×2 variant beats the central one.
  The validation rewards *any* flattening of the net curve, so "DR halves OOS errors" is not
  evidence for DR as such. On top of that there is the leakage the authors admit.
- Spreading DR uniformly over 0…p99 means:
  - zero DR at the peaks (above p99);
  - 365 MW (SE4) and 1 542 MW (SE3) of extra demand at the floor.
  Both affect H1 and H2 directly.

Fix: base DR on the temperature-controlled estimate (M3) and on sector evidence (DH electric
boilers, industry), concentrated at low prices. Ship DR variants at e = 0, central and upper CI.

### Low

- **L1. Dust-step artefact.** Steps under 0.001 MW are dropped. In 104 SE4 QHs this leaves
  S(p_obs) about 0.0007 MW short of the target, so a plain step solver clears one grid step
  higher: +0.05 to +10 EUR/MWh (e.g. 2026-10-16 23:45Z, 160.14 → 165). The claim
  "6148/6148 exact" holds only with the builder's tolerance. *Fix:* fold dust into the adjacent
  step, or document a 0.01 MW tolerance.
- **L2. The DR step representation is biased upward.** `demand_inflexible_mw` subtracts the
  continuous e·(p_max − p), but the bids are at integer prices with "buy if p ≤ price".
  Clearing with `demand_steps.pqt` gives prices +0.84 / +1.35 / +1.88 EUR/MWh (p10 / median /
  p90) above observed, with a maximum of 6 (SE3) and 10 (SE4). The error exceeds 1 EUR/MWh in
  5 181 SE3 and 5 277 SE4 QHs. *Fix:* compute `demand_inflexible_mw` from the step sums.
- **L3. Grid resolution.** The 5 / 10 / 50 EUR grid quantises counterfactuals. An SE3 5 EUR
  step holds ~45 MW with DR. *Fix:* use a 1 EUR grid within ±100 EUR of p_obs, or tell 15C to
  use piecewise-linear interpolation.
- **L4. 32 NP-missing SE3 QHs.** These use metered production − consumption, although Nord Pool
  DA SE3 flows exist (`data/market/se3_flows.pqt`, `net_export_total_mw`). The difference is
  mean 74 MW, max 270 MW. *Fix:* use the flows file. SE4 already does: NP = −net import, diff
  < 0.12 MW.
- **L5. The λ target is an approximation.** 2SLS of output on the fitted shape g(p) gives λ =
  1.63 / 1.52 (SE3 hydro / thermal) against 1.70 / 1.69 published, and 0.79 / 1.39 (SE4)
  against 0.69 / 1.34. The difference is ≤ 11 % with no consistent sign. *Fix:* use the 2SLS-on-
  shape λ (one line).
- **L6. Stale text.**
  - The `curves_lib.py` docstring still lists German load as an instrument and calls the bounds
    "rolling 15-day min/max of the observed output", which omits the UMM adjustment.
  - The README says "reviewed once" before this review existed.
  - "0.73 incl. DR" at the peaks is supply only (H2.5).
- **L7. Inputs.**
  - fleet.csv and costs.csv do not enter the curves, so "bottom-up information sets the
    structure" overstates them. Only UMM outages and the B2 date enter.
  - Oil η = 0.38 and Brent as the HFO price are unsourced.
  - Södra Mönsterås is listed as "SE3/SE4?".
  - `inputs/fuel_prices_daily.csv` is untracked but not gitignored.
  - The redistribution terms of the committed Nord Pool UMM extracts are not stated.
- **L8. P_FLOOR = −5 against an observed minimum of −1.97 EUR/MWh.** This matters only through
  H1. Use ~0 with elastic wind curtailment.
- **L9. Metered vs DA.** Metered hydro and CHP include balancing activations. `r_t` is held fixed
  and treated as price-taking. This is acceptable, but it is part of why b < 1.

## Checked and found OK

- **Schema** (2 024 295 rows):
  - `ts_utc` is UTC, on QH starts (minutes 0/15/30/45), 2026-10-11 22:00Z to 2026-12-14 22:45Z.
  - 6 148 QH per zone.
  - Price is non-decreasing within (ts, zone). Steps are contiguous.
  - No null or NaN values. Minimum quantity is 0.00102 MW, and no quantity is ≤ 0.
  - No duplicate (ts, zone, step) or (ts, zone, price, tech) rows.
  - 50–236 steps per QH. Prices range from −5 to 1 000 EUR/MWh.
- **Supply-only clearing at the observed NP:**
  - Exact in all QHs except the 61 (SE3) / 66 (SE4) vertical-at-observed cases, where my solver
    returns the lower end, as documented, and the 104 dust cases (L1).
  - Supply always reaches the target. No infeasible QH.
- **NP sign:**
  - `observed.net_position_mw` is export-positive.
  - SE4 against Nord Pool flows: corr 0.99999999, mean difference 0.0004 MW.
  - SE3 against `se3_flows.net_export_total_mw`: mean difference 0.41 MW, corr 0.99997.
  - Metered production − consumption − NP has a mean of about ±5 MW.
- **No negative storage or "other" output.** The clip at 0 in the builder is harmless.
- **Karlshamn B2 strategic reserve.** The SvK news item (21 Oct 2026, accessed 2026-12-16)
  says: "En strategisk reserv på 330 MW är på plats inför vintern … Karlshamnsverket Block 2 får
  uppdraget"; "gäller 16 november 2026 till 15 mars 2027". The regime break at 2026-11-15 23:00Z
  is correct, and it applies to both `lo` and `hi`.
- **Own-wind check is not mechanically circular** (orthogonalised slope 5.31 / 1.30, see M4).
  SE3 J-test passes.
- **"SE4 wind also lowers SE3"** holds in Q4 2026 (dp3/dW4 = −0.042).
- **Excluding SvK reserves (overload GTs, Rya, B2) and Öresundsverket (UMM) from DA** is right.

## Resolution (15B lieutenant, 2026-12-17)

All findings were addressed in the build after commit 06d5ccb. Details and the new numbers are in
research/15b-supply-curves.md §7 and data/supply-curves/README.md.

- **H1: partly accepted.**
  - Changes: P_FLOOR is now −2; an assumed turndown block (±30-day minimum, offered between
    P_FLOOR and 20 EUR/MWh) is added; floor-hit shares are reported in `variants.csv`. With DR,
    removing 250 / 500 MW at fixed NP still sends SE4 to the floor in 38 % / 80 % of QHs.
  - We disagree that this is mainly an artefact. SE4's median dispatchable output is 404 MW, so
    at fixed NP a surplus really does end in wind curtailment.
  - The README now says the price there rests on P_FLOOR and an assumption, and asks 15C to
    report how often it happens.
  - Not done:
    - a sourced e-boiler block (no per-zone source found tonight);
    - a 60-day `lo` variant (the ±30-day turndown takes its place).
- **H2: accepted.**
  - The peak result is restated as a range, 84–584 MW across the slope and DR variants.
  - The ~30 GW and "few hundred MW" lines are withdrawn.
  - The fixed-NP premise is questioned with the reviewer's dNP/dW figures.
- **M1: accepted.** The cluster-robust F is reported (12.4 / 20.3). LIML and Anderson–Rubin
  intervals are not computed, which is an open item.
- **M2: accepted.** SE1+SE2 wind is dropped for SE4.
- **M3: documented, not implemented.**
  - The shipped DR is conservative, according to the reviewer's temperature run.
  - Using DA wind-forecast instruments is an open item.
- **M4–M6: accepted.** The wording is changed.
- **L1–L4 and L6: fixed.**
- **L7–L9: documented.**
