"""Public entry point: clear one QH with extra price-taking injection in SE3/SE4."""

from __future__ import annotations

import math
from collections import OrderedDict
from dataclasses import dataclass, replace
from datetime import datetime, timedelta

import numpy as np

from . import curves as C
from .dualfit import DualFit, fit as dual_fit
from .fbdata import ABSORBERS, EXTERNAL, FREE_ZONES, HUB_IDX, QH, UTC, load_qh
from .model import LPMatrices, ModelParams, QHModel, build_lp
from .prices import prices_at

HUBS_OF_INTEREST = ("SE4_BC", "SE4_NB", "SE4_SP", "SE4_SWL", "SE3_SWL", "SE3_KS", "SE3_FS",
                    "DK2_KO", "DK1_DE", "DK2", "DK2_SB")


@dataclass
class Prepared:
    qh: QH
    prices: dict
    fit: DualFit
    curves: dict
    lp: LPMatrices
    model: QHModel
    curve_label: str


_CACHE: "OrderedDict[tuple, Prepared]" = OrderedDict()
_CACHE_MAX = 64
_FIT_CACHE: dict = {}   # duals do not depend on the neighbour / curve parameters


def _norm_ts(ts) -> datetime:
    if isinstance(ts, str):
        ts = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=UTC)
    return ts.astimezone(UTC)


def _fit_for(ts, qh, pr, prm):
    fk = (ts, repr(prm.fit))
    f = _FIT_CACHE.get(fk)
    if f is None:
        f = dual_fit(qh, pr, prm.fit)
        _FIT_CACHE[fk] = f
        if len(_FIT_CACHE) > 4 * _CACHE_MAX:
            _FIT_CACHE.pop(next(iter(_FIT_CACHE)))
    return f


def prepare(ts_utc, *, curves: str = "auto", prm: ModelParams | None = None,
            variant: str = "curves", dr: bool = True) -> Prepared | str:
    """Load data, fit duals and build the LP of one QH.  Returns a status string on failure."""
    prm = prm or ModelParams()
    ts = _norm_ts(ts_utc)
    key = (ts, curves, variant, dr, repr(prm))
    if key in _CACHE:
        _CACHE.move_to_end(key)
        return _CACHE[key]
    qh = load_qh(ts)
    if qh is None:
        return "no_fb_data"
    pr = prices_at(ts)
    cv = {}
    for z in FREE_ZONES:
        c = C.get_curve(ts, z, source=curves, np0=qh.np0_of(z), p_obs=pr.get(z.lower()),
                        variant=variant, dr=dr)
        if c is None:
            return "no_curves" if curves == "15b" else "no_price"
        cv[z] = c
    f = _fit_for(ts, qh, pr, prm)
    if not f.status.startswith("ok"):
        return "dualfit_failed"
    hour = None
    if prm.hourly_gate == "hour":
        # the 4 QHs of the clock hour (CET hours start on full UTC hours): their duals decide
        # whether KS / FS / SwePol are capped for the whole hour (review-3 M1)
        h0 = ts.replace(minute=0, second=0, microsecond=0)
        hour = []
        for k in range(4):
            t2 = h0 + timedelta(minutes=15 * k)
            q2 = qh if t2 == ts else load_qh(t2)
            if q2 is None:
                continue
            f2 = f if t2 == ts else _fit_for(t2, q2, prices_at(t2), prm)
            if f2.status.startswith("ok"):
                hour.append((q2, f2))
    lp = build_lp(qh, cv, pr, f, prm, hour=hour)
    p = Prepared(qh, pr, f, cv, lp, QHModel(lp, prm), "+".join(sorted({c.label for c in cv.values()})))
    _CACHE[key] = p
    if len(_CACHE) > _CACHE_MAX:
        _CACHE.popitem(last=False)
    return p


def clear_qh(ts_utc, added_mw: dict[str, float] | None = None, *, curves: str = "auto",
             cap: float | None = None, prices: bool = True, prm: ModelParams | None = None,
             variant: str = "curves", dr: bool = True, binding_tol_mw: float = 1e-3) -> dict:
    """Clear SE3+SE4 at QH ts_utc (QH start, UTC) with added_mw = {"SE3": MW, "SE4": MW} of
    extra price-taking injection.

    Returns a dict:
      status                      "ok" | "no_fb_data" | "no_curves" | "no_price" |
                                  "dualfit_failed" | "infeasible:<highs status>"
      price_se3, price_se4        EUR/MWh, midpoint rule (±delta finite differences)
      price_range_se3/se4         (left, right) derivatives: price for one MW less / more
      dual_price_se3/se4          raw HiGHS dual of the balance row (one subgradient)
      net_position_se3/se4        MW, JAO convention (+ = net export / injection)
      np0_se3/se4, p_obs_se3/se4  observed point
      hub_np, hub_delta           NP and change for HUBS_OF_INTEREST (SWL flow SE3->SE4 =
                                  -hub_np["SE3_SWL"])
      absorbed_mw                 per absorber zone / external hub: -Delta (MW absorbed)
      binding                     [(row name, type, mu EUR/MWh per MW)] rows active in the
                                  solution with nonzero dual
      dualfit                     residuals (P_hat - observed) per zone/hub, HVDC KKT
                                  violations, stage objectives, n binding rows at NP0
      curve_source, cap_mw, circulation_fixed
    """
    added = {z: float((added_mw or {}).get(z, 0.0)) for z in FREE_ZONES}
    prm = prm or ModelParams()
    if cap is not None and cap != prm.cap_mw:   # review-1 L1: only override prm if given
        prm = replace(prm, cap_mw=cap)
    ts = _norm_ts(ts_utc)
    p = prepare(ts, curves=curves, prm=prm, variant=variant, dr=dr)
    base = {"ts_utc": ts, "added_mw": added, "cap_mw": prm.cap_mw}
    if isinstance(p, str):
        return {**base, "status": p}
    sol = p.model.solve(added)
    if sol.status != "ok":
        return {**base, "status": f"infeasible:{sol.status}", "curve_source": p.curve_label}
    lp, qh = p.lp, p.qh
    x = sol.x
    delta = x[lp.delta_cols]
    np_new = qh.np0 + delta
    out = {**base, "status": "ok", "curve_source": p.curve_label}
    for z in FREE_ZONES:
        zl = z.lower()
        out[f"dual_price_{zl}"] = float(sol.row_dual[lp.bal_rows[z]])
        out[f"net_position_{zl}"] = float(np_new[HUB_IDX[z]])
        out[f"np0_{zl}"] = float(qh.np0[HUB_IDX[z]])
        out[f"p_obs_{zl}"] = p.prices.get(zl)
        out[f"curve_floor_{zl}"] = float(p.curves[z].supply_price.min())
    if prices:
        pz = p.model.prices(added, sol.obj)
        for z in FREE_ZONES:
            zl = z.lower()
            out[f"price_{zl}"] = pz[z]["price"]
            out[f"price_range_{zl}"] = (pz[z]["left"], pz[z]["right"])
    out["hub_np"] = {h: float(np_new[HUB_IDX[h]]) for h in HUBS_OF_INTEREST}
    out["hub_delta"] = {h: float(delta[HUB_IDX[h]]) for h in HUBS_OF_INTEREST}
    out["absorbed_mw"] = {h: float(-delta[HUB_IDX[h]]) for h in (*ABSORBERS, *EXTERNAL)}
    for z in FREE_ZONES:
        cols = [i for i, n in enumerate(lp.col_names) if n.startswith((f"spill[{z}", f"lol[{z}"))]
        out[f"spill_lol_{z.lower()}"] = tuple(float(x[i]) for i in cols)
    # binding rows in the solution: active and with a nonzero dual
    fb_act = sol.row_act[lp.fb_rows]
    fb_dual = sol.row_dual[lp.fb_rows]
    ub = lp.row_hi[lp.fb_rows]
    act = (ub - fb_act <= binding_tol_mw) & (np.abs(fb_dual) > 1e-7)
    out["binding"] = sorted(((qh.names[k], qh.types[k], float(-fb_dual[k]))
                             for k in np.flatnonzero(act)), key=lambda t: -abs(t[2]))
    out["area_price_pi"] = {a: float(sol.row_dual[r]) for a, r in lp.sum_rows.items()}
    f = p.fit
    out["dualfit"] = {"source": f.source, "mu_pub_max_dev": f.mu_pub_dev, "pi": f.pi,
                      "resid": f.resid, "hvdc_kkt_viol": f.hvdc_kkt_viol, "stage1": f.stage1,
                      "stage2": f.stage2, "n_binding_np0": int(f.binding.sum()),
                      "binding_np0": sorted(((qh.names[k], float(f.mu[k]))
                                             for k in np.flatnonzero(f.mu > 1e-6)),
                                            key=lambda t: -t[1])}
    out["circulation_fixed"] = list(p.model.fixed_circulation)
    # added-wind curtailment (review-1 H3) and last-resort spill / loss of load
    for z in FREE_ZONES:
        zl = z.lower()
        cc = lp.curt_cols.get(z)
        out[f"curtailed_mw_{zl}"] = float(x[cc]) if cc is not None else 0.0
        sp, ll = out[f"spill_lol_{zl}"]
        out[f"spill_flag_{zl}"] = bool(sp > 1e-6 or ll > 1e-6)
        # review-3 L1: price-taking supply not dispatched = existing 15B supply at <= the bid
        # backed down + added wind curtailed (relative to full dispatch of both)
        fc = lp.floor_cols.get(z, [])
        out[f"displaced_floor_supply_mw_{zl}"] = float(
            sum(lp.col_hi[j] - x[j] for j in fc)) + out[f"curtailed_mw_{zl}"]
    out["far_absorbed_mw"] = {zf: float(x[j]) for zf, j in lp.far_cols.items()}
    # review-1 M3: exploding row duals
    fbd = np.abs(sol.row_dual[lp.fb_rows]) if len(lp.fb_rows) else np.zeros(1)
    out["max_fb_dual"] = float(fbd.max())
    out["dual_flag"] = bool(fbd.max() > 1e4)
    out["gates"] = {"closed": len(lp.gate_log.get("closed", [])),
                    "wedged": len(lp.gate_log.get("wedged", [])),
                    "closed_list": list(lp.gate_log.get("closed", []))}
    return out
