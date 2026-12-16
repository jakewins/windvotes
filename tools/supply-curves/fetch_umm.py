"""Step 15B: per-unit available capacity per QH in SE3/SE4 from REMIT UMMs.

Source: Nord Pool UMM platform public API (https://ummapi.nordpoolgroup.com,
documented at /swagger/v1/swagger.json, no login).  GET /messages "Returns
messages (only the lastest versions)"; we ask for messageTypes=1 (production
unavailability) in areas SE3 (10Y1001A1001A46L) and SE4 (10Y1001A1001A47J) and
page through ALL latest versions (a few thousand), then filter client side on
event overlap with the study period.  (The server-side EventStartDate /
EventStopDate filters have undocumented semantics and drop events that started
before the window, so we do not rely on them.)

Rules applied:
  * one row per messageId, highest version (defensive; API already returns latest)
  * eventStatus != 1 dropped (3 = cancelled, carries cancellationReason;
    2 = dismissed/inactive)
  * only units whose areaEic is SE3/SE4
  * units keyed by production unit EIC (generation-unit messages are rolled up
    to their production unit):  per QH,
        unavail_PU = min(installed, max(max_msgs PU-level unavail,
                                        sum_GU max_msgs GU-level unavail))
    i.e. overlapping messages for the same (sub)unit -> min availability
  * a time period covering only part of a QH contributes unavailable MW
    weighted by the covered fraction of the QH.
  * units with no message overlapping the period but with UMM events after
    2023-01-01 are included at available = installed (unit_has_period_msgs=False);
    older ones (decommissioned Ringhals 1-2 / Oskarshamn 1-2, stale EICs) are not.
  * installed MW per unit = value in its most recently published message.

Outputs
  data/supply-curves/inputs/umm_units.pqt   (ts_utc, zone, unit_name, unit_eic,
      fuel_type, installed_mw, available_mw, n_active_msgs, unit_has_period_msgs)
  data/supply-curves/inputs/umm_messages.csv (flat list of messages used)
Raw cache: data/raw/nordpool-umm/messages_latest_<YYYYMMDD>.json (+ enums).

Usage: uv run --package supply-curves fetch-umm [--refresh] [--no-fetch]
  default: reuse the newest snapshot if one exists, else fetch.
  --refresh: fetch a new snapshot (dated today) even if one exists.
"""

from __future__ import annotations

import json
import sys
import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx
import numpy as np
import polars as pl

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/nordpool-umm"
OUT = ROOT / "data/supply-curves/inputs"

API = "https://ummapi.nordpoolgroup.com"
ZONES = {"10Y1001A1001A46L": "SE3", "10Y1001A1001A47J": "SE4"}
PERIOD_START = datetime(2026, 10, 1, tzinfo=timezone.utc)
PERIOD_END = datetime(2026, 12, 17, tzinfo=timezone.utc)  # exclusive
QH = timedelta(minutes=15)
RECENT_CUTOFF = datetime(2023, 1, 1, tzinfo=timezone.utc)  # see "fully available" units
PAGE = 500
SLEEP_S = 1.5

# Fallbacks; refreshed from /infrastructure/* on fetch.
FUEL = {1: "Biomass", 2: "Fossil Brown coal/Lignite", 3: "Fossil Coal-derived gas",
        4: "Fossil Gas", 5: "Fossil Hard coal", 6: "Fossil Oil", 7: "Fossil Oil shale",
        8: "Fossil Peat", 9: "Geothermal", 10: "Hydro Pumped Storage",
        11: "Hydro Run-of-river and poundage", 12: "Hydro Water Reservoir", 13: "Marine",
        14: "Nuclear", 15: "Other renewable", 16: "Solar", 17: "Waste",
        18: "Wind Offshore", 19: "Wind Onshore", 100: "Other"}
UNAV_TYPE = {1: "Unplanned", 2: "Planned"}


def _get(client: httpx.Client, path: str, params=None):
    for attempt in range(4):
        r = client.get(API + path, params=params)
        if r.status_code == 200:
            return r.json()
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(10 * (attempt + 1))
            continue
        r.raise_for_status()
    r.raise_for_status()


def fetch_snapshot() -> Path:
    RAW.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    dest = RAW / f"messages_latest_{stamp}.json"
    items: list[dict] = []
    with httpx.Client(timeout=60) as client:
        for name in ("fueltypes", "unavailabilitytypes", "reasoncodes"):
            (RAW / f"enum_{name}.json").write_text(
                json.dumps(_get(client, f"/infrastructure/{name}"), ensure_ascii=False))
            time.sleep(SLEEP_S)
        skip, total = 0, None
        while total is None or skip < total:
            params = [("messageTypes", 1), ("areas", "10Y1001A1001A46L"),
                      ("areas", "10Y1001A1001A47J"), ("limit", PAGE), ("skip", skip)]
            d = _get(client, "/messages", params)
            total = d["total"]
            items.extend(d["items"])
            print(f"  fetched {len(items)}/{total}", file=sys.stderr)
            if not d["items"]:
                break
            skip += PAGE
            time.sleep(SLEEP_S)
    meta = {"source": API + "/messages", "query": "messageTypes=1&areas=SE3,SE4 (latest versions)",
            "fetched_utc": datetime.now(timezone.utc).isoformat(), "total": total}
    dest.write_text(json.dumps({"meta": meta, "items": items}, ensure_ascii=False))
    return dest


def latest_snapshot() -> Path | None:
    snaps = sorted(RAW.glob("messages_latest_*.json"))
    return snaps[-1] if snaps else None


def _ts(s: str) -> datetime:
    # "2026-12-14T10:15:00.0000000Z" -> aware datetime (7 fractional digits)
    s = s.rstrip("Z")
    if "." in s:
        a, b = s.split(".")
        s = f"{a}.{b[:6]}"
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc)


def build(snapshot: Path) -> None:
    fuel = FUEL
    fp = RAW / "enum_fueltypes.json"
    if fp.exists():
        fuel = {x["value"]: x["text"] for x in json.loads(fp.read_text())}
    raw = json.loads(snapshot.read_text())["items"]

    # latest version per messageId
    best: dict[str, dict] = {}
    for m in raw:
        if m.get("messageType") != 1:
            continue
        cur = best.get(m["messageId"])
        if cur is None or m["version"] > cur["version"]:
            best[m["messageId"]] = m
    n_latest = len(best)
    msgs = [m for m in best.values() if m.get("eventStatus") == 1]
    n_dropped_status = n_latest - len(msgs)

    nq = int((PERIOD_END - PERIOD_START) / QH)
    q_edges = np.array([(PERIOD_START + i * QH).timestamp() for i in range(nq + 1)])

    def qh_profile(periods: list[tuple[float, float, float]]) -> np.ndarray:
        """Time-weighted unavailable MW per QH for one message on one (sub)unit."""
        prof = np.zeros(nq)
        for a, b, mw in periods:
            lo = np.maximum(q_edges[:-1], a)
            hi = np.minimum(q_edges[1:], b)
            frac = np.clip(hi - lo, 0, None) / QH.total_seconds()
            prof += frac * mw
        return prof

    units: dict[str, dict] = {}  # PU key -> info
    pu_lvl: dict[str, list[np.ndarray]] = defaultdict(list)
    gu_lvl: dict[str, dict[str, list[np.ndarray]]] = defaultdict(lambda: defaultdict(list))
    active: dict[str, np.ndarray] = {}
    rows_csv = []

    for m in msgs:
        entries = []
        for u in m.get("productionUnits") or []:
            entries.append(("PU", u, u.get("eic") or u["name"], u["name"],
                            u.get("eic"), u["installedCapacity"], None, None))
        for u in m.get("generationUnits") or []:
            pkey = u.get("productionUnitEic") or u.get("productionUnitName") or u["name"]
            entries.append(("GU", u, pkey, u.get("productionUnitName") or u["name"],
                            u.get("productionUnitEic"),
                            u.get("productionUnitInstalledCapacity") or u["installedCapacity"],
                            u.get("eic") or u["name"], u["name"]))
        for lvl, u, key, pname, peic, pinst, gkey, gname in entries:
            zone = ZONES.get(u.get("areaEic"))
            if zone is None:
                continue
            periods = []
            for tp in u.get("timePeriods") or []:
                a, b = _ts(tp["eventStart"]), _ts(tp["eventStop"])
                if b <= PERIOD_START or a >= PERIOD_END:
                    continue
                un = tp.get("unavailableCapacity")
                if un is None:
                    un = u["installedCapacity"] - (tp.get("availableCapacity") or 0)
                periods.append((a.timestamp(), b.timestamp(), float(un)))
                rows_csv.append({
                    "message_id": m["messageId"], "version": m["version"],
                    "publication_utc": m["publicationDate"][:19],
                    "publisher": m.get("publisherName"), "level": lvl,
                    "unit_name": pname, "unit_eic": peic, "sub_unit": gname,
                    "zone": zone, "fuel_type": fuel.get(u.get("fuelType"), str(u.get("fuelType"))),
                    "installed_mw": u["installedCapacity"], "unavailable_mw": un,
                    "available_mw": tp.get("availableCapacity"),
                    "event_start_utc": a.isoformat()[:19], "event_stop_utc": b.isoformat()[:19],
                    "type": UNAV_TYPE.get(m.get("unavailabilityType"), str(m.get("unavailabilityType"))),
                    "reason": ((m.get("unavailabilityReason") or "") + " | " + (m.get("remarks") or ""))[:200]
                              .replace("\n", " ").replace("\r", " "),
                })
            if not periods:
                continue
            info = units.setdefault(key, {"names": defaultdict(int), "eic": peic, "zone": zone,
                                          "fuel": fuel.get(u.get("fuelType"), str(u.get("fuelType"))),
                                          "installed": 0.0, "pub": ""})
            info["names"][pname] += 1
            if m["publicationDate"] > info["pub"]:  # installed MW from newest message
                info["installed"], info["pub"] = float(pinst), m["publicationDate"]
            prof = qh_profile(periods)
            if lvl == "PU":
                pu_lvl[key].append(prof)
            else:
                gu_lvl[key][gkey].append(prof)
            active[key] = active.get(key, np.zeros(nq, dtype=np.int32)) + (prof > 0)

    # Units with UMMs in recent years but none overlapping the period: fully available
    # (as far as UMMs tell).  Cutoff drops decommissioned units (Ringhals 1-2,
    # Oskarshamn 1-2) and stale EICs.
    n_period_units = len(units)
    for m in msgs:
        for lvl in ("productionUnits", "generationUnits"):
            for u in m.get(lvl) or []:
                zone = ZONES.get(u.get("areaEic"))
                tps = u.get("timePeriods") or []
                if zone is None or not tps:
                    continue
                if max(_ts(t["eventStop"]) for t in tps) < RECENT_CUTOFF:
                    continue
                if lvl == "productionUnits":
                    key, name, eic, inst = u.get("eic") or u["name"], u["name"], u.get("eic"), u["installedCapacity"]
                else:
                    key = u.get("productionUnitEic") or u.get("productionUnitName") or u["name"]
                    name, eic = u.get("productionUnitName") or u["name"], u.get("productionUnitEic")
                    inst = u.get("productionUnitInstalledCapacity") or u["installedCapacity"]
                if key in units and units[key].get("period", True):
                    continue
                info = units.setdefault(key, {"names": defaultdict(int), "eic": eic, "zone": zone,
                                              "fuel": fuel.get(u.get("fuelType"), str(u.get("fuelType"))),
                                              "installed": 0.0, "pub": "", "period": False})
                info["names"][name] += 1
                if m["publicationDate"] > info["pub"]:
                    info["installed"], info["pub"] = float(inst), m["publicationDate"]
    for info in units.values():
        info.setdefault("period", True)

    ts = pl.datetime_range(PERIOD_START, PERIOD_END - QH, interval="15m",
                           time_zone="UTC", eager=True).alias("ts_utc")
    frames = []
    for key, info in units.items():
        inst = info["installed"]
        un_pu = np.max(pu_lvl[key], axis=0) if pu_lvl.get(key) else np.zeros(nq)
        un_gu = np.zeros(nq)
        for profs in gu_lvl.get(key, {}).values():
            un_gu += np.max(profs, axis=0)
        un = np.minimum(np.maximum(un_pu, un_gu), inst)
        name = max(info["names"].items(), key=lambda kv: kv[1])[0]
        frames.append(pl.DataFrame({
            "ts_utc": ts, "zone": info["zone"], "unit_name": name, "unit_eic": info["eic"],
            "fuel_type": info["fuel"], "installed_mw": inst,
            "available_mw": np.clip(inst - un, 0, None),
            "n_active_msgs": active.get(key, np.zeros(nq, dtype=np.int32)),
            "unit_has_period_msgs": info["period"],
        }, schema_overrides={"unit_eic": pl.Utf8}))
    df = pl.concat(frames).sort("zone", "unit_name", "ts_utc")
    OUT.mkdir(parents=True, exist_ok=True)
    df.write_parquet(OUT / "umm_units.pqt")
    pl.DataFrame(rows_csv).sort("zone", "unit_name", "event_start_utc").write_csv(OUT / "umm_messages.csv")
    print(f"snapshot {snapshot.name}: {len(raw)} items, {n_latest} latest msgs, "
          f"{n_dropped_status} dropped (cancelled/dismissed), "
          f"{len({r['message_id'] for r in rows_csv})} msgs overlap period in SE3/SE4, "
          f"{n_period_units} units with msgs in period + {len(units) - n_period_units} "
          f"recently-reporting units at full availability, {df.height} rows", file=sys.stderr)


def main() -> None:
    args = sys.argv[1:]
    snap = latest_snapshot()
    if "--refresh" in args or (snap is None and "--no-fetch" not in args):
        snap = fetch_snapshot()
    if snap is None:
        sys.exit("no snapshot; run without --no-fetch")
    build(snap)


if __name__ == "__main__":
    main()
