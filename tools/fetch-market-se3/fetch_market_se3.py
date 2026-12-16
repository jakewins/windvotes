"""Step 15A: SE3 market inputs for the study period 2026-10-01 CET .. latest day-ahead day.

Writes (one row per quarter-hour, `ts_utc` = QH start in UTC):
- data/market/se3_prodcons.pqt        SE3 production by type + consumption (eSett EXP16/EXP15)
- data/market/se4_prodcons_esett.pqt  SE4, same columns, same source (full period; for team 15B)
- data/market/se3_flows.pqt           SE3 DA commercial flows per border (Nord Pool) + SE3 net
                                      position (JAO Nordic FB netPos), positive = export from SE3
- data/market/se3_prices.pqt          SE3 DA price for the whole period (Nord Pool; energy-charts
                                      fallback for 2026-10-01..10-11, which Nord Pool no longer serves)

Sources (free, no auth), raw cache under data/raw/<source>/15a/ (new) plus read-only use of the
caches that tools/fetch-market and tools/fetch-market-history already made:
- eSett open data https://api.opendata.esett.com  /EXP16/Volumes, /EXP15/Consumption (CC0)
- Nord Pool data portal https://dataportal-api.nordpoolgroup.com/api  DayAheadFlow, DayAheadPrices
  (rolling window: about 63 days back)
- JAO Nordic publication tool https://publicationtool.jao.eu/nordic/api/data/netPos

eSett values are MWh per settlement period; converted to mean MW over the period (x 60/period_min,
same as tools/fetch-market-history). All Q4 2026 eSett data are 15-min.

Usage: uv run --package fetch-market-se3 fetch-market-se3 [--no-fetch]
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx
import polars as pl

ROOT = Path(__file__).resolve().parents[2]
RAW_ES = ROOT / "data/raw/esett/15a"
RAW_NP_OLD = ROOT / "data/raw/nordpool"          # tools/fetch-market cache (read only)
RAW_NP = ROOT / "data/raw/nordpool/15a"
RAW_JAO_OLD = ROOT / "data/raw/jao"              # tools/fetch-market cache (read only)
RAW_JAO = ROOT / "data/raw/jao/15a"
RAW_EC_SE3 = ROOT / "data/raw/energy-charts/history/price_SE3_2026.json"  # read only
OUT = ROOT / "data/market"

STO = ZoneInfo("Europe/Stockholm")
UTC = timezone.utc
QH = timedelta(minutes=15)
FIRST_DAY = date(2026, 10, 1)
MBA = {"SE3": "10Y1001A1001A46L", "SE4": "10Y1001A1001A47J"}
MONTHS = [(2026, 10), (2026, 11), (2026, 12)]
ES_BASE = "https://api.opendata.esett.com"
NP_BASE = "https://dataportal-api.nordpoolgroup.com/api"
JAO_BASE = "https://publicationtool.jao.eu/nordic/api/data"
NP_PRICE_AREAS = ["SE2", "SE3", "SE4", "DK1", "DK2", "GER", "LT", "PL"]  # as tools/fetch-market
# Nord Pool SE3 connection areas -> column suffix
NP_SE3_AREAS = {"SE2": "se2", "NO1": "no1", "FI": "fi", "DK1": "dk1", "SE4": "se4_ac",
                "SE4 (SWL)": "se4_swl"}
# JAO virtual HVDC hubs at the SE3 end -> border suffix. hub value = injection into the SE3 AC
# grid, so SE3 net export on that link = -hub.
JAO_SE3_HVDC = {"hub_SE3_FS": "fi", "hub_SE3_KS": "dk1", "hub_SE3_SWL": "se4_swl"}
GUARD_MIN_RATIO = 0.5

client = httpx.Client(timeout=180, headers={"User-Agent": "windvotes research (non-commercial)"})


def day_bounds(d: date) -> tuple[datetime, datetime]:
    a = datetime(d.year, d.month, d.day, tzinfo=STO)
    n = d + timedelta(days=1)
    return a.astimezone(UTC), datetime(n.year, n.month, n.day, tzinfo=STO).astimezone(UTC)


def month_bounds(y: int, m: int) -> tuple[datetime, datetime]:
    a = datetime(y, m, 1, tzinfo=STO).astimezone(UTC)
    b = datetime(y + (m == 12), m % 12 + 1, 1, tzinfo=STO).astimezone(UTC)
    return a, b


def zms(t: datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(UTC)


# --------------------------------------------------------------------------- fetch

def _get(url: str, params: dict) -> httpx.Response | None:
    for k in range(6):
        time.sleep(1.5)
        try:
            r = client.get(url, params=params)
        except httpx.HTTPError as e:
            print(f"  ! {url} {e!r}; retry")
            time.sleep(10 * (k + 1))
            continue
        if r.status_code == 429 or r.status_code >= 500:
            wait = float(r.headers.get("Retry-After") or 15 * 2 ** k)
            print(f"  ! {r.status_code} {url}; sleeping {wait:.0f}s")
            time.sleep(min(wait, 600))
            continue
        return r
    return None


def fetch_esett() -> None:
    now = datetime.now(UTC)
    for zone, mba in MBA.items():
        for y, m in MONTHS:
            a, b = month_bounds(y, m)
            for exp, ep in (("exp16", "EXP16/Volumes"), ("exp15", "EXP15/Consumption")):
                p = RAW_ES / f"{exp}_{zone}_{y}-{m:02d}.json"
                if p.exists() and b < now - timedelta(days=7):
                    continue
                r = _get(f"{ES_BASE}/{ep}", {"start": zms(a), "end": zms(b), "mba": mba})
                if r is None or r.status_code != 200 or not isinstance(r.json(), list):
                    print(f"  ! eSett {exp} {zone} {y}-{m}: "
                          f"{None if r is None else r.status_code}")
                    continue
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(r.text)
                print(f"  cached {p.relative_to(ROOT)} ({len(r.json())} rows)")


def _np_final(p: Path, key: str) -> bool:
    if not p.exists():
        return False
    d = json.loads(p.read_text())
    st = d.get("areaStates") or [d.get("areaState") or {}]
    return bool(d.get(key)) and all(s.get("state") == "Final" for s in st)


def fetch_nordpool(last_day: date) -> None:
    d = FIRST_DAY
    while d <= last_day:
        ds = d.isoformat()
        jobs = [(RAW_NP / f"flows_SE3_{ds}.json", "DayAheadFlow",
                 {"date": ds, "deliveryArea": "SE3"}, "flows")]
        if not _np_final(RAW_NP_OLD / f"prices_{ds}.json", "multiAreaEntries"):
            jobs.append((RAW_NP / f"prices_{ds}.json", "DayAheadPrices",
                         {"date": ds, "market": "DayAhead",
                          "deliveryArea": ",".join(NP_PRICE_AREAS), "currency": "EUR"},
                         "multiAreaEntries"))
        for p, ep, params, key in jobs:
            if _np_final(p, key):
                continue
            r = _get(f"{NP_BASE}/{ep}", params)
            if r is None:
                print(f"  ! nordpool {ep} {ds}: no response")
            elif r.status_code == 401:
                print(f"  nordpool {ep} {ds}: 401 (outside the free window)")
            elif r.status_code == 204 or not r.content:
                print(f"  nordpool {ep} {ds}: not published")
            elif r.status_code == 200 and r.json().get(key):
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(r.text)
                print(f"  cached {p.relative_to(ROOT)}")
            else:
                print(f"  ! nordpool {ep} {ds}: HTTP {r.status_code}")
        d += timedelta(days=1)


def fetch_jao(last_day: date) -> None:
    d = FIRST_DAY
    while d <= last_day:
        ds = d.isoformat()
        if not (RAW_JAO_OLD / f"netpos_{ds}.json.gz").exists() and \
                not (RAW_JAO / f"netpos_{ds}.json.gz").exists():
            a, b = day_bounds(d)
            r = _get(f"{JAO_BASE}/netPos",
                     {"FromUtc": zms(a), "ToUtc": zms(b), "Skip": 0, "Take": 100000})
            if r is None or r.status_code != 200 or not r.json().get("data"):
                print(f"  jao netPos {ds}: {None if r is None else r.status_code} / empty")
            else:
                j = r.json()
                if j.get("totalRowsWithFilter", j.get("totalRows", 0)) > len(j["data"]):
                    raise RuntimeError(f"jao netPos {ds}: paging needed")
                RAW_JAO.mkdir(parents=True, exist_ok=True)
                (RAW_JAO / f"netpos_{ds}.json.gz").write_bytes(gzip.compress(r.content))
                print(f"  cached jao netpos {ds} ({len(j['data'])} rows)")
        d += timedelta(days=1)


# --------------------------------------------------------------------------- build helpers

def grid(last_day: date) -> pl.DataFrame:
    a, _ = day_bounds(FIRST_DAY)
    _, b = day_bounds(last_day)
    return pl.DataFrame({"ts_utc": pl.datetime_range(a, b - QH, "15m", time_zone="UTC",
                                                     eager=True)}).with_columns(
        pl.col("ts_utc").dt.cast_time_unit("us"))


def frame(rows: dict[datetime, dict], cols: list[str]) -> pl.DataFrame:
    return pl.DataFrame([{"ts_utc": k, **{c: v.get(c) for c in cols}} for k, v in sorted(rows.items())],
                        schema={"ts_utc": pl.Datetime("us", "UTC")} | {c: pl.Float64 for c in cols})


def local_day() -> pl.Expr:
    return pl.col("ts_utc").dt.convert_time_zone("Europe/Stockholm").dt.date()


# --------------------------------------------------------------------------- eSett prodcons

PROD_PARTS = {"hydro": "prod_hydro_mw", "nuclear": "prod_nuclear_mw", "solar": "prod_solar_mw",
              "thermal": "prod_thermal_mw", "other": "prod_other_mw",
              "energyStorage": "prod_energy_storage_mw"}
PROD_COLS = ["prod_wind_mw", "prod_wind_offshore_mw", "prod_solar_mw", "prod_hydro_mw",
             "prod_nuclear_mw", "prod_thermal_mw", "prod_other_mw", "prod_energy_storage_mw",
             "prod_thermal_other_mw", "prod_total_mw"]
CONS_COLS = ["consumption_mw", "consumption_metered_mw", "consumption_profiled_mw",
             "consumption_flex_mw"]
PRODCONS_COLS = (["ts_utc"] + PROD_COLS + CONS_COLS
                 + ["prod_native_resolution_min", "cons_native_resolution_min",
                    "prod_guard", "cons_guard", "source"])


def _resolution(df: pl.DataFrame, name: str) -> pl.DataFrame:
    """Native period length (min) from the spacing to the next timestamp (last row: previous)."""
    nxt = (pl.col("ts_utc").shift(-1) - pl.col("ts_utc")).dt.total_minutes()
    prv = (pl.col("ts_utc") - pl.col("ts_utc").shift(1)).dt.total_minutes()
    return df.sort("ts_utc").with_columns(
        pl.coalesce(nxt, prv).clip(15, 60).cast(pl.Int16).alias(name))


def _expand_hourly(df: pl.DataFrame, res: str) -> pl.DataFrame:
    """Hourly rows -> 4 QH rows with the same mean MW. (None found in Q4 2026; kept for safety.)"""
    h = df.filter(pl.col(res) == 60)
    if h.height == 0:
        return df
    print(f"  expanding {h.height} hourly eSett rows to QH")
    rep = pl.concat([h.with_columns(pl.col("ts_utc") + timedelta(minutes=15 * k)) for k in range(4)])
    return pl.concat([df.filter(pl.col(res) != 60), rep]).sort("ts_utc")


def build_prodcons(zone: str, g: pl.DataFrame) -> pl.DataFrame:
    prod: dict[datetime, dict] = {}
    cons: dict[datetime, dict] = {}
    n_mismatch = 0
    for y, m in MONTHS:
        p = RAW_ES / f"exp16_{zone}_{y}-{m:02d}.json"
        for e in (json.loads(p.read_text()) if p.exists() else []):
            if e.get("mba") not in (zone, None):
                raise RuntimeError(f"{p.name}: mba {e.get('mba')}")
            r = {c: e.get(k) for k, c in PROD_PARTS.items()}
            r["prod_wind_mw"] = (None if e.get("wind") is None
                                 else e["wind"] + (e.get("windOffshore") or 0.0))
            r["prod_wind_offshore_mw"] = e.get("windOffshore")
            parts = [r[c] or 0.0 for c in ("prod_thermal_mw", "prod_other_mw",
                                           "prod_energy_storage_mw")]
            r["prod_thermal_other_mw"] = sum(parts)
            r["prod_total_mw"] = e.get("total")
            s = sum((e.get(k) or 0.0) for k in (*PROD_PARTS, "wind", "windOffshore"))
            if e.get("total") is not None and abs(s - e["total"]) > 0.01:
                n_mismatch += 1
            prod[ts(e["timestampUTC"])] = r
        p = RAW_ES / f"exp15_{zone}_{y}-{m:02d}.json"
        for e in (json.loads(p.read_text()) if p.exists() else []):
            f = lambda k: None if e.get(k) is None else -e[k]   # noqa: E731  consumption +
            cons[ts(e["timestampUTC"])] = {"consumption_mw": f("total"),
                                          "consumption_metered_mw": f("metered"),
                                          "consumption_profiled_mw": f("profiled"),
                                          "consumption_flex_mw": f("flex")}
    print(f"  {zone}: eSett EXP16 {len(prod)} rows, EXP15 {len(cons)} rows; "
          f"total != sum of types in {n_mismatch} rows")
    out = g
    for rows, cols, res in ((prod, PROD_COLS, "prod_native_resolution_min"),
                            (cons, CONS_COLS, "cons_native_resolution_min")):
        df = _expand_hourly(_resolution(frame(rows, cols), res), res)
        df = df.with_columns([pl.col(c) * (60.0 / pl.col(res)) for c in cols])
        out = out.join(df, on="ts_utc", how="left")
    # null type columns mean "none of this type" when the total is published (total == sum of
    # the types with null as 0 in every row): SE3 windOffshore, SE4 nuclear, flex consumption.
    for cols, key in ((PROD_COLS, "prod_total_mw"), (CONS_COLS, "consumption_mw")):
        out = out.with_columns(
            pl.when(pl.col(key).is_not_null()).then(pl.col(c).fill_null(0.0)).alias(c)
            for c in cols)
    # ---- guard (see README): eSett writes missing data as zeros, publishes incomplete days, and
    # has isolated single-QH spikes (e.g. SE3 consumption 145 GW on 2026-12-10 22:45Z).
    d = out.with_columns(day=local_day())
    groups = (("prod", PROD_COLS, "prod_total_mw", "prod_guard", "prod_native_resolution_min"),
              ("cons", CONS_COLS, "consumption_mw", "cons_guard", "cons_native_resolution_min"))
    cagg = d.group_by("day").agg(n=pl.col("consumption_mw").is_not_null().sum(),
                                 mean=pl.col("consumption_mw").mean())
    cmed = cagg.filter(pl.col("n") > 0)["mean"].median()
    low_cons = {r["day"]: f"day mean consumption {r['mean']:.0f} MW < {GUARD_MIN_RATIO} x "
                          f"median {cmed:.0f} (incomplete day)"
                for r in cagg.iter_rows(named=True)
                if r["n"] > 0 and r["mean"] < GUARD_MIN_RATIO * cmed}
    for grp, cols, key, gname, res in groups:
        agg = d.group_by("day").agg(n_zero=(pl.col(key) == 0).sum())
        bad = dict(low_cons)
        for r in agg.iter_rows(named=True):
            if r["n_zero"] >= 4:
                bad.setdefault(r["day"], f"{r['n_zero']} QH with {key} exactly 0")
        for k, v in sorted(bad.items()):
            print(f"  {zone} {grp} guard: nulling {k} ({v})")
        dayreason = pl.Series([bad.get(x) for x in d["day"]], dtype=pl.String)
        # spike test on the total and (consumption) on the metered/profiled parts: review 15A
        # found SE4 profiled 3264 vs ~515 MW on 2026-12-10 23:00Z, total only 1.86x the median.
        spike_cols = [key] + (["consumption_metered_mw", "consumption_profiled_mw"]
                              if grp == "cons" else [])
        spike = d.select(pl.any_horizontal(
            ((pl.col(c) > 2 * pl.col(c).rolling_median(9, center=True, min_samples=5))
             | (pl.col(c) < 0.5 * pl.col(c).rolling_median(9, center=True, min_samples=5)))
            .fill_null(False) for c in spike_cols)).to_series()
        for t, v in d.filter(spike).select("ts_utc", key).iter_rows():
            print(f"  {zone} {grp} guard: nulling QH {t} ({key} {v:.0f} MW, spike)")
        reason = (pl.when(dayreason.is_not_null()).then(dayreason)
                  .when(spike).then(pl.lit("QH spike vs 9-QH rolling median"))
                  .when(pl.col(key).is_null()).then(pl.lit("not published"))
                  .otherwise(pl.lit("ok")))
        out = out.with_columns(reason.alias(gname))
        out = out.with_columns(pl.when(pl.col(gname) == "ok").then(pl.col(c)).otherwise(None)
                               .alias(c) for c in (*cols, res))
    out = out.with_columns(source=pl.lit(f"eSett EXP16/EXP15 MBA {zone} ({MBA[zone]})"))
    return out.select(PRODCONS_COLS)


# --------------------------------------------------------------------------- flows, prices

def load_jao_netpos(last_day: date) -> pl.DataFrame:
    rows: dict[datetime, dict] = {}
    d = FIRST_DAY
    while d <= last_day:
        for base in (RAW_JAO_OLD, RAW_JAO):
            p = base / f"netpos_{d.isoformat()}.json.gz"
            if p.exists():
                for e in json.loads(gzip.decompress(p.read_bytes()))["data"]:
                    r = {"net_position_jao_mw": e.get("hub_SE3")}
                    for h, sfx in JAO_SE3_HVDC.items():
                        r[f"net_export_{sfx}_jao_mw"] = None if e.get(h) is None else 0.0 - e[h]
                    rows[ts(e["dateTimeUtc"])] = r
                break
        d += timedelta(days=1)
    cols = ["net_position_jao_mw"] + [f"net_export_{s}_jao_mw" for s in JAO_SE3_HVDC.values()]
    return frame(rows, cols)


FLOW_COLS = [f"net_export_{s}_mw" for s in NP_SE3_AREAS.values()]
FLOWS_OUT = (["ts_utc"] + FLOW_COLS + ["net_export_se4_total_mw", "net_export_total_mw",
             "net_position_jao_mw", "net_export_fi_jao_mw", "net_export_dk1_jao_mw",
             "net_export_se4_swl_jao_mw", "flows_source"])


def build_flows(g: pl.DataFrame, last_day: date) -> pl.DataFrame:
    rows: dict[datetime, dict] = {}
    se4rows: dict[datetime, dict] = {}
    d = FIRST_DAY
    while d <= last_day:
        p = RAW_NP / f"flows_SE3_{d.isoformat()}.json"
        if p.exists():
            for f in json.loads(p.read_text())["flows"]:
                unknown = set(f["byConnectionArea"]) - set(NP_SE3_AREAS)
                if unknown:
                    raise RuntimeError(f"{p.name}: unknown areas {unknown}")
                r = {f"net_export_{sfx}_mw": 0.0 - f["byConnectionArea"][a]["netPosition"]
                     for a, sfx in NP_SE3_AREAS.items() if a in f["byConnectionArea"]}
                r["net_export_total_mw"] = 0.0 - f["totalNetPosition"]  # 0.0 - x: no -0.0
                rows[ts(f["deliveryStart"])] = r
        else:
            # SE3-SE4 from the SE4 flow cache of tools/fetch-market (net import into SE4 from
            # SE3 = net export SE3 -> SE4)
            p4 = RAW_NP_OLD / f"flows_{d.isoformat()}.json"
            if p4.exists():
                for f in json.loads(p4.read_text())["flows"]:
                    b = f["byConnectionArea"]
                    se4rows[ts(f["deliveryStart"])] = {
                        "net_export_se4_ac_mw": b["SE3"]["netPosition"] if "SE3" in b else None,
                        "net_export_se4_swl_mw": (b["SE3 (SWL)"]["netPosition"]
                                                  if "SE3 (SWL)" in b else None)}
        d += timedelta(days=1)
    np_df = frame(rows, FLOW_COLS + ["net_export_total_mw"])
    s4 = frame(se4rows, ["net_export_se4_ac_mw", "net_export_se4_swl_mw"]).rename(
        {"net_export_se4_ac_mw": "_s4_ac", "net_export_se4_swl_mw": "_s4_swl"})
    jao = load_jao_netpos(last_day)
    out = g.join(np_df, on="ts_utc", how="left").join(s4, on="ts_utc", how="left").join(
        jao, on="ts_utc", how="left")
    np_ok = pl.col("net_export_total_mw").is_not_null()
    out = out.with_columns(
        flows_source=pl.when(np_ok).then(pl.lit("nordpool_se3"))
        .when(pl.col("_s4_ac").is_not_null()).then(pl.lit("nordpool_se4+jao_hvdc"))
        .when(pl.col("net_position_jao_mw").is_not_null()).then(pl.lit("jao_hvdc_only"))
        .otherwise(pl.lit("none")),
        net_export_se4_ac_mw=pl.coalesce("net_export_se4_ac_mw", "_s4_ac"),
        net_export_se4_swl_mw=pl.coalesce("net_export_se4_swl_mw", "_s4_swl",
                                          "net_export_se4_swl_jao_mw"),
        net_export_fi_mw=pl.coalesce("net_export_fi_mw", "net_export_fi_jao_mw"),
        net_export_dk1_mw=pl.coalesce("net_export_dk1_mw", "net_export_dk1_jao_mw"),
    ).with_columns(net_export_se4_total_mw=pl.col("net_export_se4_ac_mw")
                   + pl.col("net_export_se4_swl_mw"))
    return out.select(FLOWS_OUT)


def build_prices(g: pl.DataFrame, last_day: date) -> pl.DataFrame:
    rows: dict[datetime, dict] = {}
    d = FIRST_DAY
    while d <= last_day:
        for p in (RAW_NP_OLD / f"prices_{d.isoformat()}.json",
                  RAW_NP / f"prices_{d.isoformat()}.json"):
            if p.exists():
                for e in json.loads(p.read_text())["multiAreaEntries"]:
                    v = e["entryPerArea"].get("SE3")
                    rows[ts(e["deliveryStart"])] = {"np": v}
                break
        d += timedelta(days=1)
    np_df = frame(rows, ["np"])
    ec = {}
    if RAW_EC_SE3.exists():
        j = json.loads(RAW_EC_SE3.read_text())
        ec = {datetime.fromtimestamp(t, UTC): {"ec": v} for t, v in zip(j["unix_seconds"], j["price"])}
    ec_df = frame(ec, ["ec"])
    out = g.join(np_df, on="ts_utc", how="left").join(ec_df, on="ts_utc", how="left")
    both = out.drop_nulls(["np", "ec"])
    print(f"  SE3 price: Nord Pool vs energy-charts overlap {both.height} QH, "
          f"max |diff| {(both['np'] - both['ec']).abs().max()}")
    return out.select(
        "ts_utc",
        price_se3_eur_mwh=pl.coalesce("np", "ec"),
        price_se3_source=pl.when(pl.col("np").is_not_null()).then(pl.lit("nordpool"))
        .when(pl.col("ec").is_not_null()).then(pl.lit("energy-charts (internal use only)"))
        .otherwise(None))


# --------------------------------------------------------------------------- main

def last_price_day() -> date:
    d, last = FIRST_DAY, None
    while d <= date.today() + timedelta(days=2):
        for p in (RAW_NP_OLD / f"prices_{d.isoformat()}.json",
                  RAW_NP / f"prices_{d.isoformat()}.json"):
            if p.exists():
                last = d
        d += timedelta(days=1)
    if last is None:
        sys.exit("no Nord Pool prices cached")
    return last


def checks(se3: pl.DataFrame, se4: pl.DataFrame, flows: pl.DataFrame, prices: pl.DataFrame) -> None:
    print("\n== checks")
    for name, df in (("se3_prodcons", se3), ("se4_prodcons_esett", se4), ("se3_flows", flows),
                     ("se3_prices", prices)):
        dst = df.filter(local_day() == date(2026, 10, 25)).height
        gaps = (df["ts_utc"].diff().dt.total_minutes().drop_nulls() != 15).sum()
        cov = {c: round(1 - df[c].null_count() / df.height, 4) for c in df.columns if c != "ts_utc"}
        print(f"{name}: {df.height} QH {df['ts_utc'].min()} .. {df['ts_utc'].max()}, "
              f"DST day QH {dst}, grid gaps {gaps}")
        print(f"   coverage {cov}")
    j = se3.join(flows, on="ts_utc")
    for ref in ("net_position_jao_mw", "net_export_total_mw"):
        e = j.select(err=pl.col("prod_total_mw") - pl.col("consumption_mw") - pl.col(ref)).drop_nulls()
        q = e["err"].quantile
        print(f"SE3 prod_total - consumption - {ref}: n {e.height} mean {e['err'].mean():.0f} "
              f"sd {e['err'].std():.0f} p5/50/95 {q(0.05):.0f}/{q(0.5):.0f}/{q(0.95):.0f} MW, "
              f"MAE {e['err'].abs().mean():.0f}")
    f = flows.drop_nulls(["net_export_total_mw", "net_position_jao_mw"])
    print(f"Nord Pool SE3 total vs JAO hub_SE3: n {f.height} max |diff| "
          f"{(f['net_export_total_mw'] - f['net_position_jao_mw']).abs().max():.2f}")
    s = flows.filter(pl.col("flows_source") == "nordpool_se3")
    sm = s.select(pl.sum_horizontal(FLOW_COLS) - pl.col("net_export_total_mw")).to_series().abs().max()
    print(f"sum of Nord Pool borders - total: max |diff| {sm:.2f}")
    f4 = OUT / "se4_flows.pqt"
    if f4.exists():
        e = se4.join(pl.read_parquet(f4).select("ts_utc", "net_import_total_mw"), on="ts_utc").select(
            err=pl.col("prod_total_mw") - pl.col("consumption_mw") + pl.col("net_import_total_mw")
        ).drop_nulls()["err"]
        print(f"SE4 prod_total - consumption - net export (se4_flows.pqt): n {e.len()} mean "
              f"{e.mean():.0f} sd {e.std():.0f} p5/50/95 {e.quantile(0.05):.0f}/"
              f"{e.quantile(0.5):.0f}/{e.quantile(0.95):.0f} MW, MAE {e.abs().mean():.0f}")
    npf = OUT / "se4_prodcons.pqt"
    if npf.exists():
        j4 = se4.join(pl.read_parquet(npf), on="ts_utc", suffix="_np")
        for c in ("prod_wind_mw", "prod_total_mw", "consumption_mw", "prod_hydro_mw",
                  "prod_solar_mw", "prod_thermal_other_mw"):
            x = j4.select(c, f"{c}_np").drop_nulls()
            print(f"SE4 eSett vs Nord Pool se4_prodcons {c}: n {x.height} mean {x[c].mean():.0f} "
                  f"vs {x[c + '_np'].mean():.0f}, r {x.select(pl.corr(c, c + '_np')).item():.3f}, "
                  f"MAE {(x[c] - x[c + '_np']).abs().mean():.0f}")
    zf = ROOT / "data/market-history/se_zones_q4_2026.pqt"
    if zf.exists():
        z = pl.read_parquet(zf).select("ts_utc", "se3_wind_mw").join(
            se3.select("ts_utc", "prod_wind_mw"), on="ts_utc").drop_nulls()
        dd = (z["se3_wind_mw"] - z["prod_wind_mw"]).abs()
        print(f"SE3 wind vs se_zones_q4_2026 se3_wind_mw: n {z.height} max |diff| {dd.max():.2f} "
              f"mean |diff| {dd.mean():.3f} MW")
    for name, df in (("SE3", se3), ("SE4", se4)):
        h = df.drop_nulls("prod_wind_mw").with_columns(hr=pl.col("ts_utc").dt.truncate("1h"))
        rep = h.group_by("hr").agg(pl.col("prod_wind_mw").n_unique().alias("u"), pl.len().alias("n"))
        print(f"{name}: hours whose 4 QH wind values are identical: "
              f"{rep.filter((pl.col('u') == 1) & (pl.col('n') == 4)).height} of {rep.height}")


def main() -> None:
    no_fetch = "--no-fetch" in sys.argv
    if not no_fetch:
        print("== eSett"); fetch_esett()
        print("== Nord Pool"); fetch_nordpool(date.today() + timedelta(days=1))
    last = last_price_day()
    if not no_fetch:
        print("== JAO"); fetch_jao(last)
    print(f"study period: {FIRST_DAY} .. {last} (CET days)")
    g = grid(last)
    OUT.mkdir(parents=True, exist_ok=True)
    se3 = build_prodcons("SE3", g)
    se3.write_parquet(OUT / "se3_prodcons.pqt")
    se4 = build_prodcons("SE4", g)
    se4.write_parquet(OUT / "se4_prodcons_esett.pqt")
    flows = build_flows(g, last)
    flows.write_parquet(OUT / "se3_flows.pqt")
    prices = build_prices(g, last)
    prices.write_parquet(OUT / "se3_prices.pqt")
    checks(se3, se4, flows, prices)


if __name__ == "__main__":
    main()
