"""JAO Nordic flow-based (FB) domain per quarter-hour, plus hub roles.

Source files (cached by step 5 / 15A, never re-fetched here):
  data/raw/jao/fb_nonredundant_<D>.json.gz   non-redundant CNECs, PTCs, allocation constraints
  data/raw/jao/netpos_<D>.json.gz            market-clearing net positions per hub
<D> is the CET/CEST delivery day (Europe/Stockholm); JAO `dateTimeUtc` is the QH start in UTC.

Conventions (JAO):
  * Every row k reads  sum_h PTDF[k, h] * NP[h] <= RAM[k]  (zone-to-slack PTDFs, 31 hubs).
  * NP[h] > 0 is a net injection into the Nordic grid at hub h. For a bidding zone this is
    supply - demand over all borders (= -Nord Pool totalNetPosition import). For a virtual
    HVDC hub it is the power the cable delivers into the AC grid at that end (an import from
    the far side is > 0, an export < 0).
  * sum_h NP0[h] = 0 to 4e-5 MW on all 6116 QH with net positions.
"""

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
FREE_ZONES = ("SE3", "SE4")                      # cleared on their own curves
ABSORBERS = tuple(z for z in ZONES if z not in FREE_ZONES)  # other Nordic zones, fixed price

# Internal HVDC pairs (both ends in the Nordic FB domain): (hub_a, hub_b, name).
# Pair linking is NOT in the FB file; the model adds it.  Loss factors were measured from
# NP0 (receive/send ratio): identical in every QH with |flow| > 50 MW (checked over 6116 QH,
# p0 = p100), so they are the loss factors Euphemia applied.
INTERNAL_PAIRS = (
    ("SE3_SWL", "SE4_SWL", "SWL"),   # South-West Link (one-way SE3->SE4: AC_Maximum_SE3_SWL RAM 0)
    ("SE3_FS", "FI_FS", "FS"),       # Fenno-Skan
    ("SE3_KS", "DK1_KS", "KS"),      # Konti-Skan
    ("NO2_SK", "DK1_SK", "SK"),      # Skagerrak
    ("DK1_SB", "DK2_SB", "SB"),      # Great Belt (Storebaelt)
)
INTERNAL_LOSS = {"SWL": 0.0, "FS": 0.0, "KS": 0.025, "SK": 0.029, "SB": 0.018}

# External hubs: far end outside the Nordic CCR, at a fixed observed price (column suffix of
# the price file).  DK1_DE is the DK1-DE AC border, modelled by JAO as a hub.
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
# Loss factor on external links (fraction lost on the ATC line between the Nordic hub and the
# far zone; hub NP is measured at the Nordic end).  From research/15c-fb-conventions.md §4
# (Nord Pool loss functionality, NPS line-set document, AC_Minimum/AC_Maximum asymmetries
# 615/600, 1444/1400, 723/700): Baltic Cable 2.4 %, NordLink 3.1 %, NorNed 3.2 %, others 0.
EXTERNAL_LOSS = {h: 0.0 for h in EXTERNAL} | {"SE4_BC": 0.024, "NO2_NK": 0.031, "NO2_ND": 0.032}

# Synchronous areas: each balances on its own (fb-conventions §1; |sum NP0| <= 4e-5 per area
# on every QH).  DK1 is in Continental Europe; everything else, DK2 included, is Nordic.
DK1_AREA = ("DK1", "DK1_CO", "DK1_DE", "DK1_KS", "DK1_SK", "DK1_SB")
AREAS = ("NORDIC", "DK1")

# Links that Euphemia clears as hourly blocks (QPRE: no change within the hour), fb-conventions
# §5.  Central case: held at NP0 in the single-QH model (ModelParams.hourly_blocks="fixed").
HOURLY_BLOCKS = ("KS", "SE4_SP")

HUBS = tuple(sorted(list(ZONES) + [h for p in INTERNAL_PAIRS for h in p[:2]] + list(EXTERNAL)))
assert len(HUBS) == 31, len(HUBS)
HUB_IDX = {h: i for i, h in enumerate(HUBS)}

# Hub that represents each pair/external link in reports
HUB_ROLE = {h: "zone" for h in ZONES}
HUB_ROLE |= {h: "internal_hvdc" for p in INTERNAL_PAIRS for h in p[:2]}
HUB_ROLE |= {h: "external" for h in EXTERNAL}
AREA_OF = {h: ("DK1" if h in DK1_AREA else "NORDIC") for h in HUBS}
AREA_MASK = {a: np.array([AREA_OF[h] == a for h in HUBS]) for a in AREAS}


@dataclass
class QH:
    """FB domain of one QH.  Arrays are in HUBS order."""
    ts_utc: datetime
    names: list[str]
    types: list[str]            # 'CNE', 'PTC' or 'AC' (allocation constraint)
    conts: list[str]            # contingency name; (name, cont) is unique within a QH
    mrids: list[str]            # JAO mrId: join key to fbDomainShadowPrice rows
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


@lru_cache(maxsize=96)   # all study days (~3 MB each); 8 thrashed on random QH order (review-1 L2)
def load_day(day: date) -> dict[datetime, QH] | None:
    """All QHs of one CET delivery day with both FB domain and net positions.
    QHs with missing net positions (32 QH on 2026-11-06) are left out."""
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
    """FB domain for the QH starting at ts_utc (tz-aware, any zone; naive = UTC)."""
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


def measured_loss_factors(qh_list) -> dict[str, float]:
    """Median receive/send ratio per internal pair over QHs with |flow| > 50 MW (check)."""
    acc: dict[str, list] = {p[2]: [] for p in INTERNAL_PAIRS}
    for q in qh_list:
        for a, b, n in INTERNAL_PAIRS:
            x, y = q.np0_of(a), q.np0_of(b)
            if x < -50:
                acc[n].append(y / -x)
            elif y < -50:
                acc[n].append(x / -y)
    return {n: (1.0 - float(np.median(v))) if v else float("nan") for n, v in acc.items()}
