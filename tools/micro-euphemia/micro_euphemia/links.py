"""Realised HVDC / external-link flows over the study period (JAO net positions), used for
round-2 link caps and outage detection (review-15c-2 H2).

* Realised per-direction caps: the maximum observed hub NP per direction over all QHs with net
  positions (import = NP > 0 into the Nordic grid, export = -NP).  Example: Baltic Cable never
  exceeds 420 MW import / 431 MW export in Q4 2026 although the Nordic allocation rows allow
  600 / 615 (the limit is on the Hansa/TenneT side).
* Rolling caps (round 3, central): the same maximum over a +-7-day window around the QH (review-3
  L2: Baltic Cable's limit moves week to week, export max 216 MW in weeks 43-44 against 431 over
  the period).  The period maximum stays as `link_caps="realised"`.
* Outages: a link whose hub NP stays within +-1 MW for >= 24 h (96 consecutive QHs) is treated
  as out for every QH in that run, PROVIDED the price gap between its two zones lies outside the
  loss band (|p_a - p_b| > l * max(|p_a|, |p_b|) + 1 EUR/MWh) in at least half of the run
  (round 3, review-3 L3: zero flow at equal prices is economic, not an outage; this drops the
  Storebaelt run 10-30/11-01, which never left the band).  Example: NorNed 2026-10-16 22:00 - 11-18 22:45 UTC (3 140 QHs)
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

from .fbdata import EXTERNAL, EXTERNAL_LOSS, INTERNAL_LOSS, INTERNAL_PAIRS, RAW_JAO, UTC

ZERO_MW = 1.0
OUTAGE_QH = 96
LINK_HUBS = tuple(EXTERNAL) + tuple(h for p in INTERNAL_PAIRS for h in p[:2])
WINDOW_QH = 7 * 96
GAP_SHARE = 0.5
# (zone at the hub, zone at the other end, loss) per link hub, for the outage price-gap test
_NEAR = {"SE4_BC": "se4", "SE4_NB": "se4", "SE4_SP": "se4", "DK2_KO": "dk2", "DK1_DE": "dk1",
         "NO2_NK": "no2", "NO2_ND": "no2", "DK1_CO": "dk1", "FI_EL": "fi"}
LINK_ZONES = {h: (_NEAR[h], EXTERNAL[h], EXTERNAL_LOSS.get(h, 0.0)) for h in EXTERNAL}
for _a, _b, _n in INTERNAL_PAIRS:
    _za, _zb = _a.split("_")[0].lower(), _b.split("_")[0].lower()
    LINK_ZONES[_a] = (_za, _zb, INTERNAL_LOSS[_n])
    LINK_ZONES[_b] = (_zb, _za, INTERNAL_LOSS[_n])


def _ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(UTC)


@lru_cache(maxsize=1)
def link_table():
    """Returns (ts list, {hub: NP0 array}, period caps {hub: (max_import, max_export)},
    out {hub: set of ts in outage runs}, rolling caps {hub: (imp array, exp array)})."""
    from .prices import prices_at
    rows = []
    for f in sorted(RAW_JAO.glob("netpos_*.json.gz")):
        for r in json.loads(gzip.decompress(f.read_bytes()))["data"]:
            if any(r.get(f"hub_{h}") is None for h in LINK_HUBS):
                continue
            rows.append(r)
    rows.sort(key=lambda r: r["dateTimeUtc"])
    ts = [_ts(r["dateTimeUtc"]) for r in rows]
    prices = [prices_at(t) for t in ts]
    series, caps, out, roll = {}, {}, {}, {}
    for h in LINK_HUBS:
        v = np.array([float(r[f"hub_{h}"]) for r in rows])
        series[h] = v
        caps[h] = (float(max(v.max(), 0.0)), float(max((-v).max(), 0.0)))
        imp, exp = np.maximum(v, 0.0), np.maximum(-v, 0.0)
        n = len(v)
        ri, re_ = np.empty(n), np.empty(n)
        for i in range(n):                 # +-7-day window (rows are time-ordered QHs)
            lo, hi = max(0, i - WINDOW_QH), min(n, i + WINDOW_QH + 1)
            ri[i], re_[i] = imp[lo:hi].max(), exp[lo:hi].max()
        roll[h] = (ri, re_)
        za, zb, ell = LINK_ZONES[h]
        gap = np.array([(p.get(za) is not None and p.get(zb) is not None and
                         abs(p[za] - p[zb]) > ell * max(abs(p[za]), abs(p[zb])) + 1.0)
                        for p in prices])
        z = np.abs(v) < ZERO_MW
        s_out = set()
        i = 0
        while i < n:
            if z[i]:
                j = i
                while j < n and z[j]:
                    j += 1
                if j - i >= OUTAGE_QH and gap[i:j].mean() >= GAP_SHARE:
                    s_out.update(ts[i:j])
                i = j
            else:
                i += 1
        out[h] = s_out
    return ts, series, caps, out, roll


@lru_cache(maxsize=1)
def _ts_index():
    return {t: i for i, t in enumerate(link_table()[0])}


def realised_caps(hub: str, ts_utc=None) -> tuple[float, float]:
    """(max import, max export) MW: over the period, or over +-7 days around ts_utc."""
    if ts_utc is None:
        return link_table()[2][hub]
    i = _ts_index().get(ts_utc.astimezone(UTC))
    if i is None:
        return link_table()[2][hub]
    ri, re_ = link_table()[4][hub]
    return float(ri[i]), float(re_[i])


def is_out(hub: str, ts_utc) -> bool:
    return ts_utc.astimezone(UTC) in link_table()[3][hub]
