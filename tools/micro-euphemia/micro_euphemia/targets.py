"""Empirical response targets for calibrating / validating the neighbour treatment.

Per MW of own-zone wind (eSett metered SE4 / SE3 wind, onshore + offshore), Q4 2026 QHs with
JAO net positions; OLS with day + hour-of-day fixed effects, controls: the other zone's wind,
DK1+DK2 wind (data/market/dk.pqt), DE wind and DE load (data/market-history/q4_2026.pqt),
SE3 and SE4 consumption (eSett).  95 % CI by day-block bootstrap (200 draws).

Outcomes: prices (SE3, SE4, spread, SE3-SE2, DK2, DE), NP_SE4, NP_SE3 (JAO, + = export) and the
flow split from JAO hubs: SWL SE3->SE4 (= -hub_SE3_SWL), Oresund SE4->DK2 (= -(NP_DK2 +
NP_DK2_KO + NP_DK2_SB), DK2's AC import, DK2 has no other AC border), Kontek export (-NP_DK2_KO),
Baltic Cable export (-NP_SE4_BC), NordBalt export (-NP_SE4_NB).

Samples: all, octnov (calibration), dec (hold-out), and lag24_spread_gt30 (spread 24 h earlier
> 30 EUR/MWh, as the step-14 beta).  Writes data/micro-euphemia/targets_regression.csv.
Also (--iv): 2SLS with the forecast-based SE4 wind proxy as instrument (see iv_fit), written to
data/micro-euphemia/targets_regression_iv.csv.

Usage: uv run --package micro-euphemia python -m micro_euphemia.targets [--iv]
"""

from __future__ import annotations

import numpy as np
import polars as pl

from .fbdata import HUB_IDX, ROOT, all_qh_timestamps, load_qh

OUT = ROOT / "data/micro-euphemia/targets_regression.csv"
OUTCOMES = ["np_se4", "np_se3", "price_se4", "price_se3", "spread", "se3_minus_se2", "price_dk2",
            "price_de_lu", "swl_se3_to_se4", "oresund_se4_to_dk2", "kontek_export",
            "bc_export", "nb_export"]


def build() -> pl.DataFrame:
    rows = []
    for ts in all_qh_timestamps():
        q = load_qh(ts)
        g = lambda h: float(q.np0[HUB_IDX[h]])  # noqa: E731
        rows.append({"ts_utc": ts, "np_se4": g("SE4"), "np_se3": g("SE3"),
                     "swl_se3_to_se4": -g("SE3_SWL"),
                     "oresund_se4_to_dk2": -(g("DK2") + g("DK2_KO") + g("DK2_SB")),
                     "kontek_export": -g("DK2_KO"), "bc_export": -g("SE4_BC"),
                     "nb_export": -g("SE4_NB")})
    N = pl.DataFrame(rows).with_columns(pl.col("ts_utc").dt.cast_time_unit("us"))
    P = pl.read_parquet(ROOT / "data/micro-euphemia/prices_allzones.pqt").select(
        "ts_utc", pl.col("price_se4_eur_mwh").alias("price_se4"),
        pl.col("price_se3_eur_mwh").alias("price_se3"), pl.col("price_se2_eur_mwh").alias("p2"),
        pl.col("price_dk2_eur_mwh").alias("price_dk2"),
        pl.col("price_de_lu_eur_mwh").alias("price_de_lu"))
    w4 = pl.read_parquet(ROOT / "data/market/se4_prodcons_esett.pqt").select(
        "ts_utc", (pl.col("prod_wind_mw") + pl.col("prod_wind_offshore_mw").fill_null(0)).alias("w4"),
        pl.col("consumption_mw").alias("c4"))
    w3 = pl.read_parquet(ROOT / "data/market/se3_prodcons.pqt").select(
        "ts_utc", (pl.col("prod_wind_mw") + pl.col("prod_wind_offshore_mw").fill_null(0)).alias("w3"),
        pl.col("consumption_mw").alias("c3"))
    dk = pl.read_parquet(ROOT / "data/market/dk.pqt").select(
        "ts_utc", (pl.col("dk1_wind_mw") + pl.col("dk2_wind_mw")).alias("wdk"))
    de = pl.read_parquet(ROOT / "data/market-history/q4_2026.pqt").select(
        "ts_utc", pl.col("de_wind_mw").alias("wde"), pl.col("de_load_mw").alias("lde"))
    d = (N.join(P, on="ts_utc").join(w4, on="ts_utc").join(w3, on="ts_utc").join(dk, on="ts_utc")
         .join(de, on="ts_utc", how="left").drop_nulls())
    loc = pl.col("ts_utc").dt.convert_time_zone("Europe/Stockholm")
    d = d.with_columns(spread=pl.col("price_se4") - pl.col("price_se3"),
                       se3_minus_se2=pl.col("price_se3") - pl.col("p2"),
                       day=loc.dt.date().cast(pl.Utf8), hr=loc.dt.hour(), month=loc.dt.month())
    lag = d.select("ts_utc", "spread").with_columns(
        (pl.col("ts_utc") + pl.duration(hours=24)).alias("ts_utc"), pl.col("spread").alias("lag24"))
    d = d.join(lag.select("ts_utc", "lag24"), on="ts_utc", how="left")
    return d.sort("ts_utc")


def _fit(d: pl.DataFrame, y: str, x: str, ctrl: list[str], n_boot=200, seed=0):
    days = d["day"].to_numpy()
    hrs = d["hr"].to_numpy()
    ud, inv = np.unique(days, return_inverse=True)
    X0 = np.column_stack([d[x].to_numpy()] + [d[c].to_numpy() for c in ctrl])
    Y = d[y].to_numpy()

    def ols(idx):
        Xi, Yi = X0[idx], Y[idx]
        # within-transform: demean by day, then add hour dummies
        dd = inv[idx]
        H = np.column_stack([(hrs[idx] == h).astype(float) for h in range(1, 24)])
        Z = np.column_stack([Xi, H])
        cnt = np.bincount(dd)
        Zm = np.vstack([np.bincount(dd, weights=Z[:, k]) / np.maximum(cnt, 1) for k in range(Z.shape[1])]).T
        Ym = np.bincount(dd, weights=Yi) / np.maximum(cnt, 1)
        Zw, Yw = Z - Zm[dd], Yi - Ym[dd]
        b, *_ = np.linalg.lstsq(Zw, Yw, rcond=None)
        return b[0]
    est = ols(np.arange(len(Y)))
    rng = np.random.default_rng(seed)
    groups = [np.flatnonzero(inv == i) for i in range(len(ud))]
    bs = []
    for _ in range(n_boot):
        pick = rng.integers(0, len(ud), len(ud))
        idx = np.concatenate([groups[i] for i in pick])
        # relabel days so duplicates stay separate groups
        bs.append(ols(idx))
    return est, float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def iv_fit(d: pl.DataFrame, ys, n_boot=200, seed=0) -> dict:
    """2SLS: metered SE4 wind instrumented by the forecast-based SE4 wind proxy
    (data/market-history/q4_2026.pqt `se4_wind_proxy_cf`, Open-Meteo historical forecasts through
    a power curve; review-5 B).  DA net positions clear on forecasts, so OLS on metered wind is
    attenuated by the forecast error (errors in variables).  Same FE and controls as OLS."""
    days = d["day"].to_numpy()
    _, inv = np.unique(days, return_inverse=True)
    hrs = d["hr"].to_numpy()
    H = np.column_stack([(hrs == h).astype(float) for h in range(1, 24)])
    C = np.column_stack([d[c].to_numpy() for c in ["w3", "wdk", "wde", "lde", "c3", "c4"]] + [H])
    X = d["w4"].to_numpy()
    Z = d["se4_wind_proxy_cf"].to_numpy()
    Ys = {y: d[y].to_numpy() for y in ys}

    def est(idx):
        dd = inv[idx]
        cnt = np.bincount(dd)

        def w(v):
            v = v[idx]
            if v.ndim == 1:
                return v - (np.bincount(dd, weights=v) / np.maximum(cnt, 1))[dd]
            return np.column_stack([w1 - (np.bincount(dd, weights=w1) / np.maximum(cnt, 1))[dd]
                                    for w1 in v.T])
        Cw = w(C)
        Q, _ = np.linalg.qr(Cw)

        def res(v):
            return v - Q @ (Q.T @ v)
        xr, zr = res(w(X)), res(w(Z))
        return {y: float((zr @ res(w(Ys[y]))) / (zr @ xr)) for y in ys}, \
            float(np.corrcoef(xr, zr)[0, 1] ** 2)
    point, r2 = est(np.arange(len(X)))
    rng = np.random.default_rng(seed)
    groups = [np.flatnonzero(inv == i) for i in range(inv.max() + 1)]
    bs = {y: [] for y in ys}
    for _ in range(n_boot):
        idx = np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))])
        b, _ = est(idx)
        for y in ys:
            bs[y].append(b[y])
    return {y: (point[y], float(np.percentile(bs[y], 2.5)), float(np.percentile(bs[y], 97.5)))
            for y in ys}, r2


def main_iv():
    d = build()
    px = pl.read_parquet(ROOT / "data/market-history/q4_2026.pqt").select("ts_utc", "se4_wind_proxy_cf")
    d = d.join(px, on="ts_utc", how="left").drop_nulls("se4_wind_proxy_cf")
    out = []
    for sname, s in (("all", d), ("octnov", d.filter(pl.col("month").is_in([10, 11]))),
                     ("dec", d.filter(pl.col("month") == 12)),
                     ("lag24_spread_gt30", d.filter(pl.col("lag24") > 30))):
        res, r2 = iv_fit(s, OUTCOMES)
        for y, (b, lo, hi) in res.items():
            out.append({"regressor": "se4_wind_iv_proxy", "sample": sname, "outcome": y,
                        "n_qh": s.height, "first_stage_partial_r2": r2, "coef_per_mw": b,
                        "ci_lo": lo, "ci_hi": hi})
            print(f"IV {sname:18s} {y:20s} {b:+.4f} [{lo:+.4f}, {hi:+.4f}] R2fs {r2:.2f}", flush=True)
    pl.DataFrame(out).write_csv(ROOT / "data/micro-euphemia/targets_regression_iv.csv")


def main():
    d = build()
    samples = {"all": d, "octnov": d.filter(pl.col("month").is_in([10, 11])),
               "dec": d.filter(pl.col("month") == 12),
               "lag24_spread_gt30": d.filter(pl.col("lag24") > 30)}
    out = []
    for regressor, other in (("w4", "w3"), ("w3", "w4")):
        ctrl = [other, "wdk", "wde", "lde", "c3", "c4"]
        for sname, s in samples.items():
            for y in OUTCOMES:
                est, lo, hi = _fit(s, y, regressor, ctrl)
                out.append({"regressor": {"w4": "se4_wind", "w3": "se3_wind"}[regressor],
                            "sample": sname, "outcome": y, "n_qh": s.height,
                            "coef_per_mw": est, "ci_lo": lo, "ci_hi": hi})
                print(f"{regressor} {sname:18s} {y:20s} {est:+.4f} [{lo:+.4f}, {hi:+.4f}] n={s.height}",
                      flush=True)
    pl.DataFrame(out).write_csv(OUT)


if __name__ == "__main__":
    import sys
    main_iv() if "--iv" in sys.argv else main()
