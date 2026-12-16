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

Step 13a (SE3 scoping; research/13a-se3-beta.md): SE3 wind as its own regressor. eSett actual
wind for SE1, SE2, SE3 and the energy-charts SE2 price come from
data/market-history/se_zones_q4_<YYYY>.pqt (`fetch-market-history --se-zones`). Spec (c13):
SE4 wind, SE3 wind, SE1+SE2 wind (all eSett), DK1, DK2, DE wind, DE load, SE load, hour FE, year FE
(pooled). Outcomes: SE2, SE3, SE4 price levels, the SE4-SE3 spread (`spread`) and the SE3-SE2
spread (`se3_minus_se2`). Filters: lag24_se3se2_gt30 / lag24_se3se2_gt10 (SE3-SE2 spread 24 h
earlier > 30 / > 10 EUR/MWh), all, and the step-6 lag24_spread_gt30. One row per coefficient:
spec `c13:<regressor>` (beta = MINUS that regressor's coefficient, so > 0 means more of that wind
lowers the outcome). `c13:se3_minus_se4_wind` is beta(SE3 wind) - beta(SE4 wind) from the same
draws (sanity check, review-10 H1). `c13_restpooled` pools SE1+SE2+SE3 eSett wind into one
regressor (spec (c) structure on eSett data); `c13_nose3` keeps SE1+SE2 and omits SE3 wind. Also
per-year rows and leave-one-year-out pools (`pooled_2021_2026_excl_<Y>`), week-FE and
day-FE variants (`c13_weekfe:..`, `c13_dayfe:..`) for the key outcomes, and spec (c) refitted on
the c13 sample (`c_13asample`) so the effect of adding SE3 wind is not confounded with the
sample change (SE1-SE3 eSett is null on 2026-12-12..15; SE4 used Nord Pool on 12-12/13). The step-13a
rows are appended after all earlier rows, which stay byte-identical.

Step 14 (user decision 2026-12-16, research/review-13a-se3-beta.md H1): the page's beta. With
SE3 wind separate the data identify only about beta_SE4 + 1.44 * beta_SE3, so the SE4 share needs
a physical restriction. Spec (c13_cons): the c13 regression of the SE4-SE3 spread on the
step-6 sample (pooled_2021_2026 / lag24_spread_gt30), least squares subject to
    beta_SE4 >= beta_DK2 >= 0   and   beta_SE3 <= 0
(beta = minus the coefficient; an SE4 MW narrows the spread at least as much as a DK2 MW, and
SE3 wind does not narrow it). Solved exactly as a small convex QP by enumerating the active
sets of the three inequalities (each an equality-constrained LS via its KKT system; the
feasible candidate with the lowest SSR is the optimum). Columns are standardised before the
solve. Rows: spec `c13_cons:<regressor>` (year FE; se4_wind is the page's central beta),
`c13_cons_weekfe:` and `c13_cons_dayfe:`, each for se4_wind, se3_wind and dk2_wind (outcome
spread). CI: the same day-block bootstrap with the constrained fit re-solved per draw. With a parameter on the boundary the percentile bootstrap is
only approximate (review-13a L4): read the CI as indicative. Appended after all earlier rows.

CI: block bootstrap over local days (1-day and 3-day blocks), 2000 draws, seed 0, computed
from per-block X'X and X'y sums (exact OLS per draw, fast).

Usage: uv run --package calibrate-headroom dk-history-beta
Writes data/market/beta_history.csv.
"""

from __future__ import annotations

import itertools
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


# ---- step 13a: SE3 wind as its own regressor (research/13a-se3-beta.md) --------------------
SE3SE2 = "price_se3_minus_se2_eur_mwh"
C13 = ["se4_wind_mw", "se3_wind_mw", "se12_wind_mw", "dk1_wind_mw", "dk2_wind_mw",
       "de_wind_mw", "de_load_mw", "se_load_mw"]
DIFF34 = "se3_minus_se4_wind"   # pseudo-regressor: beta(SE3 wind) - beta(SE4 wind)
SE3P12 = "se123_wind_mw"         # SE1+SE2+SE3 eSett wind: spec c13_restpooled (c on eSett data)
C13_NAMES = {SE3P12: "se4_wind_vs_rest_pooled", "se4_wind_mw": "se4_wind", "se3_wind_mw": "se3_wind", "se12_wind_mw": "se12_wind",
             "dk1_wind_mw": "dk1_wind", "dk2_wind_mw": "dk2_wind", "de_wind_mw": "de_wind",
             "de_load_mw": "de_load", "se_load_mw": "se_load"}
OUT13 = {"se2": "price_se2_eur_mwh", "se3": "price_se3_eur_mwh", "se4": "price_se4_eur_mwh",
         "spread": Y, "se3_minus_se2": SE3SE2}
FILT13 = {"lag24_se3se2_gt30": pl.col("se3se2_lag24") > 30,
          "lag24_se3se2_gt10": pl.col("se3se2_lag24") > 10,
          "all": None,
          "lag24_spread_gt30": pl.col("spread_lag24") > 30}


def load13(data: dict[int, pl.DataFrame]) -> pl.DataFrame | None:
    parts = []
    for y, d in data.items():
        f = HIST / f"se_zones_q4_{y}.pqt"
        if not f.exists():
            return None
        z = pl.read_parquet(f).select("ts_utc", "price_se2_eur_mwh", "se1_wind_mw", "se2_wind_mw",
                                      "se3_wind_mw")
        d = d.join(z, on="ts_utc", how="left").with_columns(
            se12_wind_mw=pl.col("se1_wind_mw") + pl.col("se2_wind_mw"),
            se123_wind_mw=pl.col("se1_wind_mw") + pl.col("se2_wind_mw") + pl.col("se3_wind_mw"),
            **{SE3SE2: pl.col("price_se3_eur_mwh") - pl.col("price_se2_eur_mwh")})
        lag = d.select(ts_utc=pl.col("ts_utc") + pl.duration(hours=24), se3se2_lag24=pl.col(SE3SE2))
        parts.append(d.join(lag, on="ts_utc", how="left"))
    # also C, so spec (c) can be refitted on exactly the same QH (c_13asample)
    return pl.concat(parts, how="diagonal_relaxed").drop_nulls(
        list(dict.fromkeys(C13 + C + list(OUT13.values()))))


def fit13(df: pl.DataFrame, xs: list[str], outs: dict[str, str], fe: str) -> dict:
    """OLS of several outcomes on the same design; returns {(outcome, regressor): stats} for every
    regressor in xs. fe: 'year' (year FE if pooled), 'week' (year-week FE) or 'day' (within
    transform by local day, exact per bootstrap draw since days nest in blocks). Bootstrap as
    fit(): 2000 draws, seed 0, 1-day and 3-day blocks of local days."""
    pooled = df["year"].n_unique() > 1
    X = design(df, xs, year_fe=pooled and fe == "year", week_fe=fe == "week")
    Ys = np.column_stack([df[c].to_numpy().astype(float) for c in outs.values()])
    days = df["day"].to_numpy()
    ud = np.unique(days)
    di = np.searchsorted(ud, days)
    if fe == "day":
        cnt = np.bincount(di).astype(float)
        dm = lambda M: M - (np.stack([np.bincount(di, weights=M[:, j]) for j in range(M.shape[1])], 1)
                            / cnt[:, None])[di]
        X, Ys = dm(X), dm(Ys)
        X = X[:, np.abs(X).max(axis=0) > 1e-9]
    nx = len(xs)
    b = np.linalg.lstsq(X, Ys, rcond=None)[0][:nx]           # nx x outcomes
    # pseudo-regressor: beta(SE3 wind) - beta(SE4 wind), from the same draws (sanity check H1)
    dpair = ((xs.index("se3_wind_mw"), xs.index("se4_wind_mw"))
             if {"se3_wind_mw", "se4_wind_mw"} <= set(xs) else None)
    res = {(o, x): {"beta_eur_mwh_per_mw": -float(b[j, i])}
           for i, o in enumerate(outs) for j, x in enumerate(xs)}
    if dpair:
        for i, o in enumerate(outs):
            res[(o, DIFF34)] = {"beta_eur_mwh_per_mw": -float(b[dpair[0], i] - b[dpair[1], i])}
    for bl in (1, 3):
        g = di // bl
        G = g.max() + 1
        k = X.shape[1]
        XtX = np.zeros((G, k, k))
        XtY = np.zeros((G, k, Ys.shape[1]))
        for j in range(G):
            m = g == j
            XtX[j] = X[m].T @ X[m]
            XtY[j] = X[m].T @ Ys[m]
        rng = np.random.default_rng(SEED)
        bs = np.empty((BOOT, nx, Ys.shape[1]))
        for t in range(BOOT):
            s_ = rng.integers(0, G, G)
            c_ = np.bincount(s_, minlength=G).astype(float)
            bs[t] = np.linalg.lstsq(np.tensordot(c_, XtX, 1), np.tensordot(c_, XtY, 1),
                                    rcond=None)[0][:nx]
        bs = -bs
        sfx = "" if bl == 1 else "_3day"
        for i, o in enumerate(outs):
            for j, x in enumerate(xs):
                res[(o, x)][f"beta_lo{sfx}_eur_mwh_per_mw"] = float(np.percentile(bs[:, j, i], 2.5))
                res[(o, x)][f"beta_hi{sfx}_eur_mwh_per_mw"] = float(np.percentile(bs[:, j, i], 97.5))
            if dpair:
                dd = bs[:, dpair[0], i] - bs[:, dpair[1], i]
                res[(o, DIFF34)][f"beta_lo{sfx}_eur_mwh_per_mw"] = float(np.percentile(dd, 2.5))
                res[(o, DIFF34)][f"beta_hi{sfx}_eur_mwh_per_mw"] = float(np.percentile(dd, 97.5))
    # identities: SE4 = SE3 + spread, SE3 - SE2 = se3_minus_se2 (point estimates)
    oi = list(outs)
    if {"se2", "se3", "se4", "spread", "se3_minus_se2"} <= set(oi):
        bb = {o: b[:, oi.index(o)] for o in oi}
        dev = max(np.abs(bb["se4"] - bb["se3"] - bb["spread"]).max(),
                  np.abs(bb["se3"] - bb["se2"] - bb["se3_minus_se2"]).max())
        if dev > 1e-9:
            raise SystemExit(f"CHECK FAILED: step 13a outcome identities (max |diff| {dev:.2e})")
    return res


def rows13_from(df: pl.DataFrame, lab: str, filt: str, spec: str, res: dict,
                keep: set | None = None) -> list[dict]:
    base = {"n_qh": df.height, "n_days": df["day"].n_unique(),
            "n_qh_nordpool_wind": int((df["se4_wind_source"] == "nordpool").sum()),
            "max_se4_wind_mw": float(df["se4_wind_mw"].max()),
            "p99_se4_wind_mw": float(df["se4_wind_mw"].quantile(0.99)),
            "mean_spread_eur_mwh": float(df[Y].mean()),
            "share_spread_le_1": float((df[Y] <= 1).mean()),
            "corr_se4_dk2_wind": float(np.corrcoef(df["se4_wind_mw"].to_numpy(),
                                                   df["dk2_wind_mw"].to_numpy())[0, 1])}
    out = []
    for (o, x), r in res.items():
        if keep is not None and (o, x) not in keep:
            continue
        nm = C13_NAMES.get(x, x)
        if spec.startswith("c13_restpooled"):
            nm = "se4_wind" if x == "se4_wind_mw" else nm
        sp = spec if spec == "c_13asample" else f"{spec}:{nm}"
        out.append({"sample": lab, "filter": filt, "spec": sp, "outcome": o, **base,
                    "mean_outcome_eur_mwh": float(df[OUT13[o]].mean()), **r})
    return out


def step13a_rows(data: dict[int, pl.DataFrame]) -> list[dict]:
    d13 = load13(data)
    if d13 is None:
        print("step 13a: se_zones_q4_<YYYY>.pqt missing; skipped")
        return []
    rows = []
    key_se3se2 = {("se3_minus_se2", "se3_wind_mw"), ("se3_minus_se2", "se4_wind_mw"),
                  ("se3_minus_se2", "se12_wind_mw")}
    key_step6 = {("se3", "se4_wind_mw"), ("se3", "se3_wind_mw"), ("spread", "se4_wind_mw"),
                 ("spread", "se3_wind_mw")}
    for filt, cond in FILT13.items():
        df = d13 if cond is None else d13.filter(cond)
        print(f"step 13a pooled {filt}: n {df.height}/{df['day'].n_unique()}d  max SE3 wind "
              f"{df['se3_wind_mw'].max():.0f} MW, p99 {df['se3_wind_mw'].quantile(0.99):.0f}, "
              f"mean SE3-SE2 {df[SE3SE2].mean():.1f}")
        cw = np.corrcoef(np.column_stack([df[x].to_numpy() for x in
                                          ("se4_wind_mw", "se3_wind_mw", "se12_wind_mw", "dk2_wind_mw")]).T)
        print(f"   corr SE4-SE3 {cw[0, 1]:.2f}  SE4-SE12 {cw[0, 2]:.2f}  SE3-SE12 {cw[1, 2]:.2f}  "
              f"SE3-DK2 {cw[1, 3]:.2f}  SE4-DK2 {cw[0, 3]:.2f}")
        res = fit13(df, C13, OUT13, "year")
        rows += rows13_from(df, "pooled_2021_2026", filt, "c13", res)
        for o in OUT13:
            print("   " + o.ljust(14) + "  ".join(
                f"{C13_NAMES[x]} {res[(o, x)]['beta_eur_mwh_per_mw']:+.4f} "
                f"[{res[(o, x)]['beta_lo_eur_mwh_per_mw']:+.4f},{res[(o, x)]['beta_hi_eur_mwh_per_mw']:+.4f}]"
                for x in C13[:3]))
        if filt in ("lag24_se3se2_gt30", "lag24_spread_gt30"):
            keep = key_se3se2 | key_step6 | {("se3", DIFF34)}
            # spec (c) structure on eSett data: SE1+SE2+SE3 pooled as one rest-of-SE regressor
            xr = ["se4_wind_mw", SE3P12] + C13[3:]
            r5 = fit13(df, xr, {o: OUT13[o] for o in ("se3", "spread")}, "year")
            rows += rows13_from(df, "pooled_2021_2026", filt, "c13_restpooled", r5,
                                {(o, "se4_wind_mw") for o in ("se3", "spread")})
            # SE1+SE2 wind separate, SE3 wind omitted: shows which part of the split moves beta
            xn = [x for x in C13 if x != "se3_wind_mw"]
            r7 = fit13(df, xn, {o: OUT13[o] for o in ("se3", "spread")}, "year")
            rows += rows13_from(df, "pooled_2021_2026", filt, "c13_nose3", r7,
                                {(o, "se4_wind_mw") for o in ("se3", "spread")})
            for y in sorted(data):                       # per year (no year FE)
                dfy = df.filter(pl.col("year") == y)
                r6 = fit13(dfy, C13, {o: OUT13[o] for o in ("se3", "spread", "se3_minus_se2")}, "year")
                rows += rows13_from(dfy, str(y), filt, "c13", r6, keep)
            for fe in ("week", "day"):
                r2 = fit13(df, C13, {o: OUT13[o] for o in ("se3", "spread", "se3_minus_se2")}, fe)
                rows += rows13_from(df, "pooled_2021_2026", filt, f"c13_{fe}fe", r2, keep)
            for y in sorted(data):
                dfy = df.filter(pl.col("year") != y)
                r3 = fit13(dfy, C13, {o: OUT13[o] for o in ("se3", "spread", "se3_minus_se2")}, "year")
                rows += rows13_from(dfy, f"pooled_2021_2026_excl_{y}", filt, "c13", r3, keep)
        if filt == "lag24_spread_gt30":
            # step-6 spec (c) on the same (c13) sample: isolates the effect of the SE3 control
            r4 = fit13(df, C, {o: OUT13[o] for o in ("se3", "spread", "se4")}, "year")
            rows += rows13_from(df, "pooled_2021_2026", filt, "c_13asample", r4,
                                {(o, "se4_wind_mw") for o in ("se3", "spread", "se4")})
    print(f"step 13a: {len(rows)} rows")
    return rows


# ---- step 14: constrained SE4 beta with SE3 wind controlled (review-13a H1) ----------------
# (beta-space constraints) beta_SE4 >= beta_DK2, beta_DK2 >= 0, beta_SE3 <= 0. In coefficient
# space (coef = -beta) each is a row a with a @ coef <= 0:
#   coef_SE4 - coef_DK2 <= 0,  coef_DK2 <= 0,  -coef_SE3 <= 0.
CONS_REGS = ("se4_wind_mw", "se3_wind_mw", "dk2_wind_mw")      # rows written (one per regressor)
CONS_SPECS = {"c13_cons": "year", "c13_cons_weekfe": "week", "c13_cons_dayfe": "day"}
CONS_ROW = ("pooled_2021_2026", "lag24_spread_gt30")


def cons_rows_matrix(k: int, xs: list[str]) -> np.ndarray:
    i4, i3, id2 = (xs.index(x) for x in CONS_REGS)
    A = np.zeros((3, k))
    A[0, i4], A[0, id2] = 1.0, -1.0
    A[1, id2] = 1.0
    A[2, i3] = -1.0
    return A


def solve_cls(XtX: np.ndarray, Xty: np.ndarray, A: np.ndarray) -> tuple[np.ndarray, int]:
    """min b'XtX b - 2 b'Xty subject to A b <= 0 (A has few rows). Exact: enumerate the active
    sets; for each solve the equality-constrained LS through its KKT system and keep the
    feasible solution with the lowest objective (convex QP, so that solution is the optimum;
    least-squares solves, because a bootstrap draw can make XtX singular in nuisance FE columns,
    which does not affect the constrained coefficients). Returns (coef, number of active constraints)."""
    k = XtX.shape[0]
    sc = np.trace(XtX) / k            # scale the KKT blocks alike (same optimum)
    XtX, Xty = XtX / sc, Xty / sc
    an = A / np.linalg.norm(A, axis=1, keepdims=True)
    best = None
    for r in range(A.shape[0] + 1):
        for act in itertools.combinations(range(A.shape[0]), r):
            if act:
                R = an[list(act)]
                K = np.block([[XtX, R.T], [R, np.zeros((r, r))]])
                b = np.linalg.lstsq(K, np.concatenate([Xty, np.zeros(r)]), rcond=None)[0][:k]
            else:
                # lstsq: a bootstrap draw can miss a whole week (week FE), leaving a zero dummy
                b = np.linalg.lstsq(XtX, Xty, rcond=None)[0]
            if (an @ b).max() > 1e-9:
                continue
            obj = b @ XtX @ b - 2 * b @ Xty
            if best is None or obj < best[0] - 1e-12:
                best = (obj, b, r)
    if best is None:
        raise SystemExit("CHECK FAILED: constrained beta has no feasible active set")
    return best[1], best[2]


def fit_cons(df: pl.DataFrame, xs: list[str], fe: str) -> tuple[dict, dict]:
    """Constrained c13 fit of the SE4-SE3 spread. fe: year | week | day (as fit13). Returns
    ({regressor: stats}, diagnostics). Bootstrap: 2000 draws, seed 0, 1- and 3-day blocks of
    local days, the constrained problem re-solved per draw from per-block sums."""
    pooled = df["year"].n_unique() > 1
    X = design(df, xs, year_fe=pooled and fe == "year", week_fe=fe == "week")
    y = df[Y].to_numpy().astype(float)
    days = df["day"].to_numpy()
    di = np.searchsorted(np.unique(days), days)
    if fe == "day":
        cnt = np.bincount(di).astype(float)
        X = X - (np.stack([np.bincount(di, weights=X[:, j]) for j in range(X.shape[1])], 1)
                 / cnt[:, None])[di]
        y = y - (np.bincount(di, weights=y) / cnt)[di]
        X = X[:, np.abs(X).max(axis=0) > 1e-9]
    # standardise (the constraints compare coefficients, so rescale them with the columns)
    sc = X.std(axis=0)
    const = sc < 1e-12
    sc[const] = 1.0
    mu = np.where(const, 0.0, X.mean(axis=0))
    Xs = (X - mu) / sc
    k = Xs.shape[1]
    A = cons_rows_matrix(k, xs) / sc[None, :]
    idx = [xs.index(x) for x in CONS_REGS]
    b, n_act = solve_cls(Xs.T @ Xs, Xs.T @ y, A)
    coef = b / sc
    res = {x: {"beta_eur_mwh_per_mw": -float(coef[j])} for x, j in zip(CONS_REGS, idx)}
    # unconstrained OLS on the same design: the constrained fit must differ only if it binds
    b_ols = np.linalg.lstsq(Xs, y, rcond=None)[0] / sc
    diag = {"n_active": n_act, "ols_se4": -float(b_ols[idx[0]])}
    for bl in (1, 3):
        g = di // bl
        G = g.max() + 1
        XtX = np.zeros((G, k, k))
        Xty = np.zeros((G, k))
        for j in range(G):
            m = g == j
            XtX[j] = Xs[m].T @ Xs[m]
            Xty[j] = Xs[m].T @ y[m]
        rng = np.random.default_rng(SEED)
        bs = np.empty((BOOT, len(idx)))
        n_bind = 0
        for t in range(BOOT):
            c_ = np.bincount(rng.integers(0, G, G), minlength=G).astype(float)
            bt, na = solve_cls(np.tensordot(c_, XtX, 1), c_ @ Xty, A)
            bs[t] = -(bt / sc)[idx]
            n_bind += na > 0
        sfx = "" if bl == 1 else "_3day"
        for j, x in enumerate(CONS_REGS):
            res[x][f"beta_lo{sfx}_eur_mwh_per_mw"] = float(np.percentile(bs[:, j], 2.5))
            res[x][f"beta_hi{sfx}_eur_mwh_per_mw"] = float(np.percentile(bs[:, j], 97.5))
        diag[f"share_draws_binding{sfx}"] = n_bind / BOOT
    # the solution must satisfy the constraints in beta terms
    b4, b3, bd = (res[x]["beta_eur_mwh_per_mw"] for x in CONS_REGS)
    if not (b4 >= bd - 1e-9 and bd >= -1e-9 and b3 <= 1e-9):
        raise SystemExit(f"CHECK FAILED: constrained beta violates its constraints ({b4}, {bd}, {b3})")
    return res, diag


def step14_rows(data: dict[int, pl.DataFrame]) -> list[dict]:
    d13 = load13(data)
    if d13 is None:
        print("step 14: se_zones_q4_<YYYY>.pqt missing; skipped")
        return []
    lab, filt = CONS_ROW
    df = d13.filter(FILT13[filt])
    rows = []
    for spec, fe in CONS_SPECS.items():
        res, diag = fit_cons(df, C13, fe)
        r13 = {("spread", x): v for x, v in res.items()}
        rows += rows13_from(df, lab, filt, spec, r13)
        s4 = res["se4_wind_mw"]
        print(f"step 14 {lab} {filt} ({spec}) n {df.height}/{df['day'].n_unique()}d  beta_SE4 "
              f"{s4['beta_eur_mwh_per_mw']:+.4f} [{s4['beta_lo_eur_mwh_per_mw']:+.4f}, "
              f"{s4['beta_hi_eur_mwh_per_mw']:+.4f}] 3d [{s4['beta_lo_3day_eur_mwh_per_mw']:+.4f}, "
              f"{s4['beta_hi_3day_eur_mwh_per_mw']:+.4f}]  SE3 "
              f"{res['se3_wind_mw']['beta_eur_mwh_per_mw']:+.4f}  DK2 "
              f"{res['dk2_wind_mw']['beta_eur_mwh_per_mw']:+.4f}  (OLS SE4 {diag['ols_se4']:+.4f}; "
              f"{diag['n_active']} active; binding in {diag['share_draws_binding']:.0%} of draws)")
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
    rows += step13a_rows(data)
    rows += step14_rows(data)
    pl.DataFrame(rows).write_csv(OUT, float_precision=5)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
