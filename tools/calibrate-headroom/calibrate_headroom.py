"""Step 5 review: test the headroom model against SE4 wind data, and calibrate an
alternative, data-driven headroom (data/market/headroom_alt.pqt).

Sources (free, no auth; cached under data/raw/):
- Nord Pool data portal: SE4 actual production per type and consumption per QH
  (`/api/ProductionData`, `/api/Consumption`). Only about the last 7-8 days are free
  (HTTP 401 before that), so this is a short calibration sample. Back it up.
- Open-Meteo historical-forecast API: 100 m wind speed at 8 points spread over the
  SE4 wind fleet (Skåne, Blekinge, south Kalmar/Kronoberg/Halland). Turned into an
  SE4 wind proxy with a generic power curve and a linear fit to the Nord Pool actuals.
- energy-charts.info: national SE and DE wind and load (controls).

Method: OLS of the SE4-SE3 spread on the SE4 wind proxy with controls (rest-of-Sweden
wind, DE wind, DE load, SE load, hour-of-day), day-block bootstrap CI. The slope beta
(EUR/MWh per MW) gives headroom_alt = spread / beta. See research/review-5-market.md.

Step 9 addition (research/9-dk-controls.md): if data/market/dk.pqt exists (made by
`fetch-dk`), the same regression is re-run with Danish controls (DK2 wind, DK1 wind,
DE price, a weather-based DK2 proxy) plus collinearity and divergence diagnostics. Results go
to data/market/beta_specs.csv. The baseline estimate and headroom_alt.pqt are unchanged.

Usage: uv run --package calibrate-headroom calibrate-headroom [--no-fetch]
"""

from __future__ import annotations

import json
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import httpx
import numpy as np
import polars as pl

ROOT = Path(__file__).resolve().parents[2]
RAW_NP = ROOT / "data/raw/nordpool"
RAW_EC = ROOT / "data/raw/energy-charts"
RAW_OM = ROOT / "data/raw/open-meteo"
MKT = ROOT / "data/market"
NP_BASE = "https://dataportal-api.nordpoolgroup.com/api"
START = date(2026, 10, 1)
END_EXCL = date(2027, 1, 1)
AREA = "SE4"

# Points roughly covering the SE4 onshore fleet (equal weights; a proxy, not a fleet model)
OM_POINTS = [(55.45, 13.0), (55.55, 14.1), (56.0, 13.0), (56.1, 14.6),
             (56.25, 15.6), (56.45, 16.0), (56.5, 14.6), (56.55, 13.4)]
OM_FILE = RAW_OM / "se4_proxy_points_100m.json"
BOOT = 300
SEED = 0

client = httpx.Client(timeout=120, headers={"User-Agent": "windvotes research (non-commercial)"})


# --------------------------------------------------------------------------- fetch

def _get(url: str, params: dict) -> httpx.Response:
    time.sleep(1.0)
    return client.get(url, params=params)


def fetch_nordpool() -> None:
    RAW_NP.mkdir(parents=True, exist_ok=True)
    day = START
    last = min(date.today(), END_EXCL - timedelta(days=1))
    while day <= last:
        ds = day.isoformat()
        for kind, ep, params, key in (
            ("production", "ProductionData", {"date": ds, "deliveryArea": AREA}, "content"),
            ("consumption", "Consumption", {"date": ds, "deliveryAreas": AREA}, "multiAreaEntries"),
        ):
            p = RAW_NP / f"{kind}_{AREA}_{ds}.json"
            if p.exists() and (date.today() - day).days > 5:  # recent actuals get revised
                continue
            r = _get(f"{NP_BASE}/{ep}", params)
            if r.status_code != 200 or not r.content or not r.json().get(key):
                continue  # 401 = outside the free window
            p.write_text(r.text)
        day += timedelta(days=1)


def fetch_energy_charts() -> None:
    RAW_EC.mkdir(parents=True, exist_ok=True)
    last = min(date.today() + timedelta(days=1), END_EXCL)
    for c in ("se", "de"):
        a = START
        while a < last:
            b = min(date(a.year + (a.month == 12), a.month % 12 + 1, 1), last)
            p = RAW_EC / f"public_power_{c}_{a.isoformat()}.json"
            if not p.exists() or b >= date.today():
                r = _get("https://api.energy-charts.info/public_power",
                         {"country": c, "start": f"{a}T00:00Z", "end": f"{b}T00:00Z"})
                if r.status_code == 200:
                    p.write_text(r.text)
            a = b


def fetch_open_meteo() -> None:
    RAW_OM.mkdir(parents=True, exist_ok=True)
    end = min(date.today() + timedelta(days=1), END_EXCL - timedelta(days=1))
    r = _get("https://historical-forecast-api.open-meteo.com/v1/forecast", {
        "latitude": ",".join(str(p[0]) for p in OM_POINTS),
        "longitude": ",".join(str(p[1]) for p in OM_POINTS),
        "start_date": START.isoformat(), "end_date": end.isoformat(),
        "hourly": "wind_speed_100m", "wind_speed_unit": "ms", "timezone": "GMT"})
    r.raise_for_status()
    OM_FILE.write_text(r.text)


# --------------------------------------------------------------------------- build

def _ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def build_prodcons() -> pl.DataFrame:
    rows: dict[datetime, dict] = {}
    for p in sorted(RAW_NP.glob(f"production_{AREA}_*.json")):
        for e in json.loads(p.read_text())["content"]:
            if int((_ts(e["deliveryEnd"]) - _ts(e["deliveryStart"])).total_seconds()) != 900:
                raise RuntimeError(f"non-QH production entry in {p.name}")
            r = rows.setdefault(_ts(e["deliveryStart"]), {})
            bt = e["byType"]
            r["prod_wind_mw"] = bt.get("WindOnshore", 0.0) + bt.get("WindOffshore", 0.0)
            r["prod_solar_mw"] = bt.get("Solar", 0.0)
            r["prod_hydro_mw"] = sum(v for k, v in bt.items() if k.startswith("Hydro"))
            r["prod_thermal_other_mw"] = sum(
                v for k, v in bt.items()
                if not (k.startswith("Wind") or k.startswith("Hydro") or k == "Solar"))
            r["prod_total_mw"] = e["total"]
    for p in sorted(RAW_NP.glob(f"consumption_{AREA}_*.json")):
        for e in json.loads(p.read_text())["multiAreaEntries"]:
            rows.setdefault(_ts(e["deliveryStart"]), {})["consumption_mw"] = \
                e["entryPerArea"][AREA]["volume"]
    df = pl.DataFrame([{"ts_utc": k, **v} for k, v in rows.items()])
    return df.with_columns(pl.col("ts_utc").dt.convert_time_zone("UTC")).sort("ts_utc")


def build_energy_charts(c: str) -> pl.DataFrame:
    rows = []
    for p in sorted(RAW_EC.glob(f"public_power_{c}_*.json")):
        d = json.loads(p.read_text())
        cols = {x["name"]: x["data"] for x in d["production_types"]}
        n = len(d["unix_seconds"])
        on = cols.get("Wind onshore", [None] * n)
        off = cols.get("Wind offshore", [0.0] * n)
        load = cols.get("Load", [None] * n)
        for i, t in enumerate(d["unix_seconds"]):
            rows.append({
                "ts_utc": datetime.fromtimestamp(t, timezone.utc),
                f"{c}_wind_mw": None if on[i] is None else on[i] + (off[i] or 0.0),
                f"{c}_load_mw": load[i],
            })
    return (pl.DataFrame(rows).unique("ts_utc").sort("ts_utc")
            .with_columns(pl.col("ts_utc").dt.convert_time_zone("UTC")))


def _power_curve(v: np.ndarray) -> np.ndarray:
    """Generic onshore curve: cut-in 3, rated 12.5, cut-out 25 m/s, cubic between."""
    return np.where(v < 3, 0.0, np.where(v >= 12.5, np.where(v > 25, 0.0, 1.0),
                                         ((v - 3) / 9.5) ** 3))


def build_wind_proxy(actual: pl.DataFrame) -> tuple[pl.DataFrame, dict]:
    d = json.loads(OM_FILE.read_text())
    th = np.array([datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp()
                   for s in d[0]["hourly"]["time"]])
    W = np.array([[np.nan if v is None else v for v in p["hourly"]["wind_speed_100m"]]
                  for p in d])
    cf = np.nanmean(_power_curve(W), axis=0)
    tq = np.arange(th[0], th[-1] + 1, 900)
    px = pl.DataFrame({"ts_utc": [datetime.fromtimestamp(x, timezone.utc) for x in tq],
                       "cf_proxy": np.interp(tq, th, cf)})
    px = px.with_columns(pl.col("ts_utc").dt.convert_time_zone("UTC"))
    j = actual.join(px, on="ts_utc").drop_nulls("prod_wind_mw")
    x, y = j["cf_proxy"].to_numpy(), j["prod_wind_mw"].to_numpy()
    a, b = np.polyfit(x, y, 1)
    fit = {"slope_mw": a, "intercept_mw": b, "n_qh": j.height,
           "r": float(np.corrcoef(x, y)[0, 1]),
           "rmse_mw": float(np.sqrt(np.mean((a * x + b - y) ** 2))),
           "from": str(j["ts_utc"].min()), "to": str(j["ts_utc"].max())}
    return px.with_columns(se4_wind_proxy_mw=pl.col("cf_proxy") * a + b).drop("cf_proxy"), fit


def ols_boot(df: pl.DataFrame, y: str, xs: list[str]) -> dict[str, tuple[float, float, float]]:
    """OLS with hour-of-day dummies; 95% CI from a day-block bootstrap."""
    hour = df["hour"].to_numpy()
    X = np.column_stack([df[x].to_numpy() for x in xs] + [np.ones(df.height)]
                        + [(hour == h).astype(float) for h in range(1, 24)])
    Y = df[y].to_numpy().astype(float)
    b, *_ = np.linalg.lstsq(X, Y, rcond=None)
    days = df["day"].to_numpy()
    ud = np.unique(days)
    idx = {u: np.where(days == u)[0] for u in ud}
    rng = np.random.default_rng(SEED)
    bs = []
    for _ in range(BOOT):
        s = np.concatenate([idx[u] for u in rng.choice(ud, len(ud))])
        bb, *_ = np.linalg.lstsq(X[s], Y[s], rcond=None)
        bs.append(bb[:len(xs)])
    bs = np.array(bs)
    return {x: (float(b[i]), float(np.percentile(bs[:, i], 2.5)),
                float(np.percentile(bs[:, i], 97.5))) for i, x in enumerate(xs)}


def main() -> None:
    if "--no-fetch" not in sys.argv:
        fetch_nordpool()
        fetch_energy_charts()
        fetch_open_meteo()
    pc = build_prodcons()
    pc.write_parquet(MKT / "se4_prodcons.pqt")
    proxy, fit = build_wind_proxy(pc)
    print("SE4 wind proxy fit vs Nord Pool actuals:", {k: (round(v, 3) if isinstance(v, float) else v)
                                                       for k, v in fit.items()})

    h = pl.read_parquet(MKT / "headroom.pqt")
    p = pl.read_parquet(MKT / "prices.pqt")
    d = (h.join(p, on="ts_utc").join(proxy, on="ts_utc", how="left")
         .join(build_energy_charts("se"), on="ts_utc", how="left")
         .join(build_energy_charts("de"), on="ts_utc", how="left"))
    local = pl.col("ts_utc").dt.convert_time_zone("Europe/Stockholm")
    d = d.with_columns(hour=local.dt.hour(), day=local.dt.date(),
                       se_other_wind_mw=pl.col("se_wind_mw") - pl.col("se4_wind_proxy_mw"))
    xs = ["se4_wind_proxy_mw", "se_other_wind_mw", "de_wind_mw", "de_load_mw", "se_load_mw"]
    reg = d.drop_nulls(xs)
    print(f"regression sample: {reg.height} QH, {reg['day'].n_unique()} days")
    res = {}
    for y in ("price_se4_minus_se3_eur_mwh", "price_se4_eur_mwh", "price_se3_eur_mwh",
              "net_import_total_mw"):
        res[y] = ols_boot(reg, y, xs)
        c, lo, hi = res[y]["se4_wind_proxy_mw"]
        print(f"  d({y})/d(SE4 wind) = {c:.4f}  [{lo:.4f}, {hi:.4f}]")
    beta, lo, hi = res["price_se4_minus_se3_eur_mwh"]["se4_wind_proxy_mw"]
    beta, b_lo, b_hi = -beta, -hi, -lo  # positive EUR/MWh per MW; b_lo = shallow slope

    # binned check of linearity (spread relative to lowest wind bin, same controls)
    edges = [500, 1000, 1500, 2000]
    reg = reg.with_columns(wbin=pl.col("se4_wind_proxy_mw").cut(edges).cast(pl.String))
    cats = sorted(reg["wbin"].unique().to_list(), key=lambda s: float(s.split(",")[0][1:]))
    X = np.column_stack([(reg["wbin"] == c).to_numpy().astype(float) for c in cats]
                        + [reg[x].to_numpy() for x in xs[1:]]
                        + [(reg["hour"].to_numpy() == hh).astype(float) for hh in range(1, 24)])
    bb, *_ = np.linalg.lstsq(X, reg["price_se4_minus_se3_eur_mwh"].to_numpy(), rcond=None)
    print("  binned spread effect vs lowest bin:",
          {c: round(bb[i] - bb[0], 1) for i, c in enumerate(cats)})

    spread = pl.col("price_se4_minus_se3_eur_mwh")
    out = d.select(
        "ts_utc",
        price_se4_minus_se3_eur_mwh=spread,
        headroom_alt_mw=pl.when(spread > 1).then(spread / beta).otherwise(0.0),
        headroom_alt_low_mw=pl.when(spread > 1).then(spread / b_hi).otherwise(0.0),
        headroom_alt_high_mw=pl.when(spread > 1).then(spread / b_lo).otherwise(0.0),
        headroom_alt_to_10_mw=((spread - 10) / beta).clip(lower_bound=0.0),
        headroom_mw="headroom_mw",
        se4_wind_proxy_mw="se4_wind_proxy_mw",
    ).with_columns(spread_beta_eur_mwh_per_mw=pl.lit(beta),
                   spread_beta_lo_eur_mwh_per_mw=pl.lit(b_lo),
                   spread_beta_hi_eur_mwh_per_mw=pl.lit(b_hi))
    out.write_parquet(MKT / "headroom_alt.pqt")
    e = out.join(h.select("ts_utc", "expensive"), on="ts_utc").filter(pl.col("expensive"))
    for c in ("headroom_mw", "headroom_alt_low_mw", "headroom_alt_mw", "headroom_alt_high_mw",
              "headroom_alt_to_10_mw"):
        q = [round(e[c].quantile(x)) for x in (.1, .25, .5, .75, .9)]
        print(f"  expensive QH {c}: mean {e[c].mean():.0f}  p10/25/50/75/90 {q}")

    if (MKT / "dk.pqt").exists():
        dk_analysis(d, xs)


# --------------------------------------------------------------------------- step 9

# DK2 wind fleet, rough points with rough capacity weights (a proxy, not a fleet model):
# Kriegers Flak (604 MW), Rødsand I+II / Nysted (373 MW), Lolland-Falster onshore,
# West Zealand onshore, Øresund/North Zealand, Bornholm.
DK2_POINTS = [(55.03, 12.95, 0.35), (54.56, 11.65, 0.22), (54.75, 11.45, 0.20),
              (55.45, 11.35, 0.13), (55.75, 12.30, 0.06), (55.10, 14.85, 0.04)]
OM_DK2_FILE = RAW_OM / "dk2_proxy_points_100m.json"
SPREAD = "price_se4_minus_se3_eur_mwh"
SE4 = "se4_wind_proxy_mw"


def fetch_open_meteo_dk2() -> None:
    end = min(date.today() + timedelta(days=1), END_EXCL - timedelta(days=1))
    r = _get("https://historical-forecast-api.open-meteo.com/v1/forecast", {
        "latitude": ",".join(str(p[0]) for p in DK2_POINTS),
        "longitude": ",".join(str(p[1]) for p in DK2_POINTS),
        "start_date": START.isoformat(), "end_date": end.isoformat(),
        "hourly": "wind_speed_100m", "wind_speed_unit": "ms", "timezone": "GMT"})
    r.raise_for_status()
    OM_DK2_FILE.write_text(r.text)


def build_dk2_weather_proxy(dk: pl.DataFrame) -> tuple[pl.DataFrame, dict]:
    """Same construction as the SE4 proxy (Open-Meteo 100 m -> generic curve -> linear fit to
    actuals), so that SE4 and DK2 wind enter with similar measurement error."""
    d = json.loads(OM_DK2_FILE.read_text())
    th = np.array([datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp()
                   for s in d[0]["hourly"]["time"]])
    W = np.array([[np.nan if v is None else v for v in p["hourly"]["wind_speed_100m"]]
                  for p in d])
    w = np.array([p[2] for p in DK2_POINTS])
    cf = (_power_curve(W) * w[:, None]).sum(axis=0) / w.sum()
    tq = np.arange(th[0], th[-1] + 1, 900)
    px = pl.DataFrame({"ts_utc": [datetime.fromtimestamp(x, timezone.utc) for x in tq],
                       "cf": np.interp(tq, th, cf)}).with_columns(
        pl.col("ts_utc").dt.convert_time_zone("UTC"))
    j = px.join(dk.select("ts_utc", "dk2_wind_mw"), on="ts_utc").drop_nulls()
    x, y = j["cf"].to_numpy(), j["dk2_wind_mw"].to_numpy()
    a, b = np.polyfit(x, y, 1)
    fit = {"r": float(np.corrcoef(x, y)[0, 1]),
           "rmse_mw": float(np.sqrt(np.mean((a * x + b - y) ** 2))), "n_qh": j.height}
    return px.with_columns(dk2_wind_wx_proxy_mw=pl.col("cf") * a + b).drop("cf"), fit


BOOT_DK = 2000  # step 9 draws (the baseline keeps BOOT = 300 so headroom_alt.pqt is unchanged)


def _design(df: pl.DataFrame, xs: list[str], fe: str = "hour") -> np.ndarray:
    hour = df["hour"].to_numpy()
    cols = [df[x].to_numpy().astype(float) for x in xs] + [np.ones(df.height)]
    cols += [(hour == h).astype(float) for h in range(1, 24)]
    if fe in ("day", "year"):
        g = df[fe].to_numpy()
        cols += [(g == u).astype(float) for u in np.unique(g)[1:]]
    return np.column_stack(cols)


def _blocks(df: pl.DataFrame, block_days: int) -> list[np.ndarray]:
    """Index arrays of consecutive blocks of `block_days` local days (by day rank)."""
    days = df["day"].to_numpy()
    ud = np.unique(days)
    rank = np.searchsorted(ud, days) // block_days
    return [np.where(rank == k)[0] for k in np.unique(rank)]


def ols_draws(df: pl.DataFrame, y: str, xs: list[str], fe: str = "hour",
              block_days: int = 1, boot: int = BOOT_DK) -> tuple[np.ndarray, np.ndarray]:
    """Point estimates and block-bootstrap draws (boot x len(xs)) for the first len(xs)
    coefficients. Blocks are `block_days` consecutive local days. Same seed and therefore the
    same block draws for every spec on the same sample (paired)."""
    X, Y = _design(df, xs, fe), df[y].to_numpy().astype(float)
    b, *_ = np.linalg.lstsq(X, Y, rcond=None)
    blocks = _blocks(df, block_days)
    # exact OLS per draw from per-block X'X and X'y sums (fast)
    XtX = np.stack([X[ix].T @ X[ix] for ix in blocks])
    Xty = np.stack([X[ix].T @ Y[ix] for ix in blocks])
    G = len(blocks)
    rng = np.random.default_rng(SEED)
    bs = []
    for _ in range(boot):
        cnt = np.bincount(rng.integers(0, G, G), minlength=G).astype(float)
        bb = np.linalg.lstsq(np.tensordot(cnt, XtX, 1), cnt @ Xty, rcond=None)[0]
        bs.append(bb[:len(xs)])
    return b[:len(xs)], np.array(bs)


def _resid(df: pl.DataFrame, y: str, xs: list[str], fe: str = "hour") -> np.ndarray:
    X = _design(df, xs, fe)
    Y = df[y].to_numpy().astype(float)
    b, *_ = np.linalg.lstsq(X, Y, rcond=None)
    return Y - X @ b


def _vif(df: pl.DataFrame, target: str, others: list[str]) -> float:
    r = _resid(df, target, others)
    y = df[target].to_numpy().astype(float)
    return float(np.var(y) / np.var(r)) if np.var(r) > 0 else float("inf")


def _ci(c: float, d: np.ndarray) -> tuple[float, float, float]:
    """Return beta as a positive number (EUR/MWh per MW) with its 95% CI."""
    return -c, -float(np.percentile(d, 97.5)), -float(np.percentile(d, 2.5))


def _spec_row(name: str, reg: pl.DataFrame, sx: list[str], target: str, fe: str = "hour",
              base3: np.ndarray | None = None, base1: np.ndarray | None = None,
              note: str = "") -> tuple[dict, np.ndarray, np.ndarray]:
    b, bs1 = ols_draws(reg, SPREAD, sx, fe, 1)
    _, bs3 = ols_draws(reg, SPREAD, sx, fe, 3)
    beta, lo, hi = _ci(b[0], bs1[:, 0])
    _, lo3, hi3 = _ci(b[0], bs3[:, 0])
    others = [x for x in sx if x != target]
    row = {"spec": name, "n_qh": reg.height, "n_days": reg["day"].n_unique(),
           "controls": "+".join(others) + f"+{fe}_fe" + (f"; {note}" if note else ""),
           "beta_eur_mwh_per_mw": beta, "beta_lo_eur_mwh_per_mw": lo,
           "beta_hi_eur_mwh_per_mw": hi, "beta_lo_3day_eur_mwh_per_mw": lo3,
           "beta_hi_3day_eur_mwh_per_mw": hi3,
           "vif_se4": _vif(reg, target, others) if fe == "hour" else None}
    if base1 is not None:
        d1, d3 = -(bs1[:, 0] - base1), -(bs3[:, 0] - base3)
        row.update(delta_vs_a_lo=float(np.percentile(d1, 2.5)),
                   delta_vs_a_hi=float(np.percentile(d1, 97.5)),
                   delta_vs_a_lo_3day=float(np.percentile(d3, 2.5)),
                   delta_vs_a_hi_3day=float(np.percentile(d3, 97.5)))
    for x in ("dk2_wind_mw", "dk1_wind_mw", "price_de_lu_eur_mwh", "dk2_wind_wx_proxy_mw"):
        if x in sx:
            k = sx.index(x)
            row[f"coef_{x}"] = float(b[k])
    print(f"  {name:<30} beta {beta:.4f} [{lo:.4f}, {hi:.4f}] 3-day [{lo3:.4f}, {hi3:.4f}]  "
          f"n {reg.height}/{reg['day'].n_unique()}d"
          + (f"  VIF {row['vif_se4']:.2f}" if row["vif_se4"] else "")
          + (f"  delta vs a [{row['delta_vs_a_lo']:+.4f}, {row['delta_vs_a_hi']:+.4f}]"
             if "delta_vs_a_lo" in row else ""))
    return row, bs1[:, 0], bs3[:, 0]


def dk_analysis(d: pl.DataFrame, xs: list[str]) -> None:
    dk = pl.read_parquet(MKT / "dk.pqt")
    if not OM_DK2_FILE.exists():
        fetch_open_meteo_dk2()
    wx, wfit = build_dk2_weather_proxy(dk)
    print("\n=== step 9: DK controls ===")
    print("DK2 weather proxy fit vs Energinet DK2 wind:",
          {k: round(v, 3) if isinstance(v, float) else v for k, v in wfit.items()})
    d = d.join(dk, on="ts_utc", how="left").join(wx, on="ts_utc", how="left")
    extra = ["dk1_wind_mw", "dk2_wind_mw", "price_de_lu_eur_mwh", "dk2_wind_wx_proxy_mw"]
    reg = d.drop_nulls(xs + extra + [SPREAD])
    print(f"common sample: {reg.height} QH, {reg['day'].n_unique()} days "
          f"({reg['ts_utc'].min()} .. {reg['ts_utc'].max()}); {BOOT_DK} draws, "
          "1-day and 3-day blocks")

    c_x = xs + ["dk1_wind_mw", "dk2_wind_mw"]
    specs = {
        "a_baseline": (xs, "hour"),
        "b_dk2_wind": (xs + ["dk2_wind_mw"], "hour"),
        "c_dk1_dk2_wind": (c_x, "hour"),
        "c_wx_dk1_wind_dk2_weather_proxy": (xs + ["dk1_wind_mw", "dk2_wind_wx_proxy_mw"], "hour"),
        "c_both_dk2_measured_and_proxy": (c_x + ["dk2_wind_wx_proxy_mw"], "hour"),
        "d_dk2_wind_de_price": (xs + ["dk2_wind_mw", "price_de_lu_eur_mwh"], "hour"),
        "b_wx_dk2_weather_proxy": (xs + ["dk2_wind_wx_proxy_mw"], "hour"),
        "c_dayfe_dk1_dk2_wind": (c_x, "day"),
    }
    rows = []
    base1 = base3 = None
    for name, (sx, fe) in specs.items():
        r, d1, d3 = _spec_row(name, reg, sx, SE4, fe, base3, base1)
        if name == "a_baseline":
            base1, base3 = d1, d3
            r, _, _ = _spec_row(name, reg, sx, SE4, fe, base3, base1)  # adds zero deltas
        rows.append(r)

    # sub-samples: month split, drop October, drop the 2026-10-25 storm/curtailment day
    month = reg["ts_utc"].dt.convert_time_zone("Europe/Stockholm").dt.month()
    subs = {"oct": month == 10, "nov": month == 11, "dec": month == 12,
            "drop_oct": month != 10, "drop_2026-10-25": reg["day"] != date(2026, 10, 25)}
    for lab, m in subs.items():
        sub = reg.filter(m)
        for sname in ("a_baseline", "c_dk1_dk2_wind", "c_wx_dk1_wind_dk2_weather_proxy"):
            sx, fe = specs[sname]
            r, _, _ = _spec_row(f"{sname}__{lab}", sub, sx, SE4, fe, note=lab)
            ctrl = [x for x in xs if x != SE4]
            r["partial_corr_se4_dk2"] = float(np.corrcoef(
                _resid(sub, SE4, ctrl), _resid(sub, "dk2_wind_mw", ctrl))[0, 1])
            rows.append(r)
    for lab in ("oct", "nov", "dec"):
        print(f"  partial corr(SE4 proxy, DK2 wind | baseline controls) {lab}: "
              f"{next(r['partial_corr_se4_dk2'] for r in rows if r['spec'].endswith(lab)):.2f}")

    # mediator check for (d): does SE4 wind move the DE price, given the other controls?
    for y in ("price_de_lu_eur_mwh", "price_dk2_eur_mwh"):
        b, bs = ols_draws(reg, y, xs + ["dk2_wind_mw"])
        print(f"  d({y})/d(SE4 proxy) | a-controls + DK2 wind: {b[0]:.4f} "
              f"[{np.percentile(bs[:, 0], 2.5):.4f}, {np.percentile(bs[:, 0], 97.5):.4f}]")

    # collinearity
    s4, k2 = reg[SE4].to_numpy(), reg["dk2_wind_mw"].to_numpy()
    ctrl = [x for x in xs if x != SE4]
    pr = np.corrcoef(_resid(reg, SE4, ctrl), _resid(reg, "dk2_wind_mw", ctrl))[0, 1]
    print(f"  corr(SE4 proxy, DK2 wind) raw {np.corrcoef(s4, k2)[0, 1]:.3f}; partial {pr:.3f}; "
          f"vs DK2 weather proxy {np.corrcoef(s4, reg['dk2_wind_wx_proxy_mw'].to_numpy())[0, 1]:.3f}; "
          f"vs DK1 {np.corrcoef(s4, reg['dk1_wind_mw'].to_numpy())[0, 1]:.3f}; "
          f"vs DE {np.corrcoef(s4, reg['de_wind_mw'].to_numpy())[0, 1]:.3f}")

    # "SE4-specific wind": Frisch-Waugh with the SAME control set on both sides. This is
    # algebraically spec (c), so it is a check, not independent evidence.
    oth = [x for x in c_x if x != SE4]
    r_se4, r_y = _resid(reg, SE4, oth), _resid(reg, SPREAD, oth)
    print(f"  FWL check: slope of residualised spread on residualised SE4 = "
          f"{-np.polyfit(r_se4, r_y, 1)[0]:.5f} (= beta of spec c)")
    q = np.quantile(r_se4, [0.2, 0.4, 0.6, 0.8])
    binq = np.searchsorted(q, r_se4)
    print("  quintiles of SE4-specific wind (mean residual MW: mean adjusted spread):",
          [(round(float(r_se4[binq == k].mean())), round(float(r_y[binq == k].mean()), 1))
           for k in range(5)])

    # capacity-factor gap contrast (quasi-independent, small n)
    cf4, cf2 = s4 / np.percentile(s4, 99), k2 / np.percentile(k2, 99)
    gap = cf4 - cf2
    hi_m, mid_m = gap > 0.25, np.abs(gap) <= 0.25
    blocks = _blocks(reg, 1)
    rng = np.random.default_rng(SEED)
    con = []
    for _ in range(BOOT_DK):
        s = np.concatenate([blocks[k] for k in rng.integers(0, len(blocks), len(blocks))])
        a_, b_ = s[hi_m[s]], s[mid_m[s]]
        con.append(r_y[a_].mean() - r_y[b_].mean() if len(a_) else np.nan)
    days = reg["day"].to_numpy()
    for lab, m in (("SE4 windier (gap>+0.25)", hi_m), ("similar", mid_m),
                   ("DK2 windier (gap<-0.25)", gap < -0.25)):
        print(f"    {lab:<24} n {m.sum():5d} ({len(np.unique(days[m]))} days)  "
              f"SE4 {s4[m].mean():5.0f}  DK2 {k2[m].mean():5.0f}  adj spread {r_y[m].mean():+5.1f}")
    print(f"  'SE4 windier' minus 'similar': {r_y[hi_m].mean() - r_y[mid_m].mean():+.1f} EUR/MWh "
          f"[{np.nanpercentile(con, 2.5):+.1f}, {np.nanpercentile(con, 97.5):+.1f}]")

    # other outcomes and binned shape under spec c
    for y in ("price_se4_eur_mwh", "price_se3_eur_mwh", "net_import_total_mw"):
        b, bs = ols_draws(reg, y, c_x)
        print(f"  spec c: d({y})/d(SE4 proxy) = {b[0]:.4f} "
              f"[{np.percentile(bs[:, 0], 2.5):.4f}, {np.percentile(bs[:, 0], 97.5):.4f}]")
    rb = reg.with_columns(wbin=pl.col(SE4).cut([500, 1000, 1500, 2000]).cast(pl.String))
    cats = sorted(rb["wbin"].unique().to_list(), key=lambda s_: float(s_.split(",")[0][1:]))
    bins = [f"bin{k}" for k in range(1, len(cats))]
    rb = rb.with_columns([(pl.col("wbin") == c).cast(pl.Float64).alias(n)
                          for n, c in zip(bins, cats[1:])])
    b, bs = ols_draws(rb, SPREAD, bins + oth)
    print("  spec c binned spread effect vs lowest bin (mean proxy MW: effect [95% CI]):",
          [(round(float(rb.filter(pl.col("wbin") == c)[SE4].mean())), round(float(b[k]), 1),
            round(float(np.percentile(bs[:, k], 2.5)), 1),
            round(float(np.percentile(bs[:, k], 97.5)), 1)) for k, c in enumerate(cats[1:])])

    # actual SE4 wind (8 days, Nord Pool): point estimates only
    pc = pl.read_parquet(MKT / "se4_prodcons.pqt").select("ts_utc", "prod_wind_mw")
    a8 = reg.join(pc, on="ts_utc").drop_nulls("prod_wind_mw")
    if a8.height:
        for sx in (["prod_wind_mw"] + ctrl, ["prod_wind_mw"] + ctrl + ["dk2_wind_mw"]):
            bb, *_ = np.linalg.lstsq(_design(a8, sx), a8[SPREAD].to_numpy(), rcond=None)
            print(f"  8-day actual SE4 wind ({a8.height} QH), +DK2={'dk2_wind_mw' in sx}: "
                  f"beta {-bb[0]:.4f} (negative = spread rises with wind; no CI)")

    pl.DataFrame(rows, infer_schema_length=None).write_csv(MKT / "beta_specs.csv",
                                                           float_precision=5)
    print(f"  wrote {MKT / 'beta_specs.csv'}")


if __name__ == "__main__":
    main()
