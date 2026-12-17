"""Published Euphemia shadow prices of the JAO Nordic flow-based domain, and the area prices
they imply.

Source: JAO Nordic publication tool, "Shadow Price and Flow FB" page
  https://publicationtool.jao.eu/nordic/api/data/fbDomainShadowPrice
(same query form as finalComputation; filter NonRedundant=true). Cached per CET delivery day
as data/raw/jao/shadowprice_<D>.json.gz (gzip of the raw JSON response).

Each row is a copy of the corresponding finalComputation row (same mrId, cnecName, contName,
ram, PTDFs) plus `shadowPrice` (EUR/MWh, >= 0, Euphemia dual of PTDF·NP <= RAM) and `flowFb`.
The JAO `id` differs between the two endpoints, so the join key is (dateTimeUtc, mrId).
Checked on 2026-12-04: unique on both sides, all 12112 non-redundant FB rows matched, identical
ram/PTDFs/cnecName.  (cnecName + contName is also unique; cnecName alone is not.)

Price identity (plain FB, one balance per synchronous area):
    p_h = pi_area(h) - sum_k mu_k * PTDF[k, h]
Areas: DK1 synchronous area {DK1, DK1_CO, DK1_DE, DK1_KS, DK1_SK, DK1_SB}; Nordic area = all
other hubs (incl. DK2).  External-link and HVDC-pair congestion is priced on Euphemia ATC lines
outside this domain, so it does not appear in mu (e.g. AC_Maximum_SE4_NB can bind at mu = 0).

CLI:
  uv run --package micro-euphemia python -m micro_euphemia.shadowprices fetch [FIRST LAST]
  uv run --package micro-euphemia python -m micro_euphemia.shadowprices check
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
RAW_JAO = ROOT / "data/raw/jao"
CET = ZoneInfo("Europe/Stockholm")
UTC = ZoneInfo("UTC")
URL = "https://publicationtool.jao.eu/nordic/api/data/fbDomainShadowPrice"
TAKE = 100000

ZONES = ("SE1", "SE2", "SE3", "SE4", "NO1", "NO2", "NO3", "NO4", "NO5", "FI", "DK1", "DK2")
DK1_AREA = frozenset({"DK1", "DK1_CO", "DK1_DE", "DK1_KS", "DK1_SK", "DK1_SB"})


def area_of(hub: str) -> str:
    return "DK1" if hub in DK1_AREA else "NORDIC"


def path_for(day: date) -> Path:
    return RAW_JAO / f"shadowprice_{day.isoformat()}.json.gz"


def _ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(UTC)


# --------------------------------------------------------------------------- fetch

def _cet_bounds(day: date) -> tuple[datetime, datetime]:
    a = datetime(day.year, day.month, day.day, tzinfo=CET)
    n = day + timedelta(days=1)
    b = datetime(n.year, n.month, n.day, tzinfo=CET)
    return a.astimezone(UTC), b.astimezone(UTC)


def fetch_day(day: date, client=None) -> str:
    """Fetch and cache one CET day. Returns 'cached', 'ok', 'empty' or 'http <code>'."""
    import httpx

    p = path_for(day)
    if p.exists():
        return "cached"
    a, b = _cet_bounds(day)
    own = client is None
    client = client or httpx.Client(timeout=300)
    try:
        params = {"FromUtc": a.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
                  "ToUtc": b.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
                  "Skip": 0, "Take": TAKE, "Filter": json.dumps({"NonRedundant": True})}
        delay = 5.0
        for _ in range(6):
            r = client.get(URL, params=params)
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(delay)
                delay *= 2
                continue
            break
        if r.status_code != 200:
            return f"http {r.status_code}"
        d = r.json()
        if not d.get("data"):
            return "empty"
        total = d.get("totalRowsWithFilter", d.get("totalRows", 0))
        if total > len(d["data"]):
            raise RuntimeError(f"shadowprice {day}: paging needed ({total} > {len(d['data'])})")
        RAW_JAO.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        tmp.write_bytes(gzip.compress(r.content))
        tmp.rename(p)
        return "ok"
    finally:
        if own:
            client.close()


def fetch_range(first: date, last: date, pause_s: float = 1.5) -> dict[date, str]:
    import httpx

    out = {}
    with httpx.Client(timeout=300) as c:
        d = first
        while d <= last:
            st = fetch_day(d, c)
            out[d] = st
            print(f"  shadowprice {d}: {st}", flush=True)
            if st != "cached":
                time.sleep(pause_s)
            d += timedelta(days=1)
    return out


# --------------------------------------------------------------------------- load

@dataclass
class SPRow:
    mrid: str
    cnec_name: str
    cont_name: str
    mu: float          # shadowPrice, EUR/MWh
    ram: float
    flow_fb: float | None
    ptdf: dict[str, float]


@lru_cache(maxsize=8)
def load_rows(day: date) -> dict[datetime, list[SPRow]]:
    """All non-redundant rows with shadow price, per QH (UTC start). {} if not cached."""
    p = path_for(day)
    if not p.exists():
        return {}
    data = json.loads(gzip.decompress(p.read_bytes()))["data"]
    out: dict[datetime, list[SPRow]] = {}
    for r in data:
        out.setdefault(_ts(r["dateTimeUtc"]), []).append(SPRow(
            mrid=r["mrId"], cnec_name=r["cnecName"], cont_name=r.get("contName") or "",
            mu=float(r.get("shadowPrice") or 0.0), ram=float(r["ram"]),
            flow_fb=r.get("flowFb"),
            ptdf={k[5:]: float(v) for k, v in r.items() if k.startswith("ptdf_") and v is not None}))
    return out


def load_shadow_prices(day: date) -> dict[datetime, dict[str, float]]:
    """{ts_utc: {mrId: mu}} for every non-redundant row (mu = 0 for non-binding rows).
    Join to fb_nonredundant rows on (dateTimeUtc, mrId)."""
    return {ts: {r.mrid: r.mu for r in rows} for ts, rows in load_rows(day).items()}


def match_fb(day: date) -> dict:
    """Verify the join with data/raw/jao/fb_nonredundant_<day>.json.gz.
    Returns counts: fb rows, matched, rows whose ram/PTDF/name differ, sp rows unmatched."""
    fbp = RAW_JAO / f"fb_nonredundant_{day.isoformat()}.json.gz"
    sp = load_rows(day)
    if not fbp.exists() or not sp:
        return {"fb_rows": 0, "matched": 0, "differ": 0, "sp_unmatched": 0}
    S = {(ts, r.mrid): r for ts, rows in sp.items() for r in rows}
    seen = set()
    n = m = diff = 0
    for r in json.loads(gzip.decompress(fbp.read_bytes()))["data"]:
        n += 1
        k = (_ts(r["dateTimeUtc"]), r["mrId"])
        s = S.get(k)
        if s is None:
            continue
        m += 1
        seen.add(k)
        if (abs(s.ram - r["ram"]) > 1e-9 or s.cnec_name != r["cnecName"]
                or any(abs(s.ptdf.get(h[5:], 0.0) - v) > 1e-12
                       for h, v in r.items() if h.startswith("ptdf_"))):
            diff += 1
    return {"fb_rows": n, "matched": m, "differ": diff, "sp_unmatched": len(S) - len(seen)}


# --------------------------------------------------------------------------- implied prices

def hub_offsets(rows: list[SPRow]) -> dict[str, float]:
    """o_h = -sum_k mu_k PTDF[k, h]  (so p_h = pi_area(h) + o_h)."""
    o: dict[str, float] = {}
    for r in rows:
        if r.mu == 0.0:
            continue
        for h, v in r.ptdf.items():
            o[h] = o.get(h, 0.0) - r.mu * v
    if rows:
        for h in rows[0].ptdf:
            o.setdefault(h, 0.0)
    return o


@dataclass
class AreaPrices:
    pi: dict[str, float | None]          # {"NORDIC": ..., "DK1": ...}
    implied: dict[str, float]            # every hub: pi_area + o_h
    residual: dict[str, float]           # zone: p_obs - implied (zones with a price only)
    n_binding: int


def area_prices(rows: list[SPRow], p_obs: dict[str, float | None]) -> AreaPrices:
    """pi per synchronous area by least squares over the zones with observed prices
    (p_obs keyed by zone code, e.g. 'SE3'); residuals p_obs - (pi - PTDF^T mu)."""
    o = hub_offsets(rows)
    pi: dict[str, float | None] = {}
    for area in ("NORDIC", "DK1"):
        vals = [p_obs[z] - o.get(z, 0.0) for z in ZONES
                if area_of(z) == area and p_obs.get(z) is not None]
        pi[area] = float(np.mean(vals)) if vals else None
    implied = {h: (pi[area_of(h)] + oh) if pi[area_of(h)] is not None else float("nan")
               for h, oh in o.items()}
    res = {z: p_obs[z] - implied[z] for z in ZONES
           if p_obs.get(z) is not None and z in implied}
    return AreaPrices(pi=pi, implied=implied, residual=res,
                      n_binding=sum(1 for r in rows if r.mu > 0))


def observed_zone_prices(ts: datetime) -> dict[str, float | None]:
    from .prices import prices_at
    p = prices_at(ts)
    return {z: p.get(z.lower()) for z in ZONES}


def cached_days() -> list[date]:
    return sorted(date.fromisoformat(p.name[len("shadowprice_"):-len(".json.gz")])
                  for p in RAW_JAO.glob("shadowprice_*.json.gz"))


def check_all(days: list[date] | None = None) -> dict:
    """Residual check over all cached QH. Returns per-zone max/p99 |residual| and coverage."""
    days = days or cached_days()
    res: dict[str, list[float]] = {}
    nq = 0
    worst: dict[str, tuple[float, datetime]] = {}
    for d in days:
        for ts, rows in load_rows(d).items():
            nq += 1
            ap = area_prices(rows, observed_zone_prices(ts))
            for z, e in ap.residual.items():
                res.setdefault(z, []).append(e)
                if abs(e) > worst.get(z, (-1.0, ts))[0]:
                    worst[z] = (abs(e), ts)
    out = {"qh": nq, "days": len(days), "zones": {}}
    for z in ZONES:
        a = np.abs(np.array(res.get(z, [])))
        out["zones"][z] = ({"n": int(a.size), "max": float(a.max()), "p99": float(np.percentile(a, 99)),
                            "median": float(np.median(a)), "worst_ts": worst[z][1].isoformat()}
                           if a.size else {"n": 0})
    return out


def main(argv: list[str]) -> None:
    if not argv or argv[0] not in ("fetch", "check"):
        print(__doc__)
        return
    if argv[0] == "fetch":
        first = date.fromisoformat(argv[1]) if len(argv) > 1 else date(2026, 10, 1)
        last = date.fromisoformat(argv[2]) if len(argv) > 2 else date(2026, 12, 14)
        fetch_range(first, last)
    else:
        r = check_all()
        print(f"QH with shadow prices: {r['qh']} over {r['days']} days")
        for z, s in r["zones"].items():
            if s["n"]:
                print(f"  {z:4s} n={s['n']:5d} max|res| {s['max']:.4f}  p99 {s['p99']:.4f}  "
                      f"median {s['median']:.4f}  worst {s['worst_ts']}")
            else:
                print(f"  {z:4s} no observed price")


if __name__ == "__main__":
    main(sys.argv[1:])
