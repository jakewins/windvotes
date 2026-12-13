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


if __name__ == "__main__":
    main()
