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

Step 10 (SE3 price response; JOURNAL "lead: step 10 queued"): the same regressions on two more
outcomes, the SE3 and SE4 day-ahead price LEVELS (column `outcome` = spread | se3 | se4; the
spread rows above are `outcome = spread` and unchanged). Sign convention as for the spread: the
reported beta is MINUS the OLS coefficient, so beta_se3 > 0 means more SE4 wind lowers SE3.
OLS is linear in y and the three outcomes share X and the bootstrap draws, so
beta_se4 = beta_se3 + beta_spread holds exactly (to float rounding) per estimate and per draw
(checked). Filters lag24_spread_gt30 and all. Samples: pooled_2021_2026,
pooled_2021_2025 and each year (per year: no year FE). Specs:
  (c)        as above, year FE (pooled)
  (c_weekfe) (c) with year-week fixed effects instead of year FE (local ISO week; nests year FE).
             Absorbs slow confounders of price LEVELS: gas/coal/CO2 prices, hydro balance,
             cold spells at weekly frequency
  (c_de)     (c) + DE-LU day-ahead price. The DE price is partly a MEDIATOR (SE4 wind lowers it
             too, step 9), so (c_de) is a lower-bound check, not a central estimate
TTF gas was not added: no free source with a clear redistribution licence and automated access
was found; c_weekfe absorbs gas at weekly frequency.

Step 10 review (research/review-10-se3-and-dayfe.md Part B): three more spread rows on
pooled_2021_2026 / lag24_spread_gt30: c_dayfe (day FE), c_eqdk2 (beta_SE4 = beta_DK2 imposed:
one regressor SE4 + DK2 wind, year FE) and c_eqdk2_dayfe (the same with day FE; the data
behind the cautious beta 0.010).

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
        year_week=pl.lit(year) * 100 + local.dt.week(),
        se_other_wind_mw=pl.col("se_wind_mw") - pl.col("se4_wind_mw"),
        spread_lag1=pl.col(Y).shift(1), spread_lag4=pl.col(Y).shift(4))
    return d


def design(df: pl.DataFrame, xs: list[str], year_fe: bool, week_fe: bool = False) -> np.ndarray:
    hour = df["hour"].to_numpy()
    cols = [df[x].to_numpy().astype(float) for x in xs] + [np.ones(df.height)]
    cols += [(hour == h).astype(float) for h in range(1, 24)]
    if week_fe:          # year-week FE (nests year FE)
        wk = df["year_week"].to_numpy()
        cols += [(wk == u).astype(float) for u in np.unique(wk)[1:]]
    elif year_fe:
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


# ---- step 10: price levels -----------------------------------------------------------------
OUTCOMES = {"spread": Y, "se3": "price_se3_eur_mwh", "se4": "price_se4_eur_mwh"}
DE_PRICE = "price_de_lu_eur_mwh"
LEVEL_SPECS = {"c": (C, "year"), "c_weekfe": (C, "week"), "c_de": (C + [DE_PRICE], "year")}
LEVEL_SAMPLES = ("pooled_2021_2026", "pooled_2021_2025") + tuple(str(y) for y in YEARS)
LEVEL_FILTERS = ("lag24_spread_gt30", "all")


def fit_multi(df: pl.DataFrame, xs: list[str], fe: str) -> dict[str, dict]:
    """fit() for several outcomes at once with the SAME design and the SAME bootstrap draws
    (seed 0, as fit()), so beta_se4 - beta_se3 - beta_spread is ~0 per estimate and per draw."""
    pooled = df["year"].n_unique() > 1
    X = design(df, xs, year_fe=pooled and fe == "year", week_fe=fe == "week")
    Ys = np.column_stack([df[c].to_numpy().astype(float) for c in OUTCOMES.values()])
    b = np.linalg.lstsq(X, Ys, rcond=None)[0]
    out = {o: {"beta_eur_mwh_per_mw": -float(b[0, i])} for i, o in enumerate(OUTCOMES)}
    days = df["day"].to_numpy()
    ud = np.unique(days)
    max_ident = abs(b[0, 2] - b[0, 0] - b[0, 1])
    for bl in (1, 3):
        g = np.searchsorted(ud, days) // bl
        G = g.max() + 1
        k = X.shape[1]
        XtX = np.zeros((G, k, k))
        XtY = np.zeros((G, k, Ys.shape[1]))
        for j in range(G):
            m = g == j
            XtX[j] = X[m].T @ X[m]
            XtY[j] = X[m].T @ Ys[m]
        rng = np.random.default_rng(SEED)
        bs = []
        for _ in range(BOOT):
            s = rng.integers(0, G, G)
            cnt = np.bincount(s, minlength=G).astype(float)
            bs.append(np.linalg.lstsq(np.tensordot(cnt, XtX, 1),
                                      np.tensordot(cnt, XtY, 1), rcond=None)[0][0])
        bs = -np.array(bs)                                    # BOOT x outcomes
        max_ident = max(max_ident, float(np.abs(bs[:, 2] - bs[:, 0] - bs[:, 1]).max()))
        sfx = "" if bl == 1 else "_3day"
        for i, o in enumerate(OUTCOMES):
            out[o][f"beta_lo{sfx}_eur_mwh_per_mw"] = float(np.percentile(bs[:, i], 2.5))
            out[o][f"beta_hi{sfx}_eur_mwh_per_mw"] = float(np.percentile(bs[:, i], 97.5))
    if max_ident > 1e-9:
        raise SystemExit(f"CHECK FAILED: beta_se4 != beta_se3 + beta_spread (max |diff| {max_ident:.2e})")
    return out


def level_rows(data: dict[int, pl.DataFrame], base: dict) -> list[dict]:
    rows = []
    sets = {"pooled_2021_2026": list(data), "pooled_2021_2025": [y for y in data if y <= 2025],
            **{str(y): [y] for y in YEARS}}
    for lab in LEVEL_SAMPLES:
        ys = [y for y in sets[lab] if y in data]
        if not ys:
            continue
        df0 = pl.concat([data[y] for y in ys], how="diagonal_relaxed")
        for filt in LEVEL_FILTERS:
            for spec, (xs, fe) in LEVEL_SPECS.items():
                df = df0.drop_nulls(xs + list(OUTCOMES.values()))
                if filt == "lag24_spread_gt30":
                    df = df.filter(pl.col("spread_lag24") > 30)
                res = fit_multi(df, xs, fe)
                for o, col in OUTCOMES.items():
                    key = (lab, filt, spec)
                    if o == "spread" and key in base:
                        # the spread row of spec (c) already exists (fit(), identical numbers)
                        b0 = base[key]["beta_eur_mwh_per_mw"]
                        if abs(b0 - res[o]["beta_eur_mwh_per_mw"]) > 1e-9:
                            raise SystemExit(f"CHECK FAILED: fit_multi spread {key} != fit()")
                        continue
                    r = {"sample": lab, "filter": filt, "spec": spec, "outcome": o,
                         "n_qh": df.height, "n_days": df["day"].n_unique(),
                         "n_qh_nordpool_wind": int((df["se4_wind_source"] == "nordpool").sum()),
                         "max_se4_wind_mw": float(df["se4_wind_mw"].max()),
                         "p99_se4_wind_mw": float(df["se4_wind_mw"].quantile(0.99)),
                         "mean_spread_eur_mwh": float(df[Y].mean()),
                         "share_spread_le_1": float((df[Y] <= 1).mean()),
                         "corr_se4_dk2_wind": float(np.corrcoef(df["se4_wind_mw"].to_numpy(),
                                                                df["dk2_wind_mw"].to_numpy())[0, 1]),
                         "mean_outcome_eur_mwh": float(df[col].mean()), **res[o]}
                    rows.append(r)
                    print(f"{lab:<17} {filt:<18} ({spec:<8}) {o:<6} n {df.height:5d}/{r['n_days']:3d}d  "
                          f"mean {r['mean_outcome_eur_mwh']:6.1f}  beta "
                          f"{r['beta_eur_mwh_per_mw']:+.4f} [{r['beta_lo_eur_mwh_per_mw']:+.4f}, "
                          f"{r['beta_hi_eur_mwh_per_mw']:+.4f}] 3d [{r['beta_lo_3day_eur_mwh_per_mw']:+.4f}, "
                          f"{r['beta_hi_3day_eur_mwh_per_mw']:+.4f}]")
    return rows


# ---- step 10 review (research/review-10-se3-and-dayfe.md Part B): day FE, SE4 = DK2 ----------
SE4_DK2 = "se4_plus_dk2_wind_mw"
# spec -> (regressors, fixed effects). The first regressor is the one reported.
#   c_dayfe        spec (c) with day FE (local day) instead of year FE
#   c_eqdk2        spec (c) with beta_SE4 = beta_DK2 imposed (one regressor SE4 + DK2 wind), year FE
#   c_eqdk2_dayfe  the same with day FE: the within-day estimate behind the cautious 0.010
DAYFE_SPECS = {"c_dayfe": (C, "day"),
               "c_eqdk2": ([SE4_DK2] + [x for x in C if x not in ("se4_wind_mw", "dk2_wind_mw")], "year"),
               "c_eqdk2_dayfe": ([SE4_DK2] + [x for x in C if x not in ("se4_wind_mw", "dk2_wind_mw")], "day")}
DAYFE_ROW = ("pooled_2021_2026", "lag24_spread_gt30")


def fit_fe(df: pl.DataFrame, xs: list[str], fe: str) -> dict:
    """fit() with year FE or day FE. Day FE by the within transform (demean every column by local
    day; the intercept drops out). Days are nested in the bootstrap blocks, so a resampled block
    keeps its own day means and the within transform is exact per draw. Same bootstrap as fit()."""
    X = design(df, xs, year_fe=fe == "year")
    y = df[Y].to_numpy().astype(float)
    days = df["day"].to_numpy()
    ud = np.unique(days)
    di = np.searchsorted(ud, days)
    if fe == "day":
        cnt = np.bincount(di).astype(float)
        X = X - (np.stack([np.bincount(di, weights=X[:, j]) for j in range(X.shape[1])], 1) / cnt[:, None])[di]
        y = y - (np.bincount(di, weights=y) / cnt)[di]
        X = X[:, np.abs(X).max(axis=0) > 1e-9]        # drop the intercept (now all zero)
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    out = {"beta_eur_mwh_per_mw": -float(b[0])}
    for bl in (1, 3):
        g = di // bl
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
            c_ = np.bincount(s, minlength=G).astype(float)
            bs.append(np.linalg.lstsq(np.tensordot(c_, XtX, 1), c_ @ Xty, rcond=None)[0][0])
        bs = -np.array(bs)
        sfx = "" if bl == 1 else "_3day"
        out[f"beta_lo{sfx}_eur_mwh_per_mw"] = float(np.percentile(bs, 2.5))
        out[f"beta_hi{sfx}_eur_mwh_per_mw"] = float(np.percentile(bs, 97.5))
    return out


def dayfe_rows(data: dict[int, pl.DataFrame]) -> list[dict]:
    lab, filt = DAYFE_ROW
    df = (pl.concat(list(data.values()), how="diagonal_relaxed").drop_nulls(C + [Y])
          .filter(pl.col("spread_lag24") > 30)
          .with_columns((pl.col("se4_wind_mw") + pl.col("dk2_wind_mw")).alias(SE4_DK2)))
    rows = []
    for spec, (xs, fe) in DAYFE_SPECS.items():
        r = {"sample": lab, "filter": filt, "spec": spec, "outcome": "spread",
             "n_qh": df.height, "n_days": df["day"].n_unique(),
             "n_qh_nordpool_wind": int((df["se4_wind_source"] == "nordpool").sum()),
             "max_se4_wind_mw": float(df["se4_wind_mw"].max()),
             "p99_se4_wind_mw": float(df["se4_wind_mw"].quantile(0.99)),
             "mean_spread_eur_mwh": float(df[Y].mean()),
             "share_spread_le_1": float((df[Y] <= 1).mean()),
             "corr_se4_dk2_wind": float(np.corrcoef(df["se4_wind_mw"].to_numpy(),
                                                    df["dk2_wind_mw"].to_numpy())[0, 1]),
             "mean_outcome_eur_mwh": float(df[Y].mean()), **fit_fe(df, xs, fe)}
        rows.append(r)
        print(f"{lab:<17} {filt:<18} ({spec:<13}) spread beta {r['beta_eur_mwh_per_mw']:+.4f} "
              f"[{r['beta_lo_eur_mwh_per_mw']:+.4f}, {r['beta_hi_eur_mwh_per_mw']:+.4f}] 3d "
              f"[{r['beta_lo_3day_eur_mwh_per_mw']:+.4f}, {r['beta_hi_3day_eur_mwh_per_mw']:+.4f}]")
    return rows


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
                r = {"sample": lab, "filter": filt, "spec": spec, "outcome": "spread",
                     "n_qh": df.height,
                     "n_days": df["day"].n_unique(),
                     "n_qh_nordpool_wind": int((df["se4_wind_source"] == "nordpool").sum()),
                     "max_se4_wind_mw": float(df["se4_wind_mw"].max()),
                     "p99_se4_wind_mw": float(df["se4_wind_mw"].quantile(0.99)),
                     "mean_spread_eur_mwh": float(df[Y].mean()),
                     "share_spread_le_1": float((df[Y] <= 1).mean()),
                     "corr_se4_dk2_wind": float(np.corrcoef(df["se4_wind_mw"].to_numpy(),
                                                            df["dk2_wind_mw"].to_numpy())[0, 1]),
                     "mean_outcome_eur_mwh": float(df[Y].mean()),
                     **fit(df, xs, pooled)}
                rows.append(r)
                print(f"{lab:<17} {filt:<21} ({spec}) n {df.height:5d}/{r['n_days']:3d}d  "
                      f"mean spread {r['mean_spread_eur_mwh']:6.1f}  beta "
                      f"{r['beta_eur_mwh_per_mw']:+.4f} [{r['beta_lo_eur_mwh_per_mw']:+.4f}, "
                      f"{r['beta_hi_eur_mwh_per_mw']:+.4f}] 3d [{r['beta_lo_3day_eur_mwh_per_mw']:+.4f}, "
                      f"{r['beta_hi_3day_eur_mwh_per_mw']:+.4f}]  r(SE4,DK2) {r['corr_se4_dk2_wind']:.2f}")
    base = {(r["sample"], r["filter"], r["spec"]): r for r in rows}
    rows += level_rows(data, base)
    rows += dayfe_rows(data)
    pl.DataFrame(rows).write_csv(OUT, float_precision=5)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
