"""Step 3: wind at the refused parks, one row per QH -> data/weather/<slug>.pqt

Source: Open-Meteo historical-forecast API, model pinned to `ecmwf_ifs` (ECMWF IFS
HRES, ~9 km). Hourly wind speed at 100 m and 200 m (both vary independently in time,
unlike Open-Meteo's 80/120 m, which are a fixed profile scaled from 100 m). Hourly
instantaneous values are linearly interpolated to the midpoint of each QH.
See data/weather/README.md.

Parks: data/wind-parks/*.toml (slug, kind, location.lat/lon) if any exist, else the
rows of data/wind-parks/INDEX.md that have coordinates.

Re-running extends the period. Raw responses are cached per (month chunk, cell
selection, location) in data/raw/open-meteo/weather/. A cached entry is re-fetched until
it was fetched more than FINAL_AFTER_DAYS after its chunk ended, because recent hours are
still forecasts.

SE3 (step 15A): `--zone SE3` reads data/wind-parks-se3/*.toml (TOMLs only, no INDEX
fallback), caches raw responses in data/raw/open-meteo/weather-se3/ (the SE4 cache is never
touched), writes data/weather/<slug>.pqt (same schema) and data/weather/locations-se3.csv,
and refuses any slug that is also an SE4 park. Its period ends where the SE4 files end
(last ts_utc of the first park in data/weather/locations.csv, + 15 min), so both zones
cover the same QH. `--end-utc` overrides the exclusive end in either zone.

Usage: uv run --package fetch-weather fetch-weather [--no-fetch] [--zone SE3]
         [--end-utc 2026-12-15T23:00Z] [--parks-dir D --out-dir D --raw-dir D]   (dirs: tests)
"""

from __future__ import annotations

import json
import re
import sys
import time
import tomllib
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx
import numpy as np
import polars as pl

ROOT = Path(__file__).resolve().parents[2]
PARKS_DIR = ROOT / "data/wind-parks"
RAW = ROOT / "data/raw/open-meteo/weather"
OUT = ROOT / "data/weather"
SE4_WEATHER = ROOT / "data/weather"     # reference for the SE3 period and slug collisions
ZONE_DIRS = {"SE4": (PARKS_DIR, RAW, "locations.csv"),
             "SE3": (ROOT / "data/wind-parks-se3", ROOT / "data/raw/open-meteo/weather-se3",
                     "locations-se3.csv")}

CET = ZoneInfo("Europe/Stockholm")
UTC = timezone.utc
START = datetime(2026, 10, 1, tzinfo=CET).astimezone(UTC)       # 2026-09-30T22:00Z
END_EXCL = datetime(2027, 1, 1, tzinfo=CET).astimezone(UTC)     # 2026-12-31T23:00Z

API = "https://historical-forecast-api.open-meteo.com/v1/forecast"
MODEL = "ecmwf_ifs"
HEIGHTS = (100, 200)
SOURCE = f"open-meteo:historical-forecast:{MODEL}"
BATCH = 25                # locations per request
SLEEP_S = 2.0             # between requests
FINAL_AFTER_DAYS = 3      # chunk cache is final once its last day is this old
QH = timedelta(minutes=15)
MAX_PLAUSIBLE_M_S = 60.0

client = httpx.Client(timeout=120, headers={"User-Agent": "windvotes research (non-commercial)"})


@dataclass(frozen=True)
class Park:
    slug: str
    kind: str      # onshore | offshore
    lat: float
    lon: float

    @property
    def cell_selection(self) -> str:
        # Open-Meteo picks a grid cell; default "land" can put an offshore park on a
        # coastal land cell. Offshore -> "sea", onshore -> "land".
        return "sea" if self.kind == "offshore" else "land"

    @property
    def key(self) -> str:
        return f"{self.lat:.4f},{self.lon:.4f}"


# --------------------------------------------------------------------------- parks

def load_parks(index_fallback: bool = True) -> list[Park]:
    tomls = sorted(PARKS_DIR.glob("*.toml"))
    parks: list[Park] = []
    if not tomls and not index_fallback:
        sys.exit(f"no TOMLs in {PARKS_DIR}")
    if tomls:
        for p in tomls:
            d = tomllib.loads(p.read_text())
            loc = d.get("location", {})
            if "lat" not in loc or "lon" not in loc:
                print(f"skip {p.name}: no location.lat/lon", file=sys.stderr)
                continue
            parks.append(Park(d.get("slug", p.stem), d["kind"], float(loc["lat"]), float(loc["lon"])))
        print(f"parks: {len(parks)} from {len(tomls)} TOMLs")
        return parks
    # Fallback: INDEX.md main table rows "| # | `slug` | name | kind | kommun | län | lat, lon | ..."
    rows = 0
    for line in (PARKS_DIR / "INDEX.md").read_text().splitlines():
        m = re.match(r"^\|\s*\d+\s*\|\s*`([a-z0-9-]+)`\s*\|", line)
        if not m:
            continue
        rows += 1
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        kind, latlon = cols[3], cols[6]
        ll = re.fullmatch(r"(-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?)", latlon)
        if not ll:
            print(f"skip {m.group(1)}: no coordinates ({latlon!r})", file=sys.stderr)
            continue
        parks.append(Park(m.group(1), kind, float(ll.group(1)), float(ll.group(2))))
    print(f"parks: {len(parks)} with coordinates of {rows} INDEX.md rows (no TOMLs yet)")
    return parks


# --------------------------------------------------------------------------- period

def period_end() -> datetime:
    """Exclusive end: end of the latest CET day with a published day-ahead auction
    (tomorrow, CET), capped at the study period end."""
    tomorrow = datetime.now(CET).date() + timedelta(days=1)
    end_day = datetime.combine(tomorrow + timedelta(days=1), datetime.min.time(), CET)
    return min(end_day.astimezone(UTC), END_EXCL)


def se4_end() -> datetime:
    """Exclusive end of the SE4 weather files (SE3 must cover the same QH)."""
    slug = pl.read_csv(SE4_WEATHER / "locations.csv")["slug"][0]
    return pl.read_parquet(SE4_WEATHER / f"{slug}.pqt")["ts_utc"].max() + QH


def se4_slugs() -> set[str]:
    """Every slug the SE4 data uses: TOML stems, INDEX.md rows, SE4 weather locations."""
    out = {p.stem for p in ZONE_DIRS["SE4"][0].glob("*.toml")}
    for line in (ZONE_DIRS["SE4"][0] / "INDEX.md").read_text().splitlines():
        m = re.match(r"^\|\s*\d+\s*\|\s*`([a-z0-9-]+)`\s*\|", line)
        if m:
            out.add(m.group(1))
    return out | set(pl.read_csv(SE4_WEATHER / "locations.csv")["slug"].to_list())


def arg(name: str) -> str | None:
    if name not in sys.argv:
        return None
    i = sys.argv.index(name)
    if i + 1 >= len(sys.argv):
        sys.exit(f"{name} needs a value")
    return sys.argv[i + 1]


def chunks(first: date, last: date) -> list[tuple[date, date]]:
    """UTC-date chunks [a, b] inclusive, split at month boundaries (Sep 30 joins October)."""
    out, a = [], first
    while a <= last:
        nxt = date(a.year + (a.month == 12), a.month % 12 + 1, 1)
        if a.month == 9 and a.day == 30:          # the single UTC day before the study start
            nxt = date(a.year, 11, 1)
        b = min(nxt - timedelta(days=1), last)
        out.append((a, b))
        a = b + timedelta(days=1)
    return out


# --------------------------------------------------------------------------- fetch

def cache_path(a: date, b: date, cell: str) -> Path:
    return RAW / f"{MODEL}_{cell}_{a.isoformat()}_{b.isoformat()}.json"


def fetch(parks: list[Park], last_day: date, no_fetch: bool) -> dict[tuple, dict]:
    """Returns {(chunk_start, chunk_end, cell, key): open-meteo response for one location}."""
    RAW.mkdir(parents=True, exist_ok=True)
    out: dict[tuple, dict] = {}
    by_cell: dict[str, dict[str, Park]] = {}
    for p in parks:
        by_cell.setdefault(p.cell_selection, {})[p.key] = p
    for a, b in chunks(START.date(), last_day):
        for cell, locs in by_cell.items():
            path = cache_path(a, b, cell)
            cache = json.loads(path.read_text()) if path.exists() else {}
            if not no_fetch:
                # An entry is final only if it was *fetched* more than FINAL_AFTER_DAYS
                # after the chunk end; otherwise its last hours may be forecasts. (Judging
                # by today's date alone would freeze a chunk fetched before it ended.)
                cache = {k: x for k, x in cache.items()
                         if (datetime.fromisoformat(x["_request"]["fetched_utc"]).date() - b).days
                         > FINAL_AFTER_DAYS}
            missing = [k for k in locs if k not in cache]
            if missing and no_fetch:
                sys.exit(f"--no-fetch but {len(missing)} locations missing in {path.name}")
            for i in range(0, len(missing), BATCH):
                ks = missing[i:i + BATCH]
                params = {
                    "latitude": ",".join(k.split(",")[0] for k in ks),
                    "longitude": ",".join(k.split(",")[1] for k in ks),
                    "start_date": a.isoformat(), "end_date": b.isoformat(),
                    "hourly": ",".join(f"wind_speed_{h}m" for h in HEIGHTS),
                    "models": MODEL, "wind_speed_unit": "ms", "timezone": "GMT",
                    "cell_selection": cell,
                }
                time.sleep(SLEEP_S)
                r = client.get(API, params=params)
                r.raise_for_status()
                res = r.json()
                res = res if isinstance(res, list) else [res]
                if len(res) != len(ks):
                    sys.exit(f"expected {len(ks)} locations, got {len(res)}")
                for k, x in zip(ks, res):
                    x["_request"] = {"key": k, "cell_selection": cell, "start_date": a.isoformat(),
                                     "end_date": b.isoformat(), "fetched_utc": datetime.now(UTC).isoformat()}
                    cache[k] = x
                print(f"fetched {a}..{b} {cell}: {len(ks)} locations")
            path.write_text(json.dumps(cache))
            # drop superseded partial chunks with the same start
            for old in RAW.glob(f"{MODEL}_{cell}_{a.isoformat()}_*.json"):
                if old != path:
                    old.unlink()
            for k in locs:
                out[(a, b, cell, k)] = cache[k]
    return out


# --------------------------------------------------------------------------- build

def build_one(p: Park, raw: dict[tuple, dict], end: datetime) -> tuple[pl.DataFrame, dict]:
    parts = [v for (a, b, cell, k), v in sorted(raw.items(), key=lambda kv: kv[0][0])
             if cell == p.cell_selection and k == p.key]
    times, cols = [], {h: [] for h in HEIGHTS}
    for x in parts:
        h = x["hourly"]
        times += h["time"]
        for z in HEIGHTS:
            cols[z] += h[f"wind_speed_{z}m"]
    th = np.array([datetime.fromisoformat(t).replace(tzinfo=UTC).timestamp() for t in times])
    if len(th) != len(set(th)) or np.any(np.diff(th) != 3600):
        raise ValueError(f"{p.slug}: hourly series not contiguous")
    tq = np.arange(START.timestamp(), end.timestamp(), QH.total_seconds())
    mid = tq + QH.total_seconds() / 2
    if th[0] > mid[0] or th[-1] < mid[-1]:
        raise ValueError(f"{p.slug}: hourly data does not cover the QH midpoints")
    data = {"ts_utc": [datetime.fromtimestamp(t, UTC) for t in tq]}
    for z in HEIGHTS:
        v = np.array([np.nan if y is None else y for y in cols[z]], dtype=float)
        # only the two hours around each midpoint matter; any NaN there -> error
        i = np.searchsorted(th, mid, side="right") - 1
        bad = np.isnan(v[i]) | np.isnan(v[np.minimum(i + 1, len(v) - 1)])
        if bad.any():
            raise ValueError(f"{p.slug}: {bad.sum()} QH with missing {z} m input")
        data[f"wind_speed_{z}m_m_s"] = np.round(np.interp(mid, th, v), 3)
    df = pl.DataFrame(data).with_columns(
        pl.col("ts_utc").dt.cast_time_unit("us").dt.replace_time_zone("UTC"),
        *[pl.col(f"wind_speed_{z}m_m_s").cast(pl.Float32) for z in HEIGHTS],
        source=pl.lit(SOURCE),
    )
    x0 = parts[0]
    cells = {(round(x["latitude"], 4), round(x["longitude"], 4)) for x in parts}
    if len(cells) != 1:
        raise ValueError(f"{p.slug}: grid cell differs between month chunks: {cells}")
    meta = {"slug": p.slug, "kind": p.kind, "lat": p.lat, "lon": p.lon,
            "cell_selection": p.cell_selection, "grid_lat": round(x0["latitude"], 4),
            "grid_lon": round(x0["longitude"], 4), "point_elevation_m": x0.get("elevation")}
    return df, meta


def validate(df: pl.DataFrame, end: datetime, slug: str) -> None:
    n_expected = int((end - START) / QH)
    ts = df["ts_utc"]
    assert df.height == n_expected, f"{slug}: {df.height} rows, expected {n_expected}"
    assert ts.is_sorted() and ts.n_unique() == df.height, f"{slug}: ts not unique/sorted"
    assert (ts.diff().drop_nulls() == QH).all(), f"{slug}: gap in ts_utc"
    for z in HEIGHTS:
        c = df[f"wind_speed_{z}m_m_s"]
        assert c.null_count() == 0 and c.is_nan().sum() == 0, f"{slug}: nulls at {z} m"
        assert 0 <= c.min() and c.max() < MAX_PLAUSIBLE_M_S, f"{slug}: {z} m out of range"


def main() -> None:
    global PARKS_DIR, RAW, OUT
    no_fetch = "--no-fetch" in sys.argv
    zone = arg("--zone") or "SE4"
    if zone not in ZONE_DIRS:
        sys.exit(f"--zone must be one of {sorted(ZONE_DIRS)}")
    PARKS_DIR, RAW, locations = ZONE_DIRS[zone]
    PARKS_DIR = Path(arg("--parks-dir") or PARKS_DIR)
    RAW = Path(arg("--raw-dir") or RAW)
    OUT = Path(arg("--out-dir") or OUT)
    parks = load_parks(index_fallback=zone == "SE4")
    slugs = [p.slug for p in parks]
    if len(slugs) != len(set(slugs)):
        sys.exit("duplicate slugs")
    if zone != "SE4" and (clash := sorted(set(slugs) & se4_slugs())):
        sys.exit(f"{zone} slugs also used by SE4 parks (would overwrite their weather): {clash}")
    end_arg = arg("--end-utc")
    if end_arg:
        end = datetime.fromisoformat(end_arg).astimezone(UTC)
    else:
        end = period_end() if zone == "SE4" else se4_end()
    last_day = (end - timedelta(minutes=1)).date()   # UTC date holding the last needed hour
    print(f"period {START.isoformat()} .. {end.isoformat()} (excl), {int((end - START) / QH)} QH")
    raw = fetch(parks, last_day, no_fetch)
    OUT.mkdir(parents=True, exist_ok=True)
    metas = []
    for p in parks:
        df, meta = build_one(p, raw, end)
        validate(df, end, p.slug)
        df.write_parquet(OUT / f"{p.slug}.pqt")
        meta.update({f"mean_{z}m_m_s": round(float(df[f"wind_speed_{z}m_m_s"].mean()), 2) for z in HEIGHTS})
        metas.append(meta)
    pl.DataFrame(metas).write_csv(OUT / locations)
    shown = OUT.relative_to(ROOT) if OUT.is_relative_to(ROOT) else OUT
    print(f"wrote {len(parks)} files to {shown}/ + {locations}")


if __name__ == "__main__":
    main()
