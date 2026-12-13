"""Step 5: SE4 market data and per-QH headroom estimate.

Fetches (and caches under data/raw/) Nord Pool day-ahead prices and SE4 commercial
flows, plus the JAO Nordic flow-based (FB) domain and market net positions, then
writes data/market/{prices,se4_flows,headroom}.pqt.  See data/market/README.md.

Re-running extends the period: cached days are not re-downloaded (unless the
cached Nord Pool file was not yet 'Final'), new days are fetched up to the latest
published day-ahead delivery day.

Usage: uv run --package fetch-market fetch-market [--no-fetch]
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx
import numpy as np
import polars as pl
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[2]
RAW_NP = ROOT / "data/raw/nordpool"
RAW_JAO = ROOT / "data/raw/jao"
OUT = ROOT / "data/market"

START = date(2026, 10, 1)  # study period start (CET delivery day)
END_EXCL = date(2027, 1, 1)
CET = ZoneInfo("Europe/Stockholm")  # same offsets as CET/CEST
SLEEP_S = 1.0

NP_BASE = "https://dataportal-api.nordpoolgroup.com/api"
JAO_BASE = "https://publicationtool.jao.eu/nordic/api/data"

# Nord Pool area code -> our column suffix
PRICE_AREAS = {
    "SE2": "se2", "SE3": "se3", "SE4": "se4", "DK1": "dk1", "DK2": "dk2",
    "GER": "de_lu", "LT": "lt", "PL": "pl",
}
# Nord Pool SE4 connection area -> our column suffix
FLOW_AREAS = {
    "SE3": "se3_ac", "SE3 (SWL)": "se3_swl", "DK2": "dk2",
    "GER": "de_lu", "LT": "lt", "PL": "pl",
}

COUPLED_TOL_EUR_MWH = 1.0      # "same price" tolerance
EXPENSIVE_EUR_MWH = 10.0       # TASK.md definition: se4 - se3 > 10
SINK_GATE_TOL_EUR_MWH = 5.0    # sink open if its zone(s) price within this of SE4 (FB gives few-EUR gaps)
MIN_PTDF_DIFF = 0.05           # ignore |PTDF_SE4 - PTDF_sink| below this (5% zone-to-zone threshold)
LOCAL_SLACK_MW = 300.0         # ASSUMPTION (central guess, run 0..1000 as sensitivity), see README
EMPIRICAL_CAP_QUANTILE = 0.99

# Export sinks for extra SE4 injection, as JAO virtual hubs (HVDC ends) and the
# price zone(s) that must be coupled to SE4 (within tolerance) for that sink to
# absorb power at SE4's current price.  Nord Pool flow column for the empirical
# method in the last field.
SINKS = {
    "SE4_BC": (("de_lu",), "de_lu"),          # Baltic Cable SE4-DE
    "SE4_NB": (("lt",), "lt"),                # NordBalt SE4-LT
    "SE4_SP": (("pl",), "pl"),                # SwePol SE4-PL
    "DK2_KO": (("dk2", "de_lu"), "dk2"),      # Oresund (AC, in FB domain) + Kontek DK2-DE
}

client = httpx.Client(timeout=120, headers={"User-Agent": "windvotes research (non-commercial)"})


# --------------------------------------------------------------------------- fetch

def _get(url: str, params: dict) -> httpx.Response:
    time.sleep(SLEEP_S)
    for attempt in range(3):
        try:
            r = client.get(url, params=params)
            if r.status_code in (429, 500, 502, 503, 504):
                time.sleep(5 * (attempt + 1))
                continue
            return r
        except httpx.TransportError:
            time.sleep(5 * (attempt + 1))
    return client.get(url, params=params)


def _np_cached_ok(path: Path) -> bool:
    if not path.exists():
        return False
    d = json.loads(path.read_text())
    states = [s.get("state") for s in d.get("areaStates", [])] or [d.get("status")]
    return all(s == "Final" for s in states)


def fetch_nordpool(day: date) -> str:
    """Returns 'ok', 'unavailable' (401: outside free history window) or 'missing'."""
    ds = day.isoformat()
    jobs = [
        (RAW_NP / f"prices_{ds}.json", f"{NP_BASE}/DayAheadPrices",
         {"date": ds, "market": "DayAhead", "deliveryArea": ",".join(PRICE_AREAS), "currency": "EUR"},
         "multiAreaEntries"),
        (RAW_NP / f"flows_{ds}.json", f"{NP_BASE}/DayAheadFlow",
         {"date": ds, "deliveryArea": "SE4"}, "flows"),
    ]
    for path, url, params, key in jobs:
        if _np_cached_ok(path):
            continue
        r = _get(url, params)
        if r.status_code == 401:
            return "unavailable"
        if r.status_code == 204 or not r.content:
            return "missing"
        r.raise_for_status()
        d = r.json()
        if not d.get(key):
            return "missing"
        path.write_text(r.text)
    return "ok"


def cet_day_utc_bounds(day: date) -> tuple[datetime, datetime]:
    a = datetime(day.year, day.month, day.day, tzinfo=CET)
    b = a + timedelta(days=1)
    b = datetime(b.year, b.month, b.day, tzinfo=CET)
    utc = ZoneInfo("UTC")
    return a.astimezone(utc), b.astimezone(utc)


def fetch_jao(day: date) -> bool:
    ds = day.isoformat()
    a, b = cet_day_utc_bounds(day)
    rng = {"FromUtc": a.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
           "ToUtc": b.strftime("%Y-%m-%dT%H:%M:%S.000Z"), "Skip": 0, "Take": 100000}
    jobs = [
        (RAW_JAO / f"fb_nonredundant_{ds}.json.gz", "finalComputation",
         {**rng, "Filter": json.dumps({"NonRedundant": True})}),
        (RAW_JAO / f"netpos_{ds}.json.gz", "netPos", rng),
    ]
    for path, ep, params in jobs:
        if path.exists():
            continue
        r = _get(f"{JAO_BASE}/{ep}", params)
        if r.status_code != 200:
            print(f"  jao {ep} {ds}: HTTP {r.status_code}", file=sys.stderr)
            return False
        d = r.json()
        if not d.get("data"):
            return False
        if d.get("totalRowsWithFilter", d.get("totalRows", 0)) > len(d["data"]):
            raise RuntimeError(f"jao {ep} {ds}: paging needed")
        path.write_bytes(gzip.compress(r.content))
    return True


def fetch_all() -> None:
    RAW_NP.mkdir(parents=True, exist_ok=True)
    RAW_JAO.mkdir(parents=True, exist_ok=True)
    last = min(date.today() + timedelta(days=1), END_EXCL - timedelta(days=1))
    day = START
    while day <= last:
        st = fetch_nordpool(day)
        if st == "ok":
            ok = fetch_jao(day)
            print(f"{day} nordpool ok, jao {'ok' if ok else 'MISSING'}")
        else:
            print(f"{day} nordpool {st}")
            if st == "missing" and day >= date.today():
                break
        day += timedelta(days=1)


# --------------------------------------------------------------------------- build

def _expand_to_qh(rows: list[dict]) -> list[dict]:
    """Rows with ts_start/ts_end; hourly rows are repeated into four QHs."""
    out = []
    for r in rows:
        n = int((r["ts_end"] - r["ts_start"]) / timedelta(minutes=15))
        for i in range(n):
            out.append({**r, "ts_start": r["ts_start"] + i * timedelta(minutes=15)})
    return out


def _ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def build_prices() -> pl.DataFrame:
    rows = []
    for p in sorted(RAW_NP.glob("prices_*.json")):
        for e in json.loads(p.read_text())["multiAreaEntries"]:
            r = {"ts_start": _ts(e["deliveryStart"]), "ts_end": _ts(e["deliveryEnd"])}
            for code, sfx in PRICE_AREAS.items():
                r[f"price_{sfx}_eur_mwh"] = e["entryPerArea"].get(code)
            rows.append(r)
    n_hourly = sum((r["ts_end"] - r["ts_start"]) != timedelta(minutes=15) for r in rows)
    if n_hourly:
        print(f"prices: {n_hourly} non-15-min entries expanded to QH")
    df = pl.DataFrame(_expand_to_qh(rows)).drop("ts_end").rename({"ts_start": "ts_utc"})
    return df.with_columns(pl.col("ts_utc").dt.convert_time_zone("UTC")).sort("ts_utc")


def build_flows() -> pl.DataFrame:
    rows = []
    for p in sorted(RAW_NP.glob("flows_*.json")):
        for f in json.loads(p.read_text())["flows"]:
            r = {"ts_start": _ts(f["deliveryStart"]), "ts_end": _ts(f["deliveryEnd"])}
            for code, sfx in FLOW_AREAS.items():
                c = f["byConnectionArea"].get(code)
                r[f"net_import_{sfx}_mw"] = None if c is None else c["netPosition"]
            r["net_import_total_mw"] = f["totalNetPosition"]
            rows.append(r)
    df = pl.DataFrame(_expand_to_qh(rows)).drop("ts_end").rename({"ts_start": "ts_utc"})
    df = df.with_columns(
        pl.col("ts_utc").dt.convert_time_zone("UTC"),
        net_import_se3_total_mw=pl.col("net_import_se3_ac_mw") + pl.col("net_import_se3_swl_mw"),
    )
    cols = ["ts_utc", "net_import_se3_ac_mw", "net_import_se3_swl_mw", "net_import_se3_total_mw",
            "net_import_dk2_mw", "net_import_de_lu_mw", "net_import_lt_mw", "net_import_pl_mw",
            "net_import_total_mw"]
    return df.select(cols).sort("ts_utc")


def load_jao_day(day: date) -> dict[datetime, tuple] | None:
    """{ts_utc: (cnec_names, ptdf[k, zone], ram[k], zones, netpos[zone])}"""
    fb_p = RAW_JAO / f"fb_nonredundant_{day.isoformat()}.json.gz"
    np_p = RAW_JAO / f"netpos_{day.isoformat()}.json.gz"
    if not (fb_p.exists() and np_p.exists()):
        return None
    fb = json.loads(gzip.decompress(fb_p.read_bytes()))["data"]
    netpos = {_ts(r["dateTimeUtc"]): r for r in json.loads(gzip.decompress(np_p.read_bytes()))["data"]}
    zones = sorted(k[5:] for k in fb[0] if k.startswith("ptdf_"))
    by_ts: dict[datetime, list] = {}
    for r in fb:
        by_ts.setdefault(_ts(r["dateTimeUtc"]), []).append(r)
    out = {}
    for ts, rs in by_ts.items():
        if ts not in netpos or any(netpos[ts][f"hub_{z}"] is None for z in zones):
            continue  # e.g. 32 QH on 2026-11-06 published without net positions
        names = [r["cnecName"] for r in rs]
        ptdf = np.array([[r[f"ptdf_{z}"] or 0.0 for z in zones] for r in rs])
        ram = np.array([r["ram"] for r in rs])
        np0 = np.array([netpos[ts][f"hub_{z}"] for z in zones])
        out[ts] = (names, ptdf, ram, zones, np0)
    return out


def fb_export_headroom(names, ptdf, ram, zones, np0, sinks: list[str]) -> tuple[float, str, float]:
    """Max extra SE4 net position (MW) exported to `sinks` (JAO hubs) before any
    non-redundant CNEC / allocation constraint of the Nordic FB domain binds.
    Returns (headroom_mw, binding cnec name, min base-point margin_mw)."""
    margin = ram - ptdf @ np0
    base_min_margin = float(margin.min())
    slack = np.maximum(margin, 0.0)  # tiny negative = rounding at a binding CNEC
    if not sinks:
        return 0.0, "", base_min_margin
    i4 = zones.index("SE4")
    A = np.column_stack([ptdf[:, i4] - ptdf[:, zones.index(h)] for h in sinks])
    A[np.abs(A) < MIN_PTDF_DIFF] = 0.0  # rounding-level sensitivities on 0-slack CNECs would block all
    res = linprog(-np.ones(len(sinks)), A_ub=A, b_ub=slack, bounds=[(0, None)] * len(sinks),
                  method="highs")
    if res.status == 3:  # unbounded: should not happen (hub allocation constraints)
        return float("inf"), "UNBOUNDED", base_min_margin
    if res.status != 0:
        raise RuntimeError(res.message)
    x = res.x
    rem = slack - A @ x
    act = np.where((A > 0).any(axis=1), rem, np.inf)
    binding = names[int(np.argmin(act))] if np.isfinite(act).any() else ""
    return float(x.sum()), binding, base_min_margin


def build_headroom(prices: pl.DataFrame, flows: pl.DataFrame) -> tuple[pl.DataFrame, dict]:
    df = prices.join(flows, on="ts_utc", how="inner").sort("ts_utc")
    # empirical "ATC" per sink: high quantile of observed SE4 exports over the period
    caps = {}
    for h, (_, fcol) in SINKS.items():
        exp = (-df[f"net_import_{fcol}_mw"]).clip(lower_bound=0)
        caps[h] = float(exp.quantile(EMPIRICAL_CAP_QUANTILE))

    jao_cache: dict[date, dict | None] = {}
    tol = COUPLED_TOL_EUR_MWH
    out = []
    for r in df.iter_rows(named=True):
        ts = r["ts_utc"]
        se4, se3 = r["price_se4_eur_mwh"], r["price_se3_eur_mwh"]
        spread = se4 - se3
        open_sinks = [h for h, (zs, _) in SINKS.items()
                      if all(abs(se4 - r[f"price_{z}_eur_mwh"]) <= SINK_GATE_TOL_EUR_MWH for z in zs)]
        # empirical
        emp = sum(max(0.0, caps[h] + r[f"net_import_{SINKS[h][1]}_mw"]) for h in open_sinks)
        # flow-based
        cet_day = ts.astimezone(CET).date()
        if cet_day not in jao_cache:
            jao_cache[cet_day] = load_jao_day(cet_day)
        jd = jao_cache[cet_day]
        fb = fb_all = fb_margin = None
        binding = None
        if jd is not None and ts in jd:
            fb, binding, fb_margin = fb_export_headroom(*jd[ts], open_sinks)
            fb_all, _, _ = fb_export_headroom(*jd[ts], list(SINKS))
        if spread <= tol:
            method, export_hr, slack, hr = "se4_at_or_below_se3", 0.0, 0.0, 0.0
        else:
            if fb is not None:
                method, export_hr = "jao_fb_lp", fb
            else:
                method, export_hr = "empirical_atc", emp
            slack = LOCAL_SLACK_MW
            hr = export_hr + slack
        out.append({
            "ts_utc": ts,
            "headroom_mw": hr,
            "method": method,
            "export_headroom_mw": export_hr,
            "local_slack_mw": slack,
            "export_headroom_fb_mw": fb,
            "export_headroom_fb_ungated_mw": fb_all,
            "export_headroom_empirical_mw": emp,
            "fb_binding_cnec": binding,
            "fb_base_min_margin_mw": fb_margin,
            "open_sinks": ",".join(open_sinks),
            "price_se4_minus_se3_eur_mwh": spread,
            "coupled_to_continent": any(abs(se4 - r[f"price_{z}_eur_mwh"]) <= tol
                                        for z in ("dk2", "de_lu", "lt")),
            "coupled_to_se3": abs(spread) <= tol,
            "expensive": spread > EXPENSIVE_EUR_MWH,
            "net_import_total_mw": r["net_import_total_mw"],
        })
    hdf = pl.DataFrame(out).with_columns(pl.col("ts_utc").dt.convert_time_zone("UTC"))
    return hdf, caps


def summarize(prices: pl.DataFrame, h: pl.DataFrame, caps: dict) -> None:
    print(f"\nperiod: {prices['ts_utc'].min()} .. {prices['ts_utc'].max()} (QH start, UTC), "
          f"{prices.height} QH; headroom rows {h.height}")
    print("empirical p99 export caps (MW):", {k: round(v) for k, v in caps.items()})
    print(h.group_by("method").len().sort("method"))
    n = h.height
    for c in ("coupled_to_continent", "coupled_to_se3", "expensive"):
        k = int(h[c].sum())
        print(f"{c}: {k} ({k / n:.1%})")
    print(h.group_by("coupled_to_continent", "coupled_to_se3", "expensive").len()
          .sort("len", descending=True))
    e = h.filter(pl.col("expensive"))
    for col in ("headroom_mw", "export_headroom_fb_mw", "export_headroom_empirical_mw"):
        s = e[col].drop_nulls()
        if s.len():
            qs = [s.quantile(q) for q in (0, .1, .25, .5, .75, .9, 1)]
            print(f"expensive {col}: n={s.len()} mean={s.mean():.0f} "
                  f"q0/10/25/50/75/90/100={[round(q) for q in qs]}")
    print("expensive & coupled_to_continent:",
          e.filter(pl.col("coupled_to_continent")).height,
          " expensive & not coupled (SE4 island):", e.filter(~pl.col("coupled_to_continent")).height)
    print("top binding CNECs (expensive, fb>0 sinks open):")
    print(e.filter(pl.col("open_sinks") != "").group_by("fb_binding_cnec").len()
          .sort("len", descending=True).head(10))
    print("min base-point margin (should be >= ~0):", h["fb_base_min_margin_mw"].min())


def main() -> None:
    if "--no-fetch" not in sys.argv:
        fetch_all()
    OUT.mkdir(parents=True, exist_ok=True)
    prices = build_prices()
    flows = build_flows()
    dup = prices["ts_utc"].is_duplicated().sum() + flows["ts_utc"].is_duplicated().sum()
    assert dup == 0, "duplicate timestamps"
    prices.write_parquet(OUT / "prices.pqt")
    flows.write_parquet(OUT / "se4_flows.pqt")
    h, caps = build_headroom(prices, flows)
    h.write_parquet(OUT / "headroom.pqt")
    summarize(prices, h, caps)


if __name__ == "__main__":
    main()
