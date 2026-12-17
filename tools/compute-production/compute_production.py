"""Step 4: counterfactual production of the refused SE4 parks -> data/vetoed-production.pqt

One row per (park, QH): ts_utc, slug, production_mw (float32). All parks, counted or
not (step 6 filters on overlap.counted and in_scope).

Model, per park and QH (see data/vetoed-production.README.md for sources):
  1. hub-height wind from the Open-Meteo IFS 100 m / 200 m pair (data/weather/<slug>.pqt):
     hub_speed(); central = fixed shear exponent, per-QH exponent as sensitivity.
  2. a published reference power curve, per unit of rated power: onshore NREL 2023
     "Bespoke" 6 MW / 170 m, offshore IEA 15 MW / 240 m (github.com/NREL/turbine-models),
     smoothed into a wind-farm curve by a Gaussian with sigma = k (0.6 + 0.2 v)
     (Staffell & Pfenninger 2016 / Renewables.ninja), k calibrated.
  3. x nameplate x (1 - loss); loss prior from NREL Cost of Wind Energy Review 2024
     edition, times one global level factor calibrated against Nord Pool SE4 actual wind.

Validation (always run): the same model applied to the *built* SE4 fleet (Vindbrukskollen
turbines with status "Uppförd" in ELID SE4, with their own hub heights and a curve picked
by specific power, plus Lillgrund and Kårehamn offshore), compared with Nord Pool SE4
actual wind production (data/market/se4_prodcons.pqt).

Capacity: data/wind-parks/*.toml (capacity.nameplate_mw, capacity.hub_height_m, kind,
overlap.counted, slug). Until those exist: PROVISIONAL fallback from INDEX.md.

SE3 (step 15A): `--zone SE3` uses data/wind-parks-se3/*.toml (TOML only, no INDEX
fallback; counted = overlap.counted and in_scope), the same weather folder, and the SAME
physics and parameters (no recalibration). Outputs data/vetoed-production-se3{.pqt,
-parks.csv,-validation.csv}. Its validation is out-of-sample: the SE4-calibrated model on
the built SE3 fleet (Vindbrukskollen "Uppförd", ELID SE3) against eSett SE3 actual wind
(data/market-history/se_zones_q4_2026.pqt). `--validate-only` stops after the validation.

Usage: uv run --package compute-production compute-production [--no-fetch] [--zone SE3]
         [--validate-only]
"""

from __future__ import annotations

import csv
import json
import math
import re
import sqlite3
import sys
import time
import tomllib
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import httpx
import numpy as np
import polars as pl
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]
PARKS_DIR = ROOT / "data/wind-parks"
WEATHER = ROOT / "data/weather"
CURVES = ROOT / "data/raw/nrel-turbine-models"
VBK = ROOT / "data/raw/vindbrukskollen"
RAW_OM = ROOT / "data/raw/open-meteo/se4-fleet"
ACTUALS = ROOT / "data/market/se4_prodcons.pqt"
OUT = ROOT / "data/vetoed-production.pqt"
OUT_PARKS = ROOT / "data/vetoed-production-parks.csv"
OUT_VALID = ROOT / "data/vetoed-production-validation.csv"

UTC = timezone.utc
QH = timedelta(minutes=15)

# --------------------------------------------------------------------------- parameters
# Reference curves (NREL turbine-models, BSD-3). Specific power: 264 and 332 W/m2.
CURVE = {"onshore": "2023NREL_Bespoke_6MW_170", "offshore": "IEA_Reference_15MW_240"}
# Default hub heights when the TOML has none. Onshore: modern Swedish permits are for
# ~250-290 m tip height (hub ~160-170 m with a 160-170 m rotor). Offshore: IEA 15 MW hub.
DEFAULT_HUB_M = {"onshore": 160.0, "offshore": 150.0}
# Total system losses (wake, availability, electrical, environmental) from NREL Cost of
# Wind Energy Review 2024 Edition: land-based reference plant 18.8 %, fixed-bottom
# offshore 15.5 %.
LOSS_PRIOR = {"onshore": 0.188, "offshore": 0.155}
# Wind-farm smoothing (Staffell & Pfenninger 2016, after Norgaard & Holttinen 2004):
# sigma(v) = SMOOTH_SCALE * (0.6 + 0.2 v) m/s. SMOOTH_SCALE calibrated (see README).
SMOOTH_SIGMA0, SMOOTH_SIGMA_K = 0.6, 0.2
# Shear (research/review-3-weather.md): "per_qh" = per-QH exponent from the IFS 100/200 m
# pair, unclamped inside 100-200 m, clipped to [0, 0.3] only when extrapolating;
# "fixed" = constant exponent by kind.
ALPHA_EXTRAP_MIN, ALPHA_EXTRAP_MAX = 0.0, 0.3
ALPHA_FIXED = {"onshore": 0.14, "offshore": 0.08}
# Central case, calibrated 2026-12-13 against Nord Pool SE4 actual wind, 768 QH
# (data/vetoed-production-validation.csv): fixed shear, smoothing x0.75, and one global
# level factor on (1 - LOSS_PRIOR). LEVEL_CAL is the least-squares fit for that shear /
# smoothing; it is conservative (it assumes the ~730 MW of SE4 capacity missing from
# Vindbrukskollen performs like the modelled fleet).
SHEAR_MODE = "fixed"
SMOOTH_SCALE = 0.75
LEVEL_CAL = 0.854
# Sensitivities written to data/vetoed-production-parks.csv (cf_<name>):
# "per_qh_alpha": per-QH IFS shear with its own
# best smoothing and fitted level; "uncalibrated": per-QH shear, Renewables.ninja
# smoothing, NREL losses only (an upper case).
# "wind_scaled": the Renewables.ninja-style alternative calibration - keep NREL losses
# and scale hub wind by 0.9 (fits as well; allows higher peaks).
# "offshore_nrel_loss" (added in the step-4 review): central for onshore, but offshore keeps
# the NREL 15.5 % loss without the onshore-derived level factor. Out-of-sample, the model
# with the NREL offshore loss still underpredicts DK2 offshore actuals by ~5-10 % over
# Oct 1-Dec 13 2026 (research/review-4-production.md). It equals central offshore
# production x (1-0.155)/((1-0.155)*LEVEL_CAL) = x 1/LEVEL_CAL.
# (shear, smoothing scale, level factor (float, or dict by kind), wind-speed factor)
SENSITIVITIES = {"per_qh_alpha": ("per_qh", 0.5, 0.813, 1.0),
                 "wind_scaled": ("per_qh", 1.0, 1.0, 0.9),
                 "uncalibrated": ("per_qh", 1.0, 1.0, 1.0),
                 "offshore_nrel_loss": ("fixed", SMOOTH_SCALE, {"onshore": LEVEL_CAL, "offshore": 1.0}, 1.0)}

# Installed SE4 wind, in operation end of 2025: Green Power Sweden, "Kvartalsstatistik,
# fjärde kvartalet 2025" (2026-02-19), chart "Fördelning av vindkraft per elområde":
# SE4 2 687 MW in operation, 0 under construction.
SE4_INSTALLED_MW = 2687.0
# Installed SE3 wind, in operation end of Q1 2026 (latest per-zone figure found): Green
# Power Sweden, "Kvartalsstatistik, Första kvartalet 2026" (2026-06-02), chart "Fördelning
# av vindkraft per elområde, Installerad effekt samt vindkraftsprojekt under byggnation, i
# MW": SE3 4 721 MW "I drift", 356 MW "Under byggnation" (https://mb.cision.com/Main/155/
# 4355787/4125315.pdf, accessed 2026-12-17). End of 2025 (Q4 2025 report): 4 555 MW.
SE3_INSTALLED_MW = 4721.0
# Production cases of tools/simulate-parks-built (PRODUCTION_CASES), written to the SE3
# parks CSV as cf_case_<name> = cf x multiplier by kind.
PRODUCTION_CASES = {"low": {"onshore": 0.92, "offshore": 1.0},
                    "central": {"onshore": 1.0, "offshore": 1.171},
                    "high": {"onshore": 1.15, "offshore": 1.25}}

# --------------------------------------------------------------------------- physics


def hub_speed(v100: np.ndarray, v200: np.ndarray, hub_m: float, kind: str,
              mode: str | None = None) -> np.ndarray:
    """Wind at hub height from IFS 100 m and 200 m. The one place to change shear.

    per_qh: alpha = ln(v200/v100)/ln 2 per QH. For 100 <= hub <= 200 m,
      v100*(hub/100)^alpha is an interpolation (between v100 and v200), no clamp.
      Outside, extrapolate with alpha clipped to [0, 0.3], from v100 below 100 m and
      from v200 above 200 m.
    fixed: v100*(hub/100)^ALPHA_FIXED[kind]."""
    mode = mode or SHEAR_MODE
    if mode == "fixed":
        return v100 * (hub_m / 100.0) ** ALPHA_FIXED[kind]
    eps = 0.05
    alpha = np.log(np.maximum(v200, eps) / np.maximum(v100, eps)) / math.log(2.0)
    if 100.0 <= hub_m <= 200.0:
        return v100 * (hub_m / 100.0) ** alpha
    a = np.clip(alpha, ALPHA_EXTRAP_MIN, ALPHA_EXTRAP_MAX)
    return v100 * (hub_m / 100.0) ** a if hub_m < 100.0 else v200 * (hub_m / 200.0) ** a


V = np.round(np.arange(0.0, 40.0001, 0.05), 4)   # speed grid for curves, m/s


@dataclass(frozen=True)
class Curve:
    name: str
    rated_kw: float
    rotor_m: float
    pu: np.ndarray          # per-unit power on V, unsmoothed

    @property
    def specific_power(self) -> float:
        return self.rated_kw * 1e3 / (math.pi * self.rotor_m ** 2 / 4)


def load_curve(name: str) -> Curve:
    spec = {}
    for line in (CURVES / f"{name}.yaml").read_text().splitlines():
        m = re.match(r"^(\w+):\s*([^#]*)", line)
        if m:
            spec[m.group(1)] = m.group(2).strip()
    rows = list(csv.reader((CURVES / f"{name}.csv").open()))
    hdr = rows[0]
    iv, ip = hdr.index("Wind Speed [m/s]"), hdr.index("Power [kW]")
    pts = sorted((float(r[iv]), max(0.0, float(r[ip]))) for r in rows[1:] if r and r[iv])
    v, p = np.array([x[0] for x in pts]), np.array([x[1] for x in pts])
    rated = float(spec["rated_power"])
    # Below the first point: 0. Beyond the last point: hold to 25 m/s (all curves are
    # pitch-regulated with cut-out 25 m/s), 0 above.
    pu = np.interp(V, v, p / rated, left=0.0, right=float(p[-1] / rated))
    pu[V > max(25.0, v[-1])] = 0.0
    return Curve(name, rated, float(spec["rotor_diameter"]), np.clip(pu, 0.0, 1.0))


def smooth(pu: np.ndarray, scale: float = SMOOTH_SCALE) -> np.ndarray:
    """Wind-farm power curve: Gaussian convolution with sigma(v) = scale*(0.6 + 0.2 v)."""
    if scale <= 0:
        return pu
    sig = scale * (SMOOTH_SIGMA0 + SMOOTH_SIGMA_K * V)
    w = np.exp(-0.5 * ((V[None, :] - V[:, None]) / sig[:, None]) ** 2)
    w /= w.sum(axis=1, keepdims=True)
    return w @ pu


def power_pu(v_hub: np.ndarray, pu_smooth: np.ndarray) -> np.ndarray:
    return np.interp(v_hub, V, pu_smooth)


# --------------------------------------------------------------------------- parks

@dataclass
class Park:
    slug: str
    kind: str
    nameplate_mw: float
    hub_m: float
    counted: bool | None
    basis: str            # "toml" or "PROVISIONAL index: ..."


def _num(s: str) -> float | None:
    m = re.match(r"^\s*(\d+(?:\.\d+)?)", s)
    return float(m.group(1)) if m else None


def load_parks(z: Zone) -> list[Park]:
    """TOML where one exists, INDEX.md fallback (PROVISIONAL) for every other INDEX slug.
    Review fix: previously the existence of *any* TOML switched off the INDEX fallback, so a
    partly finished step 2b silently dropped every park without a TOML.
    SE3: TOMLs only. Both zones: in_scope = false parks are written with counted = false (the
    rule tools/simulate-parks-built applies when it reads the TOMLs)."""
    parks: list[Park] = []
    for p in sorted(z.parks_dir.glob("*.toml")):
        d = tomllib.loads(p.read_text())
        cap = d.get("capacity", {})
        if "nameplate_mw" not in cap:
            sys.exit(f"{p.name}: no capacity.nameplate_mw")
        kind = d["kind"]
        # both zones: in_scope = false (lead decision) is never counted (SE4 too since 2026-12-17;
        # before, the SE4 CSV still marked liasjon/taggen/... counted, review-final-2 minor #3)
        counted = bool(d.get("overlap", {}).get("counted", True)) and d.get("in_scope", True)
        parks.append(Park(d.get("slug", p.stem), kind, float(cap["nameplate_mw"]),
                          float(cap.get("hub_height_m", DEFAULT_HUB_M[kind])), counted, "toml"))
    if not z.index_fallback:
        # review fix: an SE3 slug equal to an SE4 slug would silently read the SE4 park's weather
        se4 = {p.stem for p in PARKS_DIR.glob("*.toml")}
        if clash := sorted(p.slug for p in parks if p.slug in se4):
            sys.exit(f"{z.name} slugs also used by SE4 parks: {clash}")
        return parks
    have = {p.slug for p in parks}
    for p in _index_parks():
        if p.slug not in have:
            parks.append(p)
    return parks


def _index_parks() -> list[Park]:
    parks: list[Park] = []
    # PROVISIONAL fallback: INDEX.md main table (columns looked up by header). Nameplate =
    # "MW (as applied)" if it starts with a number, else turbines x 6 MW (onshore) /
    # x 15 MW (offshore). counted = INDEX "counted" column (yes/no).
    hdr: list[str] | None = None
    for line in (PARKS_DIR / "INDEX.md").read_text().splitlines():
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if cols[:2] == ["#", "slug"]:
            hdr = cols
            continue
        m = re.match(r"^\|\s*\d+\s*\|\s*`([a-z0-9-]+)`\s*\|", line)
        if not m or hdr is None or len(cols) != len(hdr):
            continue
        r = dict(zip(hdr, cols))
        slug, kind = m.group(1), r["kind"]
        turbines, mw = _num(r["turbines"]), _num(r["MW (as applied)"])
        if mw is not None:
            np_mw, basis = mw, f"PROVISIONAL index MW column ({r['MW (as applied)'][:40]})"
        elif turbines is not None:
            per = 6.0 if kind == "onshore" else 15.0
            np_mw, basis = turbines * per, f"PROVISIONAL {turbines:.0f} turbines x {per:g} MW"
        else:
            print(f"skip {slug}: no MW and no turbine count", file=sys.stderr)
            continue
        counted = {"yes": True, "no": False}.get(r.get("counted", "").lower())
        parks.append(Park(slug, kind, np_mw, DEFAULT_HUB_M[kind], counted, basis))
    return parks


def park_production(p: Park, pu_s: dict[str, np.ndarray], loss: dict[str, float],
                    mode: str | None = None, ws: float = 1.0) -> pl.DataFrame:
    w = pl.read_parquet(WEATHER / f"{p.slug}.pqt")
    vh = hub_speed(w["wind_speed_100m_m_s"].to_numpy().astype(float),
                   w["wind_speed_200m_m_s"].to_numpy().astype(float), p.hub_m, p.kind, mode) * ws
    mw = p.nameplate_mw * (1.0 - loss[p.kind]) * power_pu(vh, pu_s[p.kind])
    return pl.DataFrame({"ts_utc": w["ts_utc"], "slug": p.slug,
                         "production_mw": mw.astype(np.float32)})


# --------------------------------------------------------------------------- SE4 fleet

def sweref99tm_to_wgs84(n: np.ndarray, e: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Inverse Gauss-Krüger, SWEREF 99 TM (GRS80, lon0 15E, k0 0.9996, FE 500 km)."""
    a, f = 6378137.0, 1 / 298.257222101
    lon0, k0, fn, fe = math.radians(15.0), 0.9996, 0.0, 500000.0
    e2 = f * (2 - f)
    nn = f / (2 - f)
    a_r = a / (1 + nn) * (1 + nn ** 2 / 4 + nn ** 4 / 64)
    d1 = nn / 2 - 2 * nn ** 2 / 3 + 37 * nn ** 3 / 96 - nn ** 4 / 360
    d2 = nn ** 2 / 48 + nn ** 3 / 15 - 437 * nn ** 4 / 1440
    d3 = 17 * nn ** 3 / 480 - 37 * nn ** 4 / 840
    d4 = 4397 * nn ** 4 / 161280
    xi = (n - fn) / (k0 * a_r)
    eta = (e - fe) / (k0 * a_r)
    xp = xi - sum(d * np.sin(2 * j * xi) * np.cosh(2 * j * eta) for j, d in enumerate((d1, d2, d3, d4), 1))
    ep = eta - sum(d * np.cos(2 * j * xi) * np.sinh(2 * j * eta) for j, d in enumerate((d1, d2, d3, d4), 1))
    phi_s = np.arcsin(np.sin(xp) / np.cosh(ep))
    dl = np.arctan(np.sinh(ep) / np.cos(xp))
    A = e2
    B = (5 * e2 ** 2 - e2 ** 3) / 6
    C = (104 * e2 ** 3 - 45 * e2 ** 4) / 120
    D = 1237 * e2 ** 4 / 1260
    s = np.sin(phi_s)
    phi = phi_s + s * np.cos(phi_s) * (A + B * s ** 2 + C * s ** 4 + D * s ** 6)
    return np.degrees(phi), np.degrees(lon0 + dl)


# Small library for the *existing* fleet: each built turbine gets the curve with the
# nearest specific power (W/m2). All from NREL turbine-models.
FLEET_LIBRARY = ["VestasV47_660kW_47", "VestasV82_1.65MW_82", "DOE_GE_1.5MW_77",
                 "2017COE_Market_Average_2.3MW_113", "IEA_Reference_3.4MW_130",
                 "2023NREL_Bespoke_6MW_170", "BAR_HighSP_5.0MW_134.9", "NREL_Reference_5MW_126"]

# Built SE4 offshore parks missing from Vindbrukskollen (land-based register).
# Lillgrund: 48 x Siemens SWT-2.3-93, hub 65 m, Öresund (Vattenfall). Kårehamn: 16 x
# Vestas V112-3.0, hub 80 m, off NE Öland (E.ON/RWE). Positions approximate (+-3 km).
FLEET_OFFSHORE = [  # name, lat, lon, n, rated MW, rotor m, hub m
    ("Lillgrund", 55.51, 12.78, 48, 2.3, 93.0, 65.0),
    ("Kårehamn", 56.97, 17.02, 16, 3.0, 112.0, 80.0),
]


@dataclass(frozen=True)
class Zone:
    name: str
    parks_dir: Path
    index_fallback: bool       # SE4 only: INDEX.md rows without a TOML (PROVISIONAL)
    raw_om: Path               # fleet weather cache
    actuals: Path
    actual_col: str
    actual_label: str
    installed_mw: float
    offshore: list             # built offshore parks missing from VBK (as FLEET_OFFSHORE)
    out: Path
    out_parks: Path
    out_valid: Path
    readme: str


ZONES = {
    "SE4": Zone("SE4", PARKS_DIR, True, RAW_OM, ACTUALS, "prod_wind_mw", "Nord Pool SE4 actual wind",
                SE4_INSTALLED_MW, FLEET_OFFSHORE, OUT, OUT_PARKS, OUT_VALID,
                "data/vetoed-production.README.md"),
    # SE3: no built offshore park is missing from VBK except Bockstigen (Gotland, ~2.75-3.3 MW,
    # hub height unknown, sources disagree; left out, 0.06 % of the fleet). Vindpark Vänern
    # (Gässlingegrund, 10 x 3 MW, lake) is in VBK and is modelled like the rest (land cell).
    "SE3": Zone("SE3", ROOT / "data/wind-parks-se3", False, ROOT / "data/raw/open-meteo/se3-fleet",
                ROOT / "data/market-history/se_zones_q4_2026.pqt", "se3_wind_mw", "eSett SE3 actual wind",
                SE3_INSTALLED_MW, [], ROOT / "data/vetoed-production-se3.pqt",
                ROOT / "data/vetoed-production-se3-parks.csv", ROOT / "data/vetoed-production-se3-validation.csv",
                "data/vetoed-production-se3.README.md"),
}


def load_fleet(z: Zone) -> pl.DataFrame:
    """Built turbines of the zone: one row per turbine with lat, lon, hub_m, rated_mw, rotor_m, cell."""
    con = sqlite3.connect(VBK / "verk/ext_foms_val.VBK_miljotillstand_vindkraftverk.gpkg")
    con.execute(f"attach '{VBK / 'omr/ext_foms_val.VBK_miljotillstand_projektomrade.gpkg'}' as o")
    rows = con.execute("""
        select v.TIV_ID, v.PROJNAMN, v.Y_KOORD, v.X_KOORD, v.NAVHOJD, v.ROTDIAMETER, v.INST_EFFEKT_TOT,
               v.TOTALHOJD, v.MODELL
        from ext_foms_val_VBK_miljotillstand_vindkraftverk v
        join o.ext_foms_val_VBK_miljotillstand_projektomrade p
          on substr(v.TIV_ID, 1, instr(v.TIV_ID, '-') - 1) = p.TIO_ID
        where v.STATUS = 'Uppförd' and p.ELID = ?""", (z.name,)).fetchall()
    rows = [_fill_hub_rotor(r) for r in rows]
    df = pl.DataFrame([r[:7] for r in rows if r[4] is not None and r[5] is not None],
                      schema=["tiv_id", "project", "n", "e", "hub_m", "rotor_m", "rated_mw"], orient="row")
    if len(df) < len(rows):
        print(f"note: dropped {len(rows) - len(df)} built {z.name} turbines without hub height or rotor")
    lat, lon = sweref99tm_to_wgs84(df["n"].to_numpy(), df["e"].to_numpy())
    df = df.with_columns(lat=pl.Series(lat), lon=pl.Series(lon), cell=pl.lit("land")).drop("n", "e")
    if z.offshore:
        off = pl.DataFrame([{"tiv_id": f"{nm}-{i}", "project": nm, "hub_m": h, "rotor_m": d, "rated_mw": mw,
                             "lat": la, "lon": lo, "cell": "sea"}
                            for nm, la, lo, k, mw, d, h in z.offshore for i in range(k)])
        df = pl.concat([df, off.select(df.columns)], how="vertical_relaxed")
    # IFS grid ~9 km: group turbines into ~0.1 deg x 0.15 deg boxes, one weather point each
    df = df.with_columns(box=pl.format("{}:{}:{}", pl.col("cell"), (pl.col("lat") / 0.1).round(0),
                                       (pl.col("lon") / 0.15).round(0)))
    return df


def _fill_hub_rotor(r: tuple) -> tuple:
    """VBK rows missing NAVHOJD/ROTDIAMETER (none in SE4; 5 in SE3, Lebo SG-6,6-155): rotor from
    the model name's trailing number, hub = TOTALHOJD - rotor/2."""
    tiv, proj, n, e, hub, rotor, mw, tip, model = r
    if rotor is None and model:
        m = re.search(r"-(\d{2,3})$", model.strip())
        rotor = float(m.group(1)) if m else None
    if hub is None and tip is not None and rotor is not None:
        hub = round(float(tip) - rotor / 2)
    return tiv, proj, n, e, hub, rotor, mw, tip, model


def fleet_points(fleet: pl.DataFrame) -> dict[str, tuple[float, float, str]]:
    g = fleet.group_by("box").agg((pl.col("lat") * pl.col("rated_mw")).sum() / pl.col("rated_mw").sum(),
                                  (pl.col("lon") * pl.col("rated_mw")).sum() / pl.col("rated_mw").sum(),
                                  pl.col("cell").first())
    return {r["box"]: (round(r["lat"], 4), round(r["lon"], 4), r["cell"]) for r in g.iter_rows(named=True)}


# --------------------------------------------------------------------------- fleet weather

API = "https://historical-forecast-api.open-meteo.com/v1/forecast"
MODEL = "ecmwf_ifs"   # same as data/weather (step 3)
FINAL_AFTER_DAYS = 3  # a cached fleet point is final once fetched this long after the period end
client = httpx.Client(timeout=120, headers={"User-Agent": "windvotes research (non-commercial)"})


def fetch_fleet_weather(points: dict[str, tuple[float, float, str]], first: date, last: date,
                        no_fetch: bool, raw_om: Path = RAW_OM) -> dict[str, dict]:
    """Hourly 100/200 m IFS wind for each fleet point over [first, last] (UTC dates).
    One cache file per (period, cell); keyed by 'lat,lon'."""
    raw_om.mkdir(parents=True, exist_ok=True)
    out: dict[str, dict] = {}
    final_now = (datetime.now(UTC).date() - last).days > FINAL_AFTER_DAYS

    def is_final(x: dict) -> bool:
        # Review fix (as in step 3): an entry is final only if it was *fetched* more than
        # FINAL_AFTER_DAYS after `last`; otherwise its tail hours are forecasts and it is
        # refetched. Entries without _fetched_utc (older caches) count as not final.
        f = x.get("_fetched_utc")
        return f is not None and (datetime.fromisoformat(f).date() - last).days > FINAL_AFTER_DAYS

    for cell in ("land", "sea"):
        keys = {f"{la:.4f},{lo:.4f}": b for b, (la, lo, c) in points.items() if c == cell}
        path = raw_om / f"{MODEL}_{cell}_{first}_{last}.json"
        cache = json.loads(path.read_text()) if path.exists() else {}
        absent = [k for k in keys if k not in cache]
        stale = [k for k in keys if k in cache and not is_final(cache[k])]
        if absent and no_fetch:
            sys.exit(f"--no-fetch but {len(absent)} fleet points missing in {path.name}")
        if no_fetch:
            if stale:
                print(f"note: --no-fetch, {len(stale)} cached fleet points in {path.name} may hold forecast hours")
            missing = []
        else:
            missing = absent + stale
        if missing and not final_now:
            print(f"note: {path.name} includes recent (forecast) hours")
        for i in range(0, len(missing), 25):
            ks = missing[i:i + 25]
            time.sleep(2.0)
            r = client.get(API, params={
                "latitude": ",".join(k.split(",")[0] for k in ks),
                "longitude": ",".join(k.split(",")[1] for k in ks),
                "start_date": first.isoformat(), "end_date": last.isoformat(),
                "hourly": "wind_speed_100m,wind_speed_200m", "models": MODEL,
                "wind_speed_unit": "ms", "timezone": "GMT", "cell_selection": cell})
            r.raise_for_status()
            res = r.json()
            res = res if isinstance(res, list) else [res]
            assert len(res) == len(ks)
            for k, x in zip(ks, res):
                x["_fetched_utc"] = datetime.now(UTC).isoformat()
                cache[k] = x
            print(f"fetched fleet {cell} {first}..{last}: {len(ks)} points")
            path.write_text(json.dumps(cache))
        for k, b in keys.items():
            out[b] = cache[k]
    return out


def hourly_to_qh(x: dict, tq: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Linear interpolation of hourly instantaneous values to QH midpoints (as step 3)."""
    h = x["hourly"]
    th = np.array([datetime.fromisoformat(t).replace(tzinfo=UTC).timestamp() for t in h["time"]])
    mid = tq + 450.0
    res = []
    for z in ("wind_speed_100m", "wind_speed_200m"):
        v = np.array([np.nan if y is None else y for y in h[z]], dtype=float)
        ok = ~np.isnan(v)
        res.append(np.interp(mid, th[ok], v[ok]))
    return res[0], res[1]


# --------------------------------------------------------------------------- validation

def fleet_gross_cf(fleet: pl.DataFrame, wx: dict[str, dict], tq: np.ndarray,
                   curves: dict[str, Curve], scale: float, mode: str, ws: float = 1.0):
    """Lossless fleet capacity factor per QH (sum of turbine MW / fleet MW)."""
    sp = {n: c.specific_power for n, c in curves.items()}
    pu_s = {n: smooth(c.pu, scale) for n, c in curves.items()}
    fleet = fleet.with_columns(
        curve=pl.Series([min(sp, key=lambda n: abs(sp[n] - s)) for s in
                         (fleet["rated_mw"] * 1e6 / (math.pi * fleet["rotor_m"] ** 2 / 4)).to_list()]))
    g = fleet.group_by("box", "hub_m", "curve", "cell").agg(pl.col("rated_mw").sum())
    tot = np.zeros(len(tq))
    for r in g.iter_rows(named=True):
        v100, v200 = _qh_cache(wx, r["box"], tq)
        kind = "offshore" if r["cell"] == "sea" else "onshore"
        tot += r["rated_mw"] * power_pu(ws * hub_speed(v100, v200, float(r["hub_m"]), kind, mode),
                                        pu_s[r["curve"]])
    return tot / fleet["rated_mw"].sum(), fleet


_QH: dict[str, tuple[np.ndarray, np.ndarray]] = {}


def _qh_cache(wx: dict[str, dict], box: str, tq: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    if box not in _QH:
        _QH[box] = hourly_to_qh(wx[box], tq)
    return _QH[box]


def stats(model_cf: np.ndarray, actual_cf: np.ndarray, installed_mw: float = SE4_INSTALLED_MW) -> dict:
    d = model_cf - actual_cf
    return {"r": float(np.corrcoef(model_cf, actual_cf)[0, 1]), "model_cf": float(model_cf.mean()),
            "actual_cf": float(actual_cf.mean()), "bias_cf": float(d.mean()),
            "rmse_cf": float(np.sqrt((d ** 2).mean())),
            "model_p95_cf": float(np.percentile(model_cf, 95)), "actual_p95_cf": float(np.percentile(actual_cf, 95)),
            "bias_mw": float(d.mean() * installed_mw),
            "rmse_mw": float(np.sqrt((d ** 2).mean()) * installed_mw)}


def validate(no_fetch: bool, start: datetime, end: datetime, z: Zone = ZONES["SE4"]) -> dict:
    fleet = load_fleet(z)
    pts = fleet_points(fleet)
    extra = "".join(f" + {nm}" for nm, *_ in z.offshore)
    print(f"{z.name} fleet: {fleet.height} turbines, {fleet['rated_mw'].sum():.0f} MW "
          f"(VBK built{extra}), {len(pts)} weather points; "
          f"reference installed {z.installed_mw:.0f} MW")
    wx = fetch_fleet_weather(pts, start.date(), (end - timedelta(minutes=1)).date(), no_fetch, z.raw_om)
    tq_all = np.arange(start.timestamp(), end.timestamp(), 900.0)
    act = pl.read_parquet(z.actuals).select("ts_utc", z.actual_col).drop_nulls()
    act = act.filter((pl.col("ts_utc") >= start) & (pl.col("ts_utc") < end))
    ta = np.array([t.timestamp() for t in act["ts_utc"].to_list()])
    idx = np.searchsorted(tq_all, ta)
    assert np.all(tq_all[idx] == ta)
    actual_cf = act[z.actual_col].to_numpy() / z.installed_mw
    curves = {n: load_curve(n) for n in FLEET_LIBRARY}
    sea_mw = fleet.filter(pl.col("cell") == "sea")["rated_mw"].sum()
    fleet_loss = float(sea_mw / fleet["rated_mw"].sum())   # offshore share of fleet MW
    prior_loss = (1 - fleet_loss) * LOSS_PRIOR["onshore"] + fleet_loss * LOSS_PRIOR["offshore"]
    rows, best = [], None
    hubs = fleet["hub_m"].to_numpy()
    w_mw = fleet["rated_mw"].to_numpy()
    print(f"fleet hub heights: <100 m {w_mw[hubs < 100].sum():.0f} MW, 100-200 m "
          f"{w_mw[hubs >= 100].sum():.0f} MW; MW-weighted mean {np.average(hubs, weights=w_mw):.0f} m")
    grid = [(m, sc, 1.0) for m in ("per_qh", "fixed") for sc in (0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5)]
    grid += [("per_qh", 1.0, ws) for ws in (0.95, 0.9, 0.85)] + [("fixed", 1.0, ws) for ws in (0.95, 0.92, 0.9)]
    for mode, scale, ws in grid:
        g_all, fl = fleet_gross_cf(fleet, wx, tq_all, curves, scale, mode, ws)
        g = g_all[idx]
        k = float((g * actual_cf).sum() / (g * g).sum())     # least-squares (1 - loss)
        levels = [("prior_loss", 1 - prior_loss), ("fitted_loss", k)]
        if z.name != "SE4":   # out of sample: the SE4-calibrated level, as used for the parks
            levels.append(("se4_cal", (1 - prior_loss) * LEVEL_CAL))
        for label, kk in levels:
            s = stats(kk * g, actual_cf, z.installed_mw)
            s.update(shear=mode, smooth_scale=scale, wind_scale=ws, loss_label=label, loss=1 - kk,
                     level_vs_prior=kk / (1 - prior_loss), fleet_cf_period=float(kk * g_all.mean()))
            rows.append(s)
            if label == "fitted_loss" and mode == SHEAR_MODE and ws == 1.0 and (best is None or s["rmse_cf"] < best["rmse_cf"]):
                best = s
        if scale == SMOOTH_SCALE and mode == SHEAR_MODE and ws == 1.0:
            curve_mix = fl.group_by("curve").agg(pl.col("rated_mw").sum()).sort("rated_mw", descending=True)
    v = pl.DataFrame(rows).select("shear", "smooth_scale", "wind_scale", "loss_label", "loss", "level_vs_prior", "r",
                                  "model_cf", "actual_cf", "bias_cf", "rmse_cf", "bias_mw", "rmse_mw",
                                  "model_p95_cf", "actual_p95_cf",
                                  "fleet_cf_period")
    v.write_csv(z.out_valid, float_precision=4)
    with pl.Config(tbl_rows=30 if z.name == "SE4" else 70, tbl_cols=20, float_precision=3):
        print(f"validation vs {z.actual_label}, {len(ta)} QH "
              f"{act['ts_utc'].min()} .. {act['ts_utc'].max()} (CF = MW / {z.installed_mw:.0f}):")
        print(v)
        print("curve mix (MW) of the built fleet at the default smoothing:")
        print(curve_mix)
    print(f"prior loss for this fleet: {prior_loss:.3f}; best smoothing for {SHEAR_MODE} shear: "
          f"scale {best['smooth_scale']}, level {best['level_vs_prior']:.3f}, r {best['r']:.3f}, "
          f"bias {best['bias_mw']:.0f} MW, RMSE {best['rmse_mw']:.0f} MW")
    cur = v.filter((pl.col("shear") == SHEAR_MODE) & (pl.col("smooth_scale") == SMOOTH_SCALE)
                   & (pl.col("wind_scale") == 1.0) & (pl.col("loss_label") == "fitted_loss"))["level_vs_prior"][0]
    if z.name != "SE4":
        oos = v.filter((pl.col("shear") == SHEAR_MODE) & (pl.col("smooth_scale") == SMOOTH_SCALE)
                       & (pl.col("wind_scale") == 1.0) & (pl.col("loss_label") == "se4_cal")).row(0, named=True)
        print(f"{z.name} out-of-sample (central, LEVEL_CAL {LEVEL_CAL}): r {oos['r']:.3f}, model CF "
              f"{oos['model_cf']:.3f} vs actual {oos['actual_cf']:.3f}, bias {oos['bias_mw']:.0f} MW, RMSE "
              f"{oos['rmse_mw']:.0f} MW, p95 {oos['model_p95_cf']:.3f} / {oos['actual_p95_cf']:.3f}; "
              f"{z.name}-fitted level would be {cur:.3f}. VBK built {fleet['rated_mw'].sum():.0f} MW of "
              f"{z.installed_mw:.0f} MW installed ({fleet['rated_mw'].sum() / z.installed_mw:.1%}).")
    elif abs(cur - LEVEL_CAL) > 0.02:
        print(f"WARNING: fitted level {cur:.3f} differs from LEVEL_CAL {LEVEL_CAL} - recalibrate?")
    return v


# --------------------------------------------------------------------------- main

def run_parks(parks: list[Park], shear: str, scale: float, level: float | dict[str, float],
              ws: float = 1.0) -> tuple[pl.DataFrame, dict]:
    lv = level if isinstance(level, dict) else {k: level for k in LOSS_PRIOR}
    loss = {k: 1 - (1 - LOSS_PRIOR[k]) * lv[k] for k in LOSS_PRIOR}
    pu_s = {k: smooth(load_curve(CURVE[k]).pu, scale) for k in CURVE}
    frames = [park_production(p, pu_s, loss, shear, ws) for p in parks]
    return pl.concat(frames).sort("slug", "ts_utc"), loss


def main() -> None:
    no_fetch = "--no-fetch" in sys.argv
    if sys.argv[-1] == "--zone":   # review fix: a missing value used to fall back to SE4 silently
        sys.exit("--zone needs a value")
    zone = sys.argv[sys.argv.index("--zone") + 1] if "--zone" in sys.argv else "SE4"
    if zone not in ZONES:
        sys.exit(f"--zone must be one of {sorted(ZONES)}")
    z = ZONES[zone]
    parks = load_parks(z)
    for p in [p for p in parks if not (WEATHER / f"{p.slug}.pqt").exists()]:
        print(f"skip {p.slug}: no weather file (no coordinates?)", file=sys.stderr)
    parks = [p for p in parks if (WEATHER / f"{p.slug}.pqt").exists()]
    provisional = any(p.basis != "toml" for p in parks)
    # Period = whatever data/weather covers (step 3 decides). SE3: its own parks' files
    # (fetch-weather --zone SE3 ends them where SE4 ends), all of which must agree.
    # Review fix: SE4 too reads one of its own parks' files; data/weather now also holds SE3
    # files, so an arbitrary *.pqt could belong to the other zone.
    w0 = pl.read_parquet(WEATHER / f"{parks[0].slug}.pqt" if parks else next(WEATHER.glob("*.pqt")))
    start, end = w0["ts_utc"].min(), w0["ts_utc"].max() + QH
    if zone != "SE4":
        for p in parks:
            ts = pl.read_parquet(WEATHER / f"{p.slug}.pqt", columns=["ts_utc"])["ts_utc"]
            if (ts.min(), ts.max() + QH) != (start, end):
                sys.exit(f"{p.slug}: weather period differs from {parks[0].slug}; re-run fetch-weather --zone {zone}")
    v = validate(no_fetch, start, end, z)
    sens_args = dict(SENSITIVITIES)
    if zone != "SE4":
        # "SE3-fit" sensitivity (lead, 2026-12-17): central chain with the level factor fitted
        # on the zone's own built fleet instead of LEVEL_CAL.
        fit = v.filter((pl.col("shear") == SHEAR_MODE) & (pl.col("smooth_scale") == SMOOTH_SCALE)
                       & (pl.col("wind_scale") == 1.0) & (pl.col("loss_label") == "fitted_loss"))["level_vs_prior"][0]
        print(f"{zone}-fitted level (sensitivity cf_{zone.lower()}_fitted_level): {fit:.3f} x prior "
              f"(central uses LEVEL_CAL {LEVEL_CAL})")
        sens_args[f"{zone.lower()}_fitted_level"] = (SHEAR_MODE, SMOOTH_SCALE, fit, 1.0)
    if "--validate-only" in sys.argv or not parks:
        print(f"no {zone} parks with weather; validation only" if not parks else "validation only")
        return

    out, loss = run_parks(parks, SHEAR_MODE, SMOOTH_SCALE, LEVEL_CAL)
    sens = {n: run_parks(parks, *a)[0].group_by("slug").agg(pl.col("production_mw").mean().alias(f"mean_{n}"))
            for n, a in sens_args.items()}
    cet_month = pl.col("ts_utc").dt.convert_time_zone("Europe/Stockholm").dt.strftime("%Y-%m")
    monthly = out.group_by("slug", cet_month.alias("m")).agg(pl.col("production_mw").mean()).pivot(
        "m", index="slug", values="production_mw", sort_columns=True)
    info = pl.DataFrame([{"slug": p.slug, "kind": p.kind, "counted": p.counted, "nameplate_mw": p.nameplate_mw,
                          "nameplate_basis": p.basis, "hub_height_m": p.hub_m} for p in parks])
    s = (info.join(out.group_by("slug").agg(mean_mw=pl.col("production_mw").mean()), on="slug")
         .join(monthly, on="slug"))
    for d in sens.values():
        s = s.join(d, on="slug")
    s = s.with_columns(curve=pl.col("kind").replace_strict(CURVE),
                       loss=pl.col("kind").replace_strict(loss).round(4),
                       cf=(pl.col("mean_mw") / pl.col("nameplate_mw")).round(4),
                       **{f"cf_{m}": (pl.col(m) / pl.col("nameplate_mw")).round(4)
                          for m in monthly.columns if m != "slug"},
                       **{f"cf_{n}": (pl.col(f"mean_{n}") / pl.col("nameplate_mw")).round(4) for n in sens})
    s = s.select("slug", "kind", "counted", "nameplate_mw", "nameplate_basis", "hub_height_m", "curve", "loss",
                 pl.col("mean_mw").round(2), "cf", "^cf_.*$").sort("kind", "slug")
    if zone != "SE4":   # the sim's production cases (offshore scaling), as CFs
        s = s.with_columns(**{f"cf_case_{c}": (pl.col("cf") * pl.col("kind").replace_strict(m)).round(4)
                              for c, m in PRODUCTION_CASES.items()})
    s.write_csv(z.out_parks)

    tbl = out.to_arrow()
    meta = {"provisional": str(provisional).lower(), "made_by": "tools/compute-production",
            "readme": z.readme}
    if zone != "SE4":
        meta["zone"] = zone
    tbl = tbl.replace_schema_metadata({**(tbl.schema.metadata or {}),
                                       **{k.encode(): v.encode() for k, v in meta.items()}})
    pq.write_table(tbl, z.out, compression="zstd")

    with pl.Config(tbl_rows=80, tbl_cols=20, tbl_width_chars=200, fmt_str_lengths=30):
        print(s.drop("nameplate_basis", "curve", "mean_mw"))
        print(s.group_by("kind", "counted").agg(pl.len(), pl.col("nameplate_mw").sum(),
              *[((pl.col(c) * pl.col("nameplate_mw")).sum() / pl.col("nameplate_mw").sum()).round(3)
                for c in s.columns if c.startswith("cf")]).sort("kind", "counted"))
    # Fleet total distribution
    tot = out.join(s.select("slug", "counted"), on="slug").group_by("ts_utc").agg(
        all_mw=pl.col("production_mw").sum(),
        counted_mw=pl.col("production_mw").filter(pl.col("counted")).sum()).sort("ts_utc")
    for c, cap in (("all_mw", s["nameplate_mw"].sum()),
                   ("counted_mw", s.filter(pl.col("counted"))["nameplate_mw"].sum())):
        x = tot[c].to_numpy()
        q = np.percentile(x, [0, 10, 25, 50, 75, 90, 100])
        print(f"{c}: nameplate {cap:.0f} MW, mean {x.mean():.0f} MW (CF {x.mean() / cap:.3f}); "
              f"p0/10/25/50/75/90/100 = {' / '.join(f'{v:.0f}' for v in q)}")
    print(f"wrote {z.out.relative_to(ROOT)} ({out.height} rows, {out['slug'].n_unique()} parks), "
          f"{z.out_parks.relative_to(ROOT)}, {z.out_valid.relative_to(ROOT)}; provisional={provisional}")


if __name__ == "__main__":
    main()
