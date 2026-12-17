# Review 15C, round 2 (adversarial): micro-Euphemia after the round-1 fixes

Reviewer: adversarial reviewer, round 2, 2026-12-17. Reviewed commit a075f8f (central =
`neighbour_response="responsive"`, elasticities Dp, `ext_gap="wedge"`, curtailable added wind
at −2 €/MWh, KS/SwePol fixed). Scripts are in `$TMPDIR/r15c2/` (not committed). They were run
with `UV_CACHE_DIR=$TMPDIR/uv-cache uv run --no-sync --package micro-euphemia python <script>`.
Variants were built by post-processing `LPMatrices` in the scripts. No package file was changed.

## Verdict

**Fit for 15D as a research comparison only after two fixes. The responsive-neighbour core is
sound. Two modelling choices that the builder treats as harmless or conservative move the
15D outputs more than any elasticity does.**

1. **Konti-Skan and SwePol fixed at NP0 (H1)** is the largest sensitivity in the model:
   - Freeing them raises the median MW needed for spread ≤ 10 from 3 400 to 4 100.
   - The share of expensive QHs cleared by 3 GW falls from 40 % to 17 %.
   - The SE4 drop at +1 GW falls from −15.2 to −9.3 €/MWh.

   QPRE only freezes these links *within* the hour. A counterfactual that adds wind to all four
   QHs of an hour can move the hourly level, so "fixed" is not the right central case.
2. **The `wedge` on external links that were stuck at NP0 (H2)** turns links that were
   capacity-limited outside the Nordic file into flat sinks at the observed hub price. Examples
   are the NorNed outage of 17 Oct–18 Nov and Baltic Cable at its Hansa/TenneT limit. This
   brings back the pinning that round 1 removed (H2 there), and it causes the Baltic Cable
   over-use. It mutes the SE4 price response at +0.5–1 GW by 30–45 %.

Both biases go the same way: they overstate SE4's export room, so the model understates the SE4
price drop. They partly offset each other in the headline (H1 overstates the drop, H2
understates it), so the round-1 numbers do not mean that the model is right.

What passed (details below):
- batch exactness;
- own-price monotonicity;
- no −500 spill;
- no exploding duals;
- losses on the far arcs are applied once, at the far end;
- no profitable circulation;
- neighbour price moves are of plausible size.

**Elasticity calibration:** "Dp" is in effect the prior. This matters less than it looks,
because the 15D outputs hardly react to any single elasticity group within plausible ranges
(table in M1).

## Findings

| # | sev | finding | evidence | fix |
|---|---|---|---|---|
| H1 | **high** | **KS + SwePol fixed at NP0 is not conservative. It is the largest single driver of the 15D outputs.** Round-1 L6 and §E call it conservative "toward less export". That is true for export room. For the claim "SE4 prices fall", fixing the links *overstates* the fall. QPRE (fb-conventions §5) forbids changes within the hour only, not a change of the hourly level. Added wind persists across the hour, so in the counterfactual both links would re-clear at a new hourly level. | 99 expensive QHs (`headroom.pqt` expensive, seed 4; `q10_sens.py`). Central vs `hourly_blocks="free"`: MW to spread ≤ 10, p10/p50/p90 = 1800/**3400**/5600 vs 2500/**4100**/>6000. QHs cleared by +1/+2/+3 GW: 2/13/**40 %** vs 0/6/**17 %**. Mean dSE4 at +0.5/1/2/3 GW: −3.2/−15.2/−49.5/−96.2 vs −2.9/**−9.3**/−32.3/−68.3 €/MWh. No elasticity variant moves these numbers by even half as much. | Central: solve the 4 QHs of each hour jointly, with one common KS and one common SP change per hour, the ramp limits at :00 (330/300 MW per hour step) and observed NP0 for the other QHs' links (the sensitivity fb-conventions §5 already proposes). Simpler fallback: let KS/SP move freely but tie them to the hour (solve each QH with the hour-mean added wind for KS/SP, then fix them). Until then, report "free" as a co-central bound in 15D, not as a footnote. |
| H2 | **high** | **A wedge on a stuck external link makes a flat sink at the NP0 hub price.** With `ext_gap="wedge"`, extra export on arc h has value k·p_far − gap = P̂_h. That is exactly the hub's own NP0 price, and the far node's slope is ~0 (e_cont 479). Where Euphemia did *not* use a link even though the far side paid tens of € more and the Nordic allocation rows had slack, the link was capped outside the Nordic file (Hansa ATC, an outage, a TenneT reduction). The model reopens that capacity at a flat price. | (a) **NorNed** NP0 = 0 on every QH from 17 Oct to 18 Nov (an outage; 70 % of all QHs at 0). The Nordic AC rows still allow 723/700 MW. At 11-10 07:30 +1 GW, **707 of the 1 000 MW leave via NorNed** (gap 104 €). At 11-09 16:15 +2 GW, 723 MW do (gap 185 €). (b) Over 200 random QHs (`q12_gaps.py`), the "more export" direction is stuck (gap > 5 € with FB slack > 10 MW) in: **SE4_BC 22 %** (median gap 46 €, slack 438 MW), NO2_ND 38 %, NO2_NK 20 %, DK2_KO 19 %, DK1_DE 16 %. (c) Realised BC NP0 never exceeds ±431 MW in Q4, while the AC rows allow 600/615. (d) Price effect, 99 expensive QHs, mean dSE4 at +0.5 / +1 / +2 GW: wedge −3.2 / −15.2 / −49.5; my "stuck-close" rule (close the direction if gap > 5 € and AC slack > 10 MW) −5.7 / −19.8 / −53.9; `ext_gap="cap"` −9.7 / −22.9 / −56.8. On 150 random QHs at +1 GW, the SE4 drop is −15.3 (wedge), −18.6 (stuck), −21.1 (cap). | Use the wedge only for gaps inside the loss/rounding band (|gap| ≤ ~2 €). Close a direction (cap) when the gap is larger and the Nordic AC rows have slack. That is the "stuck" rule, ~10 lines in `build_lp`. In addition, cap each external arc per direction at the realised max flow in a ±7-day window (BC ±431), or use JAO/ENTSO-E offered capacities when available. Re-run the calibration and the validation afterwards, because the Oct–Nov sample is half NorNed-outage days. |
| M1 | medium | **"Dp" is the prior, not a calibration. Within plausible ranges it hardly matters.** | (a) Cp (IV price targets −0.055/−0.034) and Dp (c13 targets −0.016/−0.012) end at the same e (161/41/459/12 vs 175/41/479/14) and the same moments (SE4 −0.0148 in both). The price targets had no effect. (b) Nelder–Mead starts at the prior centre. The data loss there is 1.88 and at the optimum 1.40, less than one sd of improvement. Over all evaluations in the plausible box the SE4 moment only spans −0.013…−0.018, which is far inside the target half-CI of ±0.021. (c) One group at a time, ×~1/10–×~5 (99 expensive QHs): p50 MW to spread ≤ 10 is 3 200–3 500 and dSE4 @1 GW is −13.4…−18.5. dk 2 or 200, cont 100 or 2000 and hydro 40 change it by ≤ 2 €. Only small = 3 matters a little (−18.5, rem@3 GW 46 %). Joint scaling matters more: ×0.25 gives −23.8 / 3 100 MW, and ×4 gives −10.8 / 3 500 MW. The degenerate unpenalised sets give A −31.5 / 2 900 and B −48.6 / 2 800. (d) The pooled 2021–2026 c13 targets mix the NTC regime with FB (FB went live in Oct 2024). | Call the e "assumed (prior), consistent with the data", not "calibrated". In 15D, report the joint ×0.25/×4 band (not ×0.5/×2) as the neighbour band, and set A as an extreme bracket. Identify e_dk vs e_cont from the **flow split** (Kontek/BC/Öresund moments), which the price moments cannot do. Do this after H2, because H2 changes the flow split. |
| M2 | medium | **The December hold-out does not test prices, and it rejects the flow split.** | Dec price CIs: SE4 OLS −0.006 [−0.067, 0.052], IV −0.001 [−0.076, 0.095]. Every calibrated set (A, B, C, Dp) passes. Flows (Dp, Dec): **Kontek model +0.16 vs OLS +0.82 [0.33, 1.05] and IV +1.13 [0.47, 1.80]**; **BC +0.29 vs +0.10 [−0.00, 0.20]**. NP 0.98 vs OLS 0.79 [0.60, 0.95] (outside) and IV 0.84 [0.47, 1.11]. In-sample Oct–Nov: BC 0.32 vs 0.03 [−0.04, 0.11], also outside. "December's weaker price response is reproduced" (§I3) is true but carries no information. | State in §I3 that the hold-out fails on Kontek, BC and NP (OLS). Re-test after H2. |
| M3 | medium | **Flow split diagnosis (task 6): BC is over-used because of H2, and Kontek is under-used because DK2 absorbs the power itself.** BC: 22 % of QHs are stuck plus the FB-row capacity is above the realised ±431 MW (H2). That is a wedge artefact, not the loss band (BC's band is 2.4 % ≈ 15 €) and not a Core constraint visible to the model. Kontek: at 11-10, KO imports at its 600 MW limit at DE 497 while DK2 is at 569. Reducing that import is worth 497, but DK2's own two-sided curve (e_dk 41) absorbs down to that level first: **DK2 absorbs 900 MW at +2 GW, price 569 → 546.5**. DK2's price there is set by congestion, not by its plant costs, so 900 MW of own response for a 22 € move is not credible. The data show the power transiting to DE (Kontek +0.28…+0.82 per MW). Prices barely react to e_dk (M1), so this is mostly a flow problem. | 11-10 07:30 (`q1_nbr.py`); `q12_gaps.py`; Dp flow moments. With the stuck rule (150 QH, +1 GW): BC +204 vs +283 MW (wedge), KO +127 vs +136. | H2 fix. Add a Kontek/BC/Öresund moment to the calibration so that e_dk becomes small if the data say so. Report flows in 15D only as indicative (see M4). |
| M4 | medium | **Route choice is a near-tie, so flows flip between QHs and break the HVDC ramp limits.** BC, KO, Öresund→DK2 and NorNed outlets are all valued at about the DE/NL price ± a few € of wedges/losses. The LP picks by those few €. | At constant +2 GW SE4, whole days (`q13_ramp.py`). 11-09: Kontek step up to **889 MW/QH (20 QH steps > 330)**, SB 589 (17), NB 578 (9), BC 498 (8). 12-04: Fenno-Skan step 1 409 MW (limit 600). Observed NP0 never exceeds the limits. | Prices are robust to this, flows are not. Do not use per-link flows as evidence in 15D. If flows are needed, solve sequentially with ramp rows against the previous QH's counterfactual flow, or add a small L1 penalty on Δ(flow change vs NP0) shared within the hour. |
| M5 | medium | **Cross-price non-monotonicity is common inside the 15D grid.** The added-SE3 range (≤ 5.5 GW) reaches it. It is FB-legitimate (SE3 and SE4 injections act as complements on shared CNEs), but it is large near the floors. | 220 QHs, grid a3 0…5 500 step 500 × a4 0…3 500 step 250 (`q9_mono.py`): own price never rises (0/220). **SE4 rises with added SE3** at some grid step in 144 QHs (> 1 € in 121, > 5 € in 87, max **+73 €/MWh per 500 MW**). SE3 rises with SE4 in 141 QHs (> 5 € in 74, max +23). Example: 11-01 21:15, a4 = 2 250, a3 3 500 → 4 000: SE3 11.7 → −2.0, SE4 **55.5 → 128.7**, FL1_S5 Hageskruv μ 272 → 807. This is not a midpoint/kink artefact: the left and right derivatives agree within 1 €. End to end the effect is small: +2 GW SE3 on top of +2 GW SE4 raises SE4 > 1 € in 1.4 % of QHs, and the mean is −30.7 €. | 15D: report the share of draws where adding the SE3 parks raises SE4 (against SE4 parks only), and flag QHs where it happens. Do not "fix" it in the model. |
| M6 | medium (for 15D) | **The IV argument is right about attenuation and wrong as identification of prices. The NP moment does not identify the neighbours.** | DA clears on forecasts, so OLS on metered wind is attenuated (W = F + u, u ⊥ F). The forecast proxy (partial R² 0.48) fixes that. But the instrument shares weather with DE/DK/SE3 *forecasts*, while the controls are *metered*, so exclusion fails (IV DE −0.028 per MW is not causal). This also applies to NP, with an unknown sign. The model's dNP/da (0.97) is close to 1 − SE4's own curve slope × Δp. It is set by 15B's SE4 curve, not by e_g, which is why unpenalised fits push e_g to degenerate values. | Drop the NP moment from the neighbour calibration, or treat it as a check on 15B's SE4 curve (0.86 vs 0.97 suggests 15B's SE4 supply+DR is somewhat too inelastic). |
| M7 | medium (low for prices) | **Counter-trading: plausible in direction, large gross volumes, one suspicious zone.** | 11-10 +2 GW: Nordic injections +1 357 MW (SE1 +200, SE2 +200, NO1 +450, NO3 +306, FI +201), absorptions −2 103 MW (DK2 −900, NO2 −344, NO5 −340, NO4 −300, DK1 −219), all at ≤ 2.6 € except DK2 (−22 €). 12-04 +2 GW: SE1/SE2 +538 MW at 6 → 7.8 € and 4 → 5.3 € (bottled hydro, credible). Far zones: DE −0.6…−2.6 €, NL ≤ −1.5 €, LT −32 € (e_small 14, NB −454). No FB row dual > 1e4 anywhere. Each hydro zone gets e = 175 regardless of size (NO5 = NO2 = FI). | Scale e_hydro by zone depth (as §H's DEPTH_GW does) so that small zones do not redispatch hundreds of MW for ~1 €. Bound DK2's own response (e.g. e_dk applied only to absorption below the DE price) or let the flow moments set it (M3). |
| L1 | low | `batch.clear_points(cap=math.inf)` overrides `prm.cap_mw` (same bug as round-1 L1, in the batch path). So `--param cap_mw=250` in the CLI is silently ignored unless `--cap` is also given. | `batch.py` `if cap != prm.cap_mw: prm = replace(prm, cap_mw=cap)`; CLI `--cap` default inf. | `cap: float | None = None`, and override only if given. |
| L2 | low | The batch output has no `curtailed_mw_*`, far-node absorption or `dual_flag` columns. Round-1 H3's "report curtailed MW" cannot be done from 15D's batch output. | `OUT_FLOAT`/`OUT_BOOL` in `batch.py`. | Add `curt_cols` (and `far_cols`, max FB dual) to the engine's output columns. They are affine in a like the others. |
| L3 | low | Floors: −2 €/MWh is fine. The floor matters in 10–15 % of grid points. | `add_bid_eur_mwh=0` changes nothing measurable (mw10 p50 3 400, dSE4 identical to 0.1 €). The 15B floor is −2 in both zones, so `near_floor` flags −2 outcomes correctly. In the 220-QH grid, SE4 is near the floor at 10.5 % of points and SE3 at 15 %. Of the expensive QHs, 6/99 are at SE4 ≤ 0 at +3 GW. No −500 spill in any run. | Keep −2 central, 0 as sensitivity. 15D: report period means with and without floor-driven QHs. |
| L4 | low | External arcs can carry import and export at the same time (separate gpi/gpe columns, no circulation guard for them). It only pays when the far price is negative. Far prices are negative on ≤ 63 QHs (NL) and can be driven negative by the far-node slope (LT at e = 14). I did not see it happen. | Structure of `build_lp`. | Extend `_circulating` to the external arcs, or add the 2ε start cost to both directions symmetrically (already partly done). |

### Checks that passed

1. **Batch exactness** (`q8_batch.py`). 60 random QHs × 20 random (a3 ≤ 5.5 GW, a4 ≤ 3.8 GW)
   points, current default. That is 1 200 comparisons against `clear_qh`.
   - Prices SE3/SE4: max |Δ| 2.0e-7. Left/right derivatives: max 6.2e-7. None > 1e-3. No status
     mismatches, no direct-path points.
   - 2 points differ in flows (10 and 13 MW, 10-19 13:45). With the batch's NPs fixed, the LP
     optimum equals the free optimum to 1e-9 €/h. A fresh `clear_qh` then returned the batch's
     flows. So the alternative-optimum and path-dependence claim is confirmed.
2. **Own-price monotonicity**: 0 of 220 QHs over the full 2-D grid (12 × 15 points).
3. **Losses and arcs**: the far rows apply the loss once, at the far end. Export x delivers kx;
   importing x takes x/k. NP stays at the Nordic end (JAO). Wedges are ≥ 0 and losses ≥ 0, so a
   DE→KO→DK2→SE4→BC→DE loop costs ≥ 2.4 % + wedges + 3ε. It can only be chosen when it relieves
   a Nordic CNE, which is legitimate AHC behaviour. No negative-cost cycle exists by
   construction.
4. **Import QHs by hand** (11-09 16:15, 12-04 15:45, 11-10 07:30; LP hub values from the
   solution duals, `q6_hubP.py`).
   - Added wind does not cut imports first, and it should not. Imports come from cheaper zones
     (BC at 653/0.976 = 669.5 against the BC hub value of 673 at +1 GW; NB at LT 640 against
     SE4 721).
   - Imports fall once the hub value drops below far/(1−ℓ): NB −454 MW at 12-04 +2 GW when SE4
     reaches 621. That is correct economics.
   - At 11-09, SE4 stays 30 € above π (648) at +1 GW. This is the relief value of CL3/CL7
     (μ ≈ 1 400–1 500, SE4 PTDF −0.014/−0.007). It is not a modelling error.
5. **Round-1 fixes work**:
   - SE3 falls with SE4 wind at all fact QHs.
   - dual flags 0.
   - The HVDC gate no longer matters.
   - −2 curtailment replaces −500 spill.

## Required before 15D (in order)

1. H2: replace the wedge with "close if stuck" (gap > ~2 € and AC slack), plus per-direction
   realised caps (BC). Re-run the moments and validation.
2. H1: an hourly treatment of KS/SP (a joint 4-QH LP, or a hour-tied free block). Failing that,
   report the fixed and free results side by side as the main range.
3. M1/M2: relabel the elasticities as assumed. Use ×0.25/×4 as the neighbour band. Add the flow
   moments. Correct the §I3 hold-out claim.
4. L1/L2 in the batch engine, so that 15D gets curtailment and an honest `cap`.

15D can treat prices as robust to the batch engine and to single elasticity groups. Per-link
flows are not robust (M3, M4).

## Reproduction (`$TMPDIR/r15c2/`)

| script | check |
|---|---|
| `q1_nbr.py` | fact QHs: neighbour injections, implied Nordic/far prices, wedges |
| `q2_nd.py`, `q3_caps.py`, `q4_np0.py`, `q4b.py` | NorNed/BC allocation rows; NP0 zero-flow days |
| `h.py`, `q5_stuck.py`, `q5a.py` | wedge vs stuck-close vs cap on 150 QHs |
| `q6_hubP.py` | LP hub values from solution duals |
| `q8_batch.py`, `q8b.py` | batch exactness and alternative-optimum cost check |
| `q9_mono.py`, `q9b.py`, `q9c.py` | 2-D monotonicity, worst cases |
| `q10_sens.py`, `q10p.py` | 15D outputs under elasticity, gap, KS/SP and bid variants (99 expensive QHs) |
| `q12_gaps.py` | stuck-link frequency per hub and direction |
| `q13_ramp.py` | counterfactual flow steps against the ramp limits |
