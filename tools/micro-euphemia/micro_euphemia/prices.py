"""Observed day-ahead prices (EUR/MWh) per QH for every zone the model needs.

Primary: data/micro-euphemia/prices_allzones.pqt (fetch_prices.py: Nord Pool data portal,
energy-charts outside its window): price_<sfx>_eur_mwh for se1..se4, no1..no5, fi, dk1, dk2,
de_lu, lt, pl, ee, nl.
Fallback for zones/QHs it lacks: data/market/prices.pqt (step 5: se2, se3, se4, dk1, dk2, de_lu,
lt, pl).  A zone without a price in either file is None (the dual fit skips it; an external
hub without a far-side price keeps its NP fixed).
"""

from __future__ import annotations

from datetime import datetime
from functools import lru_cache

import polars as pl

from .fbdata import ROOT, UTC

ALLZONES = ROOT / "data/micro-euphemia/prices_allzones.pqt"
STEP5 = ROOT / "data/market/prices.pqt"
SFX = ("se1", "se2", "se3", "se4", "no1", "no2", "no3", "no4", "no5", "fi", "dk1", "dk2",
       "de_lu", "lt", "pl", "ee", "nl")


def zone_sfx(zone: str) -> str:
    return zone.lower()


@lru_cache(maxsize=1)
def _table() -> dict[datetime, dict[str, float | None]]:
    frames = []
    if ALLZONES.exists():
        frames.append(pl.read_parquet(ALLZONES))
    frames.append(pl.read_parquet(STEP5))
    out: dict[datetime, dict[str, float | None]] = {}
    # later frames only fill gaps of earlier ones
    for df in frames:
        cols = [c for c in df.columns if c.startswith("price_") and c.endswith("_eur_mwh")]
        for r in df.select("ts_utc", *cols).iter_rows(named=True):
            ts = r["ts_utc"].astimezone(UTC)
            d = out.setdefault(ts, {})
            for c in cols:
                s = c[len("price_"):-len("_eur_mwh")]
                if d.get(s) is None and r[c] is not None:
                    d[s] = float(r[c])
    return out


def prices_at(ts_utc: datetime) -> dict[str, float | None]:
    d = _table().get(ts_utc.astimezone(UTC), {})
    return {s: d.get(s) for s in SFX}


def source_label() -> str:
    return "prices_allzones+step5" if ALLZONES.exists() else "step5_only(prices_allzones missing)"
