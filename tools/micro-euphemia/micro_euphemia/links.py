"""Realised link caps and outage runs from JAO net positions; see research/15c-micro-euphemia.md."""

from __future__ import annotations

import gzip
import json
from datetime import datetime
from functools import lru_cache

import numpy as np

from .fbdata import EXTERNAL, EXTERNAL_LOSS, INTERNAL_LOSS, INTERNAL_PAIRS, RAW_JAO, UTC

ZERO_MW = 1.0                      # idle: |hub NP| < 1 MW
OUTAGE_QH = 96                     # idle >= 24 h = outage, if the price gap is outside the loss band
LINK_HUBS = tuple(EXTERNAL) + tuple(h for p in INTERNAL_PAIRS for h in p[:2])
WINDOW_QH = 7 * 96  # +-7 days
GAP_SHARE = 0.5  # idle run is an outage if >= this share has a price gap > l*max|p| + 1 EUR/MWh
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
        for i in range(n):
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
    if ts_utc is None:
        return link_table()[2][hub]
    i = _ts_index().get(ts_utc.astimezone(UTC))
    if i is None:
        return link_table()[2][hub]
    ri, re_ = link_table()[4][hub]
    return float(ri[i]), float(re_[i])


def is_out(hub: str, ts_utc) -> bool:
    return ts_utc.astimezone(UTC) in link_table()[3][hub]
