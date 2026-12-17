"""Realised HVDC / external-link flows over the study period (JAO net positions), used for
round-2 link caps and outage detection (review-15c-2 H2).

* Realised per-direction caps: the maximum observed hub NP per direction over all QHs with net
  positions (import = NP > 0 into the Nordic grid, export = -NP).  Example: Baltic Cable never
  exceeds 420 MW import / 431 MW export in Q4 2026 although the Nordic allocation rows allow
  600 / 615 (the limit is on the Hansa/TenneT side).
* Outages: a link whose hub NP stays within +-1 MW for >= 24 h (96 consecutive QHs) is treated
  as out for every QH in that run.  Example: NorNed 2026-10-16 22:00 - 11-18 22:45 UTC (3 140 QHs)
  and 12-01/12-02 - 12-04; COBRA 10-26 - 10-30; Storebaelt 10-30 - 11-01; SwePol 11-14/15,
  11-20 - 11-22; SWL several (already RAM 0 in the FB file).  A 24 h idle period at finite
  prices on both sides is practically impossible without an outage or a zero capacity.
"""

from __future__ import annotations

import gzip
import json
from datetime import datetime
from functools import lru_cache

import numpy as np

from .fbdata import EXTERNAL, INTERNAL_PAIRS, RAW_JAO, UTC

ZERO_MW = 1.0
OUTAGE_QH = 96
LINK_HUBS = tuple(EXTERNAL) + tuple(h for p in INTERNAL_PAIRS for h in p[:2])


def _ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(UTC)


@lru_cache(maxsize=1)
def link_table():
    """Returns (ts list, {hub: np.ndarray NP0}, caps {hub: (max_import, max_export)},
    out {hub: set of ts in outage runs})."""
    rows = []
    for f in sorted(RAW_JAO.glob("netpos_*.json.gz")):
        for r in json.loads(gzip.decompress(f.read_bytes()))["data"]:
            if any(r.get(f"hub_{h}") is None for h in LINK_HUBS):
                continue
            rows.append(r)
    rows.sort(key=lambda r: r["dateTimeUtc"])
    ts = [_ts(r["dateTimeUtc"]) for r in rows]
    series, caps, out = {}, {}, {}
    for h in LINK_HUBS:
        v = np.array([float(r[f"hub_{h}"]) for r in rows])
        series[h] = v
        caps[h] = (float(max(v.max(), 0.0)), float(max((-v).max(), 0.0)))
        z = np.abs(v) < ZERO_MW
        s_out = set()
        i = 0
        n = len(z)
        while i < n:
            if z[i]:
                j = i
                while j < n and z[j]:
                    j += 1
                if j - i >= OUTAGE_QH:
                    s_out.update(ts[i:j])
                i = j
            else:
                i += 1
        out[h] = s_out
    return ts, series, caps, out


def realised_caps(hub: str) -> tuple[float, float]:
    return link_table()[2][hub]


def is_out(hub: str, ts_utc) -> bool:
    return ts_utc.astimezone(UTC) in link_table()[3][hub]
