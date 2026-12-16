"""Step 8: Q4 market + wind history for SE4, one parquet per year.

For each year Y the period is Y-10-01T00:00 .. Y+1-01-01T00:00 Europe/Stockholm, stored
in UTC on a quarter-hour (QH) grid (`ts_utc` = QH start). Hourly source values are
repeated 4 times (prices and MW rates alike; MW is not divided by 4).

Sources (free, no auth; raw cached under data/raw/, see data/market-history/README.md):
- energy-charts.info `/price?bzn=..`: day-ahead prices SE3, SE4, DK2, DE-LU, LT, PL.
- energy-charts.info `/public_power?country=se|de`: national wind and load (controls).
- energy-charts.info `/cbet` and `/cbpf?country=se`: SE scheduled commercial / physical
  exchange per neighbour country. Germany, Lithuania and Poland only border SE4.
- eSett open data EXP16 (production per type) and EXP15 (consumption) for MBA SE4:
  SE4 actual wind production.
- SvK Mimer SN4 wind (validation of eSett only; not in the output).
- Open-Meteo historical-forecast: 100 m wind at the 8 SE4 proxy points used by
  tools/calibrate-headroom -> fleet-average power-curve capacity factor (proxy input).

Step 13a (`--se-zones`): a sibling file per year, data/market-history/se_zones_q4_<YYYY>.pqt,
with eSett EXP16 actual wind and total production for SE1, SE2 and SE3 (same method and day
guard as SE4) and the energy-charts SE2 day-ahead price. The q4_<YYYY>.pqt files are not
touched in this mode.

Usage: uv run --package fetch-market-history fetch-market-history [--years 2021 2022 ..]
       [--no-fetch] [--refetch] [--se-zones]
"""

from __future__ import annotations

import json
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx
import numpy as np
import polars as pl

ROOT = Path(__file__).resolve().parents[2]
RAW_EC = ROOT / "data/raw/energy-charts/history"
RAW_ES = ROOT / "data/raw/esett"
RAW_OM = ROOT / "data/raw/open-meteo/history"
RAW_MI = ROOT / "data/raw/mimer"
OUT = ROOT / "data/market-history"
MKT = ROOT / "data/market"
YEARS = [2021, 2022, 2023, 2024, 2025]
STO = ZoneInfo("Europe/Stockholm")
UTC = timezone.utc
QH = timedelta(minutes=15)

# First delivery day of Nordic flow-based market coupling: 2024-10-30 (go-live trading day
# 2024-10-29). Source: Nord Pool exchange message "Successful go-live of the Nordic
# flow-based market coupling project" (2024-11-01).
FB_START_UTC = datetime(2024, 10, 30, tzinfo=STO).astimezone(UTC)
# First delivery day with 15-min MTU in SDAC: 2025-10-01 (trading day 2025-09-30).
MTU15_START_UTC = datetime(2025, 10, 1, tzinfo=STO).astimezone(UTC)

PRICE_ZONES = {"SE3": "se3", "SE4": "se4", "DK2": "dk2", "DE-LU": "de_lu", "LT": "lt", "PL": "pl"}
# energy-charts cbet/cbpf country name -> SE4 border suffix (these borders are SE4-only)
SE4_BORDERS = {"Germany": "de_lu", "Lithuania": "lt", "Poland": "pl"}
ESETT_SE4 = "10Y1001A1001A47J"
ESETT_COLS = ("se4_wind_mw", "se4_prod_total_mw", "se4_consumption_mw")
# Reviewed (step 8 review H1): 12-13 is 96 QH of exactly 0; 12-12 is incomplete
# (eSett wind 131 MW vs Nord Pool 815 MW, consumption 1153 vs 3063 MW).
ESETT_BAD_DAYS = (date(2026, 12, 12), date(2026, 12, 13))
ESETT_MIN_RATIO = 0.5
# step 13a: the other Swedish MBAs (eSett EXP16; EIC codes as in the eSett MBA list)
ESETT_SE_ZONES = {"SE1": "10Y1001A1001A44P", "SE2": "10Y1001A1001A45N", "SE3": "10Y1001A1001A46L"}
# same points as tools/calibrate-headroom (OM_POINTS)
OM_POINTS = [(55.45, 13.0), (55.55, 14.1), (56.0, 13.0), (56.1, 14.6),
             (56.25, 15.6), (56.45, 16.0), (56.5, 14.6), (56.55, 13.4)]

client = httpx.Client(timeout=180, headers={"User-Agent": "windvotes research (non-commercial)"})


def period(y: int) -> tuple[datetime, datetime]:
    return (datetime(y, 10, 1, tzinfo=STO).astimezone(UTC),
            datetime(y + 1, 1, 1, tzinfo=STO).astimezone(UTC))


def months(y: int) -> list[tuple[str, datetime, datetime]]:
    out = []
    for m in (10, 11, 12):
        a = datetime(y, m, 1, tzinfo=STO).astimezone(UTC)
        b = datetime(y + (m == 12), m % 12 + 1, 1, tzinfo=STO).astimezone(UTC)
        out.append((f"{y}-{m:02d}", a, b))
    return out


def z(t: datetime, ms: bool = False) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%S.000Z" if ms else "%Y-%m-%dT%H:%MZ")


# --------------------------------------------------------------------------- fetch

def _get(url: str, params: dict) -> httpx.Response | None:
    """GET with polite pacing; back off on 429/5xx (honours Retry-After)."""
    for k in range(7):
        time.sleep(1.5)
        try:
            r = client.get(url, params=params)
        except httpx.HTTPError as e:
            print(f"  ! {url} {e!r}; retry")
            time.sleep(10 * (k + 1))
            continue
        if r.status_code == 429 or r.status_code >= 500:
            wait = float(r.headers.get("Retry-After") or 15 * 2 ** k)
            print(f"  ! {r.status_code} {url} {params}; sleeping {wait:.0f}s")
            time.sleep(min(wait, 600))
            continue
        return r
    print(f"  ! giving up on {url} {params}")
    return None


def _cache(path: Path, url: str, params: dict, ok, refetch: bool,
           until: datetime | None = None) -> None:
    """Download once. A file whose period ends within 7 days of now is re-downloaded
    (recent data are incomplete or still revised)."""
    recent = until is not None and until > datetime.now(UTC) - timedelta(days=7)
    if path.exists() and not refetch and not recent:
        return
    r = _get(url, params)
    if r is None or r.status_code != 200:
        print(f"  ! {path.name}: HTTP {None if r is None else r.status_code} "
              f"{'' if r is None else r.text[:200]}")
        return
    if not ok(r.json() if path.suffix == ".json" else r.text):
        print(f"  ! {path.name}: empty/unexpected payload, not cached")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(r.text)
    print(f"  cached {path.relative_to(ROOT)}")


def fetch(y: int, refetch: bool) -> None:
    a, b = period(y)
    ec = "https://api.energy-charts.info"
    for bzn in PRICE_ZONES:
        _cache(RAW_EC / f"price_{bzn}_{y}.json", f"{ec}/price",
               {"bzn": bzn, "start": z(a), "end": z(b)},
               lambda d: bool(d.get("unix_seconds")), refetch, b)
    for tag, ma, mb in months(y):
        for c in ("se", "de"):
            _cache(RAW_EC / f"public_power_{c}_{tag}.json", f"{ec}/public_power",
                   {"country": c, "start": z(ma), "end": z(mb)},
                   lambda d: bool(d.get("unix_seconds")), refetch, mb)
        for ep in ("cbet", "cbpf"):
            _cache(RAW_EC / f"{ep}_se_{tag}.json", f"{ec}/{ep}",
                   {"country": "se", "start": z(ma), "end": z(mb)},
                   lambda d: bool(d.get("unix_seconds")), refetch, mb)
        es = "https://api.opendata.esett.com"
        p = {"start": z(ma, True), "end": z(mb, True), "mba": ESETT_SE4}
        _cache(RAW_ES / f"exp16_SE4_{tag}.json", f"{es}/EXP16/Volumes", p,
               lambda d: isinstance(d, list) and len(d) > 0, refetch, mb)
        _cache(RAW_ES / f"exp15_SE4_{tag}.json", f"{es}/EXP15/Consumption", p,
               lambda d: isinstance(d, list) and len(d) > 0, refetch, mb)
    # validation only: SvK Mimer settled SN4 wind, hourly kWh, CET (UTC+1) timestamps
    _cache(RAW_MI / f"SN4_VI_{y}.txt",
           "https://mimer.svk.se/ProductionConsumption/DownloadText",
           {"PeriodFrom": f"09/30/{y} 00:00:00", "PeriodTo": f"01/02/{y + 1} 00:00:00",
            "ConstraintAreaId": "SN4", "ProductionSortId": "VI"},
           lambda t: t.lstrip("\ufeff").startswith("Period") and t.count("\n") > 2, refetch, b)
    _cache(RAW_OM / f"se4_proxy_points_100m_{y}.json",
           "https://historical-forecast-api.open-meteo.com/v1/forecast",
           {"latitude": ",".join(str(p[0]) for p in OM_POINTS),
            "longitude": ",".join(str(p[1]) for p in OM_POINTS),
            "start_date": (a - timedelta(days=1)).date().isoformat(),
            "end_date": min(b, datetime.now(UTC) - timedelta(days=1)).date().isoformat(),
            "hourly": "wind_speed_100m", "wind_speed_unit": "ms", "timezone": "GMT"},
           lambda d: isinstance(d, list) and len(d) == len(OM_POINTS), refetch, b)


# --------------------------------------------------------------------------- build

def to_qh(df: pl.DataFrame, res_col: str | None = None) -> pl.DataFrame:
    """Expand a series with start timestamps to QH rows. Each row lasts until the next
    timestamp (15 or 60 min); values are repeated, not divided. A step longer than 60 min
    is a gap: the row is given the series' most common step and the gap stays null."""
    df = df.drop_nulls("ts_utc").unique("ts_utc", keep="first").sort("ts_utc")
    step = (df["ts_utc"].shift(-1) - df["ts_utc"]).dt.total_minutes()
    common = int(step.drop_nulls().mode().min()) if df.height > 1 else 60
    step = step.fill_null(common)
    step = pl.Series([s if s in (15, 60) else (common if s > 60 else None) for s in step])
    if step.null_count():
        raise RuntimeError(f"irregular step in series {df.columns}")
    df = df.with_columns(_res=step.cast(pl.Int32))
    df = df.with_columns(ts_utc=pl.datetime_ranges(
        "ts_utc", pl.col("ts_utc") + pl.duration(minutes=pl.col("_res") - 15), "15m"))
    df = df.explode("ts_utc")
    return df.rename({"_res": res_col}) if res_col else df.drop("_res")


def _unix(xs) -> list[datetime]:
    return [datetime.fromtimestamp(t, UTC) for t in xs]


def _utc(df: pl.DataFrame) -> pl.DataFrame:
    return df.with_columns(pl.col("ts_utc").dt.cast_time_unit("us").dt.convert_time_zone("UTC"))


def build_prices(y: int, lic: dict) -> pl.DataFrame | None:
    out = None
    for bzn, sfx in PRICE_ZONES.items():
        p = RAW_EC / f"price_{bzn}_{y}.json"
        if not p.exists():
            continue
        d = json.loads(p.read_text())
        lic[p.name] = d.get("license_info")
        df = _utc(pl.DataFrame({"ts_utc": _unix(d["unix_seconds"]),
                                f"price_{sfx}_eur_mwh": d["price"]},
                               schema_overrides={f"price_{sfx}_eur_mwh": pl.Float64}))
        df = to_qh(df, "native_resolution_min" if sfx == "se4" else None)
        out = df if out is None else out.join(df, on="ts_utc", how="full", coalesce=True)
    return out


def build_public_power(y: int, c: str, lic: dict) -> pl.DataFrame | None:
    parts = []
    for tag, *_ in months(y):
        p = RAW_EC / f"public_power_{c}_{tag}.json"
        if not p.exists():
            continue
        d = json.loads(p.read_text())
        lic[p.name] = d.get("license_info")
        cols = {x["name"]: x["data"] for x in d["production_types"]}
        n = len(d["unix_seconds"])
        on = cols.get("Wind onshore", [None] * n)
        off = cols.get("Wind offshore", [None] * n)
        parts.append(pl.DataFrame({
            "ts_utc": _unix(d["unix_seconds"]),
            f"{c}_wind_mw": [None if on[i] is None else on[i] + (off[i] or 0.0) for i in range(n)],
            f"{c}_load_mw": cols.get("Load", [None] * n),
        }, schema_overrides={f"{c}_wind_mw": pl.Float64, f"{c}_load_mw": pl.Float64}))
    if not parts:
        return None
    return to_qh(_utc(pl.concat(parts)))


def build_exchange(y: int, ep: str, kind: str, lic: dict) -> pl.DataFrame | None:
    """energy-charts cbet/cbpf for SE, GW with negative = export -> MW, + = into SE4."""
    parts = []
    for tag, *_ in months(y):
        p = RAW_EC / f"{ep}_se_{tag}.json"
        if not p.exists():
            continue
        d = json.loads(p.read_text())
        lic[p.name] = d.get("license_info")
        cols = {x["name"]: x["data"] for x in d["countries"]}
        n = len(d["unix_seconds"])
        parts.append(pl.DataFrame(
            {"ts_utc": _unix(d["unix_seconds"])}
            | {f"net_import_{kind}_{sfx}_mw": [None if v is None else v * 1000.0
                                               for v in cols.get(name, [None] * n)]
               for name, sfx in SE4_BORDERS.items()},
            schema_overrides={f"net_import_{kind}_{s}_mw": pl.Float64
                              for s in SE4_BORDERS.values()}))
    if not parts:
        return None
    return to_qh(_utc(pl.concat(parts)))


def build_esett(y: int) -> pl.DataFrame | None:
    rows: dict[datetime, dict] = {}
    for tag, *_ in months(y):
        p = RAW_ES / f"exp16_SE4_{tag}.json"
        if p.exists():
            for e in json.loads(p.read_text()):
                w = e.get("wind")
                rows.setdefault(datetime.fromisoformat(e["timestampUTC"].replace("Z", "+00:00")),
                                {}).update(
                    se4_wind_mw=None if w is None else w + (e.get("windOffshore") or 0.0),
                    se4_prod_total_mw=e.get("total"))
        p = RAW_ES / f"exp15_SE4_{tag}.json"
        if p.exists():
            for e in json.loads(p.read_text()):
                t = e.get("total")
                rows.setdefault(datetime.fromisoformat(e["timestampUTC"].replace("Z", "+00:00")),
                                {})["se4_consumption_mw"] = None if t is None else -t
    if not rows:
        return None
    df = pl.DataFrame([{"ts_utc": k, **v} for k, v in rows.items()],
                      schema={"ts_utc": pl.Datetime("us", "UTC"), "se4_wind_mw": pl.Float64,
                              "se4_prod_total_mw": pl.Float64, "se4_consumption_mw": pl.Float64})
    # eSett reports energy per settlement period (MWh): hourly in Q4 2021-2022, per QH from
    # Q4 2023. Mean MW = MWh * 60 / period_min. Verified against SvK Mimer SN4 (hourly kWh).
    df = to_qh(_utc(df), "se4_wind_native_resolution_min")
    k = 60.0 / pl.col("se4_wind_native_resolution_min")
    df = df.with_columns(pl.col(c) * k for c in ESETT_COLS)
    return esett_guard(df)


def esett_guard(df: pl.DataFrame) -> pl.DataFrame:
    """Null all eSett columns on local days whose data are missing-but-written-as-zero or
    clearly incomplete (step 8 review H1). A day is nulled if it is
    (a) in ESETT_BAD_DAYS (reviewed), or
    (b) has >= 4 QH with total production exactly 0 (0 such QH in Q4 2021-2025), or
    (c) where Nord Pool SE4 actuals (data/market/se4_prodcons.pqt) cover >= 90 QH of the day:
        eSett mean total production or consumption < ESETT_MIN_RATIO x Nord Pool's."""
    day = pl.col("ts_utc").dt.convert_time_zone("Europe/Stockholm").dt.date().alias("day")
    d = df.with_columns(day)
    agg = d.group_by("day").agg(
        n_zero=(pl.col("se4_prod_total_mw") == 0).sum(),
        prod=pl.col("se4_prod_total_mw").mean(), cons=pl.col("se4_consumption_mw").mean())
    bad = {x: "reviewed list" for x in ESETT_BAD_DAYS}
    for r in agg.filter(pl.col("n_zero") >= 4).iter_rows(named=True):
        bad.setdefault(r["day"], f"{r['n_zero']} QH with total production 0")
    np_file = MKT / "se4_prodcons.pqt"
    if np_file.exists():
        npc = (pl.read_parquet(np_file).with_columns(day)
               .group_by("day").agg(n=pl.len(), np_prod=pl.col("prod_total_mw").mean(),
                                    np_cons=pl.col("consumption_mw").mean())
               .filter(pl.col("n") >= 90))
        for r in agg.join(npc, on="day").iter_rows(named=True):
            if (r["prod"] is not None and r["prod"] < ESETT_MIN_RATIO * r["np_prod"]) or \
               (r["cons"] is not None and r["cons"] < ESETT_MIN_RATIO * r["np_cons"]):
                bad.setdefault(r["day"], f"eSett prod/cons {r['prod']:.0f}/{r['cons']:.0f} MW vs "
                                         f"Nord Pool {r['np_prod']:.0f}/{r['np_cons']:.0f} MW")
    hit = {k: v for k, v in bad.items() if (d["day"] == k).any()}
    for k, v in sorted(hit.items()):
        print(f"  eSett guard: nulling {k} ({v})")
    if not hit:
        return df
    m = d["day"].is_in(list(hit)).to_numpy()
    return df.with_columns(pl.when(pl.Series(m)).then(None).otherwise(pl.col(c)).alias(c)
                           for c in (*ESETT_COLS, "se4_wind_native_resolution_min"))


def power_curve(v: np.ndarray) -> np.ndarray:
    """Same generic onshore curve as tools/calibrate-headroom (cut-in 3, rated 12.5, cut-out 25)."""
    return np.where(v < 3, 0.0, np.where(v >= 12.5, np.where(v > 25, 0.0, 1.0),
                                         ((v - 3) / 9.5) ** 3))


def build_proxy(y: int) -> pl.DataFrame | None:
    p = RAW_OM / f"se4_proxy_points_100m_{y}.json"
    if not p.exists():
        return None
    d = json.loads(p.read_text())
    th = np.array([datetime.fromisoformat(s).replace(tzinfo=UTC).timestamp()
                   for s in d[0]["hourly"]["time"]])
    W = np.array([[np.nan if v is None else v for v in q["hourly"]["wind_speed_100m"]] for q in d])
    cf = np.nanmean(power_curve(W), axis=0)
    tq = np.arange(th[0], th[-1] + 1, 900)
    return _utc(pl.DataFrame({"ts_utc": _unix(tq), "se4_wind_proxy_cf": np.interp(tq, th, cf)}))


COLS = (["ts_utc", "q4_year", "regime", "native_resolution_min"]
        + [f"price_{s}_eur_mwh" for s in PRICE_ZONES.values()]
        + ["price_se4_minus_se3_eur_mwh"]
        + [f"net_import_{k}_{s}_mw" for k in ("sched", "phys") for s in SE4_BORDERS.values()]
        + ["se4_wind_mw", "se4_wind_native_resolution_min", "se4_prod_total_mw",
           "se4_consumption_mw", "se_wind_mw", "se_load_mw", "de_wind_mw", "de_load_mw",
           "se4_wind_proxy_cf"])


def build(y: int) -> tuple[pl.DataFrame, dict]:
    a, b = period(y)
    lic: dict = {}
    g = pl.DataFrame({"ts_utc": pl.datetime_range(a, b - QH, "15m", time_zone="UTC", eager=True)})
    g = _utc(g)
    for part in (build_prices(y, lic), build_public_power(y, "se", lic),
                 build_public_power(y, "de", lic), build_exchange(y, "cbet", "sched", lic),
                 build_exchange(y, "cbpf", "phys", lic), build_esett(y), build_proxy(y)):
        if part is not None:
            g = g.join(part, on="ts_utc", how="left")
    for c in COLS:
        if c not in g.columns:
            g = g.with_columns(pl.lit(None, pl.Float64).alias(c))
    g = g.with_columns(
        q4_year=pl.lit(y, pl.Int16),
        regime=pl.when(pl.col("ts_utc") >= FB_START_UTC).then(pl.lit("flow_based"))
        .otherwise(pl.lit("ntc")),
        price_se4_minus_se3_eur_mwh=pl.col("price_se4_eur_mwh") - pl.col("price_se3_eur_mwh"),
    )
    # sanity: the price MTU must switch exactly at the SDAC 15-min go-live
    r = g.drop_nulls("native_resolution_min")
    bad = r.filter((pl.col("ts_utc") >= MTU15_START_UTC) != (pl.col("native_resolution_min") == 15))
    if bad.height:
        print(f"  ! {y}: {bad.height} QH whose price resolution disagrees with the 15-min MTU date")
    return g.select(COLS).sort("ts_utc"), lic


def coverage(df: pl.DataFrame) -> dict[str, float]:
    return {c: round(1 - df[c].null_count() / df.height, 4) for c in COLS
            if c not in ("ts_utc", "q4_year", "regime")}


# --------------------------------------------------------------------------- step 13a

def fetch_se_zones(y: int, refetch: bool) -> None:
    a, b = period(y)
    _cache(RAW_EC / f"price_SE2_{y}.json", "https://api.energy-charts.info/price",
           {"bzn": "SE2", "start": z(a), "end": z(b)},
           lambda d: bool(d.get("unix_seconds")), refetch, b)
    es = "https://api.opendata.esett.com"
    for tag, ma, mb in months(y):
        for zone, mba in ESETT_SE_ZONES.items():
            _cache(RAW_ES / f"exp16_{zone}_{tag}.json", f"{es}/EXP16/Volumes",
                   {"start": z(ma, True), "end": z(mb, True), "mba": mba},
                   lambda d: isinstance(d, list) and len(d) > 0, refetch, mb)


def build_se_zones(y: int, lic: dict) -> pl.DataFrame:
    """One row per QH: SE2 price, eSett wind and total production for SE1-SE3. eSett values
    are MWh per settlement period -> mean MW (x 60/period), as build_esett. Day guard (nulls the
    zone's eSett columns for the local day):
    (a) ESETT_BAD_DAYS (reviewed for SE4; applied to every zone),
    (b) the zone has >= 4 QH with total production exactly 0,
    (c) all zones: SE1+SE2+SE3 eSett wind + SE4 eSett wind (q4 file; 0 where null) has a day mean
        below ESETT_MIN_RATIO x energy-charts national wind (`se_wind_mw`), on days whose national
        mean is > 500 MW. In Q4 2021-2026 the four-zone sum / national ratio is 0.62-1.22 per day
        (median ~1.0), so this rule only catches days with a missing zone."""
    a, b = period(y)
    g = _utc(pl.DataFrame({"ts_utc": pl.datetime_range(a, b - QH, "15m", time_zone="UTC",
                                                       eager=True)}))
    p = RAW_EC / f"price_SE2_{y}.json"
    if p.exists():
        d = json.loads(p.read_text())
        lic[p.name] = d.get("license_info")
        g = g.join(to_qh(_utc(pl.DataFrame({"ts_utc": _unix(d["unix_seconds"]),
                                            "price_se2_eur_mwh": d["price"]},
                                           schema_overrides={"price_se2_eur_mwh": pl.Float64}))),
                   on="ts_utc", how="left")
    else:
        g = g.with_columns(price_se2_eur_mwh=pl.lit(None, pl.Float64))
    q4 = pl.read_parquet(OUT / f"q4_{y}.pqt").select("ts_utc", "se_wind_mw")
    g = g.join(q4, on="ts_utc", how="left")
    day = pl.col("ts_utc").dt.convert_time_zone("Europe/Stockholm").dt.date()
    for zone in ESETT_SE_ZONES:
        zl = zone.lower()
        rows = {}
        for tag, *_ in months(y):
            f = RAW_ES / f"exp16_{zone}_{tag}.json"
            if f.exists():
                for e in json.loads(f.read_text()):
                    w = e.get("wind")
                    rows[datetime.fromisoformat(e["timestampUTC"].replace("Z", "+00:00"))] = (
                        None if w is None else w + (e.get("windOffshore") or 0.0), e.get("total"))
        cols = (f"{zl}_wind_mw", f"{zl}_prod_total_mw")
        if not rows:
            g = g.with_columns(pl.lit(None, pl.Float64).alias(c) for c in cols)
            continue
        df = pl.DataFrame({"ts_utc": list(rows), cols[0]: [v[0] for v in rows.values()],
                           cols[1]: [v[1] for v in rows.values()]},
                          schema={"ts_utc": pl.Datetime("us", "UTC"), cols[0]: pl.Float64,
                                  cols[1]: pl.Float64})
        df = to_qh(_utc(df), "_res")
        df = df.with_columns(pl.col(c) * (60.0 / pl.col("_res")) for c in cols)
        if zone == "SE3":
            df = df.rename({"_res": "se3_wind_native_resolution_min"})
        else:
            df = df.drop("_res")
        g = g.join(df, on="ts_utc", how="left")
    # day guard
    q4w = pl.read_parquet(OUT / f"q4_{y}.pqt").select("ts_utc", "se4_wind_mw")
    d = g.join(q4w, on="ts_utc", how="left").with_columns(day=day)
    zs = [f"{z_.lower()}_wind_mw" for z_ in ESETT_SE_ZONES]
    agg = d.group_by("day").agg(
        *[(pl.col(f"{z_.lower()}_prod_total_mw") == 0).sum().alias(f"nz_{z_}") for z_ in ESETT_SE_ZONES],
        four=(pl.sum_horizontal(zs) + pl.col("se4_wind_mw").fill_null(0.0)).mean(),
        nat=pl.col("se_wind_mw").mean())
    for zone in ESETT_SE_ZONES:
        zl = zone.lower()
        bad = {x: "reviewed list" for x in ESETT_BAD_DAYS}
        for r in agg.iter_rows(named=True):
            if r[f"nz_{zone}"] >= 4:
                bad.setdefault(r["day"], f"{r[f'nz_{zone}']} QH with total production 0")
            elif (r["four"] is not None and r["nat"] is not None and r["nat"] > 500
                  and r["four"] < ESETT_MIN_RATIO * r["nat"]):
                bad.setdefault(r["day"], f"SE1-SE4 eSett wind {r['four']:.0f} MW vs national "
                                         f"{r['nat']:.0f} MW")
        hit = {k: v for k, v in bad.items() if (d["day"] == k).any()}
        for k, v in sorted(hit.items()):
            print(f"  eSett guard {zone}: nulling {k} ({v})")
        if hit:
            m = pl.Series(d["day"].is_in(list(hit)).to_numpy())
            cs = [f"{zl}_wind_mw", f"{zl}_prod_total_mw"] + (
                ["se3_wind_native_resolution_min"] if zone == "SE3" else [])
            g = g.with_columns(pl.when(m).then(None).otherwise(pl.col(c)).alias(c) for c in cs)
    return g.select(SE_ZONE_COLS).sort("ts_utc")


SE_ZONE_COLS = ["ts_utc", "price_se2_eur_mwh", "se1_wind_mw", "se2_wind_mw", "se3_wind_mw",
                "se3_wind_native_resolution_min", "se1_prod_total_mw", "se2_prod_total_mw",
                "se3_prod_total_mw"]


def main_se_zones(years: list[int], fetch_: bool, refetch: bool) -> None:
    cov, lics = {}, {}
    for y in years:
        if period(y)[0] > datetime.now(UTC):
            continue
        if fetch_:
            print(f"fetching SE1-SE3 eSett + SE2 price, Q4 {y}")
            fetch_se_zones(y, refetch)
        df = build_se_zones(y, lics)
        exp = int((period(y)[1] - period(y)[0]) / QH)
        assert df.height == exp and df["ts_utc"].n_unique() == exp, (y, df.height, exp)
        df.write_parquet(OUT / f"se_zones_q4_{y}.pqt")
        cov[str(y)] = {c: round(1 - df[c].null_count() / df.height, 4) for c in SE_ZONE_COLS[1:]}
        print(f"wrote data/market-history/se_zones_q4_{y}.pqt")
    cp = OUT / "se_zones_coverage.json"
    old = json.loads(cp.read_text()) if cp.exists() else {}
    old.update(cov)
    cp.write_text(json.dumps(dict(sorted(old.items())), indent=1) + "\n")
    lp = OUT / "licence_info.json"
    oldl = json.loads(lp.read_text()) if lp.exists() else {}
    oldl.update(lics)
    lp.write_text(json.dumps(dict(sorted(oldl.items())), indent=1) + "\n")
    print(pl.DataFrame([{"year": k, **v} for k, v in sorted(old.items())]))


def main() -> None:
    args = sys.argv[1:]
    years = YEARS
    if "--years" in args:
        i = args.index("--years") + 1
        years = []
        while i < len(args) and args[i].isdigit():
            years.append(int(args[i]))
            i += 1
    OUT.mkdir(parents=True, exist_ok=True)
    if "--se-zones" in args:
        main_se_zones(years, "--no-fetch" not in args, "--refetch" in args)
        return
    cov, lics = {}, {}
    for y in years:
        if period(y)[0] > datetime.now(UTC):
            print(f"skip {y}: in the future")
            continue
        if "--no-fetch" not in args:
            print(f"fetching Q4 {y}")
            fetch(y, "--refetch" in args)
        df, lic = build(y)
        exp = int((period(y)[1] - period(y)[0]) / QH)
        assert df.height == exp and df["ts_utc"].n_unique() == exp, (y, df.height, exp)
        df.write_parquet(OUT / f"q4_{y}.pqt")
        cov[y] = coverage(df)
        lics.update(lic)
        print(f"wrote data/market-history/q4_{y}.pqt: {df.height} QH; "
              f"regimes {dict(df.group_by('regime').len().iter_rows())}")
    # merge with coverage of years not rebuilt this run
    cp = OUT / "coverage.json"
    old = json.loads(cp.read_text()) if cp.exists() else {}
    old.update({str(k): v for k, v in cov.items()})
    cp.write_text(json.dumps(dict(sorted(old.items())), indent=1) + "\n")
    lp = OUT / "licence_info.json"
    oldl = json.loads(lp.read_text()) if lp.exists() else {}
    oldl.update(lics)
    lp.write_text(json.dumps(dict(sorted(oldl.items())), indent=1) + "\n")
    print(pl.DataFrame([{"year": k, **v} for k, v in sorted(old.items())]))


if __name__ == "__main__":
    main()
