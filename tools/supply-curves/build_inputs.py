"""Team 15B inputs: per-QH SE3/SE4 production by type, consumption, DA net position, price.

Run: uv run --package supply-curves supply-curves-inputs [--no-fetch]

Sources (all free, no auth):
- eSett open data EXP16/Volumes (production per type) and EXP15/Consumption per MBA, CC0
  ("All data is provided in accordance with the Creative Commons CC Zero License",
  opendata.esett.com). Values are MWh per settlement period (15 min from Q4 2023) -> MW x4.
  Cache: data/raw/esett/15b/exp1{5,6}_<ZONE>_<YYYY-MM>.json (own copy, so the
  market-history cache is untouched).
- JAO Nordic netPos (cached by tools/fetch-market in data/raw/jao/netpos_<D>.json.gz):
  hub_SE3 / hub_SE4 = DA market-clearing net position of the AC bidding zone, MW,
  positive = export (injection). HVDC flows are separate virtual hubs (SE3_SWL, SE4_BC, ...).
- Nord Pool DA prices: data/market/prices.pqt (tools/fetch-market).

Output: data/supply-curves/inputs/zone_qh.pqt (long: ts_utc, zone, ...), one row per QH and
zone for the prices.pqt period.
"""
from __future__ import annotations

import argparse
import gzip
import json
import time
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import httpx
import polars as pl

ROOT = Path(__file__).resolve().parents[2]
RAW_ES = ROOT / "data/raw/esett/15b"
RAW_JAO = ROOT / "data/raw/jao"
OUT = ROOT / "data/supply-curves/inputs"
MBA = {"SE3": "10Y1001A1001A46L", "SE4": "10Y1001A1001A47J"}
MONTHS = [(2026, 10), (2026, 11), (2026, 12)]
TECHS = ["hydro", "nuclear", "solar", "thermal", "wind", "windOffshore", "energyStorage", "other"]


def _month_bounds(y: int, m: int) -> tuple[datetime, datetime]:
    # local-month bounds in UTC (CET/CEST); generous: start 1 day early, end 1 day late
    a = datetime(y, m, 1, tzinfo=UTC) - timedelta(hours=2)
    b = datetime(y + (m == 12), m % 12 + 1, 1, tzinfo=UTC)
    return a, b


def fetch(refetch_recent_days: int = 7) -> None:
    client = httpx.Client(timeout=120)
    es = "https://api.opendata.esett.com"
    now = datetime.now(UTC)
    for y, m in MONTHS:
        a, b = _month_bounds(y, m)
        for zone, mba in MBA.items():
            for ep, name in (("EXP16/Volumes", "exp16"), ("EXP15/Consumption", "exp15")):
                p = RAW_ES / f"{name}_{zone}_{y}-{m:02d}.json"
                recent = b > now - timedelta(days=refetch_recent_days)
                fresh = p.exists() and (now.timestamp() - p.stat().st_mtime) < 6 * 3600
                if p.exists() and (not recent or fresh):
                    continue
                params = {"start": a.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
                          "end": min(b, now).strftime("%Y-%m-%dT%H:%M:%S.000Z"), "mba": mba}
                for k in range(5):
                    time.sleep(1.5)
                    r = client.get(f"{es}/{ep}", params=params)
                    if r.status_code == 429 or r.status_code >= 500:
                        time.sleep(15 * 2 ** k)
                        continue
                    break
                if r.status_code != 200 or not isinstance(r.json(), list) or not r.json():
                    print(f"  ! {p.name}: HTTP {r.status_code}")
                    continue
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(r.text)
                print(f"  cached {p.relative_to(ROOT)} ({len(r.json())} rows)")


def _ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def load_esett() -> pl.DataFrame:
    rows: dict[tuple[datetime, str], dict] = {}
    for y, m in MONTHS:
        for zone in MBA:
            p = RAW_ES / f"exp16_{zone}_{y}-{m:02d}.json"
            if p.exists():
                for e in json.loads(p.read_text()):
                    d = rows.setdefault((_ts(e["timestampUTC"]), zone), {})
                    for t in TECHS:
                        v = e.get(t)
                        d[f"es_{t}_mw"] = None if v is None else 4.0 * v
                    d["es_prod_total_mw"] = None if e.get("total") is None else 4.0 * e["total"]
            p = RAW_ES / f"exp15_{zone}_{y}-{m:02d}.json"
            if p.exists():
                for e in json.loads(p.read_text()):
                    d = rows.setdefault((_ts(e["timestampUTC"]), zone), {})
                    t = e.get("total")
                    d["es_consumption_mw"] = None if t is None else -4.0 * t
    cols = [f"es_{t}_mw" for t in TECHS] + ["es_prod_total_mw", "es_consumption_mw"]
    return pl.DataFrame(
        [{"ts_utc": k[0], "zone": k[1], **{c: v.get(c) for c in cols}} for k, v in rows.items()],
        schema={"ts_utc": pl.Datetime("us", "UTC"), "zone": pl.String,
                **{c: pl.Float64 for c in cols}})


def load_netpos(days: list[date]) -> pl.DataFrame:
    rows = []
    for d in days:
        p = RAW_JAO / f"netpos_{d.isoformat()}.json.gz"
        if not p.exists():
            continue
        for e in json.loads(gzip.open(p).read())["data"]:
            t = _ts(e["dateTimeUtc"])
            for z in MBA:
                rows.append({"ts_utc": t, "zone": z, "net_position_mw": e.get(f"hub_{z}"),
                             "hvdc_net_import_mw": sum(
                                 (e.get(k) or 0.0) for k in e
                                 if k.startswith(f"hub_{z}_"))})
    return pl.DataFrame(rows, schema={"ts_utc": pl.Datetime("us", "UTC"), "zone": pl.String,
                                      "net_position_mw": pl.Float64,
                                      "hvdc_net_import_mw": pl.Float64}).unique(
        ["ts_utc", "zone"], keep="last")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-fetch", action="store_true")
    a = ap.parse_args()
    if not a.no_fetch:
        fetch()
    prices = pl.read_parquet(ROOT / "data/market/prices.pqt")
    long = pl.concat([
        prices.select("ts_utc", pl.lit(z).alias("zone"),
                      pl.col(f"price_{z.lower()}_eur_mwh").alias("price_eur_mwh"))
        for z in MBA])
    d0 = prices["ts_utc"].min().date() - timedelta(days=1)
    d1 = prices["ts_utc"].max().date() + timedelta(days=1)
    days = [d0 + timedelta(days=i) for i in range((d1 - d0).days + 1)]
    df = (long.join(load_netpos(days), on=["ts_utc", "zone"], how="left")
          .join(load_esett(), on=["ts_utc", "zone"], how="left")
          .sort("zone", "ts_utc"))
    OUT.mkdir(parents=True, exist_ok=True)
    df.write_parquet(OUT / "zone_qh.pqt")
    print(df.group_by("zone").agg(pl.len(), pl.all().exclude("ts_utc", "zone").null_count()
                                  .name.suffix("_nulls")).transpose(include_header=True))
    print(df.group_by("zone").agg(pl.all().exclude("ts_utc").mean()).transpose(include_header=True))


if __name__ == "__main__":
    main()
