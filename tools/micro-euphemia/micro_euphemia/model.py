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


@dataclass
class ModelParams:
    cap_mw: float = math.inf          # absorption cap per absorber / external hub (MW)
    eps: float = 1e-3                 # tie-break cost per MW moved (EUR/MWh)
    delta_mw: float = 1.0             # price finite-difference step
    gate_tol: float = 1.0             # external export gate tolerance (EUR/MWh)
    hvdc_gate_tol: float = 5e-4       # KKT violation (EUR/MWh) that closes a direction; must be
                                      # < eps, else a smaller violation still pays for a move
    fix_internal_hvdc: bool = False   # True: all internal HVDC flows fixed at NP0 too
    hourly_blocks: str = "fixed"      # "fixed": Konti-Skan + SwePol held at NP0 (QPRE hourly
                                      # blocks, fb-conventions §5); "free": treated like others
    flow_ub_mw: float = 1e5           # safety bound on flow increases (FB rows bind first)
    circulation_tol_mw: float = 1e-3
    internal_loss: dict = field(default_factory=lambda: dict(INTERNAL_LOSS))
    ext_loss: dict = field(default_factory=lambda: dict(EXTERNAL_LOSS))
    fit: DualFitParams = field(default_factory=DualFitParams)
    # neighbour treatment: "fixed" (design v0: constant value per absorbed MW) or "linear":
    # value declines as the neighbour absorbs, v(x) = v0 - (nr_k / depth_GW) * x[GW], in
    # nr_seg_mw segments up to nr_max_mw, then flat at the last value (LP stays an LP).
    neighbour_response: str = "fixed"
    nr_k: float = 0.0                 # EUR/MWh per GW absorbed per GW of depth
    nr_seg_mw: float = 50.0
    nr_max_mw: float = 3000.0
    nr_depth_gw: dict = field(default_factory=lambda: dict(DEPTH_GW))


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


def build_lp(qh: QH, curves: dict[str, ZoneCurve], prices: dict, fit: DualFit,
             prm: ModelParams) -> LPMatrices:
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
    if prm.neighbour_response not in ("fixed", "linear"):
        raise ValueError(prm.neighbour_response)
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
            if linear and lo < 0:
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
    for z in FREE_ZONES:
        cv = curves[z]
        ent = [(delta[HUB_IDX[z]], -1.0)]
        for s_, (p, q) in enumerate(zip(cv.supply_price, cv.supply_qty)):
            ent.append((col(f"q[{z},{s_}]", float(p), 0.0, float(q)), 1.0))
        for j, (p, q) in enumerate(zip(cv.demand_price, cv.demand_qty)):
            ent.append((col(f"dr[{z},{j}]", -float(p), 0.0, float(q)), -1.0))
        ent.append((col(f"spill[{z}]", -P_FLOOR, 0.0, np.inf), -1.0))
        ent.append((col(f"lol[{z}]", P_CAP, 0.0, np.inf), 1.0))
        base = cv.demand_fixed_mw + qh.np0[HUB_IDX[z]]
        bal_base[z] = float(base)
        bal_rows[z] = row(f"BAL[{z}]", ent, base, base)

    # external hubs
    ext_cols = {}
    for h, sfx in EXTERNAL.items():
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

    # internal HVDC pairs
    pair_cols, f0 = {}, {}
    for a, b, n in INTERNAL_PAIRS:
        ell = prm.internal_loss[n]
        ia, ib = HUB_IDX[a], HUB_IDX[b]
        f_ab = max(-qh.np0[ia], 0.0)
        f_ba = max(-qh.np0[ib], 0.0)
        f0[n] = (f_ab, f_ba)
        fixed = prm.fix_internal_hvdc or n in fixed_blocks
        up = 0.0 if fixed else prm.flow_ub_mw
        # starting a flow against an existing one costs 2 eps, so the LP first reduces the
        # existing direction (else the two are tied at eps and it may circulate)
        gp_ab = col(f"gp[{n},ab]", eps * (2 if f_ba > 0 else 1), 0.0, up)
        gm_ab = col(f"gm[{n},ab]", eps, 0.0, 0.0 if fixed else f_ab)
        gp_ba = col(f"gp[{n},ba]", eps * (2 if f_ab > 0 else 1), 0.0, up)
        gm_ba = col(f"gm[{n},ba]", eps, 0.0, 0.0 if fixed else f_ba)
        pair_cols[n] = (gp_ab, gm_ab, gp_ba, gm_ba)
        # HVDC gate: a KKT violation left by the dual fit means the observed flow is held by
        # a constraint outside the FB file (ramping); block the direction the LP would take.
        Pa, Pb = fit.P[ia], fit.P[ib]
        v_ab = -Pa + (1.0 - ell) * Pb   # > 0: more a->b would be profitable
        v_ba = -Pb + (1.0 - ell) * Pa
        blocked = []
        if v_ab > prm.hvdc_gate_tol:
            cols_hi[gp_ab] = 0.0
            cols_hi[gm_ba] = 0.0
            blocked.append("more a->b")
        if v_ba > prm.hvdc_gate_tol:
            cols_hi[gp_ba] = 0.0
            cols_hi[gm_ab] = 0.0
            blocked.append("more b->a")
        # a blocked net reduction also blocks starting the reverse flow (else the LP emulates
        # the reduction by circulating, which the circulation guard then has to undo)
        if f_ab > 0 and -v_ab > prm.hvdc_gate_tol:
            cols_hi[gm_ab] = 0.0
            cols_hi[gp_ba] = 0.0
            blocked.append("less a->b")
        if f_ba > 0 and -v_ba > prm.hvdc_gate_tol:
            cols_hi[gm_ba] = 0.0
            cols_hi[gp_ab] = 0.0
            blocked.append("less b->a")
        values[n] = {"P_a": float(Pa), "P_b": float(Pb), "kkt_ab": float(v_ab),
                     "kkt_ba": float(v_ba), "blocked": blocked, "f0_ab": f_ab, "f0_ba": f_ba}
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

    A = coo_matrix((rows_v, (rows_i, rows_j)), shape=(len(rnames), len(names)))
    return LPMatrices(np.array(cols_c), A, np.array(rlo, float), np.array(rhi, float),
                      np.array(cols_lo, float), np.array(cols_hi, float), names, rnames, delta,
                      bal_rows, bal_base, np.array(fb_rows), sum_rows, pair_cols, ext_cols,
                      values, f0, seg_cols)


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
        for z, r in self.lp.bal_rows.items():
            v = self.lp.bal_base[z] - float(added.get(z, 0.0))
            self.h.changeRowBounds(r, v, v)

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
        for n, (gp_ab, gm_ab, gp_ba, gm_ba) in self.lp.pair_cols.items():
            f0ab, f0ba = self.lp.f0[n]
            fab = f0ab + x[gp_ab] - x[gm_ab]
            fba = f0ba + x[gp_ba] - x[gm_ba]
            if min(fab, fba) > self.prm.circulation_tol_mw:
                out.append(n)
        return out

    def _fix_circulation(self, x) -> None:
        """Loop flows on a lossy pair (both directions > 0) burn energy; profitable only at
        negative prices and not something Euphemia does.  Fix the smaller direction to 0."""
        for n in self._circulating(x):
            gp_ab, gm_ab, gp_ba, gm_ba = self.lp.pair_cols[n]
            f0ab, f0ba = self.lp.f0[n]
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
