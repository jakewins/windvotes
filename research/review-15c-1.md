# Review 15C, round 1 (adversarial): micro-Euphemia

Reviewer: adversarial reviewer, round 1, 2026-12-17. Reviewed commit 2c941f8, plus the
uncommitted §H (`neighbour_response="linear"`) that is in the working tree.
Scripts are in `$TMPDIR/r15c/` (not committed). They were run with
`uv run --no-sync --package micro-euphemia`. `--no-sync` is needed because the working-tree
`pyproject.toml` now has a new script entry, and a normal `uv run` tries to rebuild with
network access. Builders should know this.

## Verdict

**The FB machinery is sound. The neighbour treatment is not fit for 15D's central case.**

What passed:
- Signs, hub roles, the two area balances, losses, the capacity conventions and the DST/CET
  mapping all pass independent checks.
- The baseline reproduction is exact. But that is true by construction (finding M1), so it
  says almost nothing about the counterfactual.

The main defect (H1) is the **absorb-only** rule, not only the fixed price level:
- A neighbour may only lower its net position (NP). In FB, added SE4 wind relieves corridors
  that cheap upstream zones (SE2, SE1, FI, NO3/NO4) would use. Absorb-only forbids them to
  inject, so only SE3's steep curve can fill the freed capacity.
- This alone explains the SE3 price *rise*. It also explains the 1e5 €/MWh duals behind the
  PTDF-rounding sensitivity.
- The builder's new §H keeps absorb-only. That is why no k in §H moves SE3 by more than
  −0.011 €/MWh per MW.

A two-sided, price-responsive neighbour (my prototype) fixes the SE3 sign:
- SE3 rises at +1 GW in 2 % of QHs, against 31 % in the current model.
- PTDF zeroing then has no effect on the results.
- With one crude uniform slope it lands near all the empirical targets at once.

Two further high-severity items for 15D:
- Added wind cannot be curtailed, so it produces **−500 €/MWh** prices (H3).
- The calibration targets and the comparison of dNP/da with data are not like-for-like (M4).

## Findings

| # | sev | finding | evidence | fix |
|---|---|---|---|---|
| H1 | **high** | **Absorb-only neighbours bias SE3 upward and make the LP duals explode.** When SE4 injection relieves CL3/CL7/SNITT rows, the cheap zones north of them cannot inject (Δ ≤ 0). Only SE3 can use the freed capacity, so SE3 climbs its curve and sells south at the fixed DK2/DE values. The same rule leaves rows that only an absorber's *injection* could relieve with no relief, hence μ ≈ 1e5. | LP-implied hub prices (P = c − reduced cost of Δ_h) against the absorber value v, 15b-dr. At **11-09 16:15, +1 GW**: SE2 349 (v 2.6), SE1 293 (19), FI 303 (19), NO3 509 (166). These zones "want" to inject 100–350 € above their price but may not. At **12-04 15:45, +200 MW**: FI 71 857 (v 30), NO4 1 339 (21); at +2 GW FI 177 020. SE3 at 11-09: 434 → 456 → 510 at 0/200/1000 MW. Decomposition: π stays at 650; μ(CL7) falls 1509→443, μ(CL3) 1449→815, μ(Namsos–Ogndal) rises 58→976; SE3 NP +94 MW. In the 15b-dr validation (300 QH), SE3 rises > 1 € at +1 GW SE4 in 31 % of QHs (40 % when SE4 > 200), mean +2.4 €. **Prototype** (`nbr.py`: each absorber two-sided, stepped linear, slope s MW per €/MWh, 25 MW steps, appended to the builder's LP): see the table below. | Make neighbours **two-sided** and price-responsive: inject at v + x/s, absorb at v − x/s. With finite s the "bang-bang" pinning that motivated absorb-only does not occur (shown below with s = 1000 against s ≤ 30). Drop absorb-only from the central case. Keep it, and the caps, only as sensitivities. |
| H2 | **high** | **Fixed flat values pin SE4 at the neighbour price, then let it crash.** Responses are bimodal, and each far zone is counted several times. | 15b-dr, SE4 > 200 € QHs: SE4 does not move (|d| < 0.5 €) at +500 MW in 33 % of QHs. At 11-19 21:30 and 11-18 03:30, SE4 stays at exactly 204.0 / 109.0 for +1 GW: DK2 absorbs 650–680 MW at a constant price and NordBalt 320–345 MW at a constant LT price. DE is an independent infinite sink at each of SE4_BC, DK2_KO, DK1_DE and NO2_NK. §H gives each of these hubs its own DE depth (57.6 GW each), so DE depth counts up to 4×. The same holds for NL (ND, CO). | Model each far zone (DE_LU, NL, LT, PL, EE) as **one** price-responsive node that all its hubs feed: one extra balance row per far zone, with losses on the hub→node arc. Calibrate as described in the proposal section. |
| H3 | **high** (for 15D) | **Added wind cannot be curtailed, so it produces −500 €/MWh prices.** Added MW is a fixed RHS injection. When SE4 cannot export or turn down any further, the LP spills at the −500 floor. Existing wind in 15B curtails at −2. | 15b-dr, 300 QH: SE4 price ≤ −499 in **14 QHs (4.7 %) at +2 GW, 23 (7.7 %) at +3 GW**. Each such QH adds about −35 €/MWh to a period-mean SE4 price at +3 GW (7.7 % × −500). The −2 € floor itself is reached in 10–14 % of QHs (§F3), so those prices are 15B-floor-driven. | Add the added wind as a supply step with quantity a_z at a bid price: −2 to match 15B's wind block (central), 0 as a sensitivity. Report curtailed MW. Keep spill/lol only as a feasibility guard, and flag any QH that uses them. In 15D, report floor-driven QHs separately. |
| M1 | medium | **The baseline is exact by construction, not by validation.** Published duals plus margin-0 μ rows plus the HVDC gate make Δ = 0 optimal at added = 0. The gate is essential. | 80 QH, stand-in. Default: max error 1e-10, no absorber moves. **Without the HVDC gate** (`hvdc_gate_tol=1e9`): absorbers move > 1 MW in 33 % of QHs (up to 1 572 MW), SE3 error up to 21.3 €, SE4 NP error up to 562 MW. With ε = 1e-6: absorbers move up to 15 MW in 14 % of QHs (degenerate ties, prices exact). `hourly_blocks="free"` does not change the baseline. | Say in §F that the baseline is a consistency check. Add an **out-of-sample response test**, with neighbour slopes calibrated on Oct–Nov and the moments and flow split (finding M5) checked on Dec. Also add a "remove observed SE4 wind" backcast, with symmetric ±Δ secants. |
| M2 | medium | **The HVDC gate closes real routes on price-rounding gaps.** `hvdc_gate_tol` = 5e-4 € is below the 0.01 € rounding of published prices. | 200 QH: Fenno-Skan "more SE3→FI" is blocked in 56 % of QHs, and in 49 of 200 (25 %) the FS capacity rows have slack. In two days of QHs, 28 of 83 FS blocks and 7 of 11 Storebælt blocks rest on gaps < 0.01 €. Example: 10-12 04:45, FS at 1 053 of 1 200 MW, gap 0.000x €. SWL is clean: only 1 of 200 QHs is blocked with slack capacity. | Gate only where the gap exceeds about 0.05–0.5 € **or** a pair capacity row is tight. For smaller gaps, make the two hub values equal in the dual (positive `w_hvdc_pub` for gaps < threshold) so that the ε argument in D10 no longer applies. Report the blocked routes per QH in the batch output. |
| M3 | medium | **The rounding-level PTDF sensitivity is a symptom of H1, not a data problem.** | 12-04 15:45 (15b-dr), SE3/SE4 at 0/200/1000/2000 MW. Builder, published PTDFs: 409/748, 420/744, **450**/640, **463**/632. With \|PTDF\| < 1e-4 zeroed: 409/748, 410/746, **434**/640, **440**/637. Two-sided s = 30, both versions **identical**: 408/746, 404/742, 392/712, 358/611. At 11-09, zeroing changes nothing in either model. | Keep the published PTDFs (Euphemia uses them). Fix H1. Add a diagnostic: any LP row dual > 1e4 €/MWh flags the QH. |
| M4 | medium | **The comparison of dNP/da with data and the calibration targets are not like-for-like.** | Model 0→200 MW is a one-sided marginal at the observed point. The data slopes are averages over the observed wind range. Empirical targets are confounded by correlated wind. My own day+hour-FE regression (6 042 QH, controls SE3 wind, DK1+DK2 wind, SE3/SE4 consumption) gives, per MW of SE4 wind: NP_SE4 +0.755, SE4 −0.027, SE3 −0.022, DK2 −0.024, **DE −0.019**, LT −0.037. A DE response of −0.019 per MW (19 €/GW) is not plausible as a causal effect, so DE wind is still a confounder (review-5 B2 controls for it). Also: SWL SE3→SE4 +0.15, Kontek export +0.37, DK2 NP +0.43, NordBalt export +0.10. | Calibrate on the review-5 B2 set (DE-wind controlled): NP −0.70, SE4 −0.064, SE3 −0.035, spread −0.0285. Treat step-14 β = 0.011 and 15B's 0.63–0.81 as bounds. Compute the model with symmetric secants (±300 MW) on the same QH sample and the same price filter. Use the flow split (SWL, KO, NB, DK2) as out-of-sample checks. |
| M5 | medium | **The DK2_KO export gate is closed in 42 % of QHs**, and SE4_BC in 32 %. The data show extra SE4 wind leaving through DK2 to DE (Kontek export +0.37 MW per MW). The model instead absorbs it in the DK2 zone itself. With flat values the price is nearly the same. With depth-based slopes (DK2 1.9 GW in §H) it decides the result. §H says that at k_cal absorption "moves to Kontek", which shows the dependence. | `c3_gate.py`, 200 QH. 11-09 16:15: KO gate closed (DE 653.4 > P̂_KO 649.6 + 1) while KO imports 547 MW into DK2, and the DK2 zone absorbs 695 MW at a flat 650. | With far-zone nodes (H2), replace the binary gate by a per-QH capacity on extra export: either 0, or the observed hub-to-far price gap read as a rent (an ATC-line limit). Validate the gate against the KO/BC flow responses in the data. |
| L1 | low | `clear_qh(prm=ModelParams(cap_mw=250))` silently uses cap = ∞: `cap` defaults to `math.inf`, and `if cap != prm.cap_mw` overrides prm. | `api.py`. `validate` passes `cap=`, so its results are unaffected. | Default `cap=None`, and override prm only if it is given. |
| L2 | low | `load_day` lru_cache(8) thrashes on random QH order (each JSON day reloaded). My 300-QH random run took more than 10 min. Sorting by time cut that to about 2 min. | — | 15D should iterate in time order, or the batch engine should group by CET day. |
| L3 | low | 32 QHs on 2026-11-06 have no FB data. 15D needs a rule for them. | `test_missing_netpos_qh_is_no_fb_data` | Use the same-hour domain from 11-05/11-07 with interpolated NP0, or mark them as excluded in data/sim-mm. |
| L4 | low | The midpoint price across the spill kink averages −500 and −2 (e.g. −251). | — | This goes away with H3. |
| L5 | low | ε = 1e-3 tie-breaks: with ε → 1e-6, 14 % of QHs move absorbers by up to 15 MW at identical prices. Harmless for prices. | M1 run | None needed. Document it. |
| L6 | low (conservative) | Konti-Skan and SwePol are fixed at NP0. This removes 600 MW of SE4→PL export room, which biases toward *less* export (the opposite of the over-export concern). | — | Keep as central. Report "free" as a sensitivity in 15D. |

### Checks that passed

1. **Signs.** All checks over 6 116 QH, against Nord Pool commercial flows from
   `se4_flows.pqt`. Nord Pool is independent of JAO, see data/market/README.
   - hub_SE4 = −Nord Pool total net import: max |error| 0.2 MW.
   - SE4_BC = DE import, SE4_NB = LT import, SE4_SP = PL import, SE4_SWL = SWL import into
     SE4: all exact (≤ 0.05 MW).
   - Identity −(SE4 + BC + NB + SP + SWL4) = AC import (SE3 AC + DK2): max 0.1 MW.
   - So a zone NP includes HVDC exports, and the virtual hubs carry them. Added wind on the
     zone column is right.
2. **Areas, losses and capacities.** Two balances per FB handbook Γ. Losses sit only on pair
   and external arcs. Import reduction is valued at p/(1−ℓ) and export at (1−ℓ)p.
   AC_Minimum is the sending-end capacity (615/600, 1444/1400, 723/700), consistent with
   fb-conventions §4. External loss factors: BC 0.024, NK 0.031, ND 0.032, others 0. No
   errors found.
3. **Import QHs (all of them; SE4 NP is never > −40 MW).**
   - Added wind always lowers SE4 net import first, and SE4's own price never rises.
   - When a lossy import (BC) is the cheapest outlet, it is reduced before any export
     (11-09: BC import 341 → 0, then export).
   - The order is not a merit order of v. FB effects can make DK2 absorb first even when the
     BC reduction value is higher (11-09: DK2 at 650 before BC at 669). This is legitimate FB
     behaviour. The trouble is the flat values (H2), not the order.
4. **DST and time mapping.** CET day 2026-10-25 has 100 QHs, prices and 15B curves on all of
   them, and the repeated local hour is not merged. Hourly domains are identical within each
   hour. The 64 available days have no gaps.
5. **Routes.** The model sometimes sends SE4 wind out through NordLink (NO2_NK, 317 MW at
   11-21 21:15 +1 GW) or to DK1 via Storebælt. These routes exist and are FB-legitimate. I
   found no route that does not exist: SWL stays one-way, and DK1 is reached only via SB/SK
   (KS is fixed).

## The big one: neighbour treatment (diagnosis and proposal)

### Mechanism at the peak QHs (15b-dr)

**11-09 16:15**
- SE3 price = π_N − Σ μ·PTDF_SE3. π_N stays at about 650 (DK2/DE), so SE3's price is set
  by μ on CL3_S7, CL7_S3-4 and Namsos–Ogndal.
- SE4 has negative PTDFs on CL3 (−0.014) and CL7 (−0.007). Its export to DK2
  (PTDF_DK2 ≈ 0) relieves them. μ(CL7) falls 1509 → 443.
- The relieved rows carry large PTDFs for NO3/NO4/SE2/FI (0.11–0.26). Those zones have
  observed prices of 3–19 € and are bottled up, but absorb-only stops them from injecting.
- So SE3 raises output by 94 MW (SE3 NP −4040 → −3946), climbs to 510 €, and sells through
  SWL (+85 MW) and AC to DK2 (695 MW at 650), BC (364 MW at 669) and NB.
- Binding rows at +1 GW: Namsos–Ogndal (976), CL3 (815), CL7 (443), Estlink export,
  DK2_SV_IMP (23).

**12-04 15:45**
- The same pattern holds, plus the FI_PTC_RAC_SE1-FI row.
- That row can only be relieved by FI or SE1 injection, which absorb-only forbids, so the LP
  prices it at μ ≈ 1e5. A 1e-4 PTDF then moves SE3/SE4 by tens of €. Zeroing the PTDF
  changes SE3 at +1 GW by 16 € in the builder's model and by 0.0 € in the two-sided one (M3).

**11-10 07:30**
- SE4 stays at exactly 568.58 from +200 to +1000 MW: DK2 absorbs up to 998 MW at a flat
  price.
- Then it drops to 488 when the Öresund PTC fills.

### Prototype: two-sided stepped-linear neighbours

`nbr.py` appends segments to `lp_matrices`:
- Every absorber gets 80 segments of 25 MW, in both directions, at v ± (j−½)·25/s.
- External r/e columns get declining values with slope s_ext. These are still per hub, not
  per far zone.

Results on 100 random QHs (seed 7), 15b-dr. Secant response in €/MWh per MW of added SE4:

| config | dNP_SE4/da 0→200 | dSE3 @1 GW | dSE4 @1 GW | d spread @1 GW | dSE3 @2 GW | share of QHs SE3 up > 1 € @1 GW |
|---|---|---|---|---|---|---|
| builder (absorb-only, flat) | 0.88 | −0.0025 | −0.030 | −0.027 | −0.0072 | **31 %** |
| absorb-only, s = 30 (≈ §H) | 0.84 | −0.0076 | −0.043 | −0.035 | −0.011 | 21 % |
| **two-sided**, s = 30, ext 50 (LT 10) | 0.90 | −0.012 | −0.035 | −0.023 | −0.014 | **2 %** |
| two-sided, s = 10, ext 20 (LT 5) | 0.87 | −0.017 | −0.046 | −0.029 | −0.018 | 2 % |
| two-sided, s = 3, ext 6 (LT 2) | **0.80** | **−0.025** | **−0.066** | −0.041 | −0.024 | 2 % |
| data (review-5 B2, DE-wind controls) | 0.70 [0.57, 0.89] | −0.035 [−0.057, −0.022] | −0.064 [−0.093, −0.047] | −0.0285 [−0.040, −0.020] | | SE3 falls |

At the fact QHs (SE3/SE4 at +0/+1/+2 GW), two-sided s = 30:

| QH | two-sided s = 30 | builder |
|---|---|---|
| 11-09 | 434/681 → 429/671 → 402/627 | 435/683 → 510/640 → 455/604 |
| 12-04 | 408/746 → 392/712 → 358/611 | — |
| 11-10 | 384/595 → 368/569 → 318/490 | — |

With s = 1000 (nearly flat, two-sided), SE4 stays pinned at 680 to +1 GW at 11-09. That is
the "bang-bang" pinning the builder feared, and it appears only when the slope goes to
infinity. Even a single uniform crude slope (s = 3) gets SE3, SE4 and dNP close to B2. Only
the spread is somewhat too large. §H's absorb-only sweep could not reach the SE3 target at
any k.

### Proposed treatment (concrete)

1. **Topology.**
   - Nordic absorbers become two-sided price-responsive zones.
   - Add far-zone nodes DE_LU, NL, LT, PL, EE. Each is one price-responsive node, with an
     area/balance row linking all its hubs (BC, KO, DK1_DE and NK to DE; ND and CO to NL;
     NB to LT; SP to PL; EL to EE). Losses go on the hub→node arcs, and the existing gates
     become arc capacities.
   - Response: P_z = p_z^obs + ΔNP_z / s_z, as stepped segments (LP) or a quadratic term
     (HiGHS QP). Baseline exactness still holds: Δ = 0 is optimal because the first segment
     on each side sits at v ± w/(2s).
2. **Parameters.** Three to four groups:
   - s_hydro for SE1, SE2, NO1–5 and FI;
   - s_DK for DK1 and DK2;
   - s_DE;
   - s_small for LT, EE and PL (the latter is behind SwePol, which is fixed anyway).
   - Optionally scale each group by depth, as §H does, but keep the group structure.
3. **Calibration** by simulated method of moments on a fixed random QH sample (about 300 QHs,
   Oct–Nov). Model responses are symmetric ±300 MW secants of added SE4.
   - Targets: dNP_SE4 0.70, dSE4 −0.064, dSE3 −0.035, d spread −0.0285 (review-5 B2, the
     DE-wind controlled set), with the CIs as weights.
   - Repeat for added SE3 against its own-wind slopes (15B: SE3 NP +0.72, price −0.024).
   - Bound the groups: s_DE ≥ s_DK ≥ s_small.
4. **Validation.**
   - (a) Out of sample on December: the same moments, plus the flow split, which is not
     used in calibration. My regression on SE4 wind gives SWL +0.15, Kontek export +0.37,
     DK2 NP +0.43, NordBalt export +0.10. Regenerate these with DE-wind controls.
   - (b) Sign test: SE3 must not rise with SE4 wind in more than a few % of QHs.
   - (c) Report slope ×0.5 and ×2 around the calibrated values as the neighbour sensitivity.
     This replaces caps ∞/1000/250/0 as the headline range. Keep the caps as an extreme
     bracket.
   - (d) Re-check M3: results must not change when |PTDF| < 1e-4 is zeroed.

## Reproduction

Scripts in `$TMPDIR/r15c/`:

| script | what it checks |
|---|---|
| `c1_signs.py` | sign check against Nord Pool flows |
| `c7_diag.py`, `c7_decomp.py`, `c7_hubP.py` | mechanisms and LP-implied hub prices at the fact QHs |
| `nbr.py`, `c7_slopes.py`, `c7_sample.py` | the two-sided prototype and the 100-QH sample (`sample_7.pqt`) |
| `c4_round.py` | PTDF zeroing |
| `c6_import.py` | import QHs |
| `c8_base.py` | baseline without the gate / with small ε |
| `c3_gate.py`, `c3_fs.py`, `c3_kkt.py` | HVDC and external gates |
| `reg.py` | flow and price regressions on SE4 wind |
