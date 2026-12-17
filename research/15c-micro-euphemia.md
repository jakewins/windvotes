# 15C — micro-Euphemia: SE3 + SE4 clearing under the Nordic flow-based domain

Status: **design v0 (lieutenant, 2026-12-17)**; **implementation v1 + validation below** (core builder, 2026-12-17). Builders extend this file; reviewers attack it.

## 1. Question

Per quarter-hour (QH), SE3 and SE4 clear on their own supply curves against price-taking
demand. Everything else is held at its observed price. When SE3/SE4 get `added_mw` of extra
price-taking wind, how do the SE3/SE4 prices and net positions move, given the JAO Nordic
flow-based (FB) domain?

## 2. Data per QH

- **FB domain** (`data/raw/jao/fb_nonredundant_<CET day>.json.gz`): non-redundant CNECs
  (`BRANCH`/`CNE`), power-transfer corridors (`BRANCH`/`PTC`) and `ALLOCATION_CONSTRAINT`
  rows, each `PTDF·NP ≤ RAM` with zone-to-slack PTDFs on 31 hubs: 12 bidding zones and 19
  virtual HVDC hubs (advanced hybrid coupling).
- **Market point** NP0 (`netpos_<day>.json.gz`): per hub, positive = injection into the Nordic
  grid. ΣNP0 = 0 to 4e-5 MW on all 6116 QH (checked). Base margins ≥ −3e-5.
- **Hub roles.**
  - Bidding zones: SE1 SE2 SE3 SE4 NO1..NO5 FI DK1 DK2. `hub_SE4` is the SE4 commercial net
    position over all borders (= −Nord Pool `totalNetPosition` import), i.e. supply − demand.
  - Internal HVDC pairs (both ends in the Nordic domain); flow a→b delivers (1−ℓ) at b. Loss
    factors measured from NP0 (median receive/send ratio over 6116 QH):
    SWL SE3→SE4 ℓ=0 (one-way: `AC_Maximum_SE3_SWL` RAM 0), Fenno-Skan SE3_FS↔FI_FS ℓ=0,
    Konti-Skan SE3_KS↔DK1_KS ℓ=0.025, Skagerrak NO2_SK↔DK1_SK ℓ=0.029, Great Belt
    DK1_SB↔DK2_SB ℓ=0.018. Pair linking is **not** in the FB file; the model adds it.
  - External hubs (far end outside the Nordic CCR, at a fixed observed price):
    SE4_BC→DE, SE4_NB→LT, SE4_SP→PL, DK2_KO→DE, DK1_DE→DE (AC border modelled as a hub),
    NO2_NK→DE, NO2_ND→NL, DK1_CO→NL, FI_EL→EE.
- **Prices**: `data/micro-euphemia/prices_allzones.pqt` (Nord Pool data portal, energy-charts
  for days outside its rolling window) for the 12 zones + DE_LU, LT, PL, NL, EE.

## 3. Formulation (welfare-maximising LP per QH)

Variables
- SE3, SE4: supply steps `q_{z,s} ∈ [0, Q_s]` at ask price `c_s`; demand `D_z` fixed
  (price-taking); added wind `a_z` (price-taking injection, parameter).
  `NP_z = Σ_s q_{z,s} + a_z − D_z`.
- Other Nordic zones z ("absorbers"): `NP_z = NP0_z + d_z`, **d_z ≤ 0** (absorb-only, see §4),
  value v_z per MW absorbed.
- External hubs h: `NP_h = NP0_h + d_h`, d_h ≤ 0, split into segments
  (import reduction down to 0 at value p_ext/(1−ℓ_h); further export at (1−ℓ_h)·p_ext), the
  export segment gated (§4).
- Internal HVDC pairs: directed flows f_ab, f_ba ≥ 0; NP_a = −f_ab + (1−ℓ)f_ba,
  NP_b = (1−ℓ)f_ab − f_ba.

Constraints: `PTDF·NP ≤ RAM` (all non-redundant rows, observed RAM), `Σ_hubs NP = 0`.

Objective: max Σ −c_s q_s + Σ_absorbers v·(−d) − ε·(|d| + |f − f0|) (ε = 1e-3 €/MWh per MW:
deterministic tie-break toward the observed point; its effect on prices is ≤ ε-order and is
measured).

Prices: dual of the SE3/SE4 balance. **Price-range rule:** p_z(a) = [W(a − δe_z) −
W(a + δe_z)]/(2δ), δ = 1 MW, i.e. the midpoint of the left/right derivatives of optimal
welfare w.r.t. z's injection (equals the unique dual away from kinks; midpoint of the price
range at a kink).

## 4. Neighbour treatment (decisions to be attacked)

1. **Dual-consistent neighbour values.** Observed prices are rounded and Euphemia has
   features we do not model (ramping, losses on external links, other CCRs), so raw observed
   prices are not exactly consistent with the FB duals; an LP with fixed inconsistent prices
   would arbitrage the gaps ("bang-bang") and break the baseline. So per QH we fit duals:
   π and μ_k ≥ 0 on constraints binding at NP0 (margin ≤ τ), implied hub prices
   P_h = π − Σ_k μ_k PTDF_kh, minimising a weighted L1 distance to observed zone prices
   (SE3, SE4 hard), external prices soft, subject to the internal-HVDC KKT conditions.
   Absorber values v_z = min(p_obs_z, P̂_z). Residuals are reported per QH.
2. **Absorb-only.** Added wind lowers prices, so a price-taking neighbour should never
   produce more because of it. Absorbers may only lower their NP (import more / export less).
   This also removes the artefact of unlimited "counter-trading" among fixed-price
   neighbours (any binding CNEC could otherwise be routed around at the observed shadow cost,
   pinning SE4's price indefinitely).
3. **External gate.** The export segment of external hub h is open only if
   (1−ℓ_h)·p_ext ≤ P̂_h + tol: if the far side pays more than the hub's Nordic implied price
   and still takes no more, a constraint outside the Nordic domain (Core FB, Baltic NTC)
   binds, so extra export is blocked.
4. **Absorption caps (sensitivity).** cap ∈ {∞ (central), 1000, 250, 0 (all other NPs
   fixed)} MW per absorber.

## 5. Validation plan

- Zero added wind reproduces observed SE3/SE4 prices and NPs, QH by QH (stand-in curves
  first; 15B curves when available). Error distributions; worst QHs investigated.
- Step-5 facts: peak QHs 2026-12-04 16:45, 2026-11-09 17:15, 2026-11-10 08:30 local: SE4
  boxed in; binding CNEC e.g. `FL6 S5-6 (FT64_Hemsjö)`.
- Monotonicity in added wind.
- Comparison with step-5 `headroom.pqt` and the step-14 β on a few hundred QHs.

---

# Implementation v1 (core builder, 2026-12-17)

Code: `tools/micro-euphemia/micro_euphemia/` — `fbdata.py` (domain + hub roles), `prices.py`,
`curves.py` (15B / stand-in providers), `dualfit.py` (duals), `model.py` (LP builder +
HiGHS re-solve), `api.py` (`clear_qh`), `validate.py` (`micro-euphemia-validate`); FB
specialist's `shadowprices.py` (published μ) is used, not modified. Tests:
`tools/micro-euphemia/tests/` (run with `uv run --package micro-euphemia --with pytest pytest
tools/micro-euphemia/tests`). FB conventions: `research/15c-fb-conventions.md` (specialist).

## A. Conventions

- **Time**: `ts_utc` = QH start in UTC. JAO files are per CET/CEST delivery day
  (Europe/Stockholm); `fbdata.load_qh(ts)` maps ts → CET day → file. 32 QH on 2026-11-06
  (spanning backup, no netpos) → `status = "no_fb_data"`.
- **Signs** (JAO): NP_h > 0 = injection into the Nordic AC grid at hub h. Bidding zone:
  supply − demand over all borders (`net_position_se4 = −Nord Pool net import`). Virtual HVDC
  hub: power the cable delivers into the AC grid at that end, measured at the Nordic end.
  Every FB row: Σ_h PTDF[k,h]·NP_h ≤ RAM_k (CNE, PTC and allocation rows alike, RAM as
  published).
- **Added wind** `added_mw = {"SE3": a3, "SE4": a4}` is price-taking injection at the zone's
  own hub (zone PTDF column). It only shifts the RHS of the two zone balance rows.
- **Prices** are EUR/MWh, `price_z` = midpoint rule (§C), `price_range_z = (left, right)`:
  left = price for one MW *less* injection (the higher end), right = one MW *more*.

## B. LP as implemented (per QH; HiGHS minimises cost = −welfare)

All hubs: NP_h = NP0_h + Δ_h.

| block | columns | rows |
|---|---|---|
| FB | Δ_h (31) | Σ_h PTDF[k,h] Δ_h ≤ max(RAM_k − PTDF_k·NP0, 0) |
| area balance | – | Σ_{h∈A} Δ_h = 0 for A = Nordic, DK1 (two rows, §D1; NP0 itself balances to ≤ 4e-5 MW, forcing the LP to repair that rounding was infeasible in some QHs) |
| SE3, SE4 | supply steps q ∈ [0, Q_s] at c_s; demand bids dr ∈ [0, Qd_j] at b_j (15B only); spill ≥ 0 at −500 (floor); loss-of-load ≥ 0 at 4000 (cap); Δ_z free | Σq − Σdr + lol − spill − Δ_z = D_fixed + NP0_z − added_z |
| absorbers (SE1, SE2, NO1–5, FI, DK1, DK2) | Δ_z ∈ [−cap, 0], cost (v_z − ε) | – |
| external hubs (9) | r_h ∈ [0, min(max(NP0_h,0), cap)] import reduction, value min(p_x/(1−ℓ_h), P̂_h); e_h ∈ [0, cap − r̄] extra export, value min((1−ℓ_h)p_x, P̂_h), **0 if gate closed**; both − ε | Δ_h + r_h + e_h = 0 |
| internal pairs (SWL, FS, KS, SK, SB) | per direction: f = f0 + gp − gm, gp ≥ 0, gm ∈ [0, f0], cost ε each (2ε to start a flow against an existing one) | Δ_a + g_ab − (1−ℓ)g_ba = 0, Δ_b − (1−ℓ)g_ab + g_ba = 0 |

- v_z = min(p_obs_z, P̂_z) (P̂_z if the zone has no observed price). P̂ = duals from §D2.
- External gate: open iff (1−ℓ_h)·p_x ≤ P̂_h + 1 €/MWh. A hub without a far-side price is
  held fixed.
- Hourly blocks (central, `hourly_blocks="fixed"`): Konti-Skan (both ends) and SwePol held at
  NP0 (QPRE, fb-conventions §5). `"free"` = sensitivity.
- **HVDC gate** (new, §D3): if P̂ violates an internal pair's KKT by > 5e-4 €/MWh, the
  direction that the LP would exploit is blocked (bound set to 0). "More a→b" blocks raising
  f_ab and lowering f_ba; "less a→b" (when f_ab > 0) blocks lowering f_ab **and starting
  f_ba** (otherwise the LP emulates the reduction by circulating on the pair; found at
  2026-12-10 13:15, where it made the SE4 price rise 0.15 € with added SE4 wind).
- **Circulation guard**: if a lossy pair ends with flow in both directions (burning energy;
  only profitable at negative prices, and Euphemia does not do it), the smaller direction is
  fixed to 0 and the LP re-solved; reported in `circulation_fixed`.
- ε = 1e-3 €/MWh per MW moved (absorbers, externals, flow changes): a deterministic
  tie-break toward the observed point. It shifts reported prices by at most ε-order.
- `model.build_lp` / `model.lp_matrices` return the LP as matrices (c, A, row/col bounds);
  `LPMatrices.bal_rows` / `bal_base` give the only RHS entries that depend on added_mw
  (RHS = bal_base − added). `QHModel` keeps one HiGHS instance per QH and re-solves warm
  after `changeRowBounds` (~1 ms).

## C. Price rule

p_z(a) = [C(a − δe_z) − C(a + δe_z)] / (2δ), δ = 1 MW, C = optimal cost (= −welfare). v0
wrote W(a−δ) − W(a+δ); with W read as *welfare* the sign would be inverted, so the code uses
the minimised cost C (adding 1 MW of free injection lowers cost by the price). Left =
[C(a−δ) − C(a)]/δ, right = [C(a) − C(a+δ)]/δ; the raw HiGHS balance-row dual is also returned
(`dual_price_z`, one element of [right, left]). 4 extra warm re-solves per call.

## D. Deviations from design v0 and why

1. **Two balances, not ΣNP = 0** (FB specialist, fb-conventions §1): DK1 is a separate
   synchronous area; with one balance the LP could move energy DK1 ↔ Nordic without KS/SK/SB,
   and the result would depend on the slack. Two π's in the duals.
2. **Duals: published μ first, fit as fallback.** v0 fitted μ on rows with margin ≤ τ. JAO
   publishes Euphemia's μ (`fbDomainShadowPrice`), which reproduce SE2/SE3/SE4 to 0.009 €.
   `dualfit.fit` now targets μ_pub with weight 100 per € (rows with μ_pub > 0 or margin ≤ τ
   may carry μ), after a stage that makes SE3 and SE4 exact (stage 1). Without shadow-price
   files (or `source="fit"`) it falls back to the v0 fit. Hub prices P̂_h = π_area(h) −
   Σ μ_k PTDF_kh for all 31 hubs.
3. **HVDC KKT is soft, not hard.** v0 asked for HVDC KKT "respected". On e.g. 2026-11-09
   16:15 UTC the Konti-Skan KKT cannot hold together with exact SE3/SE4 prices (43 €/MWh
   violation): Euphemia ramping limits on the ATC pair lines are not in the FB file. Making it
   hard either breaks the SE3/SE4 match or is infeasible. So: stage 1 = SE3/SE4 only; HVDC KKT
   weighted 10 in stage 2; a leftover violation is read as an unseen flow limit and closes the
   profitable direction in the LP (HVDC gate). Without it the LP moves the cable at baseline.
4. **External loss factors** BC 0.024, NK 0.031, ND 0.032, others 0 (fb-conventions §4); v0
   had none. Parameter `ModelParams.ext_loss`.
5. **Konti-Skan and SwePol fixed at NP0** in the central case (hourly QPRE blocks).
6. **Stand-in curve base block.** v0's ±6 GW of 25 MW steps does not reach 0 MW when
   Q0 = D + NP0 > 6 GW (SE3: Q0 ≈ 6–9 GW); the cumulative curve was then shifted and the
   baseline price wrong (found at 2026-12-04 15:45: 421 vs 407.5). Fix: a must-run block from 0
   to Q0 − 6 GW at the −500 floor. Stand-in D = observed eSett consumption
   (`data/market/se{3,4}_prodcons*.pqt`, guard ok), else 10000/2500 MW.
7. **Spill and loss-of-load columns** in SE3/SE4 at −500 / 4000 €/MWh (harmonised SDAC limits)
   keep the LP feasible for any added_mw.
8. **Margins clipped at 0** (NP0 is feasible to −3e-5 MW) so Δ = 0 is always feasible.
9. **Rows that carry μ > 0 are made exactly binding** (margin set to 0 in the LP; moves RAM
   by ≤ τ = 1 MW, and in practice ≤ 0.01 MW with published μ). Without this the fitted duals
   are not a certificate of NP0: a row at 0.4 MW margin with μ > 0 lets the LP shift tens of
   MW of NP when the PTDF difference is small. Found in the stand-in baseline (2026-12-09
   15:15, SE3 moved 22.6 MW, price off 0.25 €).
10. **HVDC gate tolerance 5e-4 €/MWh** (< ε): a KKT violation that is smaller than the gate
    tolerance but larger than ε still pays for a move (SE3 → Fenno-Skan → FI absorber) and
    pushes the free zones to the edge of their observed step (2026-11-17 13:45).
11. **External hubs without a far-side price are held fixed** (only until
    `prices_allzones.pqt` exists; it now covers all zones incl. EE and NL).
12. **15B curves** are read as published (`quantity_mw` per step; switch
    `curves.QUANTITY_IS_CUMULATIVE`). Two demand options: `dr=True` = `demand_inflexible_mw` +
    `demand_steps.pqt` bids (15B's proposed central, pending sign-off; default), `dr=False` =
    `demand_mw` fixed. As a step curve the observed point is exact only up to the step grid:
    without DR it sits on a step corner (price range [p_obs, next step]); with DR the 1 €/MWh
    bids make the clearing differ from p_obs by up to one grid step (validation part 0).
    `clear_qh(curves="auto")` uses 15B when the files cover the QH, else the stand-in.

## E. Parameters (ModelParams / DualFitParams)

| parameter | default | meaning |
|---|---|---|
| `clear_qh(curves=…, variant=…, dr=…)` | "auto", "curves", True | "auto" = 15B where the files cover the QH (else stand-in); `variant` = 15B file (`curves_slope_x0.5` …); `dr` = 15B price-responsive demand |
| `cap_mw` (`clear_qh(cap=…)`) | ∞ | absorption cap per absorber and per external hub; {∞, 1000, 250, 0} |
| `eps` | 1e-3 €/MWh/MW | tie-break cost |
| `delta_mw` | 1 | finite-difference step of the price rule |
| `gate_tol` | 1 €/MWh | external export gate |
| `hvdc_gate_tol` | 5e-4 €/MWh | HVDC gate |
| `hourly_blocks` | "fixed" | Konti-Skan + SwePol at NP0; "free" = sensitivity |
| `fix_internal_hvdc` | False | True: every internal pair at NP0 |
| `internal_loss`, `ext_loss` | §2 / fb-conventions §4 | loss factors |
| `fit.source` | "auto" | "published" μ if cached, else "fit" |
| `fit.tau_mw` | 1 MW | binding threshold for the fallback fit |
| `fit.w_pub, w_hvdc, w_nordic, w_ext_incons, w_ext_cons` | 100, 10, 1, 1, 0.01 | dual-fit weights |
13. **HVDC KKT weight 0 with published μ** (`w_hvdc_pub`): with weight 10 the pair-KKT terms
    pulled π_DK1 off the observed DK1 price (−61 €/MWh at 2026-11-09 16:15). With published μ,
    the observed prices pin π, and a pair-KKT gap is an ATC-line rent or ramping, which the
    HVDC gate handles.
14. **Solver fallback**: if warm dual simplex returns kUnknown, retry cold, then without
    presolve, then with IPM (1 QH of 6116 in the slope ×0.5 variant needed it).

## F. Validation (2026-12-17; `data/micro-euphemia/validation_summary.md`, parquet per spec)

All 6116 QHs with FB data (6148 − 32 spanning-backup QHs). Duals: published μ on every QH.
Prices: `prices_allzones.pqt` (all 17 zones). Specs: `standin`; `15b-dr` (15B curves +
price-responsive demand, 15B's proposed central, the default of `clear_qh`); `15b-supply`
(demand_mw fixed); slope ×0.5 / ×2 of both.

### F1. Baseline (added = 0), model − observed

| spec | price SE3 mean / p99 / max | price SE4 mean / p99 / max | NP SE3, SE4 | hubs BC/NB/SP/SWL/KS/FS/KO, absorbers |
|---|---|---|---|---|
| standin | 1e-7 / 1e-10 / 5e-5 | 2e-7 / 1e-10 / 5e-5 | p99 0, max 12.5 MW (degenerate tie, price exact) | all ≤ 0.7 MW |
| 15b-dr | +0.24 / 0.56 / 2.45 | +0.31 / 0.83 / 2.47 | max 0.87 MW | all < 1e-7 MW |
| 15b-supply | +0.59 / 1.0 / 2.45 | +0.69 / 1.9 / 7.0 | < 1e-9 MW | all < 1e-8 MW |
| slope variants | ≤ 0.64 / 1.1 / 2.45 | ≤ 0.83 / 2.0 / 9.6 | ≤ 4 MW | < 1e-7 MW |

The FB machinery reproduces NP0, every hub flow and every absorber exactly. The 15B price
offsets are the step grid: as a step curve, the observed point lies on a step corner (supply
only) or one 1-€ DR step off (with DR), so the midpoint price is +0.2 to +0.7 €/MWh. Part 0
(no network) gives the same numbers. Dual check: published μ hold to p50 0.01 / p99 0.47
€/MWh after the stage that makes SE3/SE4 exact; other Nordic zones p50 0.009, p90 0.74 €/MWh.
Runtime: 0.08–0.12 s per new QH (load + duals + build + 5 solves); a re-solve for another
added_mw is ~1–3 ms plus 4 ms for the price rule.

### F2. Step-5 facts (15b-dr; SE3 / SE4 €/MWh at added SE4 0 / 200 / 1000 / 2000 / 3000 MW)

| QH (UTC) | SE3 | SE4 | dNP_SE4/da 0→200 |
|---|---|---|---|
| 12-04 15:45 | 409 / 420 / 450 / 463 / 374 | 748 / 744 / 640 / 632 / 445 | 0.98 |
| 11-09 16:15 | 435 / 456 / 510 / 455 / 380 | 683 / 674 / 640 / 604 / 585 | 0.96 |
| 11-10 07:30 | 385 / 385 / 385 / 385 / 372 | 597 / 569 / 569 / 485 / 464 | 0.87 |

Binding at 0 includes `FL6 S5-6 (FT64_Hemsjö)` (μ 19) at 12-04, `SVK_SNITT_3 (ÖST>VÄST)`
(785), `CL3_S7 Åker` / `CL7_S3-4 Gustafs` (1200–1500) at 11-09/11-10, and `AC_Maximum_SE4_NB`
(NordBalt import at its limit). SE4 is not boxed in at the observed point. Extra SE4 output
leaves via Øresund (DK2 absorbs up to `DK2_SV_IMP`, 259–998 MW), Baltic Cable (to 615) and
NordBalt (to 1400), at the fixed DK2/DE/LT prices. So SE4 falls only to about the continental
level (~600–640 €) with 1–2 GW added, and at 3 GW the spread is still 70–200 €/MWh.

### F3. Response on 300 random QHs (15b-dr; stand-in in brackets)

- Own price never rises with own injection (largest step-to-step increase 4e-5 €, numerical).
- **dNP_SE4/da at 0→200 MW: mean 0.89, median 0.99** (stand-in 0.73), vs 15B's observed
  0.63–0.81 (0.74 overall). In high-price QHs (SE4 > 200 €) 0.94. The model exports almost all
  of the added SE4 wind. That is the fixed-price-absorber assumption (F5).
- **Cross effects**: SE3's price rises with added SE4 wind in 231/300 QHs at some grid step
  (median +0.9 €/MWh per step, max +39). Over the sample the mean change is −0.6 €/MWh at
  +1 GW and −9.5 at +2 GW, but at the peaks it is up to **+75 €/MWh** (11-09 at +1 GW).
  Mechanism (diagnosed at 11-09 and 12-04): SE4 injection relieves the SE3-internal and
  Småland rows (CL3_S7, CL7, SNITT_3) that separate SE3 from the south. SE3 then sells more
  to the fixed-price southern absorbers (DK2, via SE4 and BC/NB) and climbs the steep top of
  its 15B curve (SE3 NP +94 MW → +76 €). This is legitimate FB behaviour given fixed
  neighbours. The observed sign is the opposite: SE3 price −0.035 €/MWh per MW of SE4 wind
  (review-5 B2), so it is evidence against fixed neighbour prices at the peaks.
- **Floors** (15b-dr, share of sampled QHs; SE4 ≤ 0 / SE3 ≤ 0): added SE4 +500: 5.0 % /
  2.0 %; +1000: 6.7 / 2.3; +2000: 10.0 / 1.0; +3000: 13.7 / 1.3 (SE4 spill > 1 MW in 4.7 % /
  7.7 % at +2/+3 GW). Added SE3 +500 … +3000: SE3 ≤ 0 in 5.3 / 7.7 / 15.0 / 19.7 %. Those
  prices rest on 15B's −2 €/MWh floor and turndown block. They are flagged in the parquet
  (`near_floor_se3/se4`).

### F4. Added SE4 MW to remove an expensive QH (300 random expensive QHs)

| MW (p10 / p25 / p50 / p75 / p90) | 15b-dr | 15b-supply | standin |
|---|---|---|---|
| model, to SE4 ≤ SE3 + 1 | 488 / 1533 / 3350 / 4863 / 6318 | 430 / 1436 / 3154 / 4609 / 5938 | 1729 / 2559 / 4121 / 6865 / 7686 |
| model, to spread ≤ 10 | 469 / 1094 / 2500 / 3574 / 5156 | 371 / 1064 / 2354 / 3379 / 4727 | 1357 / 2031 / 3008 / 4189 / 5850 |
| step-5 `headroom_mw` | 300 / 300 / 300 / 1252 / 2032 | | |
| step-5 `export_headroom_fb_mw` | 0 / 0 / 0 / 952 / 1732 | | |
| step-14 β: (spread−10)/0.011 | 1535 / 3165 / 6423 / 8857 / 11049 | | |
| step-14 β: spread/0.011 | 2444 / 4074 / 7332 / 9766 / 11958 | | |

The model needs about 8× step-5's headroom (median) and about 0.4× the step-14 β figure. Its
implied (spread − 10)/MW has a median of 0.028 €/MWh per MW (cf. review-5's 0.0285, step 14's
0.011). The correlation with the β figure across QHs is only 0.2. Only 2 QHs reach spread ≤ 10
with a zone near its floor.

### F5. Absorption caps (15b-dr, 100 sample QHs, mean change vs added 0)

| cap (MW) | dNP_SE4/da 0→200 | dSE4 +1 GW | dSE3 +1 GW | dSE4 +2 GW | dSE3 +2 GW |
|---|---|---|---|---|---|
| ∞ (central) | 0.88 | −31 | −1 | −94 | −10 |
| 1000 | 0.88 | −31 | −1 | −99 | −11 |
| 250 | 0.88 | −59 | −8 | −142 | −34 |
| 0 | 0.20 | −188 | −52 | −331 | −94 |

At the fact QHs, cap 0 couples SE3 and SE4 at +1 GW (≈ 300 €/MWh); cap 250 lies in between.
The observed dNP/dW (0.74) falls between cap 0 and cap 250. The neighbour treatment drives the
result more than any curve variant. Slope ×0.5 / ×2 move the fact-QH responses by tens of
€/MWh (§F2 variants in the summary file); the caps move them by hundreds.

## G. Limitations and open issues

1. **Fixed-price, absorb-only neighbours** (central cap = ∞) over-export added wind (dNP/da
   0.89 vs 0.74 observed) and produce SE3 price *increases* at peak QHs, the opposite sign to
   the data. The obvious next step is price-responsive neighbours: a slope per absorber, or
   15B-style curves for DK2/DE as a third free zone. Until then, report cap ∞/1000/250/0 as
   the range.
2. **Duals sensitive to rounding-level PTDFs** at some QHs: at 2026-12-04 15:45 with +200 MW,
   μ on `FI_PTC_RAC_SE1-FI` reaches 7e4–1.6e5 €/MWh per MW. The row loads SE3/SE4 only at
   1e-4 (published PTDFs have 5 decimals). Zeroing |PTDF| < 1e-4 moves SE4 at +200 MW from
   744 to 702 €/MWh. It does not remove the SE3 rise (11-09 shows it without such duals). Not
   changed; worth a reviewer's look.
3. **Single QH**: no ramping between QHs. Konti-Skan and SwePol are held at NP0 (hourly QPRE
   blocks). Other HVDC directions are closed only where the published prices show a KKT gap
   (HVDC gate). A 4-QH-per-hour joint solve would be the proper treatment.
4. **External links** beyond the Nordic domain (Core AHC, Baltic) are proxied by the export
   gate. Their capacity in the counterfactual is whatever the Nordic AC/PTC rows allow.
5. **Step-curve granularity** of 15B: baseline prices are 0.2–0.7 €/MWh high. Exact anchoring
   would need the observed point mid-step (as the stand-in does).
6. **Floors**: 5–14 % of QHs reach SE4 ≤ 0 with +0.5…3 GW SE4, and 5–20 % reach SE3 ≤ 0 with
   +0.5…3 GW SE3. Those results rest on 15B's floor block.
7. **Stand-in**: 12.5 MW degenerate SE3↔SE4 swaps in a few QHs (prices exact); stand-in SE4
   supply runs out at +2–3 GW (spill at −500), so its "near floor" shares are not meaningful.
8. 15b-dr-x0.5 baseline: 1 QH (2026-12-01 14:15) failed in the saved run (HiGHS kUnknown);
   fixed afterwards by the solver fallback (D14) and not re-run.

## H. Price-responsive neighbours (optional, `neighbour_response="linear"`; default stays "fixed")

**Formulation.** For each absorber (Nordic zone, or external hub with a far-side price), the
value of absorbing x MW declines linearly, `v_h(x) = v_h0 − s_h·x`, where v_h0 is the
fixed-mode value (for external hubs, the import-reduction / gated-export segment value, so loss
and gate logic stay as before). It is implemented as 50 MW segments up to 3 GW, valued at the
segment midpoint, then one unbounded segment at the 3 GW value; values are floored at −500.
The value is concave, so the LP fills segments in order and stays an LP. In the LP, Δ_h of an
absorber is tied to its segments by a row `LIN[h]`: Δ_h + Σ seg = 0. External segments enter
the existing `EXT[h]` row, with r/e bounded to 0. The balance rows and `lp_matrices` are
unchanged; `LPMatrices.seg_cols` lists the new columns. With k = 0 it reproduces "fixed"
exactly (tested).

`s_h = k / depth_h` (k in €/MWh per GW absorbed per GW of depth). Depth proxies in GW
(`model.DEPTH_GW`):
- From repo data (Q4 2026 means): DK1 3.22, DK2 1.92 (`data/market/dk.pqt` load estimates),
  DE-LU 57.6 (`data/market-history/q4_2026.pqt`). SE1 1.2 / SE2 2.1 come from the Swedish
  total of 16.2 minus SE3/SE4; the split between them is assumed.
- Approximate, with no repo data: NO1–NO5 4.5 / 4.0 / 3.0 / 2.2 / 2.0, FI 9.5, PL 20, NL 13,
  LT 1.5, EE 1.0. External hubs use their far zone's depth.
- Coupled zones share depth only loosely (DK2 clears with DE most of the time), so the
  per-zone depth is a scale proxy, not a market model.

**Calibration** (`micro_euphemia/nrcal.py`; 150 random QHs, 115 of them lag24_spread_gt30;
15b-dr; secants over added SE4 MW; `validation_15b-dr-nr_calibration.pqt`):

| k | (a) dNP_SE4/da 0→200 | (b) dSE3/da 0→500 (lag24) | (c) d(spread)/da 0→500 (lag24) | dSE4/da 0→500 (lag24) |
|---|---|---|---|---|
| 0 (= fixed) | 0.90 | −0.001 | −0.026 | −0.027 |
| 200 | 0.87 | −0.005 | −0.039 | −0.044 |
| 800 | 0.82 | −0.007 | −0.060 | −0.067 |
| 1600 | 0.78 | −0.008 | −0.072 | −0.081 |
| **3500** (≈ 3200–3600 interpolated) | **0.72** | −0.011 | −0.087 | −0.098 |
| 7200 | 0.63 | −0.014 | −0.103 | −0.117 |
| data | 0.63–0.81 (0.74) | −0.03 (pooled lag24 c 0.032; 2026 0.049; c13 controls 0.012 [−0.006, 0.030]) | −0.011 (page β) … −0.016 (pooled lag24 c, CI 0.004–0.028) | −0.049 (pooled lag24 c) |

**k_cal = 3500 hits (a) only.**
- (b) SE3 barely responds at any k: −0.011 at k_cal against −0.03 in the data, or −0.012 with
  the c13 controls, where the model is inside the CI.
- (c) The spread response is already 1.6–2.3× the data at k = 0, and it grows with k: −0.087,
  5–8× the data, at k_cal.
- The model's SE4 level response (−0.098 at k_cal, −0.027 at k = 0) brackets the data's
  −0.049 at around k ≈ 400.

So no single k fits (a)–(c). A model whose SE3 hardly moves cannot match the data's SE4 level
and spread together.

The implied slopes at k_cal are large: **DK2 1 823 €/MWh per GW** (18 € per 10 MW absorbed),
NO2 875, DE-LU 61, LT 2 333. The fit gets
its 0.72 from the small, steep DK2/LT outlets, not from a plausible merit order. With k_cal,
absorption moves from DK2's own load to transit to DE via Kontek (`DK2_KO`), which is
physically sensible.

**Validation with k = 0 / 1750 / 3500 / 7000** (specs `15b-dr-nr0`, `-nrhalf`, `-nrcal`,
`-nrx2`; same 300-QH monotonicity sample and 300 expensive QHs as §F; parquet
`validation_15b-dr-nr*_*.pqt`, sections appended to `validation_summary.md`). `nr0` reproduces
`15b-dr` exactly. The baseline with k_cal is unchanged (prices +0.23 / +0.32 €/MWh mean, NPs
exact), since the duals hold the observed point whatever k is.

| | k = 0 | 1750 | **3500** | 7000 |
|---|---|---|---|---|
| dNP_SE4/da 0→200, mean (p10/50/90) | 0.89 (0.62/0.99/1.00) | 0.75 (0.37/0.86/0.94) | **0.70** (0.29/0.81/0.91) | 0.63 (0.16/0.74/0.87) |
| QHs where SE3 rises with SE4 MW at some grid step | 231 / 300 | 149 | **127** | 103 |
| SE3 change at +1 GW SE4: rises > 1 € / falls > 1 € (QHs) | 93 / 75 | 45 / 195 | **34 / 224** | 24 / 240 |
| mean SE3 change at +1 / +2 GW | −0.6 / −9.5 | −14.0 / −38.4 | **−18.1 / −45.7** | −23.2 / −54.0 |
| peak QHs (SE4 > 300 €, n = 45): mean SE3 change at +1 GW; QHs rising > 1 € | +2.9; 16 | −10.5; 10 | **−16.7; 8** | −22.6; 8 |
| SE4 ≤ 0 at +0.5 / 1 / 2 / 3 GW SE4 | 5 / 7 / 10 / 14 % | 10 / 15 / 23 / 35 % | **12 / 16 / 25 / 38 %** | 12 / 18 / 25 / 44 % |
| SE3 ≤ 0 at the same SE4 additions | 2 / 2 / 1 / 1 % | 6 / 9 / 17 / 26 % | **8 / 10 / 19 / 30 %** | 8 / 11 / 21 / 38 % |
| MW to spread ≤ 10, p10/p50/p90 | 469 / 2500 / 5156 | 107 / 1484 / 5322 | **68 / 1250 / 4541** | 68 / 1025 / 4082 |
| MW to SE4 ≤ SE3 + 1, p50 | 3350 | 2754 | **2393** | 1885 |
| reached with a zone near its floor | 2 | 68 | **67** | 62 |
| implied (spread − 10)/MW, median | 0.028 | 0.045 | **0.054** | 0.071 |
| corr(model MW, β-14 MW) | 0.19 | 0.04 | **−0.01** | −0.06 |

Step-14 β for comparison: (spread − 10)/0.011 has p10/50/90 1535 / 6423 / 11049 MW.

**Fact QHs, SE3 / SE4 €/MWh at added SE4 0 / 200 / 1000 / 2000 MW, k_cal:**
- 12-04 15:45: 409/748, 410/730, 450/590, 322/353. Fixed: 409/748, 420/744, 450/640, 463/632.
- 11-09 16:15: 435/683, 450/666, 494/617, 450/450 (coupled). Fixed: …, 510/640, 455/604.
- 11-10 07:30: 385/597, 385/508, 385/480, 385/438. Fixed: …, 385/569, 385/485.

What changes: Øresund absorption into DK2's own load stops after 50–100 MW. The power transits
DK2 to DE via Kontek (`DK2_KO` 184–550 MW) instead, together with Baltic Cable, NordBalt and
some Norwegian zones.

**Reading.**
1. With k_cal, the SE3 cross-effect mostly turns negative: SE3 falls in 224 of 300 QHs at +1 GW
   (mean −18 €). 34 QHs still rise > 1 €, 8 of them among the 45 peak QHs. At 11-09 SE3 still
   rises 435 → 494 at +1 GW, through the same FB mechanism as §F3.
2. **But k_cal over-shoots everything else.**
   - The spread falls about 5× faster than the β regressions say (implied 0.054 vs 0.011–0.016
     per MW).
   - The model needs a median 1.25 GW for spread ≤ 10, against 6.4 GW from β-14.
   - SE4 and SE3 hit the price floor in 12–38 % / 8–30 % of QHs, so many "removed" expensive
     QHs (67 of 300) are floor-driven (15B curve-floor caveat).
   - Across QHs the model's MW and β's MW are uncorrelated.
3. No k fits (a), (b) and (c) together. Matching dNP (a) needs neighbour slopes that are
   implausible for DE/Nordic merit orders (DK2 1.8 k€/MWh per GW). The spread and SE4-level
   responses (c) point to k ≈ 0–400. The SE3 response (b) is −0.011 at k_cal and −0.001 at
   k = 0, against −0.03 in the data, or −0.012 with controls.
   The likely cause is structural:
   - SE3 is too isolated in the model, because the FB-separating rows stay binding.
   - SE3's own neighbours (NO1, SE2) are fixed or only weakly responsive.
   - The observed dNP/dW of 0.74 also contains confounding: SE4 wind co-moves with DK2/DE wind,
     which lowers continental prices and SE4 exports.

   So the k from (a) should not be read as a structural market depth.
4. **Recommendation:** keep "fixed" as the default. Report k ∈ {0, 1750, 3500} as a
   neighbour-response sensitivity band next to the cap band (§F5). Together they span the
   step-5/β gap: the median MW to spread ≤ 10 runs from 2.5 GW (fixed) to 1.25 GW (k_cal),
   against 6.4 GW from β-14. A better treatment would make DK2 + DE (and NO1/SE2 for SE3)
   free zones with their own curves, rather than tuning one k.
