"""Welfare-maximising clearing LP for one QH: SE3 + SE4 free, the rest of the Nordic FB domain
around them at fixed (dual-fitted) values.  See research/15c-micro-euphemia.md section 3.

All hub net positions are written NP_h = NP0_h + Delta_h (JAO sign: + = injection into the
Nordic grid).  Columns (x) and rows of the LP (HiGHS minimises cost = -welfare):

columns
  Delta_h, 31 hubs           SE3/SE4 free; absorbers in [-cap, 0] (absorb-only);
                             internal/external hubs free (fixed by their link rows)
  q[z,s]   in [0, Q_s]       supply steps of SE3/SE4, cost c_s
  dr[z,j]  in [0, Qd_j]      price-responsive demand bids (15B), cost -b_j
  spill[z] >= 0              demand at the price floor (curtailment), cost -P_FLOOR
  lol[z]   >= 0              supply at the price cap (loss of load), cost P_CAP
  r[h]     in [0, imp0_h]    external hub h: import reduction, value min(p_x/(1-l), P^_h)
  e[h]     in [0, inf|0]     external hub h: extra export (gated), value min((1-l) p_x, P^_h)
  gp/gm[pair, dir]           internal HVDC flow change f_dir = f0_dir + gp - gm, gm <= f0_dir
absorber Delta_z (<= 0) has cost (v_z - eps), v_z = min(p_obs_z, P^_z): absorbing 1 MW is worth v_z.
eps (1e-3 EUR/MWh per MW) is charged on every MW of absorber/external/flow change: a
deterministic tie-break toward the observed point.

rows
  FB[k]     sum_h PTDF[k,h] Delta_h <= max(RAM_k - PTDF_k NP0, 0)   (0 if mu_k > 0)
  SUM[A]    sum_{h in A} Delta_h = 0, A in {Nordic, DK1}  (NP0 balances to <= 4e-5 MW)
            (each synchronous area balances on its own; DK1 <-> Nordic only via KS, SK, SB)
  BAL[z]    sum q - sum dr + lol - spill - Delta_z = D_fixed_z + NP0_z - added_z
            (only this RHS depends on added_mw; the LP is otherwise fixed per QH)
  EXT[h]    Delta_h + r_h + e_h = 0
  PAIR[a]   Delta_a + g_ab - (1-l) g_ba = 0     (g = gp - gm, change of directed flow)
  PAIR[b]   Delta_b - (1-l) g_ab + g_ba = 0
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import highspy
import numpy as np
from scipy.sparse import coo_matrix

from .curves import P_CAP, P_FLOOR, ZoneCurve
from .dualfit import DualFit, DualFitParams
from .links import is_out, realised_caps
from .fbdata import (ABSORBERS, AREA_MASK, AREAS, EXTERNAL, EXTERNAL_LOSS, FREE_ZONES, HOURLY_BLOCKS,
                     HUB_IDX, HUBS, INTERNAL_LOSS, INTERNAL_PAIRS, QH)


# Market-depth proxy (GW) per absorber / external hub for neighbour_response="linear".
# Sourced from repo data where available (Q4 2026 means): DK1 3.22, DK2 1.92 (data/market/dk.pqt
# load estimates), DE-LU 57.6 (data/market-history/q4_2026.pqt de_load_mw), Sweden 16.2 total
# (same file) minus SE3 10.2 / SE4 2.66 -> SE1 1.2, SE2 2.1 (split ASSUMED).  NO1..NO5 and FI:
# APPROXIMATE typical Q4 loads (no repo data): 4.5, 4.0, 3.0, 2.2, 2.0, 9.5.  PL 20, NL 13,
# LT 1.5, EE 1.0: approximate average loads.  External hubs use their far zone's depth.  Coupled
# zones share depth only loosely (DK2 and DE often clear together), so this is a scale proxy.
DEPTH_GW = {"SE1": 1.2, "SE2": 2.1, "NO1": 4.5, "NO2": 4.0, "NO3": 3.0, "NO4": 2.2, "NO5": 2.0,
            "FI": 9.5, "DK1": 3.22, "DK2": 1.92,
            "de_lu": 57.6, "pl": 20.0, "nl": 13.0, "lt": 1.5, "ee": 1.0}


# Response groups for neighbour_response="responsive" (round-1 review H1/H2).  Elasticity e_g in
# MW per EUR/MWh: a neighbour (Nordic zone or far zone) moves its net position by e_g MW per
# EUR/MWh of price change, i.e. its value per MW changes by 1/e_g EUR/MWh per MW.
#   hydro: SE1, SE2, NO1-NO5, FI -- reservoir hydro (and FI, mostly coupled to SE1/SE2 through
#          the RAC/Fenno-Skan rows) that re-schedules water against price: flexible, cheap
#   dk:    DK1, DK2 -- thermal + wind, small zones whose response is mostly transit to DE
#   cont:  DE_LU, NL, PL -- deep Core-coupled markets (PL moved here in round 3, review-3 M2:
#          with PL in "small", depth scaling made LT/EE near-rigid)
#   small: LT, EE -- shallow Baltic zones, coupled to each other and LV; e floored at
#          resp_min_e["small"] (14 MW per EUR/MWh, the round-1 group value) so neither is rigid
RESP_GROUP = {**{z: "hydro" for z in ("SE1", "SE2", "NO1", "NO2", "NO3", "NO4", "NO5", "FI")},
              "DK1": "dk", "DK2": "dk", "de_lu": "cont", "nl": "cont", "pl": "cont",
              "lt": "small", "ee": "small"}
HOURLY_GATE_LINKS = ("KS", "FS", "SE4_SP")   # gate/stuck decided on the hour (review-3 M1)
FAR_ZONES = ("de_lu", "nl", "lt", "pl", "ee")


def _e_zone(prm, z) -> float:
    """Elasticity (MW per EUR/MWh) of Nordic zone / far zone z: its group's value, scaled by the
    zone's depth relative to the group mean when prm.resp_depth_scale."""
    g = prm.resp_group[z]
    e = prm.resp_e[g]
    if prm.resp_depth_scale:
        members = [m for m, gg in prm.resp_group.items() if gg == g and m in prm.nr_depth_gw]
        mean = sum(prm.nr_depth_gw[m] for m in members) / len(members)
        e *= prm.nr_depth_gw[z] / mean
    e = max(e, prm.resp_min_e.get(g, 0.0))
    return e * prm.resp_scale


def _hour_min_gains(h, hour, prm, px, k) -> dict:
    """Min over the hour's QHs of each net direction's best NP0 gain (QH's own P_hat, this QH's
    far price).  A direction counts as capped for the hour only if that min > threshold."""
    i = HUB_IDX[h]
    out = {"export": np.inf, "import": np.inf}
    for q, f in hour:
        P = float(f.P[i])
        g_exp, g_imp = k * px - P, P - px / k
        out["export"] = min(out["export"], max(g_exp, -g_imp))
        out["import"] = min(out["import"], max(g_imp, -g_exp))
    return out


def _hour_min_pair_gains(a, b, ell, hour) -> dict:
    ia, ib = HUB_IDX[a], HUB_IDX[b]
    out = {"up": np.inf, "down": np.inf}
    for q, f in hour:
        Pa, Pb = float(f.P[ia]), float(f.P[ib])
        v_ab, v_ba = -Pa + (1 - ell) * Pb, -Pb + (1 - ell) * Pa
        out["up"] = min(out["up"], max(v_ab, -v_ba))
        out["down"] = min(out["down"], max(-v_ab, v_ba))
    return out


@dataclass
class ModelParams:
    cap_mw: float = math.inf          # absorption cap per absorber / external hub (MW)
    eps: float = 1e-3                 # tie-break cost per MW moved (EUR/MWh)
    delta_mw: float = 1.0             # price finite-difference step
    gate_tol: float = 1.0             # external export gate tolerance (EUR/MWh)
    hvdc_gate_tol: float = 0.1        # internal-pair KKT gain (EUR/MWh per MW) above which a
                                      # direction is closed; smaller gains become a wedge cost on
                                      # that direction (review-1 M2; was 5e-4 and close-only)
    fix_internal_hvdc: bool = False   # True: all internal HVDC flows fixed at NP0 too
    hourly_blocks: str = "free"       # round 2 central: Konti-Skan + SwePol re-clear per QH like
                                      # other links (QPRE freezes them only WITHIN the hour; added
                                      # wind persists over the hour).  "fixed": held at NP0
                                      # (round 0/1 central, now a sensitivity; review-2 H1)
    flow_ub_mw: float = 1e5           # safety bound on flow increases (FB rows bind first)
    circulation_tol_mw: float = 1e-3
    circ_cost: float = 0.15           # EUR/MWh on starting the opposite direction of a LOSSY link
                                      # (both directions when idle): with prices >= -2 (the 15B
                                      # floor / curtailment bid) burning energy on a loop pays at
                                      # most l*(|P_a|+|P_b|) <= 0.12, so this removes it from the LP
                                      # (round 2; the post-solve guard stays as a backstop)
    internal_loss: dict = field(default_factory=lambda: dict(INTERNAL_LOSS))
    ext_loss: dict = field(default_factory=lambda: dict(EXTERNAL_LOSS))
    fit: DualFitParams = field(default_factory=DualFitParams)
    # neighbour treatment: "fixed" (design v0: constant value per absorbed MW) or "linear":
    # value declines as the neighbour absorbs, v(x) = v0 - (nr_k / depth_GW) * x[GW], in
    # nr_seg_mw segments up to nr_max_mw, then flat at the last value (LP stays an LP).
    neighbour_response: str = "responsive"   # round 1 central (was "fixed")
    nr_k: float = 0.0                 # EUR/MWh per GW absorbed per GW of depth
    nr_seg_mw: float = 50.0
    nr_max_mw: float = 3000.0
    nr_depth_gw: dict = field(default_factory=lambda: dict(DEPTH_GW))
    # "responsive": two-sided price-responsive Nordic neighbours + one far node per external zone
    # round 2: ASSUMED values consistent with the data (review-2 M1), not identified by them:
    # hydro and small at the depth prior (group means; zones scaled by depth, resp_depth_scale);
    # dk and cont fitted to the Oct-Nov flow split (respcal.py set F, --free dk,cont, prior;
    # data/micro-euphemia/validation_resp_calibration_Fp_dk-cont.json).  15D band: joint x0.25/x4
    # (outer), x0.5/x2 (inner).
    resp_e: dict = field(default_factory=lambda: {"hydro": 174.92, "dk": 21.71, "cont": 446.21,
                                                  "small": 13.96})
    resp_group: dict = field(default_factory=lambda: dict(RESP_GROUP))
    resp_seg_mw: float = 50.0
    resp_nseg: int = 60               # 3 GW of segments each way, then a flat tail
    resp_two_sided: bool = True       # False = absorb-only (design v0 rule) with slopes
    ext_gap: str = "stuck"            # hub-vs-far price gap at NP0 (review-2 H2):
                                      # "stuck" (central): wedge if gap <= ext_wedge_max, else close
                                      #   the direction if the Nordic allocation rows have slack
                                      #   (the link was capped outside the Nordic file), else wedge;
                                      # "wedge" (round 1): always a persisting price wedge;
                                      # "cap": close if gap > gate_tol (the v0 gate)
    ext_wedge_max: float = 2.0        # EUR/MWh: loss / rounding band kept as a wedge
    stuck_slack_mw: float = 10.0      # Nordic allocation-row slack that makes a large gap "stuck"
    link_caps: str = "realised7d"     # "realised7d" (central, round 3): per-direction cap = max
                                      # observed hub NP within +-7 days; "realised": over the
                                      # period; both: links idle (|NP| < 1 MW) >= 24 h with a price
                                      # gap beyond the loss band are out (links.py); "none"
    resp_scale: float = 1.0           # multiplies every elasticity (15D band: 0.25 ... 4; CLI
                                      # --param resp_scale=0.25)
    resp_min_e: dict = field(default_factory=lambda: {"small": 14.0})   # floor per group
    hourly_gate: str = "hour"         # KS, FS, SwePol: close a direction only if its NP0 gain
                                      # exceeds the threshold in every QH of the hour (a real cap /
                                      # ramp); else the QH gain is a wedge ("qh": round-2 per-QH)
    resp_depth_scale: bool = True     # e_z = e_group * depth_z / mean depth of the group's zones
                                      # (review-2 M7: NO5 should not respond like NO2)
    # added wind: supply bid (EUR/MWh) at which the ADDED MW curtail (review-1 H3); None = the
    # added MW are must-run (only the -500 spill guard below them)
    add_bid_eur_mwh: float | None = -2.0


@dataclass
class LPMatrices:
    """min c x  s.t.  row_lo <= A x <= row_hi,  col_lo <= x <= col_hi.
    For added_mw a: row_lo[bal[z]] = row_hi[bal[z]] = bal_base[z] - a_z."""
    c: np.ndarray
    A: "coo_matrix"
    row_lo: np.ndarray
    row_hi: np.ndarray
    col_lo: np.ndarray
    col_hi: np.ndarray
    col_names: list
    row_names: list
    delta_cols: np.ndarray            # (31,) column of Delta_h, HUBS order
    bal_rows: dict                    # zone -> row index
    bal_base: dict                    # zone -> RHS at added = 0
    fb_rows: np.ndarray               # row indices of FB rows (same order as qh.names)
    sum_rows: dict                    # area -> row index
    pair_cols: dict                   # pair -> (gp_ab, gm_ab, gp_ba, gm_ba)
    ext_cols: dict                    # hub -> (r, e)
    values: dict                      # absorber/external values and gates used
    f0: dict                          # pair -> (f0_ab, f0_ba)
    seg_cols: dict = field(default_factory=dict)  # hub -> absorption-segment columns ("linear")
    # RHS/bound entries that depend on added_mw: (kind "row"|"col", index, zone, d_lo, d_hi):
    # lo(a) = lo_at_0 + d_lo * a_zone, hi(a) = hi_at_0 + d_hi * a_zone, with a column's hi
    # clamped to >= lo (so a < 0, used by the price finite difference, means no curtailment)
    # (values at a = 0 are in
    # row_lo/row_hi/col_lo/col_hi).  Balance rows: ("row", bal, z, -1, -1); curtailable added
    # wind: ("col", curt, z, 0, 1).
    param_bounds: list = field(default_factory=list)
    curt_cols: dict = field(default_factory=dict)  # zone -> curtailment column of added wind
    far_cols: dict = field(default_factory=dict)   # far zone -> X column (extra absorption, MW)
    far_arcs: dict = field(default_factory=dict)   # hub -> (gp_imp, gm_imp, gp_exp, gm_exp)
    gate_log: dict = field(default_factory=dict)   # "closed"/"wedged": list of (link, column)
    floor_cols: dict = field(default_factory=dict) # zone -> 15B supply steps at <= the added-wind
                                                   # bid (existing price-taking supply)


def build_lp(qh: QH, curves: dict[str, ZoneCurve], prices: dict, fit: DualFit,
             prm: ModelParams, hour: list | None = None) -> LPMatrices:
    """hour: [(QH, DualFit)] of the QHs of the same clock hour (incl. this one), for the
    hour-level gate of HOURLY_GATE_LINKS; None = per-QH gate."""
    cols_c, cols_lo, cols_hi, names = [], [], [], []

    def col(name, cost, lo, hi):
        names.append(name)
        cols_c.append(cost)
        cols_lo.append(lo)
        cols_hi.append(hi)
        return len(names) - 1

    cap = prm.cap_mw
    eps = prm.eps
    values: dict = {}
    linear = prm.neighbour_response == "linear"
    resp = prm.neighbour_response == "responsive"
    if prm.neighbour_response not in ("fixed", "linear", "responsive"):
        raise ValueError(prm.neighbour_response)
    pending_two: dict = {}            # Nordic zone -> (centre value, e)
    gate_log = {"closed": [], "wedged": []}
    pending_seg: dict = {}            # hub -> [(base intervals)], added after the rows exist
    delta = np.zeros(31, dtype=int)
    for h in HUBS:
        i = HUB_IDX[h]
        if h in FREE_ZONES:
            delta[i] = col(f"D[{h}]", 0.0, -np.inf, np.inf)
        elif h in ABSORBERS:
            p_obs = prices.get(h.lower())
            P_hat = fit.P[i]
            v = P_hat if p_obs is None else min(p_obs, P_hat)
            if not np.isfinite(v):
                v = p_obs if p_obs is not None else 0.0
                lo = 0.0  # no usable value: hold fixed
            else:
                lo = -cap
            values[h] = {"v": float(v), "p_obs": p_obs, "P_hat": float(P_hat)}
            if resp and lo < 0:
                # two-sided: centred on the dual-consistent hub price P_hat (with published mu
                # within 0.01 EUR/MWh of p_obs for p50), so NP0 stays optimal on both sides
                vc = float(P_hat)
                values[h]["v"] = vc
                delta[i] = col(f"D[{h}]", 0.0, -cap, cap)
                pending_two[h] = (vc, _e_zone(prm, h))
            elif linear and lo < 0:
                delta[i] = col(f"D[{h}]", 0.0, lo, 0.0)
                pending_seg[h] = ([(0.0, -lo, float(v))], prm.nr_depth_gw[h])
            else:
                delta[i] = col(f"D[{h}]", v - eps, lo, 0.0)
        else:
            delta[i] = col(f"D[{h}]", 0.0, -np.inf, np.inf)

    rows_i, rows_j, rows_v = [], [], []
    rlo, rhi, rnames = [], [], []

    def row(name, entries, lo, hi):
        r = len(rnames)
        rnames.append(name)
        rlo.append(lo)
        rhi.append(hi)
        for j, v in entries:
            if v != 0.0:
                rows_i.append(r)
                rows_j.append(j)
                rows_v.append(v)
        return r

    # FB rows
    m = np.maximum(qh.margin, 0.0)
    # rows the duals price (mu > 0) are binding by assumption: margin set to 0 (moves RAM by
    # <= tau = 1 MW).  Otherwise the LP can use that sub-MW margin, which with small PTDF
    # differences is tens of MW of NP shift, and the duals are no longer a certificate of NP0.
    m[fit.mu > 1e-9] = 0.0
    fb_rows = []
    for k in range(len(qh.names)):
        nz = np.flatnonzero(qh.ptdf[k])
        fb_rows.append(row(f"FB[{k}]", [(delta[i], qh.ptdf[k, i]) for i in nz], -np.inf, m[k]))
    sum_rows = {}
    for area in AREAS:
        idx = np.flatnonzero(AREA_MASK[area])
        # sum Delta = 0: NP0 itself balances to <= 4e-5 MW (rounding); forcing the LP to repair
        # that rounding can be infeasible when every move in the area is blocked
        sum_rows[area] = row(f"SUM[{area}]", [(delta[i], 1.0) for i in idx], 0.0, 0.0)
    fixed_blocks = HOURLY_BLOCKS if prm.hourly_blocks == "fixed" else ()

    # free zones
    bal_rows, bal_base = {}, {}
    param_bounds: list = []
    curt_cols: dict = {}
    floor_cols: dict = {}
    for z in FREE_ZONES:
        cv = curves[z]
        ent = [(delta[HUB_IDX[z]], -1.0)]
        fb_ = (prm.add_bid_eur_mwh if prm.add_bid_eur_mwh is not None else -2.0) + 1e-9
        floor_cols[z] = []
        for s_, (p, q) in enumerate(zip(cv.supply_price, cv.supply_qty)):
            cq = col(f"q[{z},{s_}]", float(p), 0.0, float(q))
            ent.append((cq, 1.0))
            if p <= fb_:
                floor_cols[z].append(cq)
        for j, (p, q) in enumerate(zip(cv.demand_price, cv.demand_qty)):
            ent.append((col(f"dr[{z},{j}]", -float(p), 0.0, float(q)), -1.0))
        if prm.add_bid_eur_mwh is not None:
            # + eps: at the same bid, existing price-taking supply (15B wind block at -2) backs
            # down first, so "curtailed" is unique (else an exact tie, alternative optima)
            cc = col(f"curt[{z}]", -float(prm.add_bid_eur_mwh) + eps, 0.0, 0.0)
            curt_cols[z] = cc
            param_bounds.append(("col", cc, z, 0.0, 1.0))
            ent.append((cc, -1.0))
        ent.append((col(f"spill[{z}]", -P_FLOOR, 0.0, np.inf), -1.0))
        ent.append((col(f"lol[{z}]", P_CAP, 0.0, np.inf), 1.0))
        base = cv.demand_fixed_mw + qh.np0[HUB_IDX[z]]
        bal_base[z] = float(base)
        bal_rows[z] = row(f"BAL[{z}]", ent, base, base)
        param_bounds.append(("row", bal_rows[z], z, -1.0, -1.0))

    # external hubs
    ext_cols = {}
    far_cols, far_arcs, far_rows = {}, {}, {}
    if resp:
        for zf in FAR_ZONES:
            far_cols[zf] = col(f"X[{zf}]", 0.0, -cap, cap)
            far_rows[zf] = row(f"FAR[{zf}]", [(far_cols[zf], -1.0)], 0.0, 0.0)
    for h, sfx in (EXTERNAL.items() if not resp else ()):
        i = HUB_IDX[h]
        px = prices.get(sfx)
        ell = prm.ext_loss.get(h, 0.0)
        P_hat = fit.P[i]
        imp0 = max(qh.np0[i], 0.0)
        if px is None or not np.isfinite(P_hat):
            r_ub = e_ub = 0.0
            vr = ve = 0.0
            gate = False
        else:
            vr = min(px / (1 - ell), P_hat)
            ve = min(px * (1 - ell), P_hat)
            gate = px * (1 - ell) <= P_hat + prm.gate_tol
            r_ub = min(imp0, cap)
            e_ub = (cap - r_ub) if gate else 0.0
        if h in fixed_blocks:
            r_ub = e_ub = 0.0
        values[h] = {"v_import_reduction": float(vr), "v_export": float(ve), "gate_open": bool(gate),
                     "p_ext": px, "P_hat": float(P_hat), "import0_mw": float(imp0)}
        if linear and px is not None and r_ub + e_ub > 0:
            ivs = [(0.0, r_ub, float(vr))] if r_ub > 0 else []
            if e_ub > 0:
                ivs.append((r_ub, r_ub + e_ub, float(ve)))
            pending_seg[h] = (ivs, prm.nr_depth_gw[sfx])
            r_ub = e_ub = 0.0
        rc = col(f"r[{h}]", -(vr - eps), 0.0, r_ub)
        ec = col(f"e[{h}]", -(ve - eps), 0.0, e_ub)
        ext_cols[h] = (rc, ec)
        row(f"EXT[{h}]", [(delta[i], 1.0), (rc, 1.0), (ec, 1.0)], 0.0, 0.0)

    if resp:
        for h, sfx in EXTERNAL.items():
            i = HUB_IDX[h]
            px = prices.get(sfx)
            ell = prm.ext_loss.get(h, 0.0)
            P_hat = float(fit.P[i])
            imp0, exp0 = max(qh.np0[i], 0.0), max(-qh.np0[i], 0.0)
            caps_on = prm.link_caps in ("realised", "realised7d")
            out = caps_on and is_out(h, qh.ts_utc)
            live = px is not None and np.isfinite(P_hat) and h not in fixed_blocks and not out
            up_i = up_e = prm.flow_ub_mw if live else 0.0
            if live and caps_on:
                cimp, cexp = realised_caps(h, qh.ts_utc if prm.link_caps == "realised7d" else None)
                up_i = max(cimp - imp0, 0.0)
                up_e = max(cexp - exp0, 0.0)
            # more export first reduces an import (and vice versa): 2 eps to start the other way
            cc = prm.circ_cost if ell > 0 else 0.0
            gpi = col(f"gpi[{h}]", eps * (2 if exp0 > 0 else 1) + (cc if imp0 <= 0 else 0.0), 0.0, up_i)
            gmi = col(f"gmi[{h}]", eps, 0.0, imp0 if live else 0.0)
            gpe = col(f"gpe[{h}]", eps * (2 if imp0 > 0 else 1) + (cc if exp0 <= 0 else 0.0), 0.0, up_e)
            gme = col(f"gme[{h}]", eps, 0.0, exp0 if live else 0.0)
            far_arcs[h] = (gpi, gmi, gpe, gme)
            row(f"EXT[{h}]", [(delta[i], 1.0), (gpi, -1.0), (gmi, 1.0), (gpe, 1.0), (gme, -1.0)],
                0.0, 0.0)
            k = 1.0 - ell
            r = far_rows[sfx]
            for j, v in ((gpe, k), (gme, -k), (gpi, -1.0 / k), (gmi, 1.0 / k)):
                rows_i.append(r)
                rows_j.append(j)
                rows_v.append(v)
            entry = {"p_ext": px, "P_hat": P_hat, "import0_mw": float(imp0),
                     "export0_mw": float(exp0), "wedge": {}, "closed": [], "out": out,
                     "cap_up_import": up_i, "cap_up_export": up_e}
            if live:
                # Nordic allocation-row slack per direction: rows loading this hub with |PTDF| >= .5
                col_h = qh.ptdf[:, i]
                mrg = np.maximum(qh.margin, 0.0)
                sl_exp = float(mrg[col_h <= -0.5].min()) if (col_h <= -0.5).any() else np.inf
                sl_imp = float(mrg[col_h >= 0.5].min()) if (col_h >= 0.5).any() else np.inf
                g_exp = k * px - P_hat            # gain per MW of more export
                g_imp = P_hat - px / k            # gain per MW of more import
                # net directions: "export" (more export / less import) and "import" (more import /
                # less export), each with two routes; decided on the best route's gain G
                dirs = (("export", sl_exp, (("more export", gpe, g_exp, True),
                                            ("less import", gmi, -g_imp, imp0 > 0))),
                        ("import", sl_imp, (("more import", gpi, g_imp, True),
                                            ("less export", gme, -g_exp, exp0 > 0))))
                thr = prm.gate_tol if prm.ext_gap == "cap" else prm.ext_wedge_max
                hour_min = _hour_min_gains(h, hour, prm, px, k) if (
                    prm.hourly_gate == "hour" and h in HOURLY_GATE_LINKS and hour) else None
                for dname, slack, routes in dirs:
                    items = [(nm, c, g) for nm, c, g, ok in routes if ok]
                    G = max([g for _, _, g in items], default=0.0)
                    if G <= 0:
                        continue
                    if prm.ext_gap == "cap":
                        close = G > prm.gate_tol
                    elif prm.ext_gap == "stuck":
                        close = G > prm.ext_wedge_max and slack > prm.stuck_slack_mw
                    else:
                        close = False
                    if close and hour_min is not None and hour_min[dname] <= thr:
                        close = False              # not a cap over the whole hour: QPRE wedge
                    if close:
                        for nm, c, *_ in routes:
                            cols_hi[c] = 0.0
                        entry["closed"].append(items[0][0])
                        gate_log["closed"].append((h, items[0][0]))
                    else:                          # wedge: NP0 stays exactly optimal
                        for nm, c, _ in items:
                            cols_c[c] += G
                            entry["wedge"][nm] = float(G)
                        gate_log["wedged"].append((h, items[0][0]))
            values[h] = entry

    # internal HVDC pairs
    pair_cols, f0 = {}, {}
    for a, b, n in INTERNAL_PAIRS:
        ell = prm.internal_loss[n]
        ia, ib = HUB_IDX[a], HUB_IDX[b]
        f_ab = max(-qh.np0[ia], 0.0)
        f_ba = max(-qh.np0[ib], 0.0)
        f0[n] = (f_ab, f_ba)
        out = (prm.link_caps in ("realised", "realised7d") and is_out(a, qh.ts_utc)
               and is_out(b, qh.ts_utc))
        fixed = prm.fix_internal_hvdc or n in fixed_blocks or out
        up = 0.0 if fixed else prm.flow_ub_mw
        # starting a flow against an existing one costs 2 eps, so the LP first reduces the
        # existing direction (else the two are tied at eps and it may circulate)
        cc = prm.circ_cost if ell > 0 else 0.0
        gp_ab = col(f"gp[{n},ab]", eps * (2 if f_ba > 0 else 1) + (cc if f_ab <= 0 else 0.0), 0.0, up)
        gm_ab = col(f"gm[{n},ab]", eps, 0.0, 0.0 if fixed else f_ab)
        gp_ba = col(f"gp[{n},ba]", eps * (2 if f_ab > 0 else 1) + (cc if f_ba <= 0 else 0.0), 0.0, up)
        gm_ba = col(f"gm[{n},ba]", eps, 0.0, 0.0 if fixed else f_ba)
        pair_cols[n] = (gp_ab, gm_ab, gp_ba, gm_ba)
        # HVDC gate (review-1 M2): the gain per MW of each direction at the dual prices P_hat.
        # A gain > hvdc_gate_tol means a constraint outside the FB file (ATC-line capacity,
        # ramping) holds the observed flow: that direction is closed.  A smaller positive gain
        # (price rounding) becomes a wedge cost on that column, so NP0 stays exactly optimal
        # without closing a real route.
        Pa, Pb = fit.P[ia], fit.P[ib]
        v_ab = -Pa + (1.0 - ell) * Pb   # gain of more a->b
        v_ba = -Pb + (1.0 - ell) * Pa   # gain of more b->a
        blocked, wedged = [], {}
        hour_min = _hour_min_pair_gains(a, b, ell, hour) if (
            prm.hourly_gate == "hour" and n in HOURLY_GATE_LINKS and hour) else None
        # each column has an equivalent one moving the net flow the same way (gp_ab ~ gm_ba,
        # gm_ab ~ gp_ba); closing one closes both, else the LP circulates around the closure
        # each net direction has two routes (a->b up: more a->b or less b->a; down: less a->b or
        # more b->a).  Decide per net direction on its best route's gain G: close both routes if
        # G > hvdc_gate_tol (for hourly blocks: in every QH of the hour), else wedge both by G
        # (>= each route's own gain, so NP0 stays optimal and the lossy route is never preferred).
        dirs = (("up", (("more a->b", gp_ab, v_ab, True), ("less b->a", gm_ba, -v_ba, f_ba > 0))),
                ("down", (("less a->b", gm_ab, -v_ab, f_ab > 0), ("more b->a", gp_ba, v_ba, True))))
        for dname, routes in dirs:
            items = [(nm, c, g) for nm, c, g, ok in routes if ok]
            G = max([g for _, _, g in items], default=0.0)
            if fixed or G <= 0:
                continue
            close = G > prm.hvdc_gate_tol
            if close and hour_min is not None:
                close = hour_min[dname] > prm.hvdc_gate_tol
            if close:
                for nm, c, *_ in routes:
                    cols_hi[c] = 0.0
                blocked.append(items[0][0])
                gate_log["closed"].append((n, items[0][0]))
            else:
                for nm, c, _ in items:
                    cols_c[c] += G
                    wedged[nm] = float(G)
                gate_log["wedged"].append((n, items[0][0]))
        values[n] = {"P_a": float(Pa), "P_b": float(Pb), "kkt_ab": float(v_ab),
                     "kkt_ba": float(v_ba), "blocked": blocked, "wedged": wedged,
                     "f0_ab": f_ab, "f0_ba": f_ba, "out": out}
        k = 1.0 - ell
        row(f"PAIR[{a}]", [(delta[ia], 1.0), (gp_ab, 1.0), (gm_ab, -1.0), (gp_ba, -k), (gm_ba, k)],
            0.0, 0.0)
        row(f"PAIR[{b}]", [(delta[ib], 1.0), (gp_ab, -k), (gm_ab, k), (gp_ba, 1.0), (gm_ba, -1.0)],
            0.0, 0.0)

    # price-responsive neighbours: absorption segments, sum(seg) = -Delta_h
    seg_cols: dict = {}
    for h, (ivs, depth) in pending_seg.items():
        slope = prm.nr_k / depth / 1000.0          # EUR/MWh per MW absorbed
        cols_h = []
        for x0, x1, base in ivs:
            cuts = [x0] + [c for c in np.arange(0.0, prm.nr_max_mw + 1e-9, prm.nr_seg_mw)
                           if x0 < c < x1] + [x1]
            for a_, b_ in zip(cuts[:-1], cuts[1:]):
                xm = min((a_ + b_) / 2, prm.nr_max_mw) if np.isfinite(b_) else prm.nr_max_mw
                if a_ >= prm.nr_max_mw:
                    xm = prm.nr_max_mw
                v = max(base - slope * xm, P_FLOOR)
                cols_h.append(col(f"seg[{h},{a_:g}]", -(v - eps), 0.0, b_ - a_))
        seg_cols[h] = cols_h
        r = rnames.index(f"EXT[{h}]") if h in EXTERNAL else row(f"LIN[{h}]", [(delta[HUB_IDX[h]], 1.0)], 0.0, 0.0)
        for j in cols_h:
            rows_i.append(r)
            rows_j.append(j)
            rows_v.append(1.0)
        values[h]["nr_slope_eur_mwh_per_gw"] = slope * 1000.0

    # two-sided responsive segments: Delta_h = sum(inject) - sum(absorb)
    def two_sided(tag, centre, e, link_row, sign):
        """sign = +1: Delta enters link_row as +Delta (Nordic: Delta + sum(abs) - sum(inj) = 0);
        far nodes use X = sum(abs) - sum(inj) (X > 0 = far zone absorbs more)."""
        w, n = prm.resp_seg_mw, prm.resp_nseg
        cols_h = []
        for jj in range(1, n + 2):
            tail = jj == n + 1
            off = (n * w if tail else (jj - 0.5) * w) / e
            ub = np.inf if tail else w
            va = max(centre - off, P_FLOOR)                  # value of absorbing this MW
            ca = col(f"abs[{tag},{jj}]", -(va - eps), 0.0, ub)
            cols_h.append(ca)
            rows_i.append(link_row); rows_j.append(ca); rows_v.append(sign * 1.0)
            if prm.resp_two_sided:
                vi = min(centre + off, P_CAP)                # cost of injecting this MW
                ci = col(f"inj[{tag},{jj}]", vi + eps, 0.0, ub)
                cols_h.append(ci)
                rows_i.append(link_row); rows_j.append(ci); rows_v.append(-sign * 1.0)
        return cols_h
    for h, (vc, e) in pending_two.items():
        r = row(f"LIN[{h}]", [(delta[HUB_IDX[h]], 1.0)], 0.0, 0.0)
        seg_cols[h] = two_sided(h, vc, e, r, 1.0)
        values[h]["e_mw_per_eur"] = e
    for zf in far_cols:
        px = prices.get(zf)
        if px is None:
            continue
        r = row(f"FSEG[{zf}]", [(far_cols[zf], 1.0)], 0.0, 0.0)
        e = _e_zone(prm, zf)
        seg_cols[zf] = two_sided(zf, float(px), e, r, -1.0)
        values[zf] = {"p_far": float(px), "e_mw_per_eur": e}

    A = coo_matrix((rows_v, (rows_i, rows_j)), shape=(len(rnames), len(names)))
    return LPMatrices(np.array(cols_c), A, np.array(rlo, float), np.array(rhi, float),
                      np.array(cols_lo, float), np.array(cols_hi, float), names, rnames, delta,
                      bal_rows, bal_base, np.array(fb_rows), sum_rows, pair_cols, ext_cols,
                      values, f0, seg_cols, param_bounds, curt_cols, far_cols, far_arcs,
                      gate_log, floor_cols)


def bidir_links(lp) -> list:
    """Every two-direction link as (name, (gp_ab, gm_ab, gp_ba, gm_ba), (f0_ab, f0_ba)):
    internal HVDC pairs and (responsive mode) external arcs, where ab = export, ba = import."""
    out = [(n, cols, lp.f0[n]) for n, cols in lp.pair_cols.items()]
    for h, (gpi, gmi, gpe, gme) in getattr(lp, "far_arcs", {}).items():
        v = lp.values.get(h, {})
        out.append((f"ext:{h}", (gpe, gme, gpi, gmi),
                    (float(v.get("export0_mw", 0.0)), float(v.get("import0_mw", 0.0)))))
    return out


@dataclass
class Solution:
    status: str
    obj: float
    x: np.ndarray
    row_act: np.ndarray
    row_dual: np.ndarray


class QHModel:
    """A HiGHS instance holding one QH's LP; re-solve for any added_mw by changing the two
    balance-row RHS (warm-started dual simplex)."""

    def __init__(self, lp: LPMatrices, prm: ModelParams):
        self.lp = lp
        self.prm = prm
        h = highspy.Highs()
        h.setOptionValue("output_flag", False)
        h.setOptionValue("primal_feasibility_tolerance", 1e-9)
        h.setOptionValue("dual_feasibility_tolerance", 1e-9)
        model = highspy.HighsLp()
        A = lp.A.tocsc()
        model.num_col_ = A.shape[1]
        model.num_row_ = A.shape[0]
        model.col_cost_ = lp.c
        model.col_lower_ = np.where(np.isfinite(lp.col_lo), lp.col_lo, -highspy.kHighsInf)
        model.col_upper_ = np.where(np.isfinite(lp.col_hi), lp.col_hi, highspy.kHighsInf)
        model.row_lower_ = np.where(np.isfinite(lp.row_lo), lp.row_lo, -highspy.kHighsInf)
        model.row_upper_ = np.where(np.isfinite(lp.row_hi), lp.row_hi, highspy.kHighsInf)
        model.a_matrix_.format_ = highspy.MatrixFormat.kColwise
        model.a_matrix_.start_ = A.indptr
        model.a_matrix_.index_ = A.indices
        model.a_matrix_.value_ = A.data
        h.passModel(model)
        self.h = h
        self.fixed_circulation: list[str] = []
        self._saved_bounds: dict[int, tuple[float, float]] = {}
        self.n_retries = 0

    def _set_added(self, added: dict[str, float]):
        """The single place that applies added_mw to the HiGHS model (param_bounds)."""
        lp = self.lp
        inf = highspy.kHighsInf
        pb = lp.param_bounds or [("row", r, z, -1.0, -1.0) for z, r in lp.bal_rows.items()]
        for kind, j, z, dlo, dhi in pb:
            a = float(added.get(z, 0.0))
            if kind == "row":
                lo, hi = lp.row_lo[j] + dlo * a, lp.row_hi[j] + dhi * a
                self.h.changeRowBounds(int(j), lo if np.isfinite(lo) else -inf,
                                       hi if np.isfinite(hi) else inf)
            else:
                lo, hi = lp.col_lo[j] + dlo * a, lp.col_hi[j] + dhi * a
                hi = max(hi, lo)   # a < 0 (price finite difference at a = 0): no curtailment
                self.h.changeColBounds(int(j), lo if np.isfinite(lo) else -inf,
                                       hi if np.isfinite(hi) else inf)

    def _run(self) -> Solution:
        self.h.run()
        st = self.h.getModelStatus()
        # numerics (kUnknown) occasionally: retry cold, then without presolve, then IPM
        for opt, val in (None, None), ("presolve", "off"), ("solver", "ipm"):
            if st == highspy.HighsModelStatus.kOptimal:
                break
            self.n_retries += 1
            self.h.clearSolver()
            if opt:
                self.h.setOptionValue(opt, val)
            self.h.run()
            st = self.h.getModelStatus()
        self.h.setOptionValue("presolve", "choose")
        self.h.setOptionValue("solver", "choose")
        if st != highspy.HighsModelStatus.kOptimal:
            return Solution(str(st), np.nan, None, None, None)
        sol = self.h.getSolution()
        return Solution("ok", self.h.getInfo().objective_function_value,
                        np.array(sol.col_value), np.array(sol.row_value), np.array(sol.row_dual))

    def _circulating(self, x) -> list[str]:
        out = []
        for n, (gp_ab, gm_ab, gp_ba, gm_ba), (f0ab, f0ba) in bidir_links(self.lp):
            fab = f0ab + x[gp_ab] - x[gm_ab]
            fba = f0ba + x[gp_ba] - x[gm_ba]
            if min(fab, fba) > self.prm.circulation_tol_mw:
                out.append(n)
        return out

    def _fix_circulation(self, x) -> None:
        """Loop flows on a lossy pair (both directions > 0) burn energy; profitable only at
        negative prices and not something Euphemia does.  Fix the smaller direction to 0."""
        links = {n: (c, f) for n, c, f in bidir_links(self.lp)}
        for n in self._circulating(x):
            (gp_ab, gm_ab, gp_ba, gm_ba), (f0ab, f0ba) = links[n]
            fab = f0ab + x[gp_ab] - x[gm_ab]
            fba = f0ba + x[gp_ba] - x[gm_ba]
            gp, gm, f0 = (gp_ba, gm_ba, f0ba) if fba <= fab else (gp_ab, gm_ab, f0ab)
            for j, (lo, hi) in ((gp, (0.0, 0.0)), (gm, (f0, f0))):
                self._saved_bounds.setdefault(j, (self.lp.col_lo[j], self.lp.col_hi[j]))
                self.h.changeColBounds(j, lo, hi)
            self.fixed_circulation.append(n)

    def solve(self, added: dict[str, float]) -> Solution:
        """Solve at added_mw.  Circulation fixes from a previous call are undone first and
        stay in force for the price (midpoint) solves that follow this call."""
        for j, (lo, hi) in self._saved_bounds.items():
            self.h.changeColBounds(j, lo, hi)
        self._saved_bounds = {}
        self.fixed_circulation = []
        self._set_added(added)
        s = self._run()
        for _ in range(len(INTERNAL_PAIRS)):
            if s.x is None or not self._circulating(s.x):
                break
            self._fix_circulation(s.x)
            s = self._run()
        return s

    def objective_at(self, added: dict[str, float]) -> float:
        self._set_added(added)
        s = self._run()
        return s.obj

    def prices(self, added: dict[str, float], base_obj: float) -> dict[str, dict]:
        """Midpoint rule: p_z = [C(a - d e_z) - C(a + d e_z)] / (2 d), C = min cost (= -welfare).
        Left (decreasing injection) and right derivatives bound the price range at a kink."""
        d = self.prm.delta_mw
        out = {}
        for z in FREE_ZONES:
            am = dict(added)
            am[z] = am.get(z, 0.0) - d
            ap = dict(added)
            ap[z] = ap.get(z, 0.0) + d
            cm = self.objective_at(am)
            cp = self.objective_at(ap)
            left = (cm - base_obj) / d
            right = (base_obj - cp) / d
            out[z] = {"price": (cm - cp) / (2 * d), "left": left, "right": right}
        self._set_added(added)
        return out


def lp_matrices(qh, curves, prices, fit, prm) -> LPMatrices:
    """Public alias: the LP of one QH in matrix form (for the batch engine)."""
    return build_lp(qh, curves, prices, fit, prm)
