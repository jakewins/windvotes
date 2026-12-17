"""Observed day-ahead prices (EUR/MWh) per QH: prices_allzones.pqt, gaps filled from data/market/prices.pqt."""

from __future__ import annotations

from datetime import datetime
from functools import lru_cache

import polars as pl

from .fbdata import ROOT, UTC

ALLZONES = ROOT / "data/micro-euphemia/prices_allzones.pqt"
STEP5 = ROOT / "data/market/prices.pqt"
SFX = ("se1", "se2", "se3", "se4", "no1", "no2", "no3", "no4", "no5", "fi", "dk1", "dk2",
       "de_lu", "lt", "pl", "ee", "nl")


@lru_cache(maxsize=1)
def _table() -> dict[datetime, dict[str, float | None]]:
    frames = []
    if ALLZONES.exists():
        frames.append(pl.read_parquet(ALLZONES))
    frames.append(pl.read_parquet(STEP5))
    out: dict[datetime, dict[str, float | None]] = {}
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
