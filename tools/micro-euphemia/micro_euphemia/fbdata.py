"""JAO Nordic flow-based domain per QH; conventions in research/15c-fb-conventions.md (NP > 0 = injection into the Nordic grid)."""

from __future__ import annotations

import gzip
import json
from dataclasses import dataclass, field
from datetime import date, datetime
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
RAW_JAO = ROOT / "data/raw/jao"
CET = ZoneInfo("Europe/Stockholm")
UTC = ZoneInfo("UTC")

ZONES = ("SE1", "SE2", "SE3", "SE4", "NO1", "NO2", "NO3", "NO4", "NO5", "FI", "DK1", "DK2")
FREE_ZONES = ("SE3", "SE4")
ABSORBERS = tuple(z for z in ZONES if z not in FREE_ZONES)

# Internal HVDC losses: measured NP0 receive/send ratio, identical in every QH with |flow| > 50 MW.
INTERNAL_PAIRS = (
    ("SE3_SWL", "SE4_SWL", "SWL"),
    ("SE3_FS", "FI_FS", "FS"),
    ("SE3_KS", "DK1_KS", "KS"),
    ("NO2_SK", "DK1_SK", "SK"),
    ("DK1_SB", "DK2_SB", "SB"),
)
INTERNAL_LOSS = {"SWL": 0.0, "FS": 0.0, "KS": 0.025, "SK": 0.029, "SB": 0.018}

# external hub -> far-side price zone
EXTERNAL = {
    "SE4_BC": "de_lu",   # Baltic Cable
    "SE4_NB": "lt",      # NordBalt
    "SE4_SP": "pl",      # SwePol
    "DK2_KO": "de_lu",   # Kontek
    "DK1_DE": "de_lu",   # DK1-DE AC
    "NO2_NK": "de_lu",   # NordLink
    "NO2_ND": "nl",      # NorNed
    "DK1_CO": "nl",      # COBRAcable
    "FI_EL": "ee",       # Estlink 1+2
}
# Nord Pool loss functionality / AC_Min/AC_Max asymmetries (research/15c-fb-conventions.md §4)
EXTERNAL_LOSS = {h: 0.0 for h in EXTERNAL} | {"SE4_BC": 0.024, "NO2_NK": 0.031, "NO2_ND": 0.032}

# synchronous areas balance separately (fb-conventions §1); DK1 is Continental
DK1_AREA = ("DK1", "DK1_CO", "DK1_DE", "DK1_KS", "DK1_SK", "DK1_SB")
AREAS = ("NORDIC", "DK1")

# hourly blocks in Euphemia (QPRE), fb-conventions §5
HOURLY_BLOCKS = ("KS", "SE4_SP")

HUBS = tuple(sorted(list(ZONES) + [h for p in INTERNAL_PAIRS for h in p[:2]] + list(EXTERNAL)))
assert len(HUBS) == 31, len(HUBS)
HUB_IDX = {h: i for i, h in enumerate(HUBS)}

HUB_ROLE = {h: "zone" for h in ZONES}
HUB_ROLE |= {h: "internal_hvdc" for p in INTERNAL_PAIRS for h in p[:2]}
HUB_ROLE |= {h: "external" for h in EXTERNAL}
AREA_OF = {h: ("DK1" if h in DK1_AREA else "NORDIC") for h in HUBS}
AREA_MASK = {a: np.array([AREA_OF[h] == a for h in HUBS]) for a in AREAS}


@dataclass
class QH:
    ts_utc: datetime
    names: list[str]
    types: list[str]
    conts: list[str]
    mrids: list[str]
    ptdf: np.ndarray            # (K, 31)
    ram: np.ndarray             # (K,)
    np0: np.ndarray             # (31,)
    hubs: tuple = HUBS
    margin: np.ndarray = field(init=False)

    def __post_init__(self):
        self.margin = self.ram - self.ptdf @ self.np0

    def np0_of(self, hub: str) -> float:
        return float(self.np0[HUB_IDX[hub]])


def _ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def cet_day(ts_utc: datetime) -> date:
    return ts_utc.astimezone(CET).date()


@lru_cache(maxsize=96)  # >= number of study days
def load_day(day: date) -> dict[datetime, QH] | None:
    fb_p = RAW_JAO / f"fb_nonredundant_{day.isoformat()}.json.gz"
    np_p = RAW_JAO / f"netpos_{day.isoformat()}.json.gz"
    if not (fb_p.exists() and np_p.exists()):
        return None
    fb = json.loads(gzip.decompress(fb_p.read_bytes()))["data"]
    netpos = {_ts(r["dateTimeUtc"]): r
              for r in json.loads(gzip.decompress(np_p.read_bytes()))["data"]}
    by_ts: dict[datetime, list] = {}
    for r in fb:
        by_ts.setdefault(_ts(r["dateTimeUtc"]), []).append(r)
    out = {}
    for ts, rs in by_ts.items():
        npr = netpos.get(ts)
        if npr is None or any(npr.get(f"hub_{h}") is None for h in HUBS):
            continue
        names = [r["cnecName"] for r in rs]
        types = ["AC" if r["cnecType"] == "ALLOCATION_CONSTRAINT" else (r.get("cneType") or "?")
                 for r in rs]
        ptdf = np.array([[r.get(f"ptdf_{h}") or 0.0 for h in HUBS] for r in rs])
        ram = np.array([r["ram"] for r in rs], dtype=float)
        np0 = np.array([npr[f"hub_{h}"] for h in HUBS], dtype=float)
        conts = [r.get("contName") or "" for r in rs]
        mrids = [r.get("mrId") or "" for r in rs]
        out[ts] = QH(ts.astimezone(UTC), names, types, conts, mrids, ptdf, ram, np0)
    return out


def load_qh(ts_utc: datetime) -> QH | None:
    if ts_utc.tzinfo is None:
        ts_utc = ts_utc.replace(tzinfo=UTC)
    d = load_day(cet_day(ts_utc))
    if d is None:
        return None
    return d.get(ts_utc.astimezone(UTC))


def available_days() -> list[date]:
    return sorted(date.fromisoformat(p.name[len("fb_nonredundant_"):-len(".json.gz")])
                  for p in RAW_JAO.glob("fb_nonredundant_*.json.gz")
                  if (RAW_JAO / p.name.replace("fb_nonredundant_", "netpos_")).exists())


def all_qh_timestamps() -> list[datetime]:
    out = []
    for d in available_days():
        day = load_day(d)
        if day:
            out.extend(day.keys())
    return sorted(out)

