"""Step 8 analysis: re-estimate beta (SE4-SE3 spread vs SE4 wind) on Q4 2021-2025 with the
tools/calibrate-headroom specification, using eSett SE4 wind actuals and, for comparison,
the Open-Meteo power-curve proxy (calibrated per year against the actuals).

Spec (as calibrate_headroom.ols_boot): OLS of price_se4_minus_se3_eur_mwh on
[se4 wind, se_other_wind = se_wind - se4 wind, de_wind, de_load, se_load] + intercept +
local hour-of-day dummies; 95% CI from a day-block bootstrap (300 draws, seed 0).
Pooled models add year fixed effects (q4_year dummies).

Prints markdown tables used in research/8-history-notes.md.
Usage: uv run --package fetch-market-history analyze-market-history
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import polars as pl

ROOT = Path(__file__).resolve().parents[2]
HIST = ROOT / "data/market-history"
MKT = ROOT / "data/market"
BOOT = 300
SEED = 0
Y = "price_se4_minus_se3_eur_mwh"
CTRL = ["se_other_wind_mw", "de_wind_mw", "de_load_mw", "se_load_mw"]
EDGES = [500, 750, 1000, 1250, 1500, 1750, 2000, 2250]  # review-5 B1 bins
REG_EDGES = [500, 1000, 1500, 2000]                      # review-5 B2 binned regression
TOL = 1.0          # fetch_market COUPLED_TOL_EUR_MWH
EXPENSIVE = 10.0   # TASK.md


def load() -> pl.DataFrame:
    df = pl.concat([pl.read_parquet(p) for p in sorted(HIST.glob("q4_*.pqt"))])
    local = pl.col("ts_utc").dt.convert_time_zone("Europe/Stockholm")
    return df.with_columns(hour=local.dt.hour(), day=local.dt.date())


def add_proxy(df: pl.DataFrame) -> tuple[pl.DataFrame, list[dict]]:
    """Per-year linear calibration of the power-curve CF to eSett SE4 wind (the step-5 method
    calibrated on 8 days of Nord Pool actuals; here each year gets its own full-quarter fit)."""
    parts, fits = [], []
    for (y,), g in df.group_by("q4_year", maintain_order=True):
        j = g.drop_nulls(["se4_wind_proxy_cf", "se4_wind_mw"])
        if j.height < 100:
            parts.append(g.with_columns(se4_wind_proxy_mw=pl.lit(None, pl.Float64)))
            continue
        x, w = j["se4_wind_proxy_cf"].to_numpy(), j["se4_wind_mw"].to_numpy()
        a, b = np.polyfit(x, w, 1)
        fits.append({"year": y, "slope_mw": a, "intercept_mw": b,
                     "r": float(np.corrcoef(x, w)[0, 1]),
                     "rmse_mw": float(np.sqrt(np.mean((a * x + b - w) ** 2))), "n_qh": j.height})
        parts.append(g.with_columns(se4_wind_proxy_mw=pl.col("se4_wind_proxy_cf") * a + b))
    return pl.concat(parts), fits


def design(df: pl.DataFrame, wind: str, extra: list[np.ndarray] | None = None,
           fe: bool = False) -> tuple[np.ndarray, list[str]]:
    hour = df["hour"].to_numpy()
    cols = [df[wind].to_numpy()] + (extra or []) + [df[c].to_numpy() for c in CTRL]
    names = [wind] + [f"x{i}" for i in range(len(extra or []))] + CTRL
    cols += [np.ones(df.height)] + [(hour == h).astype(float) for h in range(1, 24)]
    if fe:
        yrs = sorted(df["q4_year"].unique().to_list())
        cols += [(df["q4_year"].to_numpy() == yy).astype(float) for yy in yrs[1:]]
    return np.column_stack(cols), names


def ols_boot(df: pl.DataFrame, X: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    """Coefficients of the first k regressors, plus (BOOT, k) day-block bootstrap draws."""
    Yv = df[Y].to_numpy().astype(float)
    b, *_ = np.linalg.lstsq(X, Yv, rcond=None)
    days = df["day"].to_numpy()
    ud = np.unique(days)
    idx = {u: np.where(days == u)[0] for u in ud}
    rng = np.random.default_rng(SEED)
    bs = []
    for _ in range(BOOT):
        s = np.concatenate([idx[u] for u in rng.choice(ud, len(ud))])
        bb, *_ = np.linalg.lstsq(X[s], Yv[s], rcond=None)
        bs.append(bb[:k])
    return b[:k], np.array(bs)


def beta(df: pl.DataFrame, wind: str, fe: bool = False) -> dict:
    """beta = -d(spread)/d(SE4 wind) in EUR/MWh per MW (positive = spread narrows)."""
    d = df.with_columns(se_other_wind_mw=pl.col("se_wind_mw") - pl.col(wind))
    d = d.drop_nulls([Y, wind, *CTRL])
    X, _ = design(d, wind, fe=fe)
    b, bs = ols_boot(d, X, 1)
    lo, hi = np.percentile(-bs[:, 0], [2.5, 97.5])
    return {"beta": -b[0], "lo": lo, "hi": hi, "n_qh": d.height, "n_days": d["day"].n_unique()}


def regime_diff(df: pl.DataFrame, wind: str) -> dict:
    """Pooled, year FE, controls/hour shared; SE4 wind slope allowed to differ under FB."""
    d = df.with_columns(se_other_wind_mw=pl.col("se_wind_mw") - pl.col(wind))
    d = d.drop_nulls([Y, wind, *CTRL])
    fb = (d["regime"] == "flow_based").to_numpy().astype(float)
    X, _ = design(d, wind, extra=[d[wind].to_numpy() * fb, fb], fe=True)
    b, bs = ols_boot(d, X, 2)
    ntc, ntc_bs = -b[0], -bs[:, 0]
    fbb, fb_bs = -(b[0] + b[1]), -(bs[:, 0] + bs[:, 1])
    diff_bs = fb_bs - ntc_bs
    p = lambda a: tuple(np.percentile(a, [2.5, 97.5]))  # noqa: E731
    return {"ntc": (ntc, *p(ntc_bs)), "fb": (fbb, *p(fb_bs)),
            "fb_minus_ntc": (fbb - ntc, *p(diff_bs)),
            "share_boot_fb_gt_ntc": float(np.mean(diff_bs > 0))}


def classify(df: pl.DataFrame) -> pl.DataFrame:
    se4 = pl.col("price_se4_eur_mwh")
    cont = pl.any_horizontal([(se4 - pl.col(f"price_{z}_eur_mwh")).abs() <= TOL
                              for z in ("dk2", "de_lu", "lt")])
    return df.with_columns(
        cls=pl.when(pl.col(Y).abs() <= TOL).then(pl.lit("se3"))
        .when(cont).then(pl.lit("continent")).otherwise(pl.lit("intermediate")))


def binned_table(df: pl.DataFrame, wind: str) -> pl.DataFrame:
    labels = (["<500"] + [f"{a}–{b}" for a, b in zip(EDGES[:-1], EDGES[1:])]
              + [f"≥{EDGES[-1]}"])
    d = classify(df.drop_nulls([Y, wind])).with_columns(
        wbin=pl.col(wind).cut(EDGES, labels=labels, left_closed=True))
    t = d.group_by("wbin").agg(
        qh=pl.len(),
        se3_pct=(pl.col("cls") == "se3").mean() * 100,
        intermediate_pct=(pl.col("cls") == "intermediate").mean() * 100,
        continent_pct=(pl.col("cls") == "continent").mean() * 100,
        expensive_pct=(pl.col(Y) > EXPENSIVE).mean() * 100,
        median_spread=pl.col(Y).median(),
        mean_de_wind_mw=pl.col("de_wind_mw").mean(),
    )
    order = {lab: i for i, lab in enumerate(labels)}
    return t.with_columns(wbin=pl.col("wbin").cast(pl.String)).sort(
        pl.col("wbin").replace_strict(order, return_dtype=pl.Int32))


def binned_reg(df: pl.DataFrame, wind: str, fe: bool = False) -> list[tuple[str, int, float, float]]:
    """Spread effect of each SE4-wind bin relative to <500 MW, with controls + hour (+ year FE).
    Returns (bin, QH, mean wind in bin, effect)."""
    d = df.with_columns(se_other_wind_mw=pl.col("se_wind_mw") - pl.col(wind)).drop_nulls(
        [Y, wind, *CTRL])
    labels = ["<500"] + [f"{a}–{b}" for a, b in zip(REG_EDGES[:-1], REG_EDGES[1:])] + ["≥2000"]
    d = d.with_columns(wbin=pl.col(wind).cut(REG_EDGES, labels=labels, left_closed=True)
                       .cast(pl.String))
    cats = [c for c in labels if (d["wbin"] == c).any()]
    hour = d["hour"].to_numpy()
    cols = ([(d["wbin"] == c).to_numpy().astype(float) for c in cats]
            + [d[x].to_numpy() for x in CTRL]
            + [(hour == h).astype(float) for h in range(1, 24)])
    if fe:
        yrs = sorted(d["q4_year"].unique().to_list())
        cols += [(d["q4_year"].to_numpy() == yy).astype(float) for yy in yrs[1:]]
    bb, *_ = np.linalg.lstsq(np.column_stack(cols), d[Y].to_numpy(), rcond=None)
    out = []
    for i, c in enumerate(cats):
        s = d.filter(pl.col("wbin") == c)
        out.append((c, s.height, float(s[wind].mean()), float(bb[i] - bb[0])))
    return out


def validate(df: pl.DataFrame) -> None:
    """Cross-checks of the history data against independent series in the repo."""
    print("## Validation\n")
    rows = []
    for p in sorted((ROOT / "data/raw/mimer").glob("SN4_VI_*.txt")):
        for line in p.read_text(encoding="utf-8-sig").splitlines()[1:]:
            a = line.split(";")
            if len(a) >= 3 and not a[0].startswith("Summa"):
                rows.append((a[0], float(a[1].replace(",", ".")) / 1000.0, a[2]))
    if rows:
        m = pl.DataFrame(rows, schema=["t", "mimer_mw", "published"], orient="row").with_columns(
            ts_utc=pl.col("t").str.to_datetime("%Y-%m-%d %H:%M").dt.replace_time_zone("Etc/GMT-1")
            .dt.convert_time_zone("UTC").dt.cast_time_unit("us"))
        h = df.group_by(pl.col("ts_utc").dt.truncate("1h")).agg(
            pl.col("se4_wind_mw").mean(), pl.col("q4_year").first())
        j = h.join(m, on="ts_utc").drop_nulls(["se4_wind_mw", "mimer_mw"])
        print("eSett SE4 wind (hourly mean) vs SvK Mimer SN4 settled wind (kWh/h, CET):\n")
        print("| Q4 | hours | r | mean eSett MW | mean Mimer MW | MAE MW | max abs diff MW | "
              "latest Mimer publication |\n|---|---|---|---|---|---|---|---|")
        for r in j.group_by("q4_year").agg(
                n=pl.len(), r=pl.corr("se4_wind_mw", "mimer_mw"), e=pl.col("se4_wind_mw").mean(),
                mi=pl.col("mimer_mw").mean(),
                mae=(pl.col("se4_wind_mw") - pl.col("mimer_mw")).abs().mean(),
                mx=(pl.col("se4_wind_mw") - pl.col("mimer_mw")).abs().max(),
                pub=pl.col("published").max()).sort("q4_year").iter_rows(named=True):
            print(f"| {r['q4_year']} | {r['n']} | {r['r']:.4f} | {r['e']:.1f} | {r['mi']:.1f} | "
                  f"{r['mae']:.1f} | {r['mx']:.1f} | {r['pub']} |")
    h26 = df.filter(pl.col("q4_year") == 2026)
    if h26.height:
        pc = pl.read_parquet(MKT / "se4_prodcons.pqt")
        a = h26.join(pc, on="ts_utc").drop_nulls(["se4_wind_mw", "prod_wind_mw"])
        print(f"\neSett vs Nord Pool SE4 actual wind (data/market/se4_prodcons.pqt), {a.height} QH "
              f"{a['ts_utc'].min()} … {a['ts_utc'].max()}: r {a.select(pl.corr('se4_wind_mw', 'prod_wind_mw')).item():.3f}, "
              f"mean eSett {a['se4_wind_mw'].mean():.0f} MW vs Nord Pool {a['prod_wind_mw'].mean():.0f} MW, "
              f"MAE {(a['se4_wind_mw'] - a['prod_wind_mw']).abs().mean():.0f} MW")
        p = pl.read_parquet(MKT / "prices.pqt")
        j = h26.join(p, on="ts_utc", suffix="_np")
        print(f"\nenergy-charts vs Nord Pool prices (data/market/prices.pqt), {j.height} QH: max abs "
              "diff " + ", ".join(
                  f"{z} {(j[f'price_{z}_eur_mwh'] - j[f'price_{z}_eur_mwh_np']).abs().max():.4f}"
                  for z in ("se3", "se4", "dk2", "de_lu", "lt", "pl")))
        fl = pl.read_parquet(MKT / "se4_flows.pqt")
        j = h26.join(fl, on="ts_utc")
        print("\nenergy-charts border flows vs Nord Pool DA commercial flows (data/market/se4_flows.pqt):\n")
        print("| border | series | r | mean ours MW | mean Nord Pool MW | MAE MW |\n|---|---|---|---|---|---|")
        for zz in ("de_lu", "lt", "pl"):
            for k in ("sched", "phys"):
                a = j.drop_nulls([f"net_import_{k}_{zz}_mw", f"net_import_{zz}_mw"])
                x, y = a[f"net_import_{k}_{zz}_mw"], a[f"net_import_{zz}_mw"]
                print(f"| {zz} | {k} | {np.corrcoef(x, y)[0, 1]:.3f} | {x.mean():.0f} | {y.mean():.0f} | "
                      f"{(x - y).abs().mean():.0f} |")
    print()


def f(x: float, n: int = 4) -> str:
    return "–" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{n}f}"


def main() -> None:
    df, fits = add_proxy(load())
    validate(df)
    years = sorted(df["q4_year"].unique().to_list())
    hist = df.filter(pl.col("q4_year") <= 2025)

    print("## Proxy calibration per year (eSett actual ~ a*cf + b)\n")
    print("| Q4 | slope MW | intercept MW | r | RMSE MW | QH |\n|---|---|---|---|---|---|")
    for x in fits:
        print(f"| {x['year']} | {x['slope_mw']:.0f} | {x['intercept_mw']:.0f} | {x['r']:.3f} | "
              f"{x['rmse_mw']:.0f} | {x['n_qh']} |")

    print("\n## Context per year\n")
    print("| Q4 | QH with spread | mean SE4 € | mean SE3 € | mean spread € | expensive % | "
          "SE4 wind min / p50 / p90 / p99 / max MW | mean SE4 wind MW | DA MTU |")
    print("|---|---|---|---|---|---|---|---|---|")
    for y in years:
        g = df.filter((pl.col("q4_year") == y) & pl.col(Y).is_not_null())
        w = g["se4_wind_mw"].drop_nulls()
        q = [w.min(), w.quantile(.5), w.quantile(.9), w.quantile(.99), w.max()]
        res = sorted(g["native_resolution_min"].unique().drop_nulls().to_list())
        print(f"| {y} | {g.height} | {g['price_se4_eur_mwh'].mean():.1f} | "
              f"{g['price_se3_eur_mwh'].mean():.1f} | {g[Y].mean():.1f} | "
              f"{(g[Y] > EXPENSIVE).mean() * 100:.1f} | "
              f"{' / '.join(f'{v:.0f}' for v in q)} | {w.mean():.0f} | {res} |")

    print("\n## beta per year (EUR/MWh per MW; positive = spread narrows), 95% day-block CI\n")
    print("| sample | β actual (eSett) | 95% CI | β proxy | 95% CI | QH | days |")
    print("|---|---|---|---|---|---|---|")
    rows = [(str(y), df.filter(pl.col("q4_year") == y), False) for y in years]
    rows += [("pooled 2021–2025, year FE", hist, True),
             ("pooled 2023–2025, year FE (excl. gas-crisis years)",
              hist.filter(pl.col("q4_year") >= 2023), True),
             ("NTC only (2021-10-01 … 2024-10-29), year FE",
              hist.filter(pl.col("regime") == "ntc"), True),
             ("flow-based only (2024-10-30 … 2025-12-31), year FE",
              hist.filter(pl.col("regime") == "flow_based"), True),
             ("Q4 2024 NTC part (Oct 1–29)",
              df.filter((pl.col("q4_year") == 2024) & (pl.col("regime") == "ntc")), False),
             ("Q4 2024 FB part (Oct 30–Dec 31)",
              df.filter((pl.col("q4_year") == 2024) & (pl.col("regime") == "flow_based")), False)]
    for name, g, fe in rows:
        a = beta(g, "se4_wind_mw", fe)
        p = beta(g, "se4_wind_proxy_mw", fe) if g["se4_wind_proxy_mw"].drop_nulls().len() else None
        print(f"| {name} | {f(a['beta'])} | {f(a['lo'])}–{f(a['hi'])} | "
              f"{f(p['beta']) if p else '–'} | {f(p['lo']) + '–' + f(p['hi']) if p else '–'} | "
              f"{a['n_qh']} | {a['n_days']} |")

    # Step-5 sample (2026-10-12..12-14) with the step-5 proxy vs eSett actuals
    if 2026 in years:
        print("\n## Step-5 sample re-run: data/market proxy vs eSett actual, same QH\n")
        ha = pl.read_parquet(MKT / "headroom_alt.pqt").select("ts_utc", "se4_wind_proxy_mw")
        g = (df.filter(pl.col("q4_year") == 2026).drop("se4_wind_proxy_mw")
             .join(ha, on="ts_utc", how="inner"))
        g = g.drop_nulls(["se4_wind_mw", "se4_wind_proxy_mw", Y, *CTRL[1:], "se_wind_mw"])
        r = np.corrcoef(g["se4_wind_mw"], g["se4_wind_proxy_mw"])[0, 1]
        print(f"QH {g.height}, days {g['day'].n_unique()}; r(proxy, eSett) = {r:.3f}; "
              f"mean proxy {g['se4_wind_proxy_mw'].mean():.0f} MW vs eSett "
              f"{g['se4_wind_mw'].mean():.0f} MW; max {g['se4_wind_proxy_mw'].max():.0f} vs "
              f"{g['se4_wind_mw'].max():.0f} MW; p99 {g['se4_wind_proxy_mw'].quantile(.99):.0f} vs "
              f"{g['se4_wind_mw'].quantile(.99):.0f} MW; sample "
              f"{g['ts_utc'].min()} … {g['ts_utc'].max()}\n")
        print("| wind series | β | 95% CI |\n|---|---|---|")
        for w in ("se4_wind_proxy_mw", "se4_wind_mw"):
            a = beta(g, w)
            print(f"| {w} | {f(a['beta'])} | {f(a['lo'])}–{f(a['hi'])} |")

    print("\n## Regime interaction (pooled 2021–2025, year FE, slope differs under FB)\n")
    for w in ("se4_wind_mw", "se4_wind_proxy_mw"):
        r = regime_diff(hist, w)
        print(f"- {w}: NTC β {f(r['ntc'][0])} [{f(r['ntc'][1])}, {f(r['ntc'][2])}]; "
              f"FB β {f(r['fb'][0])} [{f(r['fb'][1])}, {f(r['fb'][2])}]; FB−NTC "
              f"{f(r['fb_minus_ntc'][0])} [{f(r['fb_minus_ntc'][1])}, {f(r['fb_minus_ntc'][2])}]; "
              f"share of bootstrap draws with FB > NTC {r['share_boot_fb_gt_ntc']:.2f}")

    print("\n## Binned spread vs actual SE4 wind (review-5 B1 bins)\n")
    for y in years:
        t = binned_table(df.filter(pl.col("q4_year") == y), "se4_wind_mw")
        print(f"\n### Q4 {y}\n")
        print("| SE4 wind (MW) | QH | SE4≈SE3 % | intermediate % | SE4≈continent % | expensive % | "
              "median spread € | mean DE wind MW |\n|---|---|---|---|---|---|---|---|")
        for r in t.iter_rows(named=True):
            print(f"| {r['wbin']} | {r['qh']} | {r['se3_pct']:.1f} | {r['intermediate_pct']:.0f} | "
                  f"{r['continent_pct']:.0f} | {r['expensive_pct']:.0f} | "
                  f"{r['median_spread']:.1f} | {r['mean_de_wind_mw']:.0f} |")

    print("\n## Binned regression: spread effect vs <500 MW bin, controls + hour (B2 style)\n")
    print("| sample | " + " | ".join(["500–1000", "1000–1500", "1500–2000", "≥2000"]) +
          " |\n|---|---|---|---|---|")
    samples = [(str(y), df.filter(pl.col("q4_year") == y), False) for y in years]
    samples.append(("pooled 2021–2025, year FE", hist, True))
    for name, g, fe in samples:
        res = {c: (n, m, e) for c, n, m, e in binned_reg(g, "se4_wind_mw", fe)}
        cells = []
        for c in ["500–1000", "1000–1500", "1500–2000", "≥2000"]:
            if c in res:
                n, m, e = res[c]
                cells.append(f"{e:+.1f} (n={n}, w̄={m:.0f}, {e / (m - res['<500'][1]):+.4f}/MW)"
                             if n else "–")
            else:
                cells.append("–")
        print(f"| {name} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
