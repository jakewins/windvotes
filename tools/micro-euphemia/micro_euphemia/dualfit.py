"""Per-QH duals of the FB domain: hub prices consistent with the published domain and close
to the observed prices / Euphemia's published shadow prices.

Why: the clearing LP holds every non-free zone at a fixed value.  Those values must be duals of
the published domain at NP0, otherwise the LP arbitrages the inconsistencies and leaves the
observed point even with zero added wind.

KKT of the welfare LP (max W s.t. sum_{h in area A} NP_h = 0 for A in {Nordic, DK1},
PTDF NP <= RAM):
    P_h = pi_{area(h)} - sum_k mu_k PTDF[k, h],    mu_k >= 0,  mu_k = 0 unless row k binds.
(Verified on Euphemia's published shadow prices to 0.009 EUR/MWh, research/15c-fb-conventions.md
§1.)  Internal HVDC pair a->b with loss l (f_ab >= 0 delivers (1-l) f_ab at b):
    -P_a + (1-l) P_b <= 0,  with equality if f_ab > 0       (and the same for b->a).
These are soft: the pair is an ATC line in Euphemia with ramping limits that are not in the
FB file, so observed prices can violate them; a remaining violation is read as an unseen flow
limit and the clearing LP blocks the profitable direction (model.py, "HVDC gate").

Dual source
  * "published" (primary, when data/raw/jao/shadowprice_<CET day>.json.gz exists, via
    shadowprices.load_shadow_prices, joined on mrId): Euphemia's mu_k are the stage-2 target
    with a heavy weight (w_pub per EUR/MWh of |mu_k - mu_pub_k|); pi_N, pi_DK1 are fitted.
    Result: the published duals, up to the small changes that make SE3 and SE4 exact
    (price rounding, 0.01 EUR/MWh).
  * "fit" (fallback, and cross-check): mu fitted on rows binding at NP0 (margin <= tau).
One LP in two stages:
  stage 1: minimise |P_SE3 - p_SE3| + |P_SE4 - p_SE4|   ("hard if feasible")
  stage 2: stage-1 cost <= optimum + 1e-4; minimise
             w_pub * sum_k |mu_k - mu_pub_k|          (published source only)
           + w_hvdc * internal-HVDC KKT violations   (fit mode only; 0 with published mu,
             else they pull pi_DK1 off the observed DK1 price: -61 EUR/MWh at 2026-11-09 16:15)
           + w_nordic * sum_{other Nordic zones with a price} |P_z - p_z|
           + external terms + w_mu_reg * sum mu
External hub h (far price p_x, loss l_h): import (NP0_h > thr) is consistent with
P_h >= p_x/(1-l), export with P_h <= (1-l) p_x (an outside constraint - Core AHC, Baltic NTC,
or the ATC-line capacity itself, which Euphemia prices on the ATC line and not in mu - explains
the gap).  The "inconsistent" side is penalised with w_ext_incons, the consistent side with
w_ext_cons; zero flow: only outside [(1-l)p_x, p_x/(1-l)], with w_ext_cons.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix

from .fbdata import (AREA_OF, EXTERNAL, EXTERNAL_LOSS, FREE_ZONES, HUB_IDX, HUBS, INTERNAL_LOSS,
                     INTERNAL_PAIRS, QH, ZONES, cet_day)


@dataclass
class DualFitParams:
    source: str = "auto"          # "auto" (published if available) | "published" | "fit"
    tau_mw: float = 1.0
    flow_thr_mw: float = 1.0
    w_pub: float = 100.0
    w_nordic: float = 1.0
    w_hvdc: float = 10.0          # fit mode
    w_hvdc_pub: float = 0.0       # published mode: observed prices pin pi; pair-KKT gaps are
                                  # ATC-line rents / ramping (handled by the HVDC gate)
    w_ext_incons: float = 1.0
    w_ext_cons: float = 0.01
    w_mu_reg: float = 1e-6
    stage1_tol: float = 1e-4
    internal_loss: dict = field(default_factory=lambda: dict(INTERNAL_LOSS))
    ext_loss: dict = field(default_factory=lambda: dict(EXTERNAL_LOSS))


@dataclass
class DualFit:
    P: np.ndarray              # (31,) hub prices, HUBS order
    pi: dict                   # area -> balance dual
    mu: np.ndarray             # (K,)
    binding: np.ndarray        # (K,) bool, rows allowed a mu (margin <= tau or mu_pub > 0)
    resid: dict                # zone/hub -> P - observed (EUR/MWh)
    hvdc_kkt_viol: dict        # pair name -> max KKT violation (EUR/MWh)
    stage1: float              # min |SE3|+|SE4| residual
    stage2: float
    status: str
    source: str                # "published" | "fit"
    mu_pub: np.ndarray | None = None
    mu_pub_dev: float = float("nan")    # max |mu - mu_pub|


def published_mu(qh: QH) -> np.ndarray | None:
    """Euphemia's mu per row of qh (0 for rows without a published value), or None."""
    try:
        from .shadowprices import load_shadow_prices
    except ImportError:
        return None
    day = load_shadow_prices(cet_day(qh.ts_utc))
    m = day.get(qh.ts_utc) if day else None
    if not m:
        return None
    return np.array([m.get(r, 0.0) for r in qh.mrids])


class _Terms:
    """Collects  expr(y) - target = s+ - s-  with weights (w+, w-) and a stage."""

    def __init__(self):
        self.rows, self.tgt, self.wp, self.wm, self.stage = [], [], [], [], []

    def add(self, coef, target, wp, wm, stage):
        if wp == 0 and wm == 0:
            return
        self.rows.append(coef)
        self.tgt.append(target)
        self.wp.append(wp)
        self.wm.append(wm)
        self.stage.append(stage)


def fit(qh: QH, prices: dict[str, float | None], prm: DualFitParams | None = None) -> DualFit:
    prm = prm or DualFitParams()
    K = len(qh.names)
    mu_pub = None if prm.source == "fit" else published_mu(qh)
    if prm.source == "published" and mu_pub is None:
        return DualFit(np.full(31, np.nan), {}, np.zeros(K), np.zeros(K, bool), {}, {}, np.nan,
                       np.nan, "no_published_mu", "published")
    binding = qh.margin <= prm.tau_mw
    if mu_pub is not None:
        binding |= mu_pub > 0
    B = np.flatnonzero(binding)
    nb = len(B)
    ny = 2 + nb                      # y = [pi_N, pi_DK1, mu_B]
    coefP = np.zeros((31, ny))
    for h in HUBS:
        coefP[HUB_IDX[h], 0 if AREA_OF[h] == "NORDIC" else 1] = 1.0
    coefP[:, 2:] = -qh.ptdf[B, :].T

    T = _Terms()
    for z in ZONES:
        p = prices.get(z.lower())
        if p is None:
            continue
        if z in FREE_ZONES:
            T.add(coefP[HUB_IDX[z]], p, 1.0, 1.0, 1)
        else:
            T.add(coefP[HUB_IDX[z]], p, prm.w_nordic, prm.w_nordic, 2)
    for a, b, n in INTERNAL_PAIRS:
        ell = prm.internal_loss[n]
        ia, ib = HUB_IDX[a], HUB_IDX[b]
        f_ab, f_ba = max(-qh.np0[ia], 0.0), max(-qh.np0[ib], 0.0)
        w = prm.w_hvdc if mu_pub is None else prm.w_hvdc_pub
        T.add(-coefP[ia] + (1 - ell) * coefP[ib], 0.0, w, w if f_ab > prm.flow_thr_mw else 0.0, 2)
        T.add(-coefP[ib] + (1 - ell) * coefP[ia], 0.0, w, w if f_ba > prm.flow_thr_mw else 0.0, 2)
    for h, sfx in EXTERNAL.items():
        px = prices.get(sfx)
        if px is None:
            continue
        ell = prm.ext_loss.get(h, 0.0)
        imp_val, exp_val = px / (1 - ell), px * (1 - ell)
        n0 = qh.np0[HUB_IDX[h]]
        c = coefP[HUB_IDX[h]]
        if n0 > prm.flow_thr_mw:
            T.add(c, imp_val, prm.w_ext_cons, prm.w_ext_incons, 2)
        elif n0 < -prm.flow_thr_mw:
            T.add(c, exp_val, prm.w_ext_incons, prm.w_ext_cons, 2)
        else:
            T.add(c, imp_val, prm.w_ext_cons, 0.0, 2)
            T.add(c, exp_val, 0.0, prm.w_ext_cons, 2)
    if mu_pub is not None:
        for j, k in enumerate(B):
            e = np.zeros(ny)
            e[2 + j] = 1.0
            T.add(e, mu_pub[k], prm.w_pub, prm.w_pub, 2)

    nt = len(T.rows)
    A = np.array(T.rows) if nt else np.zeros((0, ny))
    Aeq = csr_matrix(np.hstack([A, -np.eye(nt), np.eye(nt)]))
    beq = np.array(T.tgt)
    bounds = [(None, None)] * 2 + [(0.0, None)] * nb + [(0.0, None)] * (2 * nt)
    stage = np.array(T.stage)
    wp, wm = np.array(T.wp), np.array(T.wm)
    c1 = np.concatenate([np.zeros(ny), np.where(stage == 1, wp, 0.0), np.where(stage == 1, wm, 0.0)])
    src = "published" if mu_pub is not None else "fit"
    r1 = linprog(c1, A_eq=Aeq, b_eq=beq, bounds=bounds, method="highs")
    if r1.status != 0:
        return DualFit(np.full(31, np.nan), {}, np.zeros(K), binding, {}, {}, np.nan, np.nan,
                       f"stage1_failed:{r1.message}", src, mu_pub)
    opt1 = float(r1.fun)
    reg = np.zeros(ny)
    reg[2:] = prm.w_mu_reg
    c2 = np.concatenate([reg, np.where(stage == 2, wp, 0.0), np.where(stage == 2, wm, 0.0)])
    r2 = linprog(c2, A_ub=c1[None, :], b_ub=[opt1 + prm.stage1_tol], A_eq=Aeq, b_eq=beq,
                 bounds=bounds, method="highs")
    if r2.status != 0:
        x, status, opt2 = r1.x, f"stage2_failed:{r2.message}", np.nan
    else:
        x, status, opt2 = r2.x, "ok", float(r2.fun)
    y = x[:ny]
    P = coefP @ y
    mu = np.zeros(K)
    mu[B] = y[2:]
    resid = {}
    for z in ZONES:
        p = prices.get(z.lower())
        if p is not None:
            resid[z] = float(P[HUB_IDX[z]] - p)
    for h, sfx in EXTERNAL.items():
        px = prices.get(sfx)
        if px is not None:
            resid[h] = float(P[HUB_IDX[h]] - px)
    kkt = {}
    for a, b, n in INTERNAL_PAIRS:
        ell = prm.internal_loss[n]
        Pa, Pb = P[HUB_IDX[a]], P[HUB_IDX[b]]
        v = max(-Pa + (1 - ell) * Pb, -Pb + (1 - ell) * Pa, 0.0)
        if -qh.np0[HUB_IDX[a]] > prm.flow_thr_mw:
            v = max(v, abs(-Pa + (1 - ell) * Pb))
        if -qh.np0[HUB_IDX[b]] > prm.flow_thr_mw:
            v = max(v, abs(-Pb + (1 - ell) * Pa))
        kkt[n] = float(v)
    dev = float(np.abs(mu - mu_pub).max()) if mu_pub is not None and K else float("nan")
    return DualFit(P, {"NORDIC": float(y[0]), "DK1": float(y[1])}, mu, binding, resid, kkt,
                   opt1, opt2, status, src, mu_pub, dev)
