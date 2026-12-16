"""Shared pieces for the 15B supply curves: data prep, revealed-supply estimation, curve build.

Model (per zone z in {SE3, SE4}, per QH t, price p in EUR/MWh):

    S_t(p) = F_t + N_t + sum_k S_kt(p)                   (supply offered at price <= p)
    F_t    = wind + solar + other + storage (observed, price-taking at the floor)
             + r_t  (DA-vs-metered adjustment, see below)
    N_t    = nuclear (observed, price-taking at the floor; SE3 only)
    S_kt(p)= clip(q_kt + lam_k * (g_k(p) - g_k(p_t)), lo_kt, hi_kt)   k in {hydro, thermal}

g_k is a monotone piecewise-linear "revealed supply" function of price, estimated from the
observed (price, output) of tech k in the zone with day and hour-of-day fixed effects (NNLS on
a ramp basis with knots at price quantiles). lam_k rescales it so that its mean slope equals
the 2SLS slope (instruments: wind outside the zone; see instruments()), which corrects the
attenuation of OLS. lo/hi are the rolling +-7-day min / max of the observed output (the
demonstrated range, hi net of REMIT outages); below lo a turndown block down to the +-30-day
minimum is offered between P_FLOOR and TURNDOWN_P. r_t = D_t + NP_t - metered production makes S_t(p_t) = D_t + NP_t exactly
(the DA market cleared on forecasts; the gap is mostly wind and load forecast error, so it is
treated as price-taking).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import polars as pl
from scipy.optimize import nnls

ROOT = Path(__file__).resolve().parents[2]
ZONES = ("SE3", "SE4")
FLEX = ("hydro", "thermal")
P_FLOOR = -2.0  # EUR/MWh, offer price of price-taking supply (observed SE3/SE4 minimum -1.97)
# Turndown below the recent (+-7 d) minimum: flexible output can fall further, to the +-30 d
# minimum, only at prices between P_FLOOR and TURNDOWN_P (CHP turbine bypass / heat-only
# operation, hydro down to its minimum flow). An ASSUMPTION (review H1), see README.
TURNDOWN_P = 20.0
TURNDOWN_HALF_WINDOW_QH = 30 * 96
KNOT_Q = (0.01, 0.05, 0.15, 0.30, 0.50, 0.70, 0.85, 0.95, 0.99)
SMOOTH = 0.1  # first-difference penalty on segment slopes (relative weight, see estimate())
BOUND_HALF_WINDOW_QH = 7 * 96  # rolling min/max window: +-7 days
# Karlshamn block 2 (330 MW oil, SE4) is in the strategic reserve from 2026-11-16 to 2027-03-15
# and may not trade in the DA market (SvK news 2026-10-21; README sources): the demonstrated
# thermal maximum must not carry over that date.
REGIME_BREAKS = {("SE4", "thermal"): datetime(2026, 11, 15, 23, 0, tzinfo=UTC)}


def price_grid(extra_max: float = 1000.0) -> np.ndarray:
    g = np.concatenate([[P_FLOOR], np.arange(0, 400, 2.0), np.arange(400, 800, 5.0),
                        np.arange(800, extra_max + 1, 50.0)])
    return np.unique(g)


# --------------------------------------------------------------------------- data

def load_zone_qh() -> pl.DataFrame:
    """Per QH and zone: observed price, DA net position, metered production by group,
    cleaned consumption. Adds instruments (wind outside the zone, DE load)."""
    d = pl.read_parquet(ROOT / "data/supply-curves/inputs/zone_qh.pqt").sort("zone", "ts_utc")
    # consumption outliers (3 QH: eSett spikes of 6-145 GW): replace by the 9-QH rolling median
    d = d.with_columns(
        _med=pl.col("es_consumption_mw").rolling_median(9, center=True, min_samples=3)
        .over("zone"))
    d = d.with_columns(
        cons_outlier=(pl.col("es_consumption_mw") - pl.col("_med")).abs() > 800)
    d = d.with_columns(
        demand_mw=pl.when(pl.col("cons_outlier")).then(pl.col("_med"))
        .otherwise(pl.col("es_consumption_mw"))).drop("_med")
    # 32 QH on 2026-11-06 without JAO net positions: SE4 from Nord Pool total net import,
    # SE3 from metered production - consumption
    # (Nord Pool DA flows: SE4 from tools/fetch-market, SE3 from team 15A's se3_flows.pqt)
    fl = pl.read_parquet(ROOT / "data/market/se4_flows.pqt").select(
        "ts_utc", (-pl.col("net_import_total_mw")).alias("_np_se4_nordpool"))
    d = d.join(fl, on="ts_utc", how="left")
    f3 = ROOT / "data/market/se3_flows.pqt"
    if f3.exists():
        d = d.join(pl.read_parquet(f3).select(
            "ts_utc", pl.col("net_export_total_mw").alias("_np_se3_nordpool")), on="ts_utc",
            how="left")
    else:
        d = d.with_columns(_np_se3_nordpool=pl.lit(None, pl.Float64))
    np_np = pl.when(pl.col("zone") == "SE4").then(pl.col("_np_se4_nordpool")).otherwise(
        pl.col("_np_se3_nordpool"))
    d = d.with_columns(
        np_source=pl.when(pl.col("net_position_mw").is_not_null()).then(pl.lit("jao_netpos"))
        .when(np_np.is_not_null()).then(pl.lit("nordpool_flows"))
        .otherwise(pl.lit("metered_prod_minus_cons")),
        net_position_mw=pl.coalesce(
            "net_position_mw", np_np,
            pl.col("es_prod_total_mw") - pl.col("demand_mw"))).drop(
        "_np_se4_nordpool", "_np_se3_nordpool")
    d = d.with_columns(
        pt_wind_mw=pl.col("es_wind_mw") + pl.col("es_windOffshore_mw").fill_null(0.0),
        pt_solar_mw=pl.col("es_solar_mw"),
        pt_other_mw=pl.col("es_other_mw") + pl.col("es_energyStorage_mw"),
        nuclear_mw=pl.col("es_nuclear_mw").fill_null(0.0),
        hydro_mw=pl.col("es_hydro_mw"),
        thermal_mw=pl.col("es_thermal_mw"),
    )
    d = d.with_columns(
        prod_mw=pl.sum_horizontal("pt_wind_mw", "pt_solar_mw", "pt_other_mw", "nuclear_mw",
                                  "hydro_mw", "thermal_mw"))
    d = d.with_columns(r_mw=pl.col("demand_mw") + pl.col("net_position_mw") - pl.col("prod_mw"))
    loc = pl.col("ts_utc").dt.convert_time_zone("Europe/Stockholm")
    d = d.with_columns(day=loc.dt.date(), hod=loc.dt.hour())
    # instruments
    sz = pl.read_parquet(ROOT / "data/market-history/se_zones_q4_2026.pqt").select(
        "ts_utc", (pl.col("se1_wind_mw") + pl.col("se2_wind_mw")).alias("z_se12_wind"),
        pl.col("se3_wind_mw").alias("z_se3_wind"))
    h = pl.read_parquet(ROOT / "data/market-history/q4_2026.pqt").select(
        "ts_utc", pl.col("de_wind_mw").alias("z_de_wind"), pl.col("de_load_mw").alias("z_de_load"))
    dk = pl.read_parquet(ROOT / "data/market/dk.pqt").select(
        "ts_utc", (pl.col("dk1_wind_mw") + pl.col("dk2_wind_mw")).alias("z_dk_wind"))
    d = d.join(sz, on="ts_utc", how="left").join(h, on="ts_utc", how="left").join(
        dk, on="ts_utc", how="left")
    return d.sort("zone", "ts_utc")


def instruments(x: pl.DataFrame | None, zone: str) -> list[str]:
    """Wind outside the zone. German load is NOT used: it co-moves with Nordic heating demand
    and fails the exclusion test (it gives a positive 'demand slope'; see research note)."""
    if zone == "SE4":
        # SE1+SE2 wind is dropped for SE4: weak (first-stage R2 0.005) and rejected by the
        # over-identification test (review M2)
        return ["z_dk_wind", "z_de_wind", "z_se3_wind"]
    return ["z_se12_wind", "z_dk_wind", "z_de_wind"]


# --------------------------------------------------------------------------- estimation

def ramp_basis(p: np.ndarray, knots: np.ndarray) -> np.ndarray:
    """Ramp basis; the top segment is open-ended (its slope continues above the last knot)."""
    p = np.asarray(p, float)[:, None]
    w = (knots[1:] - knots[:-1]).astype(float)
    w[-1] = np.inf
    return np.clip(p - knots[None, :-1], 0.0, w[None, :])


def demean2(X: np.ndarray, g1: np.ndarray, g2: np.ndarray, it: int = 40) -> np.ndarray:
    """Two-way within transformation (alternating projections)."""
    X = np.asarray(X, float).copy()
    for _ in range(it):
        for g in (g1, g2):
            _, inv = np.unique(g, return_inverse=True)
            c = np.bincount(inv).astype(float)
            s = np.zeros((c.size,) + X.shape[1:])
            np.add.at(s, inv, X)
            X -= (s / (c[:, None] if X.ndim > 1 else c))[inv]
    return X


def cluster_f(Z: np.ndarray, y: np.ndarray, coef: np.ndarray, cluster: np.ndarray) -> float:
    """Cluster-robust Wald F of the first stage (H0: all instrument coefficients 0)."""
    e = y - Z @ coef
    _, inv = np.unique(cluster, return_inverse=True)
    S = np.zeros((inv.max() + 1, Z.shape[1]))
    np.add.at(S, inv, Z * e[:, None])
    A = np.linalg.inv(Z.T @ Z)
    G = S.shape[0]
    V = A @ (S.T @ S) @ A * G / (G - 1)
    return float(coef @ np.linalg.solve(V, coef) / Z.shape[1])


@dataclass
class Revealed:
    zone: str
    tech: str
    knots: np.ndarray
    slopes: np.ndarray      # MW per EUR/MWh on each knot segment (OLS-NNLS shape)
    lam: float              # IV / OLS rescale
    ols_lin: float          # linear OLS slope, MW per EUR/MWh (same FE)
    iv_lin: float           # 2SLS slope, MW per EUR/MWh
    iv_ci: tuple[float, float]
    first_stage_f: float
    n: int

    def g(self, p: np.ndarray) -> np.ndarray:
        """lam-scaled revealed supply function (MW, up to a constant)."""
        return self.lam * (ramp_basis(p, self.knots) @ self.slopes)

    def slope_at(self, p: np.ndarray) -> np.ndarray:
        i = np.clip(np.searchsorted(self.knots, p, side="right") - 1, 0, len(self.slopes) - 1)
        inside = p >= self.knots[0]
        return np.where(inside, self.lam * self.slopes[i], 0.0)


def estimate(x: pl.DataFrame, zone: str, tech: str, n_boot: int = 200,
             lam_override: float | None = None, seed: int = 0) -> Revealed:
    """Revealed supply of `tech` (hydro|thermal) in `zone` from rows `x` (one zone)."""
    col = f"{tech}_mw"
    zc = instruments(x, zone)
    x = x.drop_nulls([col, "price_eur_mwh", *zc])
    p = x["price_eur_mwh"].to_numpy()
    q = x[col].to_numpy()
    day = x["day"].cast(pl.String).to_numpy()
    hod = x["hod"].to_numpy()
    knots = np.unique(np.quantile(p, KNOT_Q))
    B = demean2(ramp_basis(p, knots), day, hod)
    qd = demean2(q, day, hod)
    # NNLS with a smoothness penalty on adjacent segment slopes (MW per EUR/MWh); the penalty
    # rows are scaled by the data's price variation so SMOOTH is unit-free
    nseg = B.shape[1]
    Dm = np.zeros((nseg - 1, nseg))
    Dm[np.arange(nseg - 1), np.arange(nseg - 1)] = -1.0
    Dm[np.arange(nseg - 1), np.arange(1, nseg)] = 1.0
    w = np.sqrt(SMOOTH * len(p)) * float(np.std(pd_ := demean2(p, day, hod)))
    slopes, _ = nnls(np.vstack([B, w * Dm]), np.concatenate([qd, np.zeros(nseg - 1)]))
    Z = demean2(x.select(zc).to_numpy(), day, hod)
    coef = np.linalg.lstsq(Z, pd_, rcond=None)[0]
    phat = Z @ coef
    # first-stage F, cluster-robust by day (Wald / k), review M1
    k = Z.shape[1]
    f = cluster_f(Z, pd_, coef, day)
    ols = float(pd_ @ qd / (pd_ @ pd_))
    iv = float(phat @ qd / (phat @ pd_))
    # day-block bootstrap of the IV slope
    _, inv = np.unique(day, return_inverse=True)
    groups = [np.flatnonzero(inv == i) for i in range(inv.max() + 1)]
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(n_boot):
        s = np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))])
        bs.append(phat[s] @ qd[s] / (phat[s] @ pd_[s]))
    # lam: make the mean local slope of the shape over the observed prices equal the 2SLS slope
    i = np.clip(np.searchsorted(knots, p, side="right") - 1, 0, nseg - 1)
    shape_lin = float(np.mean(np.where(p >= knots[0], slopes[i], 0.0)))
    lam = lam_override if lam_override is not None else (
        max(iv, 0.0) / shape_lin if shape_lin > 1e-9 else 1.0)
    return Revealed(zone, tech, knots, slopes, float(lam), ols, iv,
                    (float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)))
                    if bs else (np.nan, np.nan),
                    float(f), len(p))


def rolling_bounds(x: pl.DataFrame, col: str, mask_out: np.ndarray | None = None,
                   half: int = BOUND_HALF_WINDOW_QH, segment: np.ndarray | None = None
                   ) -> tuple[np.ndarray, np.ndarray]:
    """Rolling min/max of `col` over +-half QH (rows of one zone, time-sorted).
    Rows in mask_out are ignored (set to NaN) so validation bounds don't see test days.
    Windows never cross a change in `segment` (a regime break, e.g. a plant leaving the market)."""
    v = x[col].to_numpy().astype(float).copy()
    if mask_out is not None:
        v[mask_out] = np.nan
    seg = np.zeros(len(v), int) if segment is None else segment
    lo = np.full(len(v), np.nan)
    hi = np.full(len(v), np.nan)
    w = 2 * half + 1
    for sg in np.unique(seg):
        m = seg == sg
        s = pl.Series(v[m]).fill_nan(None)
        lo[m] = s.rolling_min(w, center=True, min_samples=96).to_numpy()
        hi[m] = s.rolling_max(w, center=True, min_samples=96).to_numpy()
        lo[m] = np.where(np.isnan(lo[m]), np.nanmin(v[m]), lo[m])
        hi[m] = np.where(np.isnan(hi[m]), np.nanmax(v[m]), hi[m])
    return lo, hi


# --------------------------------------------------------------------------- curves

def flex_cum(rv: Revealed, grid: np.ndarray, q_anchor: np.ndarray, p_anchor: np.ndarray,
             lo: np.ndarray, hi: np.ndarray, lo2: np.ndarray | None = None) -> np.ndarray:
    """Cumulative offered MW of one flexible tech at each grid price, per QH: (T, G).
    Lower bound: lo at prices >= TURNDOWN_P, falling linearly to lo2 (<= lo) at P_FLOOR."""
    lo = np.minimum(lo, q_anchor)
    hi = np.maximum(hi, q_anchor)
    lo2 = lo if lo2 is None else np.minimum(lo2, lo)
    w = np.clip((grid - P_FLOOR) / (TURNDOWN_P - P_FLOOR), 0.0, 1.0)[None, :]
    lower = lo2[:, None] + (lo - lo2)[:, None] * w
    gg = rv.g(grid)[None, :]
    ga = rv.g(p_anchor)[:, None]
    x = q_anchor[:, None] + gg - ga
    return np.minimum(np.maximum(x, lower), hi[:, None])


def invert(grid: np.ndarray, cum: np.ndarray, target: np.ndarray) -> np.ndarray:
    """Price where the continuous (piecewise-linear in p) supply reaches target, per row.
    Below the curve's minimum -> grid[0]; above its maximum -> grid[-1] (flagged by caller)."""
    out = np.empty(len(target))
    for i in range(len(target)):
        c = cum[i]
        if target[i] <= c[0]:
            out[i] = grid[0]
        elif target[i] >= c[-1]:
            out[i] = grid[-1]
        else:
            j = int(np.searchsorted(c, target[i], side="left"))
            # c[j-1] < target <= c[j]; flat stretches resolve to the lowest price reaching it
            c0, c1 = c[j - 1], c[j]
            out[i] = grid[j - 1] + (grid[j] - grid[j - 1]) * (
                (target[i] - c0) / (c1 - c0) if c1 > c0 else 1.0)
    return out


# --------------------------------------------------------------------------- UMM outages

UMM_GROUP = {"Hydro": "hydro", "Hydro Reservoir": "hydro", "Hydro Run-of-river and poundage": "hydro",
             "Hydro Pumped Storage": "hydro", "Biomass": "thermal", "Fossil Gas": "thermal",
             "Fossil Oil": "thermal", "Fossil Hard coal": "thermal", "Waste": "thermal",
             "Other renewable": "thermal", "Other": "thermal", "Fossil Peat": "thermal",
             "Hydro Water Reservoir": "hydro", "Nuclear": "nuclear"}


def umm_outage() -> pl.DataFrame:
    """Per QH, zone and group (hydro|thermal|nuclear): MW unavailable per REMIT UMMs
    (installed - available, summed over units). From inputs/umm_units.pqt (fetch-umm)."""
    u = pl.read_parquet(ROOT / "data/supply-curves/inputs/umm_units.pqt")
    unknown = set(u["fuel_type"].unique()) - set(UMM_GROUP) - {
        "Wind Onshore", "Wind Offshore", "Solar"}
    if unknown:
        print(f"  ! UMM fuel types not mapped (ignored): {sorted(unknown)}")
    return (u.with_columns(group=pl.col("fuel_type").replace_strict(UMM_GROUP, default=None))
            .drop_nulls("group")
            .group_by("ts_utc", "zone", "group")
            .agg(outage_mw=(pl.col("installed_mw") - pl.col("available_mw")).sum(),
                 installed_mw=pl.col("installed_mw").sum()))


def add_umm(d: pl.DataFrame) -> pl.DataFrame:
    o = umm_outage().pivot(on="group", index=["ts_utc", "zone"], values="outage_mw")
    o = o.rename({c: f"umm_out_{c}_mw" for c in o.columns if c not in ("ts_utc", "zone")})
    d = d.join(o, on=["ts_utc", "zone"], how="left")
    for g in ("hydro", "thermal", "nuclear"):
        c = f"umm_out_{g}_mw"
        d = d.with_columns((pl.col(c) if c in d.columns else pl.lit(0.0)).fill_null(0.0).alias(c))
    return d


def flex_bounds(x: pl.DataFrame, tech: str, mask_out: np.ndarray | None = None
                ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """lo = rolling +-7 d min of output; lo2 = rolling +-30 d min (turndown floor);
    hi = rolling +-7 d max of (output + UMM outage) - current outage (demonstrated capacity,
    net of what UMMs say is out now). Windows don't cross REGIME_BREAKS."""
    out = x[f"umm_out_{tech}_mw"].to_numpy()
    seg = None
    zone = x["zone"][0]
    for (z, k), t0 in REGIME_BREAKS.items():
        if z == zone and k == tech:
            seg = (x["ts_utc"] >= t0).cast(pl.Int32).to_numpy()
    lo, _ = rolling_bounds(x, f"{tech}_mw", mask_out, segment=seg)
    x2 = x.with_columns((pl.col(f"{tech}_mw") + pl.col(f"umm_out_{tech}_mw")).alias("_avail"))
    _, hi = rolling_bounds(x2, "_avail", mask_out, segment=seg)
    hi = hi - out
    lo2, _ = rolling_bounds(x, f"{tech}_mw", mask_out, half=TURNDOWN_HALF_WINDOW_QH, segment=seg)
    return lo, np.maximum(hi, lo), np.minimum(lo2, lo)


def iv_slope(x: pl.DataFrame, zone: str, col: str, n_boot: int = 500, seed: int = 0
             ) -> tuple[float, float, float]:
    """2SLS slope d(col)/d(price), day + hour-of-day FE, instruments(zone); day-block bootstrap."""
    zc = instruments(x, zone)
    x = x.drop_nulls([col, "price_eur_mwh", *zc])
    day = x["day"].cast(pl.String).to_numpy()
    hod = x["hod"].to_numpy()
    p = demean2(x["price_eur_mwh"].to_numpy(), day, hod)
    q = demean2(x[col].to_numpy(), day, hod)
    Z = demean2(x.select(zc).to_numpy(), day, hod)
    ph = Z @ np.linalg.lstsq(Z, p, rcond=None)[0]
    b = float(ph @ q / (ph @ p))
    _, inv = np.unique(day, return_inverse=True)
    groups = [np.flatnonzero(inv == i) for i in range(inv.max() + 1)]
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(n_boot):
        s = np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))])
        bs.append(ph[s] @ q[s] / (ph[s] @ p[s]))
    if not bs:
        return b, float("nan"), float("nan")
    return b, float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


@dataclass
class DemandResponse:
    """Price-responsive demand: buy bids of density `e` MW per EUR/MWh, uniformly priced over
    [0, p_max] (p_max = the zone's 99th-percentile price). Flexible demand accepted at price p:
    F(p) = e * clip(p_max - p, 0, p_max). Observed demand includes F(p_obs)."""
    e: float
    p_max: float

    def accepted(self, p: np.ndarray) -> np.ndarray:
        return self.e * np.clip(self.p_max - np.asarray(p, float), 0.0, self.p_max)
