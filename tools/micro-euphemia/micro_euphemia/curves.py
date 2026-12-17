"""Per-zone supply/demand curves (15B or stand-in) for SE3/SE4; see research/15c-micro-euphemia.md."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from functools import lru_cache

import numpy as np
import polars as pl

from .fbdata import ROOT, UTC

SC_DIR = ROOT / "data/supply-curves"
QUANTITY_IS_CUMULATIVE = False   # 15B build_curves.py writes per-step increments

P_FLOOR = -500.0   # EUR/MWh, SDAC harmonised min clearing price
P_CAP = 4000.0     # EUR/MWh, SDAC harmonised max clearing price (2026)

STANDIN_STEP_MW = 25.0
STANDIN_SLOPE = {"SE3": 0.01, "SE4": 0.03}       # EUR/MWh per MW
STANDIN_RANGE_MW = 6000.0
STANDIN_DEMAND_FALLBACK = {"SE3": 10000.0, "SE4": 2500.0}


@dataclass
class ZoneCurve:
    zone: str
    supply_price: np.ndarray
    supply_qty: np.ndarray
    demand_fixed_mw: float
    demand_price: np.ndarray
    demand_qty: np.ndarray
    np_anchor_mw: float
    p_anchor: float
    label: str


@lru_cache(maxsize=1)
def _standin_demand() -> dict[tuple[datetime, str], float]:
    out = {}
    for zone, f in (("SE3", "se3_prodcons.pqt"), ("SE4", "se4_prodcons_esett.pqt")):
        p = ROOT / "data/market" / f
        if not p.exists():
            continue
        df = pl.read_parquet(p).filter((pl.col("cons_guard") == "ok")
                                       & pl.col("consumption_mw").is_not_null())
        for ts, c in df.select("ts_utc", "consumption_mw").iter_rows():
            out[(ts.astimezone(UTC), zone)] = float(c)
    return out


def standin_curve(ts_utc: datetime, zone: str, np0: float, p_obs: float) -> ZoneCurve:
    """Synthetic test curve through the observed point (p_obs at Q0 = D + NP0); not 15B."""
    D = _standin_demand().get((ts_utc.astimezone(UTC), zone), STANDIN_DEMAND_FALLBACK[zone])
    q0 = D + np0
    if q0 < STANDIN_STEP_MW:
        D += STANDIN_STEP_MW - q0
        q0 = STANDIN_STEP_MW
    w = STANDIN_STEP_MW
    n = int(STANDIN_RANGE_MW / w)
    i = np.arange(-n, n + 1)
    mid = q0 + w * i
    lo = np.maximum(mid - w / 2, 0.0)
    hi = mid + w / 2
    keep = hi > lo
    price = np.clip(p_obs + STANDIN_SLOPE[zone] * (mid - q0), P_FLOOR, P_CAP)
    price, qty = price[keep], (hi - lo)[keep]
    base = lo[keep].min()
    if base > 0:
        price = np.concatenate([[P_FLOOR], price])
        qty = np.concatenate([[base], qty])
    return ZoneCurve(zone, price, qty, D, np.zeros(0), np.zeros(0), np0, p_obs, "standin")


def have_15b(variant: str = "curves") -> bool:
    return all((SC_DIR / f).exists() for f in (f"{variant}.pqt", "demand.pqt", "observed.pqt"))


@lru_cache(maxsize=3)
def _load_15b(variant: str = "curves"):
    c = pl.read_parquet(SC_DIR / f"{variant}.pqt").sort("zone", "ts_utc", "step").with_row_index("i")
    pr = c["price_eur_mwh"].to_numpy()
    qt = c["quantity_mw"].to_numpy()
    g = c.group_by("ts_utc", "zone").agg(pl.col("i").min().alias("a"), pl.col("i").max().alias("b"))
    idx: dict[tuple[datetime, str], tuple[int, int]] = {
        (t.astimezone(UTC), z): (int(a), int(b) + 1) for t, z, a, b in g.iter_rows()}
    dem = {(t.astimezone(UTC), z): (d, di) for t, z, d, di in pl.read_parquet(
        SC_DIR / "demand.pqt").select("ts_utc", "zone", "demand_mw", "demand_inflexible_mw"
                                      ).iter_rows()}
    obs = {(t.astimezone(UTC), z): (p, n_) for t, z, p, n_ in pl.read_parquet(
        SC_DIR / "observed.pqt").select("ts_utc", "zone", "price_eur_mwh", "net_position_mw"
                                        ).iter_rows()}
    steps = {}
    ds = SC_DIR / "demand_steps.pqt"
    if ds.exists():
        d = pl.read_parquet(ds).sort("zone", "step")
        for z in d["zone"].unique().to_list():
            dz = d.filter(pl.col("zone") == z)
            steps[z] = (dz["price_eur_mwh"].to_numpy(), dz["quantity_mw"].to_numpy())
    return pr, qt, idx, dem, obs, steps


def curve_15b(ts_utc: datetime, zone: str, *, variant: str = "curves",
              dr: bool = True) -> ZoneCurve | None:
    pr, qt, idx, dem, obs, steps = _load_15b(variant)
    key = (ts_utc.astimezone(UTC), zone)
    if key not in idx or key not in dem or key not in obs:
        return None
    a, b = idx[key]
    p, q = pr[a:b].copy(), qt[a:b].copy()
    if QUANTITY_IS_CUMULATIVE:
        q = np.diff(np.concatenate([[0.0], q]))
    order = np.argsort(p, kind="stable")
    p, q = p[order], np.maximum(q[order], 0.0)
    d_all, d_inflex = dem[key]
    p_obs, np_obs = obs[key]
    if dr and zone in steps and d_inflex is not None:
        dp, dq = steps[zone]
        fixed = d_inflex
    else:
        dp, dq, fixed = np.zeros(0), np.zeros(0), d_all
    lab = f"15b:{variant}" + (":dr" if dr else ":nodr")
    return ZoneCurve(zone, p, q, float(fixed), dp, dq, float(np_obs), float(p_obs), lab)


def get_curve(ts_utc: datetime, zone: str, *, source: str, np0: float, p_obs: float | None,
              variant: str = "curves", dr: bool = True) -> ZoneCurve | None:
    if source in ("15b", "auto") and have_15b(variant):
        c = curve_15b(ts_utc, zone, variant=variant, dr=dr)
        if c is not None or source == "15b":
            return c
    elif source == "15b":
        return None
    if p_obs is None:
        return None
    return standin_curve(ts_utc, zone, np0, p_obs)


def clearing_interval(c: ZoneCurve, np_mw: float, added_mw: float = 0.0) -> tuple[float, float]:
    """[p_lo, p_hi] at which the zone alone clears at np_mw (no network)."""
    T = c.demand_fixed_mw + np_mw - added_mw
    cand = np.unique(np.concatenate([c.supply_price, c.demand_price, [P_FLOOR, P_CAP]]))
    mids = (cand[:-1] + cand[1:]) / 2
    allp = np.sort(np.concatenate([cand, mids]))
    sp = np.argsort(c.supply_price)
    sprice, scum = c.supply_price[sp], np.concatenate([[0.0], np.cumsum(c.supply_qty[sp])])
    dp = np.argsort(c.demand_price)
    dprice, dcum = c.demand_price[dp], np.concatenate([[0.0], np.cumsum(c.demand_qty[dp])])
    dtot = dcum[-1]
    smax = scum[np.searchsorted(sprice, allp, side="right")]
    smin = scum[np.searchsorted(sprice, allp, side="left")]
    dmax = dtot - dcum[np.searchsorted(dprice, allp, side="left")]
    dmin = dtot - dcum[np.searchsorted(dprice, allp, side="right")]
    # spill unlimited at P_FLOOR, loss of load at P_CAP
    smin = np.where(allp > P_FLOOR, smin, -np.inf)
    smax = np.where(allp >= P_CAP, np.inf, smax)
    ok = (smin - dmax <= T + 1e-6) & (T - 1e-6 <= smax - dmin)
    if not ok.any():
        return (np.nan, np.nan)
    return float(allp[ok].min()), float(allp[ok].max())
