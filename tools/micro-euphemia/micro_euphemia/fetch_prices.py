"""Fetch day-ahead prices for every zone of the Nordic FB domain plus the external
HVDC neighbours (EE, NL), which data/market/prices.pqt does not hold.

Nord Pool data portal (free, ~63-day rolling window), cached per CET delivery day in
data/raw/nordpool/prices_allzones_<D>.json.  Days outside the window are filled from
energy-charts (`/price?bzn=X`), cached in data/raw/energy-charts/price_<X>_<D>.json.
Writes data/micro-euphemia/prices_allzones.pqt: ts_utc + price_<zone>_eur_mwh.

Usage: uv run --package micro-euphemia micro-euphemia-fetch-prices [--no-fetch]
"""

from __future__ import annotations

import json
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import httpx
import polars as pl

ROOT = Path(__file__).resolve().parents[3]
RAW_NP = ROOT / "data/raw/nordpool"
RAW_EC = ROOT / "data/raw/energy-charts"
OUT = ROOT / "data/micro-euphemia/prices_allzones.pqt"

# Nord Pool code -> column suffix
AREAS = {
    "SE1": "se1", "SE2": "se2", "SE3": "se3", "SE4": "se4",
    "NO1": "no1", "NO2": "no2", "NO3": "no3", "NO4": "no4", "NO5": "no5",
    "FI": "fi", "DK1": "dk1", "DK2": "dk2",
    "GER": "de_lu", "LT": "lt", "PL": "pl", "EE": "ee", "NL": "nl",
}
EC_BZN = {"se1": "SE1", "se2": "SE2", "se3": "SE3", "se4": "SE4", "no1": "NO1", "no2": "NO2",
          "no3": "NO3", "no4": "NO4", "no5": "NO5", "fi": "FI", "dk1": "DK1", "dk2": "DK2",
          "de_lu": "DE-LU", "lt": "LT", "pl": "PL", "ee": "EE", "nl": "NL"}
START = date(2026, 10, 1)
NP_URL = "https://dataportal-api.nordpoolgroup.com/api/DayAheadPrices"
EC_URL = "https://api.energy-charts.info/price"

client = httpx.Client(timeout=120, headers={"User-Agent": "windvotes research (non-commercial)"})


def _ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def _get(url, params):
    for attempt in range(4):
        time.sleep(1.0)
        try:
            r = client.get(url, params=params)
        except httpx.TransportError:
            time.sleep(5 * (attempt + 1))
            continue
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(10 * (attempt + 1))
            continue
        return r
    return client.get(url, params=params)


def np_path(day: date) -> Path:
    return RAW_NP / f"prices_allzones_{day.isoformat()}.json"


def fetch_np(day: date) -> str:
    p = np_path(day)
    if p.exists():
        d = json.loads(p.read_text())
        if all(s.get("state") == "Final" for s in d.get("areaStates", [])):
            return "cached"
    r = _get(NP_URL, {"date": day.isoformat(), "market": "DayAhead",
                      "deliveryArea": ",".join(AREAS), "currency": "EUR"})
    if r.status_code == 401:
        return "unavailable"
    if r.status_code == 204 or not r.content:
        return "missing"
    r.raise_for_status()
    if not r.json().get("multiAreaEntries"):
        return "missing"
    p.write_text(r.text)
    return "ok"


def fetch_ec(day: date) -> bool:
    from zoneinfo import ZoneInfo
    cet = ZoneInfo("Europe/Stockholm")
    a = datetime(day.year, day.month, day.day, tzinfo=cet)
    b = a + timedelta(days=1)
    ok = True
    for col, bzn in EC_BZN.items():
        p = RAW_EC / f"price_{bzn}_{day.isoformat()}.json"
        if p.exists():
            continue
        r = _get(EC_URL, {"bzn": bzn, "start": a.isoformat(), "end": (b - timedelta(minutes=15)).isoformat()})
        if r.status_code != 200:
            print(f"  energy-charts {bzn} {day}: HTTP {r.status_code}", file=sys.stderr)
            ok = False
            continue
        p.write_text(r.text)
    return ok


def fetch_all(last: date) -> None:
    RAW_NP.mkdir(parents=True, exist_ok=True)
    RAW_EC.mkdir(parents=True, exist_ok=True)
    day = START
    while day <= last:
        st = fetch_np(day)
        if st == "unavailable":
            ok = fetch_ec(day)
            st = f"nordpool 401 -> energy-charts {'ok' if ok else 'INCOMPLETE'}"
        print(day, st)
        if st == "missing" and day >= date.today():
            break
        day += timedelta(days=1)


def build() -> pl.DataFrame:
    rows: dict[datetime, dict] = {}
    for p in sorted(RAW_NP.glob("prices_allzones_*.json")):
        for e in json.loads(p.read_text())["multiAreaEntries"]:
            a, b = _ts(e["deliveryStart"]), _ts(e["deliveryEnd"])
            n = int((b - a) / timedelta(minutes=15))
            for i in range(n):
                r = rows.setdefault(a + i * timedelta(minutes=15), {"source": "nordpool"})
                for code, sfx in AREAS.items():
                    r[f"price_{sfx}_eur_mwh"] = e["entryPerArea"].get(code)
    for p in sorted(RAW_EC.glob("price_*_*.json")):
        stem = p.stem  # price_<BZN>_<date>
        bzn = stem[len("price_"):-11]
        col = {v: k for k, v in EC_BZN.items()}.get(bzn)
        if col is None:
            continue
        d = json.loads(p.read_text())
        secs, prices = d.get("unix_seconds", []), d.get("price", [])
        for i, (s, v) in enumerate(zip(secs, prices)):
            t0 = datetime.fromtimestamp(s, tz=ZoneInfoUTC)
            step = (secs[i + 1] - s) if i + 1 < len(secs) else 900
            for k in range(max(1, step // 900)):
                t = t0 + timedelta(minutes=15 * k)
                r = rows.setdefault(t, {"source": "energy-charts"})
                if r["source"] == "energy-charts":
                    r[f"price_{col}_eur_mwh"] = v
    df = pl.DataFrame([{"ts_utc": t, **r} for t, r in sorted(rows.items())])
    return df.with_columns(pl.col("ts_utc").dt.convert_time_zone("UTC"))


from datetime import timezone as _tz  # noqa: E402
ZoneInfoUTC = _tz.utc


def main() -> None:
    if "--no-fetch" not in sys.argv:
        fetch_all(min(date.today() + timedelta(days=1), date(2026, 12, 31)))
    df = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.write_parquet(OUT)
    print(df.height, "QH;", df["ts_utc"].min(), "..", df["ts_utc"].max())
    print(df.null_count())


if __name__ == "__main__":
    main()
