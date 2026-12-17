"""Exact batch clearing of one QH at many points by caching optimal bases; see research/15c-micro-euphemia.md, "Batch engine"."""

from __future__ import annotations

import math
import os
import time
from dataclasses import dataclass, field, replace

import highspy
import numpy as np

from .api import HUBS_OF_INTEREST, prepare
from .fbdata import ABSORBERS, FREE_ZONES, HUB_IDX
from .model import ModelParams, bidir_links

FEAS_TOL = 1e-7          # MW
COEF_TOL = 1e-12
FLOOR_TOL = 0.5          # EUR/MWh above the lowest supply step
SPILL_TOL = 1.0          # MW

OUT_FLOAT = (["price_se3_eur_mwh", "price_se4_eur_mwh",
              "price_left_se3_eur_mwh", "price_right_se3_eur_mwh",
              "price_left_se4_eur_mwh", "price_right_se4_eur_mwh",
              "net_position_se3_mw", "net_position_se4_mw"]
             + [f"np_{h.lower()}_mw" for h in HUBS_OF_INTEREST]
             + ["spill_se3_mw", "spill_se4_mw", "lol_se3_mw", "lol_se4_mw",
                "curtailed_mw_se3", "curtailed_mw_se4",
                "displaced_floor_supply_mw_se3", "displaced_floor_supply_mw_se4"]
             + [f"far_absorbed_{z}_mw" for z in ("de_lu", "nl", "lt", "pl", "ee")]
             + ["nordic_absorbed_total_mw", "max_fb_dual"])
OUT_BOOL = ["near_floor_se3", "near_floor_se4", "spill_se3", "spill_se4", "lol_se3", "lol_se4",
            "direct_solve", "dual_flag"]
FAR = ("de_lu", "nl", "lt", "pl", "ee")
DUAL_FLAG = 1e4


@dataclass
class Region:
    key: bytes
    G: np.ndarray          # region = {a : G a <= h + FEAS_TOL}
    h: np.ndarray
    C0: float              # C(a) = C0 + g . a
    g: np.ndarray
    X0: np.ndarray         # x_O(a) = X0 + DX a
    DX: np.ndarray
    a_star: np.ndarray = None
    G_all: np.ndarray = None
    h_all: np.ndarray = None
    maxdual: float = float("nan")


@dataclass
class EngineStats:
    n_points: int = 0
    n_lookups: int = 0
    n_regions: int = 0
    n_solves: int = 0
    n_direct: int = 0
    n_self: int = 0
    t_prepare: float = 0.0
    t_solve: float = 0.0
    t_region: float = 0.0
    t_assign: float = 0.0
    extra: dict = field(default_factory=dict)


def _morton_order(P: np.ndarray, cell: float = 16.0) -> np.ndarray:
    q = np.floor((P - P.min(axis=0)) / cell).astype(np.uint64)
    q = np.minimum(q, np.uint64(0xFFFF))

    def spread(v):
        v = (v | (v << np.uint64(8))) & np.uint64(0x00FF00FF)
        v = (v | (v << np.uint64(4))) & np.uint64(0x0F0F0F0F)
        v = (v | (v << np.uint64(2))) & np.uint64(0x33333333)
        v = (v | (v << np.uint64(1))) & np.uint64(0x55555555)
        return v
    key = spread(q[:, 0]) | (spread(q[:, 1]) << np.uint64(1))
    return np.lexsort((P[:, 1], P[:, 0], key))


def param_bounds(lp, zones) -> list[tuple[int, int, float, float]]:
    """[(index into (cols, rows), zone k, d_lo, d_hi)]: lo(a) = lo(0) + d_lo a_k, hi likewise."""
    n = lp.A.shape[1]
    zk = {z: k for k, z in enumerate(zones)}
    spec = getattr(lp, "param_bounds", None)
    if not spec:
        spec = [("row", lp.bal_rows[z], z, -1.0, -1.0) for z in zones]
    out = []
    for kind, i, z, dlo, dhi in spec:
        out.append((int(i) if kind == "col" else n + int(i), zk[z], float(dlo), float(dhi)))
    return out


class QHEngine:

    def __init__(self, prepared, feas_tol: float = FEAS_TOL):
        self.p = prepared
        lp = prepared.lp
        self.lp = lp
        self.model = prepared.model
        self.feas_tol = feas_tol
        A = lp.A.tocsc()
        self.m, self.n = A.shape
        self.Ad = A.toarray()
        self.Asp = A.tocsr()
        self.zones = list(FREE_ZONES)
        self.lo0 = np.concatenate([lp.col_lo, lp.row_lo]).astype(float)
        self.hi0 = np.concatenate([lp.col_hi, lp.row_hi]).astype(float)
        self.Llo = np.zeros((self.n + self.m, 2))
        self.Lhi = np.zeros((self.n + self.m, 2))
        for zi, k, dlo, dhi in param_bounds(lp, self.zones):
            self.Llo[zi, k] += dlo
            self.Lhi[zi, k] += dhi
        self.par = np.flatnonzero((self.Llo != 0).any(axis=1) | (self.Lhi != 0).any(axis=1))
        self.colpar = self.par[self.par < self.n]
        self.cost = np.concatenate([lp.c, np.zeros(self.m)])
        names = lp.col_names
        self.spill = [names.index(f"spill[{z}]") for z in self.zones]
        self.lol = [names.index(f"lol[{z}]") for z in self.zones]
        self.hub_cols = [int(lp.delta_cols[HUB_IDX[h]]) for h in HUBS_OF_INTEREST]
        self.zone_cols = [int(lp.delta_cols[HUB_IDX[z]]) for z in self.zones]
        self.pairs = bidir_links(lp)
        pair_c = [c for _, cols, _ in self.pairs for c in cols]
        self.curt = [lp.curt_cols[z] for z in self.zones if z in getattr(lp, "curt_cols", {})]
        self.far = [lp.far_cols[z] for z in FAR if z in getattr(lp, "far_cols", {})]
        self.far_names = [z for z in FAR if z in getattr(lp, "far_cols", {})]
        self.absorber = [int(lp.delta_cols[HUB_IDX[z]]) for z in ABSORBERS]
        cols = self.zone_cols + self.hub_cols + self.spill + self.lol
        self.o_curt = len(cols)
        cols += self.curt
        self.o_far = len(cols)
        cols += self.far
        self.o_abs = len(cols)
        cols += self.absorber
        fl = getattr(lp, "floor_cols", {})
        self.floor = [list(fl.get(z, [])) for z in self.zones]
        self.floor_cap = [float(sum(lp.col_hi[j] for j in f)) for f in self.floor]
        self.o_floor = []
        for f in self.floor:
            self.o_floor.append((len(cols), len(cols) + len(f)))
            cols += f
        self.o_pairs = len(cols)
        self.out_cols = np.array(cols + pair_c)
        self.fb_rows = np.asarray(lp.fb_rows)
        self.regions: list[Region] = []
        self.keys: set[bytes] = set()
        self.box = None
        self.stats = EngineStats()

    def _restore_bounds(self):
        mdl = self.model
        for j, (lo, hi) in mdl._saved_bounds.items():
            mdl.h.changeColBounds(j, lo, hi)
        mdl._saved_bounds = {}
        mdl.fixed_circulation = []

    def _solve_plain(self, a: np.ndarray):
        self._restore_bounds()
        t = time.perf_counter()
        self.model._set_added({z: float(a[k]) for k, z in enumerate(self.zones)})
        s = self.model._run()
        self.stats.n_solves += 1
        self.stats.t_solve += time.perf_counter() - t
        return s

    def _resid(self, D, bv, isc, R) -> float:
        Dx = np.zeros((self.n, 2))
        Dx[bv[isc]] = D[isc]
        res = self.Asp @ Dx - R
        res[-1 - bv[~isc]] -= D[~isc]
        return float(np.abs(res).max() / max(1.0, np.abs(D).max(), np.abs(R).max()))

    def _basis_solve(self, bv, isc, R):
        # HiGHS' logical for row i is -(row activity): flip sign on logicals
        try:
            cols = []
            for k in range(R.shape[1]):
                st, x = self.model.h.getBasisSolve(np.ascontiguousarray(R[:, k]))
                if st != highspy.HighsStatus.kOk:
                    return None
                cols.append(np.asarray(x, float))
        except Exception:
            return None
        D = np.column_stack(cols)
        D[~isc] *= -1.0
        if not np.isfinite(D).all() or self._resid(D, bv, isc, R) > 1e-8:
            return None
        return D

    def _region(self, a: np.ndarray, sol, box) -> Region | None:
        t = time.perf_counter()
        st, bv = self.model.h.getBasicVariables()
        bv = np.asarray(bv)
        if len(bv) != self.m:
            return None
        idx = np.where(bv >= 0, bv, self.n + (-1 - bv))
        isb = np.zeros(self.n + self.m, bool)
        isb[idx] = True
        zfull = np.concatenate([sol.x, sol.row_act])
        lo0, Llo = self.lo0, self.Llo
        cl = self.colpar[(self.hi0[self.colpar] + self.Lhi[self.colpar] @ a)
                         < (self.lo0[self.colpar] + self.Llo[self.colpar] @ a)]
        hi0, Lhi = self.hi0, self.Lhi
        if len(cl):
            hi0, Lhi = hi0.copy(), Lhi.copy()
            hi0[cl], Lhi[cl] = lo0[cl], Llo[cl]
        hi_a = hi0 + Lhi @ a
        at_hi = np.abs(zfull - hi_a) <= 1e-9 * np.maximum(1.0, np.abs(hi_a))
        at_hi[isb] = False
        Dfull = np.zeros((self.n + self.m, 2))
        lo_a = lo0 + Llo @ a
        dual = None
        for j in self.par:
            if isb[j]:
                continue
            on_lo = abs(zfull[j] - lo_a[j]) <= 1e-9 * max(1.0, abs(lo_a[j]))
            if at_hi[j] and on_lo:
                # lo = hi at a*: reduced cost sign picks the bound (min: d < 0 -> upper)
                if dual is None:
                    so = self.model.h.getSolution()
                    dual = np.concatenate([np.asarray(so.col_dual), np.asarray(so.row_dual)])
                at_hi[j] = dual[j] < 0
                on_lo = not at_hi[j]
            if at_hi[j]:
                Dfull[j] = Lhi[j]
            elif on_lo:
                Dfull[j] = Llo[j]
        key = (np.sort(idx).astype(np.int32).tobytes() + np.packbits(at_hi).tobytes()
               + np.asarray(cl, np.int32).tobytes())
        dN = Dfull[: self.n]
        R = -(self.Asp @ dN)
        R += Dfull[self.n:]
        isc = bv >= 0
        D = self._basis_solve(bv, isc, R)
        if D is None:
            self.stats.extra["numpy_basis_solves"] = self.stats.extra.get("numpy_basis_solves", 0) + 1
            B = np.zeros((self.m, self.m))
            B[:, isc] = self.Ad[:, bv[isc]]
            B[-1 - bv[~isc], np.flatnonzero(~isc)] = -1.0
            try:
                D = np.linalg.solve(B, R)
            except np.linalg.LinAlgError:
                return None
            if self._resid(D, bv, isc, R) > 1e-8:
                return None
        D[np.abs(D) < COEF_TOL] = 0.0
        zB = zfull[idx]
        v0 = zB - D @ a
        G, hh = [], []
        for bnd0, LB, sign in ((lo0[idx], Llo[idx], -1.0), (hi0[idx], Lhi[idx], 1.0)):
            fin = np.isfinite(bnd0)
            coef = sign * (D - LB)
            rhs = sign * (bnd0 - v0)
            nz = fin & (np.abs(coef).max(axis=1) > 0)
            G.append(coef[nz])
            hh.append(rhs[nz])
        cons = (self.Llo - self.Lhi)[self.par]
        rhs = (self.hi0 - self.lo0)[self.par]
        clp = np.isin(self.par, cl)
        cons[clp], rhs[clp] = -cons[clp], -rhs[clp]
        nz = np.isfinite(rhs) & (np.abs(cons).max(axis=1) > 0)
        G.append(cons[nz])
        hh.append(rhs[nz])
        G = np.vstack(G)
        hh = np.concatenate(hh)
        G_all, h_all = G, hh
        G, hh = self._filter(G, hh, box)
        Dfull[idx] = D
        g = self.cost @ Dfull
        C0 = float(sol.obj - g @ a)
        DX = Dfull[self.out_cols]
        X0 = sol.x[self.out_cols] - DX @ a
        self.stats.t_region += time.perf_counter() - t
        return Region(key, G, hh, C0, g, X0, DX, a.copy(), G_all, h_all, self._maxdual(sol))

    def _maxdual(self, sol) -> float:
        if sol.row_dual is None or len(self.fb_rows) == 0:
            return float("nan")
        return float(np.abs(np.asarray(sol.row_dual)[self.fb_rows]).max())

    def _filter(self, G, hh, box):
        lo_b, hi_b = box
        corners_max = np.maximum(G[:, 0] * lo_b[0], G[:, 0] * hi_b[0]) + \
            np.maximum(G[:, 1] * lo_b[1], G[:, 1] * hi_b[1])
        keep = corners_max > hh - self.feas_tol
        return G[keep], hh[keep]

    def _inside(self, reg: Region, P: np.ndarray) -> np.ndarray:
        if reg.G.shape[0] == 0:
            return np.ones(len(P), bool)
        return np.all(P @ reg.G.T <= reg.h + self.feas_tol, axis=1)

    def evaluate(self, A: np.ndarray):
        """C_pts (N, 5) at [a, a-d e3, a+d e3, a-d e4, a+d e4] and outputs X (N, |O|)."""
        d = self.model.prm.delta_mw
        N = len(A)
        offs = np.array([[0, 0], [-d, 0], [d, 0], [0, -d], [0, d]], float)
        P = (A[:, None, :] + offs[None, :, :]).reshape(-1, 2)
        Pu, inv = np.unique(P, axis=0, return_inverse=True)
        inv = inv.reshape(-1)
        nU = len(Pu)
        box = (Pu.min(axis=0) - 1.0, Pu.max(axis=0) + 1.0)
        if self.box is None or (box[0] < self.box[0]).any() or (box[1] > self.box[1]).any():
            if self.box is not None:
                box = (np.minimum(box[0], self.box[0]), np.maximum(box[1], self.box[1]))
            for reg in self.regions:
                reg.G, reg.h = self._filter(reg.G_all, reg.h_all, box)
            self.box = box
        box = self.box
        reg_of = np.full(nU, -1, dtype=np.int64)
        Cv = np.full(nU, np.nan)
        Xv = {}
        MDv = {}
        self.stats.n_points += N
        self.stats.n_lookups += nU
        t = time.perf_counter()
        for ri, reg in enumerate(self.regions):
            un = np.flatnonzero(reg_of < 0)
            if len(un) == 0:
                break
            ins = self._inside(reg, Pu[un])
            reg_of[un[ins]] = ri
        self.stats.t_assign += time.perf_counter() - t
        order = _morton_order(Pu) if os.environ.get("ME_BATCH_ORDER", "morton") == "morton" \
            else np.lexsort((Pu[:, 1], Pu[:, 0] + Pu[:, 1]))
        pos = 0
        failed = np.zeros(nU, bool)
        while True:
            while pos < nU and (reg_of[order[pos]] != -1 or failed[order[pos]]):
                pos += 1
            if pos >= nU:
                break
            i = order[pos]
            a = Pu[i]
            sol = self._solve_plain(a)
            if sol.status != "ok":
                failed[i] = True
                continue
            reg = self._region(a, sol, box) if sol.x is not None else None
            if reg is None or reg.key in self.keys:
                Cv[i] = sol.obj
                Xv[i] = sol.x[self.out_cols].copy()
                MDv[i] = self._maxdual(sol)
                reg_of[i] = -2
                self.stats.n_self += 1
                continue
            self.regions.append(reg)
            self.keys.add(reg.key)
            ri = len(self.regions) - 1
            t = time.perf_counter()
            un = np.flatnonzero(reg_of < 0)
            ins = self._inside(reg, Pu[un])
            reg_of[un[ins]] = ri
            self.stats.t_assign += time.perf_counter() - t
            if reg_of[i] < 0:
                Cv[i] = sol.obj
                Xv[i] = sol.x[self.out_cols].copy()
                MDv[i] = self._maxdual(sol)
                reg_of[i] = -2
                self.stats.n_self += 1
        self.stats.n_regions = len(self.regions)
        has = reg_of >= 0
        if self.regions:
            C0 = np.array([r.C0 for r in self.regions])
            g = np.array([r.g for r in self.regions])
            ri = reg_of[has]
            Cv[has] = C0[ri] + np.einsum("ij,ij->i", g[ri], Pu[has])
        C_pts = Cv[inv].reshape(N, 5)
        q = inv.reshape(N, 5)[:, 0]
        X = np.full((N, len(self.out_cols)), np.nan)
        MD = np.full(N, np.nan)
        rq = reg_of[q]
        for k in np.unique(rq[rq >= 0]):
            sel = np.flatnonzero(rq == k)
            reg = self.regions[k]
            X[sel] = reg.X0[None, :] + A[sel] @ reg.DX.T
            MD[sel] = reg.maxdual
        for j in np.flatnonzero(rq == -2):
            X[j] = Xv[q[j]]
            MD[j] = MDv[q[j]]
        self._last_md = MD
        return C_pts, X

    def circulating(self, X: np.ndarray) -> np.ndarray:
        out = np.zeros(len(X), bool)
        tol = self.model.prm.circulation_tol_mw
        base = self.o_pairs
        for k, (_, _, (f0ab, f0ba)) in enumerate(self.pairs):
            gp_ab, gm_ab, gp_ba, gm_ba = (X[:, base + 4 * k + j] for j in range(4))
            fab = f0ab + gp_ab - gm_ab
            fba = f0ba + gp_ba - gm_ba
            out |= np.minimum(fab, fba) > tol
        return out


def _direct(p, a3: float, a4: float) -> dict:
    added = {"SE3": float(a3), "SE4": float(a4)}
    sol = p.model.solve(added)
    if sol.status != "ok":
        return {"status": f"infeasible:{sol.status}"}
    md = float(np.abs(sol.row_dual[p.lp.fb_rows]).max()) if len(p.lp.fb_rows) else float("nan")
    pz = p.model.prices(added, sol.obj)
    out = {"status": "ok", "x": sol.x, "maxdual": md}
    for z in FREE_ZONES:
        out[z] = pz[z]
    return out


def clear_points(ts_utc, a3, a4, *, curves: str = "auto", cap: float | None = None,
                 variant: str = "curves", dr: bool = True, prm: ModelParams | None = None,
                 feas_tol: float = FEAS_TOL, engine: QHEngine | None = None,
                 return_engine: bool = False):
    """Clear one QH at (a3[i], a4[i]) MW added SE3/SE4 wind; same numbers as api.clear_qh up to FEAS_TOL."""
    a3 = np.asarray(a3, float)
    a4 = np.asarray(a4, float)
    N = len(a3)
    prm = prm or ModelParams()
    if cap is not None and cap != prm.cap_mw:
        prm = replace(prm, cap_mw=cap)
    res = {c: np.full(N, np.nan) for c in OUT_FLOAT}
    res.update({c: np.zeros(N, bool) for c in OUT_BOOL})
    t0 = time.perf_counter()
    if engine is None:
        p = prepare(ts_utc, curves=curves, prm=prm, variant=variant, dr=dr)
        if isinstance(p, str):
            res["status"] = np.full(N, p, dtype=object)
            res["curve_source"] = ""
            return (res, None) if return_engine else res
        engine = QHEngine(p, feas_tol)
    p = engine.p
    engine.stats.t_prepare += time.perf_counter() - t0
    res["curve_source"] = p.curve_label
    status = np.full(N, "ok", dtype=object)
    A = np.column_stack([a3, a4])
    Au, inv = np.unique(A, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    C, X = engine.evaluate(Au)
    MD = engine._last_md.copy()
    d = engine.model.prm.delta_mw
    nU = len(Au)
    pr = {}
    for k, z in enumerate(engine.zones):
        cm, cp = C[:, 1 + 2 * k], C[:, 2 + 2 * k]
        pr[z] = ((cm - cp) / (2 * d), (cm - C[:, 0]) / d, (C[:, 0] - cp) / d)
    stu = np.full(nU, "ok", dtype=object)
    direct = engine.circulating(X) | ~np.isfinite(C).all(axis=1) | ~np.isfinite(X[:, :2]).all(axis=1)
    for j in np.flatnonzero(direct):
        r = _direct(p, Au[j, 0], Au[j, 1])
        engine.stats.n_direct += 1
        if r["status"] != "ok":
            stu[j] = r["status"]
            for z in engine.zones:
                pr[z][0][j] = pr[z][1][j] = pr[z][2][j] = np.nan
            X[j] = np.nan
            continue
        for z in engine.zones:
            pr[z][0][j], pr[z][1][j], pr[z][2][j] = r[z]["price"], r[z]["left"], r[z]["right"]
        X[j] = r["x"][engine.out_cols]
        MD[j] = r["maxdual"]
    engine._restore_bounds()
    qh = p.qh
    nh = len(engine.hub_cols)
    for k, z in enumerate(engine.zones):
        zl = z.lower()
        res[f"price_{zl}_eur_mwh"] = pr[z][0][inv]
        res[f"price_left_{zl}_eur_mwh"] = pr[z][1][inv]
        res[f"price_right_{zl}_eur_mwh"] = pr[z][2][inv]
        res[f"net_position_{zl}_mw"] = qh.np0[HUB_IDX[z]] + X[inv, k]
        res[f"spill_{zl}_mw"] = X[inv, 2 + nh + k]
        res[f"lol_{zl}_mw"] = X[inv, 4 + nh + k]
        floor = float(p.curves[z].supply_price.min())
        res[f"near_floor_{zl}"] = res[f"price_{zl}_eur_mwh"] <= floor + FLOOR_TOL
        res[f"spill_{zl}"] = res[f"spill_{zl}_mw"] > SPILL_TOL
        res[f"lol_{zl}"] = res[f"lol_{zl}_mw"] > SPILL_TOL
    for k, h in enumerate(HUBS_OF_INTEREST):
        res[f"np_{h.lower()}_mw"] = qh.np0[HUB_IDX[h]] + X[inv, 2 + k]
    res["direct_solve"] = direct[inv]
    for k, z in enumerate(engine.zones):
        res[f"curtailed_mw_{z.lower()}"] = (X[inv, engine.o_curt + k] if k < len(engine.curt)
                                           else np.zeros(N))
    for z in FAR:
        res[f"far_absorbed_{z}_mw"] = (X[inv, engine.o_far + engine.far_names.index(z)]
                                       if z in engine.far_names else np.zeros(N))
    for k, z in enumerate(engine.zones):
        a_, b_ = engine.o_floor[k]
        res[f"displaced_floor_supply_mw_{z.lower()}"] = (
            engine.floor_cap[k] - X[inv, a_:b_].sum(axis=1) + res[f"curtailed_mw_{z.lower()}"])
    res["nordic_absorbed_total_mw"] = -X[inv, engine.o_abs:engine.o_abs + len(engine.absorber)].sum(axis=1)
    res["max_fb_dual"] = MD[inv]
    res["dual_flag"] = res["max_fb_dual"] > DUAL_FLAG
    status[:] = stu[inv]
    res["status"] = status
    return (res, engine) if return_engine else res


THREAD_ENV = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "POLARS_MAX_THREADS")


def _worker_init():
    import warnings
    warnings.filterwarnings("ignore")


def _run_qh(task):
    ts, a3, a4, rows, spec = task
    t = time.perf_counter()
    try:
        res, eng = clear_points(ts, a3, a4, return_engine=True, **spec)
        st = eng.stats if eng is not None else EngineStats()
    except Exception as exc:  # noqa: BLE001
        res = {c: np.full(len(a3), np.nan) for c in OUT_FLOAT}
        res.update({c: np.zeros(len(a3), bool) for c in OUT_BOOL})
        res["status"] = np.full(len(a3), f"error:{type(exc).__name__}:{exc}"[:200], dtype=object)
        res["curve_source"] = ""
        st = EngineStats()
    st.extra["t_total"] = time.perf_counter() - t
    return rows, res, st


def _run_chunk(chunk):
    return [_run_qh(t) for t in chunk]


def _params(items, ap) -> ModelParams | None:
    if not items:
        return None
    kw = {}
    names = set(ModelParams.__dataclass_fields__)
    for it in items:
        k, _, v = it.partition("=")
        if k not in names:
            ap.error(f"unknown ModelParams field {k!r}")
        val: object = v
        if v.lower() in ("true", "false"):
            val = v.lower() == "true"
        else:
            for typ in (int, float):
                try:
                    val = typ(v)
                    break
                except ValueError:
                    pass
        kw[k] = val
    return ModelParams(**kw)


def main(argv=None):
    import argparse

    ap = argparse.ArgumentParser(
        prog="micro-euphemia-batch",
        description="Clear (ts_utc, added_mw_se3, added_mw_se4) points; output rows grouped by QH.")
    ap.add_argument("input", help="parquet with ts_utc, added_mw_se3, added_mw_se4 [, draw, pct, ...]")
    ap.add_argument("output", help="output parquet")
    ap.add_argument("--curves", default="auto", help="curve source: auto | 15b | standin (api default auto)")
    ap.add_argument("--variant", default="curves", help="15B variant file (curves, curves_slope_x0.5, ...)")
    ap.add_argument("--no-dr", action="store_true", help="15B demand_mw fixed (default: DR bids)")
    ap.add_argument("--cap", type=float, default=None,
                    help="absorption cap MW (default: ModelParams.cap_mw, i.e. inf or --param)")
    ap.add_argument("--workers", "-j", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--feas-tol", type=float, default=FEAS_TOL)
    ap.add_argument("--param", action="append", default=[], metavar="KEY=VALUE",
                    help="set a ModelParams field (repeatable), e.g. neighbour_response=linear, "
                         "nr_k=20, hourly_blocks=free; values parsed as float/int/bool if possible")
    ap.add_argument("--qh-per-task", type=int, default=24,
                    help="QHs of one CET day per worker task (default 24)")
    ap.add_argument("--limit-qh", type=int, default=None, help="only the first N QHs (testing)")
    args = ap.parse_args(argv)

    for k in THREAD_ENV:
        os.environ[k] = "1"
    import polars as pl
    import pyarrow.parquet as pq

    from .fbdata import UTC

    df = pl.read_parquet(args.input)
    for c in ("ts_utc", "added_mw_se3", "added_mw_se4"):
        if c not in df.columns:
            ap.error(f"input lacks column {c}")
    df = df.with_row_index("__row")
    spec = dict(curves=args.curves, variant=args.variant, dr=not args.no_dr, cap=args.cap,
                feas_tol=args.feas_tol, prm=_params(args.param, ap))
    groups = df.group_by("ts_utc", maintain_order=True).agg(pl.col("__row"))
    if args.limit_qh:
        groups = groups.head(args.limit_qh)
    a3_all = df["added_mw_se3"].cast(pl.Float64).fill_null(0.0).to_numpy()
    a4_all = df["added_mw_se4"].cast(pl.Float64).fill_null(0.0).to_numpy()

    from .api import _norm_ts
    from .fbdata import cet_day

    def tasks():
        by_day: dict = {}
        for ts, rows in groups.iter_rows():
            tsv = _norm_ts(ts if isinstance(ts, str) or ts.tzinfo else ts.replace(tzinfo=UTC))
            by_day.setdefault(cet_day(tsv), []).append((tsv, np.asarray(rows, dtype=np.int64)))
        for day in sorted(by_day):
            qs = sorted(by_day[day], key=lambda t: t[0])
            for i in range(0, len(qs), args.qh_per_task):
                yield [(tsv, a3_all[rows], a4_all[rows], rows, spec)
                       for tsv, rows in qs[i:i + args.qh_per_task]]

    n_qh = groups.height
    n_pts = int(sum(len(r) for r in groups["__row"]))
    print(f"{n_pts} points in {n_qh} QHs, {args.workers} workers", flush=True)
    t0 = time.perf_counter()
    writer = None
    tot = EngineStats()
    done_pts = 0
    in_cols = [c for c in df.columns if c != "__row"]

    status_counts: dict = {}

    def write(rows, res):
        nonlocal writer
        for st_, c_ in zip(*np.unique(np.asarray(res["status"]).astype(str), return_counts=True)):
            status_counts[st_] = status_counts.get(st_, 0) + int(c_)
        part = df[rows].select(in_cols)
        out = {c: res[c] for c in OUT_FLOAT + OUT_BOOL}
        out["status"] = np.asarray(res["status"]).astype(str)
        out["curve_source"] = np.full(len(rows), res["curve_source"])
        tbl = part.hstack(pl.DataFrame(out)).to_arrow()
        if writer is None:
            writer = pq.ParquetWriter(args.output, tbl.schema, compression="zstd")
        writer.write_table(tbl.cast(writer.schema))

    def accumulate(st):
        for f_ in ("n_points", "n_lookups", "n_regions", "n_solves", "n_direct", "n_self"):
            setattr(tot, f_, getattr(tot, f_) + getattr(st, f_))
        tot.t_solve += st.t_solve
        tot.t_region += st.t_region
        tot.t_assign += st.t_assign

    if args.workers <= 1:
        it = map(_run_chunk, tasks())
        pool = None
    else:
        from multiprocessing import get_context
        # fork deadlocks once polars' thread pool has run
        pool = get_context("spawn").Pool(args.workers, initializer=_worker_init)
        it = pool.imap_unordered(_run_chunk, tasks(), chunksize=1)
    try:
        k = 0
        for (rows, res, st) in (r for chunk in it for r in chunk):
            k += 1
            write(rows, res)
            accumulate(st)
            done_pts += len(rows)
            if k % max(1, n_qh // 20) == 0 or k == n_qh:
                el = time.perf_counter() - t0
                print(f"  {k}/{n_qh} QH, {done_pts} pts, {el:.0f} s, {done_pts / el:.0f} pts/s",
                      flush=True)
    finally:
        if pool is not None:
            pool.close()
            pool.join()
        if writer is not None:
            writer.close()
    el = time.perf_counter() - t0
    if status_counts:
        print("status counts: " + ", ".join(f"{k}: {v}" for k, v in sorted(status_counts.items())),
              flush=True)
    print(f"done: {done_pts} points in {el:.1f} s ({done_pts / max(el, 1e-9):.0f} pts/s); "
          f"lookups {tot.n_lookups}, regions {tot.n_regions}, HiGHS solves {tot.n_solves}, "
          f"direct (circulation/failed) {tot.n_direct}; worker time: solve {tot.t_solve:.0f} s, "
          f"region {tot.t_region:.0f} s, assign {tot.t_assign:.0f} s", flush=True)
    # no_fb_data: the 32 QHs of 2026-11-06 lack JAO net positions
    bad = {k: v for k, v in status_counts.items() if k not in ("ok", "no_fb_data")}
    if bad:
        import sys
        print(f"ERROR: {sum(bad.values())} rows failed: {bad}", file=sys.stderr, flush=True)
        sys.exit(2)


if __name__ == "__main__":
    main()
