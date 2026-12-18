# 15C — micro-Euphemia: SE3 + SE4 clearing under the Nordic flow-based domain

Status: **round 3 (2026-12-17)** — see "Current model" below and §K. Builders extend this file; reviewers attack it.

## Current model (for 15D readers; round 3, 2026-12-17)

**What it is.** One welfare-maximising LP per quarter-hour (QH). SE3 and SE4 clear on team 15B's
supply curves (price-responsive demand on). They clear against the published JAO Nordic
flow-based domain of that QH: all non-redundant rows, published RAM/PTDF, one balance per
synchronous area (Nordic; DK1). The duals are Euphemia's published shadow prices, so the
observed point (added wind = 0) is reproduced exactly: net positions, hub flows, and prices up to
15B's step grid (+0.1–0.2 €/MWh). Everything below is `ModelParams()` defaults.

**How to run**
- Python, one point:
  `micro_euphemia.clear_qh(ts_utc, {"SE3": a3_mw, "SE4": a4_mw}) -> dict`.
  `ts_utc` is the QH start, UTC. a3/a4 are MW of added price-taking wind.
- Many points (exact, same numbers as `clear_qh`):
  - Python: `micro_euphemia.batch.clear_points(ts, a3_array, a4_array)`.
  - CLI: `uv run --package micro-euphemia micro-euphemia-batch IN.pqt OUT.pqt -j 16 [--param KEY=VALUE ...]`.
  - Input columns: `ts_utc`, `added_mw_se3`, `added_mw_se4`; any other columns (`draw`, `pct`, …)
    are passed through.
  - The CLI prints status counts and exits with code 2 if any row has a status other than
    `ok` / `no_fb_data`.
- **Sensitivities via the CLI:**
  - `--param resp_scale=0.25` / `=4` (elasticity band);
  - `--param hourly_blocks=fixed`;
  - `--param ext_gap=cap`;
  - `--param link_caps=realised` (period caps);
  - `--param cap_mw=250`;
  - `--param add_bid_eur_mwh=0`.
- **Runtime:** about 1 000 points/s on 16 workers (192 k 15D-like points in 191 s), so about 5 h
  for 18 M points; `clear_qh` takes about 0.2 s for the first call per QH, then ms.

**Output columns (batch)**

| column(s) | meaning |
|---|---|
| `price_se3/se4_eur_mwh` | midpoint of the ±1 MW welfare derivative |
| `price_left/right_*` | the derivative for one MW less / more (they differ at a kink) |
| `net_position_se3/se4_mw` | JAO sign (+ = net export) |
| `np_<hub>_mw` | SE4_BC/NB/SP/SWL, SE3_SWL/KS/FS, DK2_KO, DK1_DE, DK2, DK2_SB (+ = injection into the Nordic grid) |
| `curtailed_mw_*` | added wind curtailed **after** 15B's own price-taking supply at ≤ −2 €/MWh has fully backed down |
| `displaced_floor_supply_mw_*` | that existing supply backed down **plus** curtailed added wind. Use this, or ΔNP, for "MW of added wind actually used" |
| `far_absorbed_<de_lu,nl,lt,pl,ee>_mw`, `nordic_absorbed_total_mw` | extra absorption by the far zones / other Nordic zones |
| `near_floor_*` | price ≤ lowest supply-step price (−2) + 0.5 |
| `spill_*`, `lol_*` (+ `_mw`) | the −500 / +4 000 last-resort guards used (> 1 MW); never seen in validation |
| `dual_flag` | some FB row dual > 1e4 (never seen) |
| `max_fb_dual` | indicative only (dual degeneracy: it can differ from `clear_qh` by about 10) |
| `direct_solve` | the point went through the exact `clear_qh` path (circulation guard; about 0.02 %) |
| `status` | `ok`; `no_fb_data` for the 32 QHs of 2026-11-06 (spanning backup, no JAO net positions). **15D rule: exclude them and report the count (0.5 % of the period).** |
| `curve_source` | e.g. `15b:curves:dr` |

**Model rules (central)**
- **Added wind** is a price-taking supply step bid at −2 €/MWh (matching 15B's wind). It
  curtails there.
- **Extra supply blocks** (`ModelParams.extra_supply`, CLI `--param extra_supply=SE4:1200:-2`;
  step 16, 2026-12-17): constant (zone, MW, €/MWh) steps appended to the zone's 15B supply curve.
  At −2 a block is part of the floor supply, exactly like 15B's existing nuclear (metered output
  at −2): it backs down before added wind curtails and counts in `displaced_floor_supply_mw_*`.
  Used for Barsebäck 1+2 (1 200 MW net, `data/market/barseback.json`; sim-mm run
  `central_combined_barseback`). Default `()`: the LP is unchanged (batch output bit-identical to
  the previous commit on a 650-point sample). Tests: `test_extra_supply_*`, batch spec `barseback`.
- **Where an extra block sits in the grid** (`ModelParams.extra_supply_ptdf`, CLI
  `--param "extra_supply_ptdf=ZONE:NAME@LIKE[;…]"`; step 17, Ringhals 1–2): on every FB row whose
  CNEC name is listed, each of ZONE's `extra_supply` block columns gets the entry
  PTDF[LIKE] − PTDF[ZONE], so its output loads that CNEC like an injection in LIKE while the market
  still clears it in ZONE; other zones' blocks are untouched. Exact in the LP (it follows the block's dispatch, also when it backs down at the floor);
  added wind keeps the zonal PTDF. Off by default and an identity when the block's zone is ZONE.
  Tests: `test_extra_supply_ptdf_*`. Under flow-based coupling single QHs can move either way
  (on a 102-QH November sample with Ringhals 1–2 at SE4's PTDF on the two Snitt 3 CNECs: SE4 −7.5
  EUR/MWh on average, 49 QHs lower and 14 higher by more than 0.5).
- **Neighbours.** Every other Nordic zone, and one node per external zone (DE-LU, NL, PL, LT, EE),
  answers two-sidedly around its dual-consistent price. Elasticity is in MW per €/MWh, by group,
  scaled by zone depth. These are **assumptions consistent with the data, not estimates**:

  | zone | e (MW per €/MWh) |
  |---|---|
  | SE1 | 59 |
  | SE2 | 103 |
  | NO1 / NO2 / NO3 / NO4 / NO5 | 221 / 196 / 147 / 108 / 98 |
  | FI | 467 |
  | DK1 / DK2 | 27 / 16 |
  | DE-LU / NL / PL | 851 / 192 / 296 |
  | LT / EE | 17 / 14 (floor 14) |

- **Internal HVDC** (SWL, Fenno-Skan, Konti-Skan, Skagerrak, Storebælt) is free within the FB
  rows, with losses.
  - **HVDC gate:** a direction is closed if its NP0 gain at the dual prices exceeds 0.1 €/MWh
    (an ATC-line cap or ramp outside the FB file). Smaller gains are kept as a wedge.
  - For **Konti-Skan, Fenno-Skan and SwePol** (hourly blocks) the closure is decided on the
    **hour**: closed only if the gain exceeds the threshold in all four QHs. Otherwise the QH's
    gain is a wedge.
  - Konti-Skan and SwePol re-clear per QH (`hourly_blocks="free"`; **sign-off pending**).
- **External links**
  - **Wedge vs close:** an observed hub-vs-far price gap ≤ 2 € stays a wedge. A larger gap closes
    that direction if the Nordic allocation rows have slack ("stuck").
  - **Caps:** each direction is capped at the realised maximum flow within ±7 days.
  - **Outages:** a link idle (|NP| < 1 MW) for ≥ 24 h with a price gap beyond its loss band in
    ≥ half of that time is **out**. That covers NorNed 10-16 – 12-04 (several runs), COBRA
    10-26 – 10-30 and SwePol 11-14 – 11-22. SwePol idle runs shorter than 24 h are *not* treated
    as out (review-3 L3, documented).
- **Losses** apply on the pair and external arcs. Starting the opposite direction of a lossy link
  costs 0.15 €/MWh (stops loop flows at negative prices).

**Validated range and caveats**
- **Validated range:** added SE3 ≤ 5.5 GW, SE4 ≤ 3.8 GW. Own prices never rise with own wind.
- **Cross effects:** SE4 rises when SE3 parks are added in about 2–5 % of QHs
  (FB-legitimate, report it).
- **Flows:** per-link flows are **indicative only**. Route choice between links is near a tie,
  and at degenerate points the flows are one optimum of several. Prices are robust.
- **Recommended 15D bands:**
  - **elasticity `resp_scale` ×0.25 … ×4 (headline)**, ×0.5 … ×2 (inner);
  - `hourly_blocks=fixed`;
  - `ext_gap=cap`.
- Headline numbers: §K (pre-fix; see the shadow-price note below for the post-fix values).

**Shadow-price noise fix (2026-12-17, review-final-4 E4).** JAO publishes solver-noise μ on
rows far from binding. Over all 6 116 QHs, the published μ > 0 split cleanly: 38 367 rows (948 QHs) have
1e-10 ≤ μ ≤ 1.24e-7 (margins up to 14 GW, median 820 MW), and 42 514 rows have μ ≥ 3.27e-5
(|margin| ≤ 3e-5 MW). Nothing lies in between. The old code put every μ > 0 row into the dual fit's
binding set. Most got a fitted μ of 0 and stayed unpinned. But in 587 QHs the fit used 590 of them
as free dual variables: fitted μ up to 0.31 €, mostly SVK_SNITT_4/4AC, 585 with margin > 50 MW,
median 2.9 GW. The LP then pinned those rows at zero headroom, which froze the SE3–SE4 flows.
Example: at 12-03 07:45, +2 GW SE4 cleared at −2 €/MWh; it now clears at 300 (345 at +0). Now
`dualfit.MU_NOISE = 1e-6`: a published μ below it counts as 0, and only fitted μ above it pins a
row (`model.py`; also the `binding_np0` output). Every pinned row now has margin ≤ 0.92 MW, the
same as §D9. `fit` warns if a published μ ≥ `MU_NOISE` ever sits on a row with margin > τ
(none in the period).
- **Baseline (6 116 QHs):** NPs and hub flows unchanged (≤ 3e-9 MW). Prices changed in 562 QHs
  (SE4 520, SE3 337), by at most 0.70 €/MWh (SE4). Most moved closer to observed (SE4 mean |err|
  0.129 → 0.125); 13 got worse by > 0.05 €/MWh (max 0.18).
- **300 expensive QHs (§K2 set):**
  - mean dSE4 at +0.5/1/2/3 GW: −11.3/−25.5/−52.4/−86.8 → −10.5/−25.0/−50.5/−83.2;
  - mean dSE3: −4.0/−9.2/−20.7/−36.7 → −4.0/−9.3/−21.2/−37.9;
  - MW to spread ≤ 10, p10/p50/p90: 868/3 511/6 008 → 889/3 755/6 120;
  - expensive QHs removed at +1/2/3 GW: 13/24/40 % → 12/23/37 %;
  - 15 of 300 QHs move by > 1 €/MWh at +3 GW.
- **Files:** `data/micro-euphemia/validation_15b-dr-r3mu_{baseline,step5cmp}.pqt` and
  `noise_mu_pins_removed.pqt`. Batch = `clear_qh` on 1 200 points (40 affected + 20 random QHs):
  prices within 1.4e-7, 0 status mismatches.
- sim-mm outputs are post-fix since the 2026-12-17 overnight re-run (commit e0bc06e: 126 parks,
  K = 100 `central_combined` and `central_combined_barseback`, K = 20 neighbour bands; page
  figures in `research/15d-comparison.md`, dated note at the top). That run cleared 12.3 M points
  per central run in 2 h 38 min – 2 h 55 min at `-j 16` (about 1 170–1 300 points/s).

Earlier sections (§1–§J) record how the model got here. Superseded parts are marked.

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

> **Superseded by §I (round 1):** absorb-only and fixed values are replaced by two-sided
> price-responsive neighbours and far-zone nodes; the external gate becomes a wedge. Kept as
> options (`neighbour_response="fixed"`, `resp_two_sided=False`, `ext_gap="cap"`).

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
9. **Rows that carry μ > `MU_NOISE` (1e-6; see the shadow-price note under "Current model") are made exactly binding** (margin set to 0 in the LP; moves RAM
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

*Implementation v1 defaults. Two have since changed (updated 2026-12-17 to match `model.py`):
`hvdc_gate_tol` and `hourly_blocks`, below. Parameters added later (responsive neighbours,
`ext_gap`, `link_caps`, `add_bid_eur_mwh`, `extra_supply`, …) are in "Current model" and §H–K.*

| parameter | default | meaning |
|---|---|---|
| `clear_qh(curves=…, variant=…, dr=…)` | "auto", "curves", True | "auto" = 15B where the files cover the QH (else stand-in); `variant` = 15B file (`curves_slope_x0.5` …); `dr` = 15B price-responsive demand |
| `cap_mw` (`clear_qh(cap=…)`) | ∞ | absorption cap per absorber and per external hub; {∞, 1000, 250, 0} |
| `eps` | 1e-3 €/MWh/MW | tie-break cost |
| `delta_mw` | 1 | finite-difference step of the price rule |
| `gate_tol` | 1 €/MWh | external export gate |
| `hvdc_gate_tol` | 0.1 €/MWh (v1: 5e-4) | HVDC gate: a direction closes if its NP0 gain exceeds this, else a wedge |
| `hourly_blocks` | "free" (v1: "fixed") | "free": Konti-Skan + SwePol re-clear per QH (central, sign-off pending); "fixed" = at NP0, a sensitivity |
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

> **Superseded for the central case by §I.** §F is the round-0 "fixed" model. Its baseline
> exactness is a consistency check (review-1 M1), not a validation of the counterfactual.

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

> **Superseded by §I.** Absorb-only declining values cannot move SE3 (review-1 H1).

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

## Batch engine (batch builder, 2026-12-17; `micro_euphemia/batch.py`, CLI `micro-euphemia-batch`)

For 15D's ~18 M (QH, a_SE3, a_SE4) points. Same numbers as `clear_qh` (prices to solver
noise), 3–5× fewer core-seconds per point (3× with the responsive default).

**Method (parametric RHS/bounds, critical-region cache).** Per QH, the LP depends on
a = (a_SE3, a_SE4) only through bounds that are affine in a. `LPMatrices.param_bounds`
lists them as (kind, index, zone, d_lo, d_hi): the balance-row RHS (−1) and, with
curtailable added wind, the column `curt[z]` with ub = a_z. As in `QHModel._set_added`, a
column's upper bound is clamped to ≥ its lower bound (a < 0 means no curtailment). If the
field is missing or empty, the engine falls back to `bal_rows`/`bal_base`. Costs never
change, so an optimal basis stays dual feasible for every a, and is optimal wherever it is
primal feasible. In that region:
- basic values are affine: z_B(a) = z_B(a*) + B⁻¹R·(a − a*), with R = −M_N·dz_N/da and
  M = [A, −I];
- nonbasics on a moving bound move with it;
- the optimal cost is affine: C(a) = C(a*) + c·dz/da.

The region is the polygon {a : G a ≤ h}, built from the bounds of the basic variables, plus
lo(a) ≤ hi(a) and the clamp piece of each parametric column. Halfplanes that hold on the
batch's bounding box are dropped, and are re-filtered if a later batch is wider.

Per QH, the engine collects every query a and the four price points a ± δe_z of the midpoint
rule (§C). It deduplicates them, solves an unresolved point with HiGHS (warm, `_set_added`
+ `_run`, with the same solver fallbacks), and reads the basis:
- `getBasicVariables`;
- B⁻¹R via HiGHS' own factor (`getBasisSolve`, logical sign flipped). A residual check
  guards it, with a dense numpy fallback.

It then assigns all unresolved points that lie in the new region (vectorised) and repeats.
The basis key is the basic set + the bound each nonbasic sits at + the clamp piece. Without
the bound part, 20 % of solves were duplicates. A nonbasic parametric column that is fixed at
a* (lo = hi, e.g. `curt` at a = 0) gets its bound role from the sign of its reduced cost, so
the region stays dual feasible where the bounds open. Prices, left/right derivatives, NP,
hub NPs, spill and lol come from the affine maps.

**Fallback to the exact `clear_qh` path** (`QHModel.solve` + `prices`, flagged
`direct_solve`) is used when:
- the solution at a circulates on a lossy HVDC pair (the circulation guard changes bounds,
  so the plain LP is not what `clear_qh` solves);
- a region could not be built (solver failure).

The engine is generic over `lp_matrices`: extra columns or rows (linear/responsive
neighbours, far-zone nodes, curtailment) need no change.

**Exactness** (`$TMPDIR` script; 150 QHs of the synthetic set; per QH the full ~3000-point
nested batch, then 10 batch points + 10 uniform-random points re-cleared with `clear_qh`;
3000 comparisons; specs default 15b-dr ×90 QH, cap 250, standin, 15b-supply, linear
neighbours ×15 each; model.py as of the core builder's review-1 working tree, curtailable
wind on):

| | p50 | p99 | max |
|---|---|---|---|
| price SE3 / SE4 (€/MWh) | 4e-10 / 5e-10 | 2e-6 / 2e-6 | 4.4e-4 / 1.1e-4 |
| left/right derivatives | | | ≤ 1.1e-3 (15b-supply; C noise ~1e-10 relative, divided by δ = 1 MW) |
| status mismatches | | | 0 |

- 74 of 3000 points (cap250 17, standin 20, default 36, supply 1) differ in NP or hub NPs by
  > 1e-3 MW (up to 650 MW of hub flow). All are alternative optima: the optimal cost is equal
  to ≤ 3e-6 €/h (checked by re-solving) and prices agree. Direct `clear_qh` is itself
  path-dependent there: at 12 of 25 checked points a cold solve and a warm solve after another
  point return different flows. Treat flows at dual-degenerate points as one optimum of
  several, whichever engine computes them.
- An earlier round on the pre-review model (120 QHs, 2400 points) gave the same picture
  (prices ≤ 4e-5).
- Tests: `tools/micro-euphemia/tests/test_batch.py`. It covers the default, cap 250, standin,
  linear, responsive and must-run (`add_bid_eur_mwh=None`) specs, plus a custom LP with
  emulated curtailable wind for the column-bound path and the a < 0 clamp, engine reuse, and
  the CLI with 1 and 2 spawn workers.

**Throughput** (synthetic 200 QH × 10 pct × 300 draws = 600 k points; nested monotone
build orders, 100 SE3 + 60 SE4 parks, a_SE3 ≤ 5.5 GW, a_SE4 ≤ 3.8 GW; 16 workers on the
i7-1260P, 4P+8E cores = 16 threads). The machine was shared: load average 10–20 from other
jobs.

| run | wall | points/s | regions (HiGHS solves) | direct-path points |
|---|---|---|---|---|
| pre-review model, day-grouped tasks | 92 s | 6 540 | 104 k | 0 |
| review-1 model (curtailment, HVDC wedge) | 199 s | 3 010 | 102 k | 9 151 (1.5 %, circulation) |
| **responsive default** (resp_e calibrated), 64 QH = 192 k points, Morton order | 178 s | 1 080 | 101 k | 7 836 (4.1 %) |
| same, 8 workers | 235 s | 816 | | |

- **Responsive default** (core builder, after this section was first written). It adds
  ~1800 segment columns (LP 151 × ~3700), and every 50 MW segment boundary is a facet of
  C(a). So a QH needs ~1500 regions per ~3000 points (0.5 solves per point, against 0.17
  before).
- Exactness re-checked on it (60 QHs, 1200 comparisons): prices max 4.4e-7 €/MWh (p99 2e-8),
  derivatives ≤ 4.3e-7, no NP/hub differences > 1e-3 MW, 0 status mismatches.
- Single process: 0.8–1.3 ms per HiGHS solve, ~1–2.4 ms per point in total, against ~3.4 ms
  (12-process pool: 34 ms) for `clear_qh`, so about 3× fewer core-seconds.
- In the 16-worker pool a solve costs ~7 ms (P/E cores, memory bandwidth, other jobs), so
  wall time scales poorly beyond 8 workers on this laptop.
- **Extrapolated for 18 M points on this 16-thread machine with the responsive default:
  ≈ 4.6 h** (direct `clear_qh`: ≈ 14 h on 12 processes). For the earlier fixed-neighbour
  default: 46 min to 1.7 h.
- Solve order: a Morton (Z-order) curve on a 16 MW grid keeps warm starts local, 10–30 %
  faster than ordering by a_SE3 + a_SE4 (`ME_BATCH_ORDER=sum` restores that order).
- Biggest remaining levers:
  - circulating points (4 % here, each ~6 full solves, ≈ 25–30 % of the solve time). They
    could be cached as their own engine per circulation-fix pattern;
  - new regions are found by a full HiGHS re-solve, where a numpy dual-simplex pivot across
    the violated facet would do.
- Memory: parent RSS 1.1 GB for 600 k points. Output is streamed per QH to a zstd parquet
  (33 MB per 600 k rows, so ~1 GB for 18 M). The input stays in memory (~0.7 GB at 18 M rows).

**How to run**

```
UV_CACHE_DIR=$TMPDIR/uv-cache uv run --package micro-euphemia micro-euphemia-batch \
    in.pqt out.pqt -j 16 [--curves auto|15b|standin] [--variant curves] [--no-dr] \
    [--cap 250] [--param neighbour_response=responsive --param add_bid_eur_mwh=-2] \
    [--qh-per-task 24] [--limit-qh N]
```

(or `python -m micro_euphemia.batch`; use `uv run --no-sync` if a relock would need the
network.)
- Input: `ts_utc` (QH start, UTC; naive = UTC), `added_mw_se3`, `added_mw_se4`, any other
  columns (draw, pct, …), which are copied through.
- Output: input columns + `price_{se3,se4}_eur_mwh`, `price_{left,right}_{se3,se4}_eur_mwh`,
  `net_position_{se3,se4}_mw`, `np_<hub>_mw` for `api.HUBS_OF_INTEREST` (SWL flow SE3→SE4 =
  −`np_se3_swl_mw`), `spill_/lol_{se3,se4}_mw` with > 1 MW flags, `near_floor_{se3,se4}`
  (price ≤ lowest supply step + 0.5, as in validate.py), `direct_solve`, `status` (as
  `clear_qh`), `curve_source`.
- Rows are written grouped by QH, not in input order.
- Workers use the spawn context. BLAS/OMP/polars threads are pinned to 1: with default
  OpenBLAS threading a 130×130 solve took 145 ms under contention instead of 0.3 ms. Tasks are
  ≤ 24 QHs of one CET day, so each worker parses a JAO day file once per task; this took
  throughput from 4.1 k to 6.5 k points/s.
- Python API: `batch.clear_points(ts, a3, a4, **clear_qh options)`, and `batch.QHEngine` for
  reuse across batches.

**Known limits**
- Exact up to the region feasibility tolerance (`--feas-tol`, 1e-7 MW) and HiGHS' own
  tolerances. Flows at dual-degenerate points are one of several optima (above).
- Circulating points cost a full direct clear (~6 solves). They are 1.5–4 % of points under
  the HVDC wedge default.
- Speed depends on region size. The responsive neighbour segments triple the regions per
  point compared with fixed neighbours, and finer segments would add more.
- The pyproject script entry needs a re-sync to appear in `.venv/bin`; until then use
  `python -m micro_euphemia.batch`.

---

## I. Round 1 (review-15c-1): responsive neighbours, far zones, curtailable wind — new central

### I1. What changed (code: `model.py`, `api.py`, `respcal.py`, `targets.py`, `validate.py`)

| review item | change |
|---|---|
| H1 absorb-only biases SE3 up, μ ≈ 1e5 | `neighbour_response="responsive"` (new default). Every Nordic non-free zone is two-sided: it absorbs at P̂ − x/e_g and injects at P̂ + x/e_g, in 50 MW segments to 3 GW, then a flat tail. Segments are centred on the dual-consistent hub price P̂, so NP0 stays optimal. Absorb-only is `resp_two_sided=False`; `"fixed"` and `"linear"` remain options. |
| H2 flat values, far zones counted several times | One **far node per external zone** (DE_LU, NL, LT, PL, EE) with one two-sided response curve (`FAR`/`FSEG` rows, column X_z = extra absorption). All its hubs feed it through directed import/export arcs with the link loss: export x delivers (1−ℓ)x to the far node, and importing x takes x/(1−ℓ) from it. DE is fed by BC, KO, DK1_DE and NK; NL by ND and CO. |
| M5 external gate | The on/off gate is replaced by **link capacities plus the far-node response**. The Nordic side is capped by the FB allocation/PTC rows. The NP0 hub-vs-far price gap (an ATC-line rent, or a Core/Baltic constraint outside the Nordic domain) is kept as a **price wedge** on the arc (`ext_gap="wedge"`, central). Flow responds once the far price moves past the wedge. `ext_gap="cap"` closes a direction when the gap > 1 € (the v0 gate, a sensitivity). |
| H3 −500 € prices | Added wind is **curtailable**: column `curt[z]` ∈ [0, a_z], bid `add_bid_eur_mwh` = −2 € (matching 15B's wind block; 0 as a sensitivity, `None` = must-run). Curtailed MW are reported. Spill/LOL remain last-resort guards, flagged in `spill_flag_*`. The a-dependent bound is listed in `LPMatrices.param_bounds` (batch builder's interface): columns are clamped at hi ≥ lo, so a < 0 means no curtailment. |
| M2 HVDC gate | `hvdc_gate_tol` = 0.1 €/MWh. A direction is closed only if its KKT gain > 0.1 €. A smaller gain (price rounding) becomes a wedge cost on that column, so NP0 is still exactly optimal. The same rule applies to external arcs under `ext_gap="cap"`. |
| M3 | Published PTDFs kept. `clear_qh` returns `max_fb_dual` and `dual_flag` (any FB row dual > 1e4). |
| M1/M4 | Calibration by simulated method of moments on Oct–Nov, December held out; symmetric ±300 MW secants; data targets from regressions that are like-for-like with DA clearing (§I2). |
| L1 | `clear_qh(cap=None)`: prm's cap is overridden only when cap is given (tested). |
| L2 | `load_day` cache 8 → 96 days. Validation samples are time-sorted. Batch engine: group by CET day. |
| L3 | 2026-11-06 (CET): 32 QHs, a spanning-backup domain with no JAO net positions → `status = "no_fb_data"`. **15D rule (proposal):** exclude them from data/sim-mm and report the count; they are 0.5 % of the period. The alternative is to reuse the same-hour domain of 11-05 with NP0 from Nord Pool flows (not implemented). |

**Response groups** (elasticity e_g in MW per €/MWh):
- **hydro** = SE1, SE2, NO1–NO5, FI. Reservoir hydro reschedules against price. FI is coupled to SE1 through the RAC/Fenno-Skan rows and is too small a separate signal to identify.
- **dk** = DK1, DK2. Small thermal+wind zones whose response is mostly transit to DE (that transit is the far node, so it is not counted twice).
- **cont** = DE_LU, NL. Deep markets; NL is mostly coupled to DE.
- **small** = LT, EE, PL. Shallow, or behind the fixed SwePol block.

The ordering e_cont ≥ e_dk ≥ e_small is imposed in the parametrisation.

### I2. Calibration targets: which data, and why the review-5 / 15B numbers are attenuated

`targets.py` regresses prices, NPs and the JAO flow split on metered SE4 (and SE3) wind, Q4
2026, with day + hour FE. Controls: other-zone wind, DK1+DK2 wind, **DE wind and DE load**,
SE3/SE4 consumption. 95 % CIs from a day-block bootstrap (`targets_regression.csv`).

`--iv` instruments metered SE4 wind with the **forecast-based SE4 wind proxy** (review-5,
`q4_2026.pqt se4_wind_proxy_cf`; first-stage partial R² 0.48–0.55; `targets_regression_iv.csv`).
DA net positions clear on forecasts, so OLS on metered wind is attenuated by the forecast
error.

Per MW of SE4 wind:

| outcome | OLS Oct–Nov | IV Oct–Nov [95 % CI] | OLS Dec | IV Dec | (A) c13 lag24 pooled | (B) review-5 B2 |
|---|---|---|---|---|---|---|
| NP_SE4 | +0.69 | **+0.86** [0.71, 1.00] | +0.80 | +0.84 | — (15B: 0.63–0.81, OLS) | +0.70 |
| SE4 €/MWh | −0.029 | −0.055 [−0.087, −0.021] | −0.006 | −0.001 | −0.016 [−0.037, 0.005] | −0.064 |
| SE3 | −0.015 | −0.034 [−0.070, −0.003] | −0.009 | +0.013 | −0.012 [−0.030, 0.006] | −0.035 |
| spread | −0.014 | −0.021 | +0.002 | −0.013 | −0.003 (c13_cons: −0.0105) | −0.0285 |
| DK2 / DE price | −0.020 / −0.018 | −0.032 / **−0.028** | | | | |
| Kontek export | +0.28 | +0.48 | +0.82 | +1.13 | | |
| Öresund SE4→DK2 | +0.17 | +0.25 | +0.30 | +0.46 | | |
| SWL SE3→SE4 | +0.10 | +0.07 | +0.16 | −0.09 | | |
| Baltic Cable export | +0.03 | +0.04 | +0.10 | +0.11 | | |
| NordBalt export | +0.09 | +0.06 | −0.12 | −0.02 | | |
| SE3 own wind → SE3 | | | | | −0.019 [−0.028, −0.012] (c13:se3_wind) | (15B −0.024) |

Two readings:
1. **The NP response target of 0.63–0.81 is attenuated.** Corrected for forecast error it is
   about 0.86, which is where the model naturally sits (0.93–0.98).
2. **The large price responses (B2, and the IV prices) are weather-confounded.** Even the IV
   gives DE −0.028 €/MWh per MW of SE4 wind, which is not causal for a 58 GW market: the SE4
   wind forecast co-moves with North-German/Danish weather beyond the DE-wind control. The step
   13a/14 controlled set (A) is the more credible price target.

### I3. Calibration results (`respcal.py`; 200 Oct–Nov QHs; `validation_resp_calibration_<set>.json`)

| set | targets | prior | e_hydro / e_dk / e_cont / e_small | loss | in-sample NP / SE4 / SE3 / SE3-own / spread |
|---|---|---|---|---|---|
| A | c13 (lag24) prices + NP 0.72 | no | 943 / 1.9 / 7.4 / 0.57 | 6.5 | 0.93 / −0.035 / −0.013 / −0.020 / −0.022 |
| B | review-5 B2 + SE3-own −0.024 | no | 390 / 0.02 / 0.10 / 0.01 | 2.4 | 0.87 / −0.066 / −0.017 / −0.026 / −0.050 |
| C | IV + SE3-own c13 | no | 2138 / 0.03 / 0.21 / 0.01 | 0.5 | 0.89 / −0.057 / −0.013 / −0.020 / −0.044 |
| Cp | as C | yes | 161 / 41 / 459 / 12 | 3.4 + 0.4 | 0.97 / −0.015 / −0.006 / −0.013 / −0.008 |
| **Dp (central)** | A's prices + IV NP 0.86 | yes | **175 / 41 / 479 / 14** | 1.4 + 0.2 | 0.97 / −0.015 / −0.006 / −0.013 / −0.009 |

**Prior** (`--prior`): a weak log-normal on each e_g, sd = ln 4. Centres: cont 500 (DE-LU
merit order ~1–3 €/MWh per GW), dk 50, small 20, hydro 300.

**Unpenalised fits are degenerate.**
- A, B and C each fit their NP or price targets by making DE/DK/the small zones almost
  inelastic (e_cont 0.1–7 MW/€, i.e. DE moving 0.14–10 €/MWh per **MW**) and loading
  everything onto Nordic hydro.
- No physical market behaves like this. The 0.63–0.81 NP target cannot be reached otherwise:
  through the FB network, SE3's curve plus the hydro neighbours are far more elastic than SE4's
  own ~2 MW/€.

**Central = Dp.** It sits near the plausible prior and fits A's controlled price moments within
one CI half-width:

| | SE4 | SE3 | SE3-own | spread |
|---|---|---|---|---|
| model, lag24 QHs | −0.015 | −0.006 | −0.013 | −0.009 |
| set A target | −0.016 | −0.012 | −0.019 | c13_cons −0.0105 |

The model's NP of 0.97 is within the IV CI of 0.71–1.00.

**December hold-out** (200 QHs, not used):

| | NP | SE4 | SE3 | spread |
|---|---|---|---|---|
| model | 0.98 | −0.008 | −0.005 | −0.004 |
| December data, OLS | 0.80 | −0.006 | −0.009 | +0.002 |
| December data, IV | 0.84 | −0.001 | +0.013 | −0.013 |

December's weaker price response is reproduced.

**Flow split** (Oct–Nov, model vs OLS / IV):

| | model | OLS | IV |
|---|---|---|---|
| Öresund | +0.36 | +0.17 | +0.25 |
| Kontek export | +0.17 | +0.28 | +0.48 |
| Baltic Cable export | +0.32 | +0.03 | +0.04 |
| NordBalt export | +0.07 | +0.09 | +0.06 |
| SWL | −0.02 | +0.10 | +0.07 |

The model sends too much over Baltic Cable and too little over Kontek. With `ext_gap="cap"`:
Baltic Cable +0.12, Kontek +0.11, Öresund +0.43. The data (Kontek ≫ BC) fit neither
treatment. Per-link gap treatment (cap for BC, whose hub price departs from DE beyond the loss
band because of Core AHC; wedge for KO) is a candidate for round 2.

**Gates with two-sided neighbours** (100 QHs, Cp):

| | NP | SE4 | SE3 |
|---|---|---|---|
| default (close > 0.1 €, wedge below) | 0.978 | −0.0111 | −0.0047 |
| wedge-all (no HVDC closures) | 0.979 | −0.0107 | −0.0045 |

**The HVDC gate no longer matters** for responses. It is kept because it is harmless, and it
documents real ATC-line rents (mean 2.5 closures per QH, mostly the SWL/SB ATC rent).
`validation_resp_gate_check.csv`.

### I4. Validation of the new central (15b-dr curves; `validation_15b-dr-resp*_*.pqt`, round-1 block of `validation_summary.md`)

**Baseline** (6116 QHs): prices +0.10 / +0.12 €/MWh mean (max 0.77 / 0.66). These are the
step grid of 15B. NPs, every hub flow and all absorbers/far nodes are exact (max 3 MW, 1e-9
typical). No FB row dual > 1e4 in any QH; there were none at +200 … +3000 MW either, against
1e5 at 12-04 in round 0. Runtime 0.16 s per new QH; re-solves take ms.

**Fact QHs** (SE3 / SE4 €/MWh at added SE4 0 / 1 GW / 2 GW / 3 GW):

| QH | central | round-0 "fixed" |
|---|---|---|
| 12-04 15:45 | 408/746, 395/721, 359/621, 341/576 | 409/748, 450/640, 463/632, 374/445 |
| 11-09 16:15 | 434/680, 433/679, 409/640, 363/572 | 435/683, 510/640, 455/604, 380/585 |
| 11-10 07:30 | 384/595, 375/581, 332/513, 294/460 | 385/597, 385/569, 385/485, 372/464 |

- SE3 now falls with SE4 wind at every fact QH.
- The binding rows at 0 are unchanged (Hemsjö, SNITT_3, CL3/CL7, Namsos–Ogndal).
- At 11-09, SE4 barely moves up to +1 GW. Kontek carries 645 MW to DE (e_cont 479 MW/€, so DE
  falls about 1.3 €), and the 27 € ATC-line rent between the SE4-side hub and DE is kept as a
  wedge.

**Response** (300 random QHs, added SE4 / SE3 in steps to 3 GW):

| | central | e×0.5 | e×2 | ext "cap" | set-B e | round-0 fixed |
|---|---|---|---|---|---|---|
| own price rises (steps) | 0 | 0 | 0 | — | — | 13 (≤ 4e-5, numerical) |
| QHs where SE3 rises with SE4 MW at some step | 57 | — | — | — | — | 231 |
| SE3 rises > 1 € at +1 GW (of 300) | **6** | 8 | 6 | 11 | 12 | 93 |
| peak QHs (SE4 > 300 €, n = 45): SE3 rises > 1 € at +1 GW | **0** | 0 | 0 | 0 | 1 | 16 |
| mean SE3 change at +1 / +2 GW (€/MWh) | −6.2 / −19.5 | −8.4 / −23.5 | −4.7 / −16.5 | −8.7 / −21.7 | −16.7 / −36.0 | −0.6 / −9.5 |
| dNP_SE4/da 0→200 | 0.98 | 0.97 | 0.99 | 0.95 | 0.88 | 0.89 |
| SE4 ≤ 0 at +1 / 2 / 3 GW SE4 | 1.3 / 3.0 / 7.7 % | 2.0 / 4.0 / 8.7 % | 1.3 / 2.0 / 6.0 % | 1.3 / 4.0 / 8.0 % | 2.3 / 4.7 / 11 % | 6.7 / 10.0 / 13.7 % |
| added SE4 wind curtailed (> 1 MW) at +2 / +3 GW | 1.3 / 3.0 % (mean 12 / 34 MW) | 1.0 / 2.3 % | 0 / 3.3 % | 1.3 / 3.7 % | 2.3 / 6.3 % | (spilled at −500: 4.7 / 7.7 %) |
| SE3 ≤ 0 at +1 / 2 / 3 GW **SE3** | 4.7 / 8.0 / 10.7 % | | | | | 7.7 / 15.0 / 19.7 % |

No spill at −500 occurs in any responsive run.

**Step-5 / β comparison** (300 expensive QHs; MW of added SE4 to reach the target):

| | p10 / p50 / p90 to spread ≤ 10 | p50 to SE4 ≤ SE3 + 1 | implied (spread−10)/MW, median | corr with β-14 MW |
|---|---|---|---|---|
| **central** | 1309 / **3281** / 5322 | 3740 | 0.022 | 0.21 |
| e×0.5 / e×2 | 1270 / 3154 / 5195; 1445 / 3369 / 5420 | | 0.023 / 0.020 | |
| ext "cap" | 820 / 3135 / 5273 | | 0.023 | |
| set-B elasticities | 820 / 2686 / 4414 | | 0.028 | 0.30 |
| round-0 fixed | 469 / 2500 / 5156 | 3350 | 0.028 | 0.19 |
| step-5 `headroom_mw` | 300 / 300 / 2032 | | | |
| step-14 β: (spread−10)/0.011 | 1535 / 6423 / 11049 | | 0.011 | |

The central needs about half the β-14 MW. Its implied β of 0.022 lies between β-14 (0.011)
and review-5 (0.0285). The two disagree QH by QH (corr 0.2).

**15B curve slope ×0.5 / ×2** (baseline + fact QHs): baseline errors unchanged (≤ 0.8 €).
Fact-QH responses change by less than 2 €/MWh at +1 GW and less than 10 € at +2 GW. The
network/neighbour treatment, not SE3/SE4's own curves, sets the response.

### I5. Remaining limitations (round 1)

1. **Flow split.** Too much over Baltic Cable (+0.32 vs data +0.03) and too little over
   Kontek (+0.17 vs +0.28 / +0.48). The probable cause is BC's hub-vs-DE gap, a Core-side
   constraint that `wedge` treats as a price wedge. Per-link `ext_gap` is the round-2
   candidate.
2. **The price targets are confounded.** Only the step-13a controlled set is credible, and its
   CIs are wide. The calibration is therefore prior-dominated for e_dk / e_small. e×0.5 / e×2
   is the reported neighbour band; it moves the headline less than ±5 %.
3. **NP response.** The model gives 0.97–0.98, against data 0.86 (IV) / 0.69–0.80 (OLS). It
   exports a little too much at the margin. Forcing 0.72 needs implausible near-inelastic
   continental zones (sets A, B and C unpenalised).
4. **Single QH, no ramping.** KS/SP stay fixed at NP0 (hourly blocks); other ramping is not
   modelled. HVDC gate closures (2.5 per QH) are almost all ATC-line rents on SWL/SB, and
   removing them changes nothing (§I3).
5. **Wedges.** An NP0 price gap on an external arc persists in the counterfactual (`wedge`).
   `cap` (close) is the alternative and gives similar headline numbers.

---

## J. Round 2 (review-15c-2): link realism, KS/SP free, assumed elasticities, batch — current central

### J1. Changes (code: `model.py`, `links.py` (new), `respcal.py`, `validate.py`, `batch.py`, `api.py`)

| review item | change | evidence |
|---|---|---|
| H1 KS/SP fixed | **`hourly_blocks="free"` (central).** Konti-Skan and SwePol re-clear per QH. QPRE freezes them only *within* the hour, and the added wind persists over all four QHs, so the hourly level moves. A joint 4-QH solve would break the 2-parameter batch engine. `"fixed"` = named sensitivity, reported side by side (J3). **NEEDS SIGN-OFF (lieutenant).** | fb-conventions §5; review-2 H1 |
| H2 wedge on stuck links | **`ext_gap="stuck"` (central).** An NP0 hub-vs-far gap ≤ `ext_wedge_max` = 2 €/MWh (loss/rounding band) stays a wedge. A larger gap closes that direction **if the Nordic allocation rows have slack** > 10 MW, because the link was then capped outside the Nordic file. Otherwise the gap stays a wedge (the Nordic rows bind anyway). Closing closes both columns that move NP_h that way (more export ≡ less import), so the LP cannot run import and export together. `"wedge"` (round 1) and `"cap"` (close if gap > 1 €) are sensitivities. | 200 QHs: extra export closed SwePol 42 %, Kontek 28 %, DK1–DE 27 %, Baltic Cable 25 %, NordLink 14 %, NorNed 8 %; wedges (gap ≤ 2 €) mostly NordLink, NordBalt, Estlink |
| H2 caps | **`link_caps="realised"`.** Per-direction cap = the maximum observed hub NP over the period (`links.py`). Binding cases: Baltic Cable import 420 / export 431 MW (the FB rows allow 600/615), SwePol 490/490, NorNed 599/619, Estlink import 267. The rest equal the FB limits. **Outage rule:** a link with \|NP\| < 1 MW for ≥ 24 h (96 consecutive QHs) is out for those QHs, external and internal alike. | NorNed 10-16 22:00 – 11-18 22:45 UTC (3 140 QH) and 12-01 – 12-04; COBRA 10-26 – 10-30; Storebælt 10-30 – 11-01; SwePol 11-14/15 and 11-20 – 11-22; SWL (already RAM 0). In the 200-QH sample NorNed is out in 66 % of QHs, COBRA 10 %. |
| M7 | **`resp_depth_scale`**: e_z = e_group × depth_z / mean group depth (`DEPTH_GW`), for Nordic and far zones. NO5 (2.0 GW) responds at 57 % of the hydro mean; FI (9.5) at 270 %; DE-LU vs NL 1.63 / 0.37 of the continental mean. | review-2 M7 |
| M1/M3 | **Elasticities are labelled assumptions.** e_dk / e_cont fitted to the Oct–Nov **flow split** (set F: Kontek +0.285, Öresund +0.174, Baltic Cable +0.026 per MW, OLS). Hydro and small stay at the depth prior. Result e = hydro 174.9, **dk 21.7, cont 446.2**, small 14.0 (group means). | J2 |
| M6 | The NP moment is dropped from the calibration. dNP/da is set by 15B's SE4 curve (0.94 model vs IV 0.86, OLS 0.69). | |
| L4 + circulation | **Circulation:** two gate artefacts and genuine negative-price burning. (i) Closing a direction now closes its equivalent column. In round 1, "less a→b" closed but "start b→a" stayed open, so the LP emulated the reduction by circulating (Storebælt at 120–145 €). (ii) Starting the opposite direction of a *lossy* link costs `circ_cost` = 0.15 €/MWh (both directions when idle). With prices ≥ −2 (floor / curtailment bid), burning on a loop pays ≤ ℓ·(\|P_a\|+\|P_b\|) ≤ 0.12. The guard now covers external arcs too. | Circulating points: 4.1 % → **0.25 %** (800-point sample); batch 32 of 192 000 (0.02 %) |
| H3 tie | Curtailing added wind costs ε more than backing down 15B's existing −2 €/MWh block, so `curtailed_mw_*` is unique (was an exact tie and an alternative optimum). | batch vs clear_qh curtailment diff 3 770 MW → 1e-10 |
| L1/L2 batch | `clear_points(cap=None)` and CLI `--cap` default None, so `--param cap_mw=…` is honoured. New output columns: `curtailed_mw_se3/se4`, `far_absorbed_<de_lu,nl,lt,pl,ee>_mw`, `nordic_absorbed_total_mw`, `max_fb_dual`, `dual_flag`. The dual is constant on a region (same basis) and stored per region. | tests |
| M5 | Validation reports how often SE4 rises > 1 € when +2 GW of SE3 is added on top of +1 / +2 GW of SE4. A per-point batch flag would need extra solves per point, so it is not in the batch output (15D can difference two batch runs). | J3 |

### J2. Elasticities: what the data can and cannot say (`validation_resp_calibration_Fp_dk-cont.json`, `FIVp_dk-cont.json`)

The flow split **does not identify e_dk / e_cont either.** Across the explored range (e_dk 7 → 135, e_cont 144 → 1 590):
- Kontek export moves only 0.12–0.16 per MW;
- Baltic Cable moves 0.11–0.13;
- Öresund moves 0.33 → 0.50, falling with smaller e_dk.

Set F ends at e_dk 21.7, e_cont 446, with a data loss only about 0.3 below the prior centre. FIV (IV flows) stays at the prior.

The flow mismatch is **structural**. Power reaches DE through Øresund/DK2 and Baltic Cable more than through Kontek, because route choice is a near-tie (review-2 M4). Per-link flows are therefore **indicative only** in 15D.

| per MW of SE4 wind | central model Oct–Nov | data Oct–Nov OLS [95 % CI] | model Dec | data Dec OLS [95 % CI] |
|---|---|---|---|---|
| Kontek export | 0.155 | 0.285 [−0.01, 0.45] ✓ | 0.140 | 0.82 [0.33, 1.05] ✗ |
| Öresund SE4→DK2 | 0.379 | 0.174 [0.00, 0.29] ✗ | 0.298 | 0.30 ✓ |
| Baltic Cable export | 0.125 | 0.026 [−0.04, 0.11] ✗ (just) | 0.087 | 0.10 [−0.00, 0.20] ✓ |
| NordBalt export | 0.048 | 0.092 | 0.031 | −0.12 |
| SWL SE3→SE4 | −0.022 | 0.102 | 0.090 | 0.16 |
| NP_SE4 | 0.944 | 0.69 (IV 0.86 [0.71, 1.00]) | 0.961 | 0.80 (IV 0.84) |
| SE4 price | −0.029 | −0.029 [−0.046, −0.009] ✓ | −0.019 | −0.006 [−0.067, 0.052] (uninformative) |
| SE3 price | −0.012 | −0.015 [−0.033, 0.002] ✓ | −0.010 | −0.009 |

Oct–Nov prices were *not* targets and now match the OLS point estimates. In Oct–Nov, inside the NorNed outage (133 QHs) Öresund is 0.42, outside (67 QHs) 0.29; Kontek 0.17 vs 0.12.

**Headline neighbour band (review-2 M1):** joint ×0.25 / ×4 on all four groups (outer), ×0.5 / ×2 (inner). The ×0.25 / ×4 band is about ±10 % on the median MW and ±30 % on the price drop at +1 GW. It is narrower than the KS/SP and wedge choices.

### J3. Validation of the round-2 central (`validation_15b-dr-r2*_*.pqt`; round-2 block of `validation_summary.md`)

**Baseline** (6 116 QHs):
- NPs, hub flows and neighbours exact (≤ 3 MW, typically 1e-10).
- Prices +0.12 / +0.16 €/MWh mean (max 0.84 / 0.77; 15B step grid).
- 0 QHs with an FB row dual > 1e4.
- 0.18 s per new QH.

**15D headline metrics** (300 expensive QHs, `headroom.pqt` expensive, seed 2; added SE4 only):

| spec | MW to spread ≤ 10, p10 / **p50** / p90 | mean dSE4 at +0.5 / 1 / 2 / 3 GW (€/MWh) | mean dSE3 at +1 / 3 GW | expensive QHs removed at +1 / 2 / 3 GW |
|---|---|---|---|---|
| **central (r2)** | 859 / **3 257** / 5 449 | −15.3 / **−30.7** / −65.0 / −102.0 | −12.2 / −45.2 | **13 / 28 / 46 %** |
| e ×0.25 | 635 / 2 876 / 5 254 | −23.1 / −40.5 / −78.5 / −117.6 | −17.1 / −53.9 | 15 / 34 / 52 % |
| e ×0.5 | 723 / 3 062 / 5 264 | −19.1 / −35.5 / −71.5 / −109.9 | −14.5 / −49.5 | 14 / 31 / 49 % |
| e ×2 | 977 / 3 379 / 5 674 | −12.1 / −26.6 / −57.9 / −93.9 | −10.2 / −40.8 | 11 / 26 / 44 % |
| e ×4 | 1 016 / 3 433 / 5 869 | −9.6 / −23.1 / −50.8 / −86.6 | −8.4 / −36.7 | 10 / 22 / 41 % |
| KS/SP fixed (round-1 rule) | 654 / 2 754 / 4 736 | −18.5 / −38.5 / −76.3 / −120.4 | −14.5 / −54.3 | 16 / 36 / 55 % |
| ext "cap" | 781 / 3 237 / 5 449 | −16.7 / −32.2 / −66.2 / −102.4 | −12.4 / −45.4 | 15 / 28 / 46 % |
| ext "wedge", no link caps (round-1 rule) | 1 660 / 3 823 / 5 820 | −5.5 / −14.3 / −44.5 / −82.6 | −7.6 / −36.5 | 2 / 16 / 36 % |
| round-1 central | 1 309 / 3 281 / 5 322 | — | — | 6 / 24 / 43 % (by MW) |
| step-14 β (spread−10)/0.011 | 1 535 / 6 423 / 11 049 | | | |

**Reading the table:**
- The wedge-vs-stuck choice (H2) is the largest single effect at +0.5–1 GW. The stuck rule doubles the SE4 drop at +1 GW (−14 → −31 €/MWh).
- KS/SP fixed vs free moves the median by 500 MW. This agrees in direction with the reviewer's H1.
- The elasticity band is moderate.
- Compared with step-14 β, the model removes expensive QHs with about half the MW.

**Response and flags** (300 random QHs):
- **Cross effect:** SE3 rises > 1 € at +1 GW of SE4 wind in 8 / 300 QHs, and in 0 of the 45 peak QHs. All variants: 4–10 / 300 and 0 / 45.
- **NP response:** dNP_SE4/da (0→200) is 0.94.
- **Floors:** SE4 ≤ 0 at +1 / 2 / 3 GW SE4 in 2.3 / 4.0 / 10.0 % of QHs. Added wind is curtailed (> 1 MW) at +3 GW in 2.3 %. No −500 spill.
- **M5:** SE4 rises > 1 € when +2 GW SE3 is added on top of +1 / +2 GW SE4 in 5.3 / 2.3 % of QHs (variants 0.7–5.3 %). It is FB-legitimate (shared CNEs) and is flagged, not "fixed".

**Fact QHs** (central; SE3 / SE4 at +0 / 1 / 2 / 3 GW):

| QH | SE3 / SE4 |
|---|---|
| 12-04 15:45 | 408/746, 393/714, 387/696, 322/526 |
| 11-09 16:15 | 434/681, 429/672, 410/642, 381/596 |
| 11-10 07:30 | 384/596, 368/570, 332/513, 285/449 |

### J4. Batch engine (now owned by the core builder)

- **Exactness** against `clear_qh` (1 200 points, 60 random QHs, a3 ≤ 5.5 GW, a4 ≤ 3.8 GW):
  - prices max 3.9e-7 €/MWh (p99 2e-8);
  - NPs 9e-10 MW; curtailment 1e-10; far-zone absorption 7e-10;
  - 0 status / dual-flag mismatches; 7 direct-path points.
- **Throughput:** 192 000 points (64 QHs × 100 draws × 30 build levels, 15D-like nested lines) in 191 s on 16 workers.
  - That is **1 003 points/s**, so about **5 h for 18 M points** on this laptop.
  - Lookups 928 k, regions/HiGHS solves 134 k (0.7 per point); direct path 32 (0.02 %, was 4 %).
  - The responsive segments create many small regions. Further speed would need a dual-simplex step between neighbouring regions (batch-builder note), not fewer circulation fallbacks.

### J5. Remaining limitations (round 2)

1. **KS/SP per QH** (sign-off). A joint 4-QH solve with ramp rows is the principled treatment, and it does not fit the 2-parameter engine. "Fixed" vs "free" is about ±500 MW on the median and about 8 € at +1 GW.
2. **Flow split** is wrong in detail: Öresund and Baltic Cable over, Kontek under in December. Flows are near-ties (M4), so per-link flows are not evidence. Prices in Oct–Nov match OLS.
3. **Elasticities are assumptions**, not identified by prices or flows. Report the ×0.25 / ×4 band.
4. **Realised caps are period maxima.** Direction-specific capacity reductions shorter than 24 h (other than full outages) are not detected. The ±7-day-window variant suggested by the reviewer is not implemented.
5. Single-QH ramping (review-2 M4): counterfactual flow steps between QHs can exceed HVDC ramp limits. Prices are robust to it, flows are not.

---

## K. Round 3 (review-15c-3): final fixes — current central

### K1. Changes

| item | change | effect / evidence |
|---|---|---|
| M3 | `ModelParams.resp_scale` multiplies every elasticity. Usable from the CLI: `--param resp_scale=0.25`. The batch CLI prints status counts and **exits 2** if any row is not `ok`/`no_fb_data`. | The ×0.25 / 1 / ×4 band was run through the CLI (300 expensive QHs × 5 points each): CLI = API to the cent, all rows ok, exit 0. A bad `--param` exits non-zero (test). |
| M2 | PL moved to the continental group. LT/EE form the "small" group with a floor of 14 MW per €/MWh. Per-zone values are in §"Current model". | Before: LT 2.8, EE 1.9 (NordBalt −400 MW moved LT by 143 €). Now: LT 16.8, EE 14.0; DE-LU 851, NL 192, PL 296. |
| M1 | Konti-Skan, Fenno-Skan and SwePol (`HOURLY_GATE_LINKS`): a direction closes only if its best-route NP0 gain exceeds the threshold in **all four QHs of the hour**. Otherwise the QH's gain is a wedge. All gates (internal and external) now act per **net direction**: both routes, e.g. "less a→b" and "start b→a", close together or carry the same wedge. Otherwise the LP routes around a wedge over the lossy reverse route; that made Konti-Skan circulate in 2.8 % of points in a first attempt. | Share of 200 QHs with the direction closed, per-QH → hour: KS SE3→DK1 54 → 41 %, FS SE3→FI 51 → 33 %, SwePol export 42 → 33 %, import 35 → 30 %. Circulation is back to 0.25 % (2/800 random points). |
| L1 | New output `displaced_floor_supply_mw_se3/se4`: 15B's existing supply at ≤ the added-wind bid (−2 €/MWh) that is backed down, plus curtailed added wind. | Batch = API (1e-10). |
| L2 | `link_caps="realised7d"` (central): per-direction realised maximum within ±7 days. The period maximum (`"realised"`) is the sensitivity. | Baltic Cable export cap p10/p50 216 / 431 MW; DK1–DE 2 500 / 3 479. |
| L3 | An idle run (≥ 24 h, \|NP\| < 1 MW) counts as an outage only if the zone-price gap is outside the loss band (+1 €) in ≥ 50 % of it. | Drops the Storebælt run (10-30/11-01; economic zero flow). NorNed, COBRA and SwePol stay out. SwePol idle runs < 24 h are **not** treated as out. Documented, not changed. |
| L4 | `max_fb_dual` documented as indicative (dual degeneracy). `dual_flag` is exact. | |
| M4 | §"Current model" rewritten for 15D: API/CLI, schema, flags and thresholds, the 11-06 rule, validated range, curtailment semantics, per-zone e, bands, runtime. | |

### K2. Headline validation (300 expensive QHs, `headroom.pqt` expensive, seed 2, added SE4 only; `validation_15b-dr-r3*_step5cmp.pqt`)

| spec | MW to spread ≤ 10, p10 / **p50** / p90 | mean dSE4 at +0.5 / 1 / 2 / 3 GW (€/MWh) | mean dSE3 at +0.5 / 1 / 2 / 3 GW | expensive QHs removed at +1 / 2 / 3 GW |
|---|---|---|---|---|
| **central (r3)** | 869 / **3 511** / 5 996 | −11.3 / **−25.5** / −52.4 / −86.8 | −4.0 / −9.2 / −20.7 / −36.7 | **13 / 24 / 40 %** |
| e ×0.25 | 703 / 3 247 / 5 596 | −18.0 / −34.8 / −67.9 / −103.0 | −7.1 / −13.6 / −28.7 / −45.8 | 15 / 28 / 48 % |
| e ×0.5 | 742 / 3 330 / 5 850 | −14.3 / −29.9 / −59.5 / −93.6 | −5.4 / −11.3 / −24.4 / −40.5 | 14 / 27 / 44 % |
| e ×2 | 986 / 3 623 / 6 182 | −9.0 / −22.1 / −47.2 / −81.8 | −3.0 / −7.5 / −18.0 / −33.9 | 10 / 21 / 38 % |
| e ×4 | 1 094 / 3 701 / 6 172 | −7.3 / −19.4 / −43.3 / −78.0 | −2.2 / −6.2 / −16.0 / −31.6 | 9 / 18 / 36 % |
| KS/SP fixed | 742 / 3 018 / 5 088 | −15.9 / −32.6 / −66.2 / −105.8 | −4.7 / −11.5 / −25.9 / −46.2 | 15 / 32 / 50 % |
| ext "cap" | 859 / 3 511 / 5 996 | −12.5 / −26.3 / −53.1 / −87.2 | −4.2 / −9.4 / −21.1 / −37.0 | 13 / 25 / 40 % |
| per-QH gate (round-2 rule) | 859 / 3 389 / 5 801 | −12.4 / −27.1 / −55.3 / −91.4 | | 13 / 25 / 43 % |
| period link caps | 889 / 3 530 / 6 162 | −11.1 / −24.9 / −50.7 / −83.7 | | 12 / 24 / 38 % |
| round-2 central | 859 / 3 257 / 5 449 | −15.3 / −30.7 / −65.0 / −102.0 | | 13 / 28 / 46 % |
| step-14 β (spread−10)/0.011 | 1 535 / 6 423 / 11 049 | | | |

As the reviewer predicted, M1 + M2 together soften the SE4 drop by about 15 %: −30.7 → −25.5 at
+1 GW, −102 → −87 at +3 GW. The elasticity band (×0.25 … ×4) spans −35 … −19 €/MWh at +1 GW and
3.2 – 3.7 GW for the median. KS/SP fixed and ext "cap" lie inside or at the edge of that band.

**Baseline** (6 116 QHs):
- NPs and hub flows exact (max 3 MW, typically 1e-10);
- prices +0.10 / +0.13 €/MWh (max 0.84 / 0.77, 15B step grid);
- 0 FB duals > 1e4; 0.17 s per QH.

**Fact QHs** (SE3 / SE4 at +0 / 1 / 2 / 3 GW SE4):

| QH | SE3 / SE4 |
|---|---|
| 12-04 15:45 | 408/746, 394/717, 390/704, 357/616 |
| 11-09 16:15 | 434/681, 429/672, 410/642, 385/604 |
| 11-10 07:30 | 384/596, 368/570, 332/513, 290/455 |

**Batch engine:**
- Exactness against `clear_qh` (1 200 points, 60 random QHs, a3 ≤ 5.5 GW, a4 ≤ 3.8 GW): prices max 2.4e-7 €/MWh; NP 6e-10; curtailment 2e-10; displaced supply 2e-10; far absorption 1e-9; 0 status / dual-flag mismatches; 6 direct-path points (0.5 %).
- Throughput is as in J4 (about 1 000 points/s on 16 workers, about 5 h for 18 M points). The changes in round 3 do not affect the region count.
