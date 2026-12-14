"""Step 9: Danish wind, production, load estimate and border flows per QH
(data/market/dk.pqt), from Energinet's Energi Data Service (public, no key).

Dataset: `ElectricityProdex5MinRealtime` (5-min, per price area DK1/DK2; the finest
public resolution that has wind split by area AND per-border exchanges; `PowerSystemRightNow`
is 1-min but only for DK as a whole for wind). Values are near-real-time SCADA
measurements (MW, mean over the 5 min), not settlement data. Exchanges are physical,
not Nord Pool commercial schedules. Energinet sign: positive = import INTO the Danish area.

The 3 five-minute values that make up a QH are averaged. A QH with fewer than 3 values
is kept only if it has 2 (logged); otherwise it is null.

Usage:
  uv run --package calibrate-headroom fetch-dk [--start 2026-10-01] [--end 2027-01-01]
      [--out data/market/dk.pqt] [--no-fetch]
  uv run --package calibrate-headroom fetch-dk --q4 2023 --out data/market-history/dk_q4_2023.pqt
`--end` is exclusive (UTC dates). Raw JSON is cached per 7-day chunk under
data/raw/energinet/ and is re-fetched only if the chunk ends less than 3 days ago.
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx
import polars as pl

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/energinet"
DATASET = "ElectricityProdex5MinRealtime"
URL = f"https://api.energidataservice.dk/dataset/{DATASET}"
CHUNK_DAYS = 7

# Energinet column -> (our suffix). Exchanges keep Energinet's sign (+ = import into area).
COLS = {
    "OffshoreWindPower": "wind_offshore_mw",
    "OnshoreWindPower": "wind_onshore_mw",
    "SolarPower": "solar_mw",
    "ProductionGe100MW": "prod_ge100_mw",
    "ProductionLt100MW": "prod_lt100_mw",
    "ExchangeGreatBelt": "net_import_greatbelt_mw",
    "ExchangeGermany": "net_import_de_mw",
    "ExchangeNetherlands": "net_import_nl_mw",
    "ExchangeGreatBritain": "net_import_gb_mw",
    "ExchangeNorway": "net_import_no_mw",
    "ExchangeSweden": "net_import_se_mw",
    "BornholmSE4": "net_import_bornholm_se4_mw",
}
# Which exchanges exist per area (others are null in the source)
EXCH = {
    "dk1": ["greatbelt", "de", "nl", "gb", "no", "se"],
    "dk2": ["greatbelt", "de", "se", "bornholm_se4"],
}


def _get(client: httpx.Client, params: dict) -> dict:
    """GET with polite back-off: on 429 wait what the server asks for ("Try again in N
    seconds", +5 s), else exponential; give up after 30 attempts."""
    wait = 30.0
    for _ in range(30):
        time.sleep(2.0)
        r = client.get(URL, params=params)
        if r.status_code == 429:
            m = re.search(r"in (\d+) seconds", r.text)
            w = int(m.group(1)) + 5 if m else wait
            print(f"  429, backing off {w:.0f}s", flush=True)
            time.sleep(w)
            wait = min(wait * 2, 300)
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("Energi Data Service kept returning 429")


def fetch(start: date, end: date, chunk_days: int = CHUNK_DAYS) -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    client = httpx.Client(timeout=180,
                          headers={"User-Agent": "windvotes research (non-commercial)"})
    a = start
    today = datetime.now(timezone.utc).date()
    while a < end:
        b = min(a + timedelta(days=chunk_days), end)
        p = RAW / f"{DATASET}_{a}_{b}.json.gz"
        if p.exists() and (today - b).days >= 3:
            a = b
            continue
        if a >= today:
            break
        print(f"fetch {DATASET} {a} .. {b}")
        d = _get(client, {"start": f"{a}T00:00", "end": f"{b}T00:00", "timezone": "UTC",
                          "limit": 0, "sort": "Minutes5UTC ASC"})
        if d.get("total", 0) != len(d.get("records", [])):
            raise RuntimeError(f"incomplete page: total {d.get('total')} vs "
                               f"{len(d.get('records', []))}")
        p.write_bytes(gzip.compress(json.dumps(d).encode()))
        a = b


def build(start: date, end: date) -> pl.DataFrame:
    recs = []
    for p in sorted(RAW.glob(f"{DATASET}_*.json.gz")):
        recs += json.loads(gzip.decompress(p.read_bytes()))["records"]
    if not recs:
        raise RuntimeError("no cached Energinet data")
    df = (pl.DataFrame(recs, infer_schema_length=None)
          .with_columns(ts5=pl.col("Minutes5UTC").str.to_datetime("%Y-%m-%dT%H:%M:%S",
                                                                  time_zone="UTC"))
          .filter((pl.col("ts5") >= datetime(start.year, start.month, start.day,
                                             tzinfo=timezone.utc))
                  & (pl.col("ts5") < datetime(end.year, end.month, end.day,
                                              tzinfo=timezone.utc)))
          .unique(["ts5", "PriceArea"], keep="last"))
    out = None
    for area in ("DK1", "DK2"):
        a = area.lower()
        keep = [c for c, s in COLS.items()
                if not s.startswith("net_import") or s[len("net_import_"):-3] in EXCH[a]]
        q = (df.filter(pl.col("PriceArea") == area)
             .with_columns(ts_utc=pl.col("ts5").dt.truncate("15m"))
             .group_by("ts_utc")
             .agg([pl.col(c).cast(pl.Float64).mean().alias(f"{a}_{COLS[c]}") for c in keep]
                  + [pl.len().alias(f"{a}_n5")]))
        out = q if out is None else out.join(q, on="ts_utc", how="full", coalesce=True)
    out = out.sort("ts_utc")
    for a in ("dk1", "dk2"):
        out = out.with_columns(
            (pl.col(f"{a}_wind_offshore_mw") + pl.col(f"{a}_wind_onshore_mw"))
            .alias(f"{a}_wind_mw"),
            pl.sum_horizontal(f"{a}_wind_offshore_mw", f"{a}_wind_onshore_mw", f"{a}_solar_mw",
                              f"{a}_prod_ge100_mw", f"{a}_prod_lt100_mw")
            .alias(f"{a}_production_mw"),
            pl.sum_horizontal([f"{a}_net_import_{x}_mw" for x in EXCH[a]])
            .alias(f"{a}_net_import_total_mw"),
        ).with_columns(
            # load estimate = own production + net import (incl. losses; excludes storage)
            (pl.col(f"{a}_production_mw") + pl.col(f"{a}_net_import_total_mw"))
            .alias(f"{a}_load_est_mw"))
    n_part = out.filter((pl.col("dk1_n5") < 3) | (pl.col("dk2_n5") < 3)).height
    if n_part:
        print(f"  {n_part} QH with < 3 five-minute values; those with < 2 set to null")
    value_cols = [c for c in out.columns if c.endswith("_mw")]
    bad = (pl.col("dk1_n5").fill_null(0) < 2) | (pl.col("dk2_n5").fill_null(0) < 2)
    out = out.with_columns([pl.when(bad).then(None).otherwise(pl.col(c)).alias(c)
                            for c in value_cols])
    # full QH grid so gaps are visible as nulls
    grid = pl.datetime_range(datetime(start.year, start.month, start.day, tzinfo=timezone.utc),
                             min(out["ts_utc"].max(),
                                 datetime(end.year, end.month, end.day, tzinfo=timezone.utc)),
                             "15m", eager=True, time_zone="UTC").alias("ts_utc")
    out = pl.DataFrame(grid).join(out, on="ts_utc", how="left")
    order = ["ts_utc"] + [f"{a}_{s}" for a in ("dk1", "dk2") for s in (
        "wind_mw", "wind_offshore_mw", "wind_onshore_mw", "solar_mw", "production_mw",
        "load_est_mw", "net_import_total_mw")] + \
        [f"{a}_net_import_{x}_mw" for a in ("dk1", "dk2") for x in EXCH[a]] + ["dk1_n5", "dk2_n5"]
    return out.select(order)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2026-10-01")
    ap.add_argument("--end", default="2027-01-01", help="exclusive, UTC date")
    ap.add_argument("--out", default=str(ROOT / "data/market/dk.pqt"))
    ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--chunk-days", type=int, default=CHUNK_DAYS,
                    help="days per request (fewer requests = gentler on the rate limit)")
    ap.add_argument("--q4", type=int, default=None,
                    help="Q4 of this year on the Europe/Stockholm QH grid (as data/market-history): "
                         "fetches 09-30..01-01 UTC and trims; overrides --start/--end")
    a = ap.parse_args()
    if a.q4:
        start, end = date(a.q4, 9, 30), date(a.q4 + 1, 1, 1)
    else:
        start, end = date.fromisoformat(a.start), date.fromisoformat(a.end)
    if not a.no_fetch:
        fetch(start, end, a.chunk_days)
    out = build(start, end)
    if a.q4:
        lo = datetime(a.q4, 10, 1, tzinfo=ZoneInfo("Europe/Stockholm")).astimezone(timezone.utc)
        hi = datetime(a.q4 + 1, 1, 1, tzinfo=ZoneInfo("Europe/Stockholm")).astimezone(timezone.utc)
        out = out.filter((pl.col("ts_utc") >= lo) & (pl.col("ts_utc") < hi))
    out.write_parquet(a.out)
    nn = out.drop_nulls("dk2_wind_mw")
    print(f"wrote {a.out}: {out.height} QH, {nn.height} with data, "
          f"{nn['ts_utc'].min()} .. {nn['ts_utc'].max()}")


if __name__ == "__main__":
    main()
