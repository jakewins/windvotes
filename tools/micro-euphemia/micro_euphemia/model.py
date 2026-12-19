"""Clearing LP for one QH (JAO sign: NP + = injection); see research/15c-micro-euphemia.md §B and "Current model"."""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import highspy
import numpy as np
from scipy.sparse import coo_matrix

from .curves import P_CAP, P_FLOOR, ZoneCurve
from .dualfit import MU_NOISE, DualFit, DualFitParams
from .links import is_out, realised_caps
from .fbdata import (ABSORBERS, AREA_MASK, AREAS, EXTERNAL, EXTERNAL_LOSS, FREE_ZONES, HOURLY_BLOCKS,
                     HUB_IDX, HUBS, INTERNAL_LOSS, INTERNAL_PAIRS, QH)


# Market depth (GW, Q4 2026 mean load): DK1/DK2 data/market/dk.pqt; DE-LU and Sweden total
# data/market-history/q4_2026.pqt (SE1/SE2 split assumed); NO1-5, FI, PL, NL, LT, EE approximate.
DEPTH_GW = {"SE1": 1.2, "SE2": 2.1, "NO1": 4.5, "NO2": 4.0, "NO3": 3.0, "NO4": 2.2, "NO5": 2.0,
            "FI": 9.5, "DK1": 3.22, "DK2": 1.92,
            "de_lu": 57.6, "pl": 20.0, "nl": 13.0, "lt": 1.5, "ee": 1.0}


# Elasticity groups; e in MW of net position per EUR/MWh.
RESP_GROUP = {**{z: "hydro" for z in ("SE1", "SE2", "NO1", "NO2", "NO3", "NO4", "NO5", "FI")},
              "DK1": "dk", "DK2": "dk", "de_lu": "cont", "nl": "cont", "pl": "cont",
              "lt": "small", "ee": "small"}
HOURLY_GATE_LINKS = ("KS", "FS", "SE4_SP")
FAR_ZONES = ("de_lu", "nl", "lt", "pl", "ee")


def _e_zone(prm, z) -> float:
    g = prm.resp_group[z]
    e = prm.resp_e[g]
    if prm.resp_depth_scale:
        members = [m for m, gg in prm.resp_group.items() if gg == g and m in prm.nr_depth_gw]
        mean = sum(prm.nr_depth_gw[m] for m in members) / len(members)
        e *= prm.nr_depth_gw[z] / mean
    e = max(e, prm.resp_min_e.get(g, 0.0))
    return e * prm.resp_scale


def _hour_min_gains(h, hour, prm, px, k) -> dict:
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
    cap_mw: float = math.inf
    eps: float = 1e-3                 # EUR/MWh per MW moved: tie-break toward NP0
    delta_mw: float = 1.0
    gate_tol: float = 1.0             # EUR/MWh
    hvdc_gate_tol: float = 0.1        # EUR/MWh per MW KKT gain: close above, wedge below
    fix_internal_hvdc: bool = False
    hourly_blocks: str = "free"
    flow_ub_mw: float = 1e5
    circulation_tol_mw: float = 1e-3
    circ_cost: float = 0.15           # > max loop gain l*(|P_a|+|P_b|) ~ 0.13 at prices >= -2 (15B floor)
    internal_loss: dict = field(default_factory=lambda: dict(INTERNAL_LOSS))
    ext_loss: dict = field(default_factory=lambda: dict(EXTERNAL_LOSS))
    fit: DualFitParams = field(default_factory=DualFitParams)
    neighbour_response: str = "responsive"
    nr_k: float = 0.0                 # EUR/MWh per GW absorbed per GW of depth
    nr_seg_mw: float = 50.0
    nr_max_mw: float = 3000.0
    nr_depth_gw: dict = field(default_factory=lambda: dict(DEPTH_GW))
    # hydro, small: depth prior (assumed); dk, cont: fitted to the Oct-Nov flow split
    # (data/micro-euphemia/validation_resp_calibration_Fp_dk-cont.json)
    resp_e: dict = field(default_factory=lambda: {"hydro": 174.92, "dk": 21.71, "cont": 446.21,
                                                  "small": 13.96})
    resp_group: dict = field(default_factory=lambda: dict(RESP_GROUP))
    resp_seg_mw: float = 50.0
    resp_nseg: int = 60
    resp_two_sided: bool = True
    ext_gap: str = "stuck"
    ext_wedge_max: float = 2.0        # EUR/MWh: loss / rounding band
    stuck_slack_mw: float = 10.0
    link_caps: str = "realised7d"
    resp_scale: float = 1.0
    resp_min_e: dict = field(default_factory=lambda: {"small": 14.0})   # e_small fitted in respcal set A/D (research/15c-micro-euphemia.md I3)
    hourly_gate: str = "hour"
    resp_depth_scale: bool = True
    add_bid_eur_mwh: float | None = -2.0   # 15B price-taking floor; None = must-run
    # constant supply blocks ((zone, MW, EUR/MWh), ...), e.g. Barsebäck (data/market/barseback.json);
    # CLI form "SE4:1200:-2[;...]"
    extra_supply: tuple = ()
    # where the extra_supply blocks of one zone sit in the grid, per named CNEC
    # ((blockZone, cnecName, likeZone), ...): on every row with that name the output of blockZone's
    # extra blocks loads the CNEC with likeZone's PTDF instead of blockZone's (a plant at the edge
    # of its bidding zone, e.g. Ringhals 1-2 in SE3 on SE4's side of Snitt 3,
    # data/market/ringhals12.json). Exact in the LP (it follows the block's dispatch); other zones'
    # blocks and added wind keep the zonal PTDF. CLI form "ZONE:NAME@ZONE[;...]"
    extra_supply_ptdf: tuple = ()

    def __post_init__(self):
        es = self.extra_supply
        if isinstance(es, str):
            es = [x.split(":") for x in es.split(";") if x]
        if any(len(x) != 3 for x in es):
            raise ValueError(f"extra_supply {self.extra_supply!r}: want ZONE:MW:EUR[;...]")
        es = tuple((str(z), float(mw), float(eur)) for z, mw, eur in es)
        for z, mw, eur in es:
            # not below the 15B floor (-2): near_floor / curve_floor read the curve minimum
            if z not in FREE_ZONES or not (mw >= 0 and math.isfinite(mw)) or not -2.0 <= eur <= P_CAP:
                raise ValueError(f"extra_supply entry {(z, mw, eur)}")
        self.extra_supply = es
        xp = self.extra_supply_ptdf
        if isinstance(xp, str):
            xp = [(x.split(":", 1)[0], *x.split(":", 1)[-1].rsplit("@", 1)) for x in xp.split(";") if x]
        if any(len(x) != 3 for x in xp):
            raise ValueError(f"extra_supply_ptdf {self.extra_supply_ptdf!r}: want ZONE:NAME@ZONE[;...]")
        xp = tuple((str(z), str(n), str(lz)) for z, n, lz in xp)
        if (any(z not in FREE_ZONES or not n.strip() or lz not in HUB_IDX for z, n, lz in xp)
                or len({(z, n) for z, n, _ in xp}) != len(xp)):
            raise ValueError(f"extra_supply_ptdf {xp!r}: unknown zone, empty name or a (zone, name) twice")
        self.extra_supply_ptdf = xp


@dataclass
class LPMatrices:
    c: np.ndarray
    A: "coo_matrix"
    row_lo: np.ndarray
    row_hi: np.ndarray
    col_lo: np.ndarray
    col_hi: np.ndarray
    col_names: list
    row_names: list
    delta_cols: np.ndarray
    bal_rows: dict
    bal_base: dict
    fb_rows: np.ndarray
    sum_rows: dict
    pair_cols: dict                   # pair -> (gp_ab, gm_ab, gp_ba, gm_ba)
    ext_cols: dict
    values: dict
    f0: dict
    seg_cols: dict = field(default_factory=dict)
    # (kind "row"|"col", index, zone, d_lo, d_hi): lo(a) = lo(0) + d_lo * a, hi likewise
    param_bounds: list = field(default_factory=list)
    curt_cols: dict = field(default_factory=dict)
    far_cols: dict = field(default_factory=dict)    # far zone -> X column (MW, + = absorbs more)
    far_arcs: dict = field(default_factory=dict)   # hub -> (gp_imp, gm_imp, gp_exp, gm_exp)
    gate_log: dict = field(default_factory=dict)
    floor_cols: dict = field(default_factory=dict)


def build_lp(qh: QH, curves: dict[str, ZoneCurve], prices: dict, fit: DualFit,
             prm: ModelParams, hour: list | None = None) -> LPMatrices:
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
    pending_two: dict = {}
    gate_log = {"closed": [], "wedged": []}
    pending_seg: dict = {}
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
                lo = 0.0
            else:
                lo = -cap
            values[h] = {"v": float(v), "p_obs": p_obs, "P_hat": float(P_hat)}
            if resp and lo < 0:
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

    m = np.maximum(qh.margin, 0.0)
    m[fit.mu > MU_NOISE] = 0.0
    fb_rows = []
    for k in range(len(qh.names)):
        nz = np.flatnonzero(qh.ptdf[k])
        fb_rows.append(row(f"FB[{k}]", [(delta[i], qh.ptdf[k, i]) for i in nz], -np.inf, m[k]))
    sum_rows = {}
    for area in AREAS:
        idx = np.flatnonzero(AREA_MASK[area])
        sum_rows[area] = row(f"SUM[{area}]", [(delta[i], 1.0) for i in idx], 0.0, 0.0)
    fixed_blocks = HOURLY_BLOCKS if prm.hourly_blocks == "fixed" else ()

    bal_rows, bal_base = {}, {}
    param_bounds: list = []
    curt_cols: dict = {}
    floor_cols: dict = {}
    reloc = {}   # zone -> [(FB row, like-zone hub)] for its extra blocks (extra_supply_ptdf)
    for z, n, lz in prm.extra_supply_ptdf:
        reloc.setdefault(z, []).extend((k, HUB_IDX[lz]) for k, nk in enumerate(qh.names) if nk == n)
    for z in FREE_ZONES:
        cv = curves[z]
        ent = [(delta[HUB_IDX[z]], -1.0)]
        fb_ = (prm.add_bid_eur_mwh if prm.add_bid_eur_mwh is not None else -2.0) + 1e-9
        floor_cols[z] = []
        xs = [(eur, mw) for zz, mw, eur in prm.extra_supply if zz == z]
        sp = np.concatenate([cv.supply_price, [e for e, _ in xs]])
        sq = np.concatenate([cv.supply_qty, [m for _, m in xs]])
        n_curve, zreloc = len(cv.supply_price), reloc.get(z, ())
        for s_, (p, q) in enumerate(zip(sp, sq)):
            cq = col(f"q[{z},{s_}]", float(p), 0.0, float(q))
            ent.append((cq, 1.0))
            if p <= fb_:
                floor_cols[z].append(cq)
            if s_ >= n_curve:
                # an extra_supply block: on the relocated CNECs its flow is PTDF[like] * q, so
                # the zonal PTDF[z] * q (via dNP[z]) is corrected by (PTDF[like] - PTDF[z]) * q
                for k, il in zreloc:
                    v = float(qh.ptdf[k, il] - qh.ptdf[k, HUB_IDX[z]])
                    if v != 0.0:
                        rows_i.append(fb_rows[k])
                        rows_j.append(cq)
                        rows_v.append(v)
        for j, (p, q) in enumerate(zip(cv.demand_price, cv.demand_qty)):
            ent.append((col(f"dr[{z},{j}]", -float(p), 0.0, float(q)), -1.0))
        if prm.add_bid_eur_mwh is not None:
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
                col_h = qh.ptdf[:, i]
                mrg = np.maximum(qh.margin, 0.0)
                # allocation rows of this hub: |PTDF| >= 0.5
                sl_exp = float(mrg[col_h <= -0.5].min()) if (col_h <= -0.5).any() else np.inf
                sl_imp = float(mrg[col_h >= 0.5].min()) if (col_h >= 0.5).any() else np.inf
                g_exp = k * px - P_hat
                g_imp = P_hat - px / k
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
                        close = False
                    if close:
                        for nm, c, *_ in routes:
                            cols_hi[c] = 0.0
                        entry["closed"].append(items[0][0])
                        gate_log["closed"].append((h, items[0][0]))
                    else:
                        for nm, c, _ in items:
                            cols_c[c] += G
                            entry["wedge"][nm] = float(G)
                        gate_log["wedged"].append((h, items[0][0]))
            values[h] = entry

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
        cc = prm.circ_cost if ell > 0 else 0.0
        gp_ab = col(f"gp[{n},ab]", eps * (2 if f_ba > 0 else 1) + (cc if f_ab <= 0 else 0.0), 0.0, up)
        gm_ab = col(f"gm[{n},ab]", eps, 0.0, 0.0 if fixed else f_ab)
        gp_ba = col(f"gp[{n},ba]", eps * (2 if f_ab > 0 else 1) + (cc if f_ba <= 0 else 0.0), 0.0, up)
        gm_ba = col(f"gm[{n},ba]", eps, 0.0, 0.0 if fixed else f_ba)
        pair_cols[n] = (gp_ab, gm_ab, gp_ba, gm_ba)
        Pa, Pb = fit.P[ia], fit.P[ib]
        v_ab = -Pa + (1.0 - ell) * Pb
        v_ba = -Pb + (1.0 - ell) * Pa
        blocked, wedged = [], {}
        hour_min = _hour_min_pair_gains(a, b, ell, hour) if (
            prm.hourly_gate == "hour" and n in HOURLY_GATE_LINKS and hour) else None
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

    seg_cols: dict = {}
    for h, (ivs, depth) in pending_seg.items():
        slope = prm.nr_k / depth / 1000.0   # EUR/MWh per MW absorbed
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

    def two_sided(tag, centre, e, link_row, sign):
        # sign +1: Nordic row Delta + abs - inj = 0; far node X = abs - inj (> 0 absorbs more)
        w, n = prm.resp_seg_mw, prm.resp_nseg
        cols_h = []
        for jj in range(1, n + 2):
            tail = jj == n + 1
            off = (n * w if tail else (jj - 0.5) * w) / e
            ub = np.inf if tail else w
            va = max(centre - off, P_FLOOR)
            ca = col(f"abs[{tag},{jj}]", -(va - eps), 0.0, ub)
            cols_h.append(ca)
            rows_i.append(link_row); rows_j.append(ca); rows_v.append(sign * 1.0)
            if prm.resp_two_sided:
                vi = min(centre + off, P_CAP)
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
                hi = max(hi, lo)
                self.h.changeColBounds(int(j), lo if np.isfinite(lo) else -inf,
                                       hi if np.isfinite(hi) else inf)

    def _run(self) -> Solution:
        self.h.run()
        st = self.h.getModelStatus()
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
    return build_lp(qh, curves, prices, fit, prm)
