"""FB-domain duals (hub prices) per QH consistent with NP0; see research/15c-micro-euphemia.md and 15c-fb-conventions.md."""

from __future__ import annotations

import warnings
from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix

from .fbdata import (AREA_OF, EXTERNAL, EXTERNAL_LOSS, FREE_ZONES, HUB_IDX, HUBS, INTERNAL_LOSS,
                     INTERNAL_PAIRS, QH, ZONES, cet_day)

# Published mu below this is Euphemia solver noise (all 38 k such rows <= 1.3e-7, margins to 14 GW);
# real mu >= 3.2e-5 at |margin| <= 3e-5 MW (6 116 QH; research/15c-micro-euphemia.md §D9).
MU_NOISE = 1e-6


@dataclass
class DualFitParams:
    source: str = "auto"          # "auto" | "published" | "fit"
    tau_mw: float = 1.0
    flow_thr_mw: float = 1.0
    w_pub: float = 100.0
    w_nordic: float = 1.0
    w_hvdc: float = 10.0
    w_hvdc_pub: float = 0.0
    w_ext_incons: float = 1.0
    w_ext_cons: float = 0.01
    w_mu_reg: float = 1e-6
    stage1_tol: float = 1e-4
    internal_loss: dict = field(default_factory=lambda: dict(INTERNAL_LOSS))
    ext_loss: dict = field(default_factory=lambda: dict(EXTERNAL_LOSS))


@dataclass
class DualFit:
    P: np.ndarray
    pi: dict
    mu: np.ndarray
    binding: np.ndarray
    resid: dict                # P - observed
    hvdc_kkt_viol: dict
    stage1: float
    stage2: float
    status: str
    source: str
    mu_pub: np.ndarray | None = None
    mu_pub_dev: float = float("nan")


def published_mu(qh: QH) -> np.ndarray | None:
    try:
        from .shadowprices import load_shadow_prices
    except ImportError:
        return None
    day = load_shadow_prices(cet_day(qh.ts_utc))
    m = day.get(qh.ts_utc) if day else None
    if not m:
        return None
    mu = np.array([m.get(r, 0.0) for r in qh.mrids])
    mu[mu < MU_NOISE] = 0.0
    return mu


class _Terms:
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
        slack = (mu_pub > 0) & ~binding
        if slack.any():
            warnings.warn(f"{qh.ts_utc}: published mu >= MU_NOISE on {slack.sum()} rows with margin > "
                          f"tau (max {qh.margin[slack].max():.1f} MW); they will be pinned")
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
