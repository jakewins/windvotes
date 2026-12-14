"""Step 9 review follow-up: beta with and without DK controls on Q4 2021-2025 (+ partial 2026),
using ACTUAL SE4 wind (eSett, data/market-history/q4_<YYYY>.pqt, step 8) and Energinet DK wind
(data/market-history/dk_q4_<YYYY>.pqt, made by `fetch-dk --q4 YYYY`).

Specs (outcome: SE4-SE3 day-ahead spread, EUR/MWh; regressor: se4_wind_mw):
  (a) controls: rest-of-SE wind (se_wind - se4_wind), DE wind, DE load, SE load, hour-of-day
  (c) (a) + DK1 wind + DK2 wind
Per year, pooled 2021-2025 and pooled 2021-2026 (pooled adds year fixed effects; the hour
dummies are common). Variants restricted to QH whose PREVIOUS spread is > 0 EUR/MWh (lag 1 QH,
and lag 4 QH = previous hour). These select on a lag of the outcome and are a floor check only.

State-conditioned variant (step 11, adopted 2026-12-14; research/review-8-history.md Q3):
`lag24_spread_gt30` keeps QH whose spread in the same QH 24 h earlier (UTC; the same local QH on
the previous day except across DST) was > 30 EUR/MWh. That state is known before the auction, so
it does not select on the outcome. Row (pooled_2021_2026, lag24_spread_gt30, c) is the page's
central beta.

SE4 wind 2026: eSett is nulled on 2026-12-12..13 (market-history day guard, review-8 H1). Those
days are filled with Nord Pool SE4 actual wind (data/market/se4_prodcons.pqt `prod_wind_mw`);
column `se4_wind_source`. Later days have neither and drop out.

CI: block bootstrap over local days (1-day and 3-day blocks), 2000 draws, seed 0, computed
from per-block X'X and X'y sums (exact OLS per draw, fast).

Usage: uv run --package calibrate-headroom dk-history-beta
Writes data/market/beta_history.csv.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import polars as pl

ROOT = Path(__file__).resolve().parents[2]
HIST = ROOT / "data/market-history"
OUT = ROOT / "data/market/beta_history.csv"
NP_PRODCONS = ROOT / "data/market/se4_prodcons.pqt"  # Nord Pool SE4 actuals, 2026-12-06..13
YEARS = [2021, 2022, 2023, 2024, 2025, 2026]
BOOT = 2000
SEED = 0
Y = "price_se4_minus_se3_eur_mwh"
A = ["se4_wind_mw", "se_other_wind_mw", "de_wind_mw", "de_load_mw", "se_load_mw"]
C = A + ["dk1_wind_mw", "dk2_wind_mw"]


def load(year: int) -> pl.DataFrame | None:
    q, k = HIST / f"q4_{year}.pqt", HIST / f"dk_q4_{year}.pqt"
    if year == 2026:
        k = ROOT / "data/market/dk.pqt"  # partial Q4 2026 (step 9 main file)
    if not q.exists() or not k.exists():
        return None
    d = pl.read_parquet(q).join(
        pl.read_parquet(k).select("ts_utc", "dk1_wind_mw", "dk2_wind_mw"), on="ts_utc", how="left")
    d = d.with_columns(se4_wind_source=pl.when(pl.col("se4_wind_mw").is_not_null())
                       .then(pl.lit("esett")).otherwise(None))
    if year == 2026 and NP_PRODCONS.exists():
        npw = pl.read_parquet(NP_PRODCONS).select("ts_utc", np_wind_mw="prod_wind_mw")
        d = d.join(npw, on="ts_utc", how="left").with_columns(
            se4_wind_source=pl.when(pl.col("se4_wind_mw").is_null() & pl.col("np_wind_mw").is_not_null())
            .then(pl.lit("nordpool")).otherwise(pl.col("se4_wind_source")),
            se4_wind_mw=pl.coalesce("se4_wind_mw", "np_wind_mw")).drop("np_wind_mw")
    lag24 = d.select(ts_utc=pl.col("ts_utc") + pl.duration(hours=24), spread_lag24=pl.col(Y))
    d = d.join(lag24, on="ts_utc", how="left")
    local = pl.col("ts_utc").dt.convert_time_zone("Europe/Stockholm")
    d = d.sort("ts_utc").with_columns(
        hour=local.dt.hour(), day=local.dt.date(), year=pl.lit(year),
        se_other_wind_mw=pl.col("se_wind_mw") - pl.col("se4_wind_mw"),
        spread_lag1=pl.col(Y).shift(1), spread_lag4=pl.col(Y).shift(4))
    return d


def design(df: pl.DataFrame, xs: list[str], year_fe: bool) -> np.ndarray:
    hour = df["hour"].to_numpy()
    cols = [df[x].to_numpy().astype(float) for x in xs] + [np.ones(df.height)]
    cols += [(hour == h).astype(float) for h in range(1, 24)]
    if year_fe:
        yr = df["year"].to_numpy()
        cols += [(yr == u).astype(float) for u in np.unique(yr)[1:]]
    return np.column_stack(cols)


def fit(df: pl.DataFrame, xs: list[str], year_fe: bool) -> dict:
    X, y = design(df, xs, year_fe), df[Y].to_numpy().astype(float)
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    days = df["day"].to_numpy()
    ud = np.unique(days)
    out = {"beta_eur_mwh_per_mw": -float(b[0])}
    for bl in (1, 3):
        g = np.searchsorted(ud, days) // bl
        G = g.max() + 1
        k = X.shape[1]
        XtX = np.zeros((G, k, k))
        Xty = np.zeros((G, k))
        for j in range(G):
            m = g == j
            XtX[j] = X[m].T @ X[m]
            Xty[j] = X[m].T @ y[m]
        rng = np.random.default_rng(SEED)
        bs = []
        for _ in range(BOOT):
            s = rng.integers(0, G, G)
            cnt = np.bincount(s, minlength=G).astype(float)
            A_ = np.tensordot(cnt, XtX, 1)
            r_ = cnt @ Xty
            bs.append(np.linalg.lstsq(A_, r_, rcond=None)[0][0])
        bs = -np.array(bs)
        sfx = "" if bl == 1 else "_3day"
        out[f"beta_lo{sfx}_eur_mwh_per_mw"] = float(np.percentile(bs, 2.5))
        out[f"beta_hi{sfx}_eur_mwh_per_mw"] = float(np.percentile(bs, 97.5))
    return out


def main() -> None:
    data = {y: d for y in YEARS if (d := load(y)) is not None}
    rows = []
    samples = [(str(y), [y]) for y in data] + [
        ("pooled_2021_2025", [y for y in data if y <= 2025]),
        ("pooled_2021_2026", list(data))]
    for lab, ys in samples:
        df0 = pl.concat([data[y] for y in ys], how="diagonal_relaxed")
        df0 = df0.drop_nulls(C + [Y])
        pooled = len(ys) > 1
        for filt, cond in (("all", None), ("prev_qh_spread_gt0", pl.col("spread_lag1") > 0),
                           ("prev_hour_spread_gt0", pl.col("spread_lag4") > 0),
                           ("lag24_spread_gt30", pl.col("spread_lag24") > 30)):
            df = df0 if cond is None else df0.filter(cond)
            for spec, xs in (("a", A), ("c", C)):
                r = {"sample": lab, "filter": filt, "spec": spec, "n_qh": df.height,
                     "n_days": df["day"].n_unique(),
                     "n_qh_nordpool_wind": int((df["se4_wind_source"] == "nordpool").sum()),
                     "max_se4_wind_mw": float(df["se4_wind_mw"].max()),
                     "p99_se4_wind_mw": float(df["se4_wind_mw"].quantile(0.99)),
                     "mean_spread_eur_mwh": float(df[Y].mean()),
                     "share_spread_le_1": float((df[Y] <= 1).mean()),
                     "corr_se4_dk2_wind": float(np.corrcoef(df["se4_wind_mw"].to_numpy(),
                                                            df["dk2_wind_mw"].to_numpy())[0, 1]),
                     **fit(df, xs, pooled)}
                rows.append(r)
                print(f"{lab:<17} {filt:<21} ({spec}) n {df.height:5d}/{r['n_days']:3d}d  "
                      f"mean spread {r['mean_spread_eur_mwh']:6.1f}  beta "
                      f"{r['beta_eur_mwh_per_mw']:+.4f} [{r['beta_lo_eur_mwh_per_mw']:+.4f}, "
                      f"{r['beta_hi_eur_mwh_per_mw']:+.4f}] 3d [{r['beta_lo_3day_eur_mwh_per_mw']:+.4f}, "
                      f"{r['beta_hi_3day_eur_mwh_per_mw']:+.4f}]  r(SE4,DK2) {r['corr_se4_dk2_wind']:.2f}")
    pl.DataFrame(rows).write_csv(OUT, float_precision=5)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
