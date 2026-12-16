"""Step 12 (TASK.md): November 2026 electricity bill for a model SE4 heat-pump villa, actual
SE4 prices vs. the page's counterfactual (N % of the refused parks built).

1. Temperature: hourly ERA5 2 m temperature (Open-Meteo archive API) at a few SE4 towns,
   weighted by municipal population (SCB), linearly interpolated to the midpoint of each QH.
2. Load per QH = household electricity (annual figure x hour-of-day shape)
   + heat-pump electricity = space heat (degree-hours below a balance temperature) / COP(T)
   + hot water (flat) / COP_dhw(T). COP falls with outdoor temperature (Ruhnau et al. 2019).
   The house has an air-to-water heat pump (step 12b, user correction). No statistic covers
   air-to-water houses alone, so the house's HEAT demand is calibrated from the ground-source
   statistic: the two heat coefficients are scaled so that a ground-source pump in the house,
   run on the reference year's temperatures, uses the sourced electricity (with the sourced
   household split and the hot-water share). The air-to-water electricity then follows from
   the same heat through the air-source COP. Pump swaps in the sensitivities keep the heat.
3. Bill (headline, user decision 2026-12-14): sum over November QH of load x (spot SE4 +
   supplier markup), + 25 % VAT, SEK at the Riksbank November 2026 average EUR/SEK.
   Whole-bill line adds energy tax and a grid fee (unchanged by the counterfactual).
4. Counterfactual: the page model (data/sim headline central_excl: central production, without
   the uncertain-zone park, beta 0.011 since step 14, uncapped), re-drawn here with the simulation's own
   functions, seed and build orders (K = 2000 nested draws). The bill is computed per draw and
   the median across draws is reported per pct. The draws are checked against
   data/sim/summary.pqt (mean SE4 price per pct, mean and median over draws), and pct 0 must
   reproduce the actual-price bill exactly. The capped rule (2.0 GW) is a sensitivity, and so is
   the named sensitivity beta 0.016 (step 14: the step-11 central; same setup otherwise).

Parameters and their sources: data/household/params.toml. Outputs: data/household/
(load.pqt, bill.csv, bill_draws.pqt, sensitivity.csv, site.json, README.md).

Run: uv run --package household-bill household-bill [--no-fetch]
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time
import tomllib
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx
import numpy as np
import polars as pl
import pyarrow.parquet as pq

import simulate_parks_built as sim

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "household"
PARAMS = OUT / "params.toml"
RAW_T = ROOT / "data" / "raw" / "open-meteo" / "household-temp"
RAW_SCB = ROOT / "data" / "raw" / "scb"
SIM_SUMMARY = ROOT / "data" / "sim" / "summary.pqt"
SIM_SITE = ROOT / "data" / "sim" / "site.json"

TZ = ZoneInfo("Europe/Stockholm")
UTC = dt.timezone.utc
QH = dt.timedelta(minutes=15)
ERA5_API = "https://archive-api.open-meteo.com/v1/archive"
AIR, SOIL = "temperature_2m", "soil_temperature_100_to_255cm"
RIKSBANK_API = "https://api.riksbank.se/swea/v1/ObservationAggregates/SEKEURPMI/M"
RAW_FX = ROOT / "data" / "raw" / "riksbank"
SCB_API = "https://api.scb.se/OV0104/v1/doris/sv/ssd/BE/BE0101/BE0101A/BefolkningNy"
STUDY_FETCH = (dt.date(2026, 10, 1), dt.date(2026, 12, 31))
BILL_MONTH = (2026, 11)
REPORT_PCTS = (0, 25, 50, 75, 100)
client = httpx.Client(timeout=120, headers={"User-Agent": "windvotes research (non-commercial)"})


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def die(msg: str) -> None:
    sys.exit(f"household-bill: {msg}")


# ---- inputs -------------------------------------------------------------------------------
def fetch_json(url: str, cache: Path, *, params=None, body=None, refresh: bool) -> dict:
    if cache.exists() and not refresh:
        return json.loads(cache.read_text())
    cache.parent.mkdir(parents=True, exist_ok=True)
    r = client.post(url, json=body) if body is not None else client.get(url, params=params)
    r.raise_for_status()
    cache.write_text(r.text)
    time.sleep(1.0)
    return r.json()


def population(points: list[dict], year: str, no_fetch: bool) -> dict[str, int]:
    """SCB Folkmängd (BE0101N1) per kommun for `year`."""
    codes = sorted({p["kommun_code"] for p in points})
    body = {"query": [{"code": "Region", "selection": {"filter": "item", "values": codes}},
                      {"code": "ContentsCode", "selection": {"filter": "item", "values": ["BE0101N1"]}},
                      {"code": "Tid", "selection": {"filter": "item", "values": [year]}}],
            "response": {"format": "json"}}
    cache = RAW_SCB / f"folkmangd_{year}_{'-'.join(codes)}.json"
    d = fetch_json(SCB_API, cache, body=body, refresh=not no_fetch and not cache.exists())
    pop = {row["key"][0]: int(row["values"][0]) for row in d["data"]}
    if set(pop) != set(codes):
        die(f"SCB population lacks {set(codes) - set(pop)}")
    return pop


def era5_hourly(p: dict, start: dt.date, end: dt.date, refresh: bool) -> pl.DataFrame:
    cache = RAW_T / f"{p['name'].lower()}_{start}_{end}.json"
    d = fetch_json(ERA5_API, cache, refresh=refresh or not cache.exists(), params={
        "latitude": p["lat"], "longitude": p["lon"], "start_date": str(start),
        "end_date": str(end), "hourly": f"{AIR},{SOIL}", "models": "era5", "timezone": "GMT"})
    h = d["hourly"]
    f = lambda xs: [None if v is None else float(v) for v in xs]  # noqa: E731
    return pl.DataFrame({
        "ts_utc": [dt.datetime.fromisoformat(t).replace(tzinfo=UTC) for t in h["time"]],
        f"{p['name']}|air": f(h[AIR]), f"{p['name']}|soil": f(h[SOIL])},
        schema={"ts_utc": pl.Datetime("us", "UTC"), f"{p['name']}|air": pl.Float64,
                f"{p['name']}|soil": pl.Float64})


def weighted_temperature(points, weights, start, end, refresh) -> pl.DataFrame:
    """Hourly population-weighted 2 m temperature; rows with any point missing are dropped
    (ERA5 lags real time by about five days)."""
    df = None
    for p in points:
        t = era5_hourly(p, start, end, refresh)
        df = t if df is None else df.join(t, on="ts_utc", how="full", coalesce=True)
    w = np.array([weights[p["name"]] for p in points])
    w = w / w.sum()
    air = [f"{p['name']}|air" for p in points]
    soil = [f"{p['name']}|soil" for p in points]
    df = df.sort("ts_utc").drop_nulls(air + soil)
    return pl.DataFrame({"ts_utc": df["ts_utc"], "temp_c": df.select(air).to_numpy() @ w,
                         "soil_c": df.select(soil).to_numpy() @ w})


def to_qh(hourly: pl.DataFrame, ts_qh: pl.Series, col: str = "temp_c") -> np.ndarray:
    """Instantaneous hourly values -> QH midpoints, linear; NaN outside the hourly range."""
    x = hourly["ts_utc"].dt.epoch("s").to_numpy().astype(float)
    xq = ts_qh.dt.epoch("s").to_numpy().astype(float) + 450.0
    v = np.interp(xq, x, hourly[col].to_numpy())
    v[(xq < x[0]) | (xq > x[-1])] = np.nan
    return v


def qh_grid(start_local: dt.datetime, end_local: dt.datetime) -> pl.Series:
    s, e = start_local.astimezone(UTC), end_local.astimezone(UTC)
    return pl.datetime_range(s, e - QH, interval="15m", time_zone="UTC", eager=True).alias("ts_utc")


def fx_check(b: dict, no_fetch: bool) -> str:
    """params eur_sek must be the Riksbank monthly average of SEKEURPMI for the bill month."""
    y, mo = BILL_MONTH
    d0 = dt.date(y, mo, 1)
    d1 = dt.date(y + mo // 12, mo % 12 + 1, 1) - dt.timedelta(days=1)
    cache = RAW_FX / f"SEKEURPMI_M_{d0}_{d1}.json"
    rows = fetch_json(f"{RIKSBANK_API}/{d0}/{d1}", cache, refresh=not no_fetch and not cache.exists())
    row = [x for x in rows if x["seqNr"] == mo and x["year"] == y]
    if len(row) != 1:
        die(f"Riksbank has no monthly average for {y}-{mo:02d} yet")
    avg = row[0]["average"]
    if abs(avg - b["eur_sek"]) > 1e-9:
        die(f"params eur_sek {b['eur_sek']} != Riksbank SEKEURPMI {y}-{mo:02d} average {avg}")
    return (f"check ok: eur_sek {avg} = Riksbank SEKEURPMI monthly average {y}-{mo:02d} "
            f"({row[0]['observationCount']} days)")


# ---- load model ---------------------------------------------------------------------------
def cop(temp_c: np.ndarray, soil_c: np.ndarray, sink_c: np.ndarray, hp: dict) -> np.ndarray:
    """Ruhnau et al. (2019) COP regression on dT = sink - source. Source = outdoor air (ASHP)
    or ERA5 ground temperature minus hp.ground_dt_k (GSHP, as in the paper); dT is floored at
    hp.dt_min_k (the paper: 15 K)."""
    src = temp_c if hp["source"] == "air" else soil_c - hp["ground_dt_k"]
    d = np.maximum(sink_c - src, hp["dt_min_k"])
    a, b, c = hp["cop_coeffs"]
    return hp["correction_factor"] * (a + b * d + c * d * d)


def heat_parts(temp_c: np.ndarray, soil_c: np.ndarray, m: dict, hp: dict):
    """Per QH: degree-hours of space heat demand and the two COPs of heat pump `hp`."""
    dh = np.maximum(0.0, m["balance_temp_c"] - temp_c) * 0.25          # K*h per QH
    sink_sh = hp["sink_sh_c"][0] + hp["sink_sh_c"][1] * temp_c
    cop_sh = cop(temp_c, soil_c, sink_sh, hp)
    cop_dhw = cop(temp_c, soil_c, np.full_like(temp_c, hp["sink_dhw_c"]), hp)
    if (cop_sh < 1).any() or (cop_dhw < 1).any():
        die("a COP below 1: the regression is outside its range")
    return dh, cop_sh, cop_dhw


def hour_shape(ts: pl.Series, shape24: list[float]) -> np.ndarray:
    s = np.asarray(shape24, float)
    s = s / s.mean()
    return s[ts.dt.convert_time_zone("Europe/Stockholm").dt.hour().to_numpy()]


def calibrate(temp_ref: np.ndarray, soil_ref: np.ndarray, ts_ref: pl.Series, m: dict) -> dict:
    """Heat coefficients from the sourced statistic (m.calibration): the house's heat demand
    is set so that the CALIBRATION heat pump (step 12b: ground source, the one heat-pump
    category with its own statistic) uses the statistic's electricity on the reference year.
    The house is then run with m.heat_pump (central: air-to-water) on the same heat demand.
    Unknowns: c (kWh heat per K*h of space heat demand) and d (kWh heat of hot water per QH).
    Hot water is share s of total heat:  d*N = s/(1-s) * c*HDH.
    Calibration pump electricity:  c*sum(dh/cop_sh) + d*sum(1/cop_dhw) = E_total - E_household.
    (The calibration pump has no backup heater.)"""
    n = len(temp_ref)
    if np.isnan(temp_ref).any() or np.isnan(soil_ref).any():
        die("reference-year temperature has gaps")
    hpc = m["calibration"]["heat_pump"]
    if hpc.get("bivalent_temp_c") is not None:
        die("the calibration heat pump must not have a backup heater")
    dh, cop_sh, cop_dhw = heat_parts(temp_ref, soil_ref, m, hpc)
    e_hh = m["household_kwh_year"]
    e_hp = m["calibration"]["total_kwh_year"] - e_hh
    s = m["dhw_share_of_heat"]
    hdh = dh.sum()
    k = s / (1 - s) * hdh / n                    # d = k * c
    c = e_hp / ((dh / cop_sh).sum() + k * (1 / cop_dhw).sum())
    d = k * c
    calib_heat = c * hdh + d * n
    # Review 12b: the statistic's houses (ground source: 186.5 m2) are larger than the model
    # villa (the average småhus, 157.3 m2). Heat per m2 is taken from the statistic's houses
    # and scaled to the model villa's heated area.
    area_scale = m["floor_area_m2"] / m["calibration"]["floor_area_m2"]
    c, d = c * area_scale, d * area_scale
    hh_shape = hour_shape(ts_ref, m["household_hour_shape"])
    hh_per_qh = e_hh / hh_shape.sum()            # kWh per QH at shape 1
    heat = c * hdh + d * n
    return {"c_kwh_per_kh": c, "d_kwh_heat_per_qh": d, "hh_kwh_per_qh": hh_per_qh,
            "ref_hdh_kh": hdh, "ref_n_qh": n, "ref_heat_kwh": heat, "area_scale": area_scale,
            "calib_heat_kwh": calib_heat, "calib_hp_kwh": e_hp, "calib_spf": calib_heat / e_hp}


def load_kwh(temp_c, soil_c, ts: pl.Series, m: dict, cal: dict, hp: dict | None = None
             ) -> dict[str, np.ndarray]:
    """Per-QH load of the house run with heat pump `hp` (default m.heat_pump). With
    hp.bivalent_temp_c set, the pump's space heat is capped at what it delivers at that
    temperature and an electric backup heater (COP 1) covers the rest."""
    hp = m["heat_pump"] if hp is None else hp
    dh, cop_sh, cop_dhw = heat_parts(temp_c, soil_c, m, hp)
    sh_heat = cal["c_kwh_per_kh"] * dh
    dhw_heat = np.full_like(temp_c, cal["d_kwh_heat_per_qh"])
    if hp.get("bivalent_temp_c") is not None:
        cap = cal["c_kwh_per_kh"] * max(0.0, m["balance_temp_c"] - hp["bivalent_temp_c"]) * 0.25
        backup = np.maximum(0.0, sh_heat - cap)
    else:
        backup = np.zeros_like(sh_heat)
    hp_el = (sh_heat - backup) / cop_sh + backup + dhw_heat / cop_dhw
    hh = cal["hh_kwh_per_qh"] * hour_shape(ts, m["household_hour_shape"])
    return {"household_kwh": hh, "heat_pump_kwh": hp_el, "load_kwh": hh + hp_el,
            "heat_kwh": sh_heat + dhw_heat, "backup_heat_kwh": backup, "cop_space_heat": cop_sh}


def resolve_model(base: dict, pumps: dict, **over) -> dict:
    """A copy of the [model] table with overrides; heat-pump names resolved to their tables."""
    m = json.loads(json.dumps(base))
    for k, v in over.items():
        if k == "calibration":
            m["calibration"] = m["calibration"] | v
        else:
            m[k] = v
    for t in (m, m["calibration"]):
        if isinstance(t["heat_pump"], str):
            if t["heat_pump"] not in pumps:
                die(f"unknown heat pump {t['heat_pump']}")
            t["heat_pump"] = pumps[t["heat_pump"]] | {"name": t["heat_pump"]}
    return m


# ---- the simulation's draws (page model) --------------------------------------------------
def sim_inputs():
    """The step 6 QH grid, prices and park production, built like simulate_parks_built.main()
    (same files, joins and filters). Verified against data/sim/summary.pqt in draws()."""
    parks, _ = sim.read_parks()
    prod = pl.read_parquet(sim.PRODUCTION)
    have = set(prod["slug"].unique())
    in_scope = [p for p in parks if p.counted and p.zone == "SE4" and p.slug in have
                and np.isfinite(p.nameplate_mw)]
    slugs = [p.slug for p in in_scope]
    wide = prod.filter(pl.col("slug").is_in(slugs)).pivot(on="slug", index="ts_utc",
                                                          values="production_mw")
    mkt = (pl.read_parquet(sim.PRICES).select("ts_utc", "price_se2_eur_mwh", "price_se3_eur_mwh",
                                              "price_se4_eur_mwh")
           .join(pl.read_parquet(sim.HEADROOM_ALT).select("ts_utc", "headroom_alt_to_10_mw",
                                                          "se4_wind_proxy_mw",
                                                          "price_se4_minus_se3_eur_mwh"),
                 on="ts_utc", how="left")
           .join(pl.read_parquet(sim.HEADROOM_STEP5).select("ts_utc", "headroom_mw"),
                 on="ts_utc", how="left"))
    df = mkt.join(wide, on="ts_utc", how="inner").drop_nulls().sort("ts_utc")
    return in_scope, df


def draws(in_scope, df, setup: tuple[str, str, str], pcts, weights: dict[str, np.ndarray]):
    """Per pct and draw: sum_t w(t) * price_new(t) for each weight vector in `weights` (all on
    the df grid; zero outside the bill month). Returns {pct: {name: array(K)}}, plus the
    per-draw period-mean price (for the check against data/sim/summary.pqt)."""
    case, variant, rule = setup
    if variant != "excl_uncertain_zone" or case not in sim.PRODUCTION_CASES:
        die(f"setup {setup} not supported")
    vi = sim.VARIANTS.index(variant)
    idx = [i for i, p in enumerate(in_scope) if p.slug not in sim.UNCERTAIN_ZONE]
    slugs = [in_scope[i].slug for i in idx]
    kinds = [in_scope[i].kind for i in idx]
    mult = sim.PRODUCTION_CASES[case]
    P = (np.vstack([df[s].to_numpy().astype(float) for s in slugs])
         * np.array([mult[k] for k in kinds])[:, None])
    se3 = df["price_se3_eur_mwh"].to_numpy().astype(float)
    se4 = df["price_se4_eur_mwh"].to_numpy().astype(float)
    spread = se4 - se3
    n = len(idx)
    orders = sim.build_orders(n, np.random.default_rng([sim.SEED, vi]))
    betas = {sim.beta_label(b_): b_ for b_ in sim.BETAS}
    if rule in betas:
        def price(A):
            return se4 - sim.reduction(spread, A, betas[rule])
    elif rule in sim.CAP_LEVELS:
        base_wind, _ = sim.load_base_wind(df)
        room = np.maximum(0.0, sim.CAP_LEVELS[rule] - base_wind)

        def price(A):
            return se4 - sim.reduction(spread, np.minimum(A, room), sim.CAP_BETA)
    else:
        die(f"rule {rule} not supported")
    W = np.vstack(list(weights.values())).T          # T x n_weights
    actual = np.array([float(se4 @ w) for w in weights.values()])   # same op as actual_lp
    out, cache = {}, {}
    for pct in pcts:
        m = int(np.floor(pct / 100 * n + 0.5))
        if m not in cache:
            A = sim.subset_matrix(orders, m) @ P
            pn = price(A)
            # sum w*price_new = sum w*se4 - sum w*reduction: exact at pct 0 (reduction 0)
            sums = actual[None, :] - (se4[None, :] - pn) @ W          # K x n_weights
            cache[m] = ({k: sums[:, j] for j, k in enumerate(weights)}
                        | {"_mean_price": pn.mean(axis=1), "_n_parks": m})
        out[pct] = cache[m]
    return out, n


def check_against_sim(res: dict, setup, n_counted: int) -> str:
    """The re-drawn period-mean SE4 price per pct must equal step 6's summary (mean and median
    over draws) for this setup: proves the draws, subsets and rule are the simulation's."""
    case, variant, rule = setup
    s = (pl.read_parquet(SIM_SUMMARY)
         .filter((pl.col("production_case") == case) & (pl.col("variant") == variant)
                 & (pl.col("beta") == rule)
                 & (pl.col("expensive_threshold_eur_mwh") == sim.EXPENSIVE_SPREAD_EUR_MWH)))
    worst = 0.0
    for pct, r in res.items():
        row = s.filter(pl.col("pct") == pct)
        if row.height != 1:
            die(f"summary.pqt has {row.height} rows for {setup} pct {pct}")
        row = row.row(0, named=True)
        if row["n_parks"] != r["_n_parks"] or row["n_counted"] != n_counted:
            die(f"CHECK FAILED: {setup} pct {pct}: {r['_n_parks']}/{n_counted} parks, "
                f"summary has {row['n_parks']}/{row['n_counted']}")
        mp = r["_mean_price"]
        worst = max(worst, abs(float(mp.mean()) - row["mean_price_se4"]),
                    abs(float(np.median(mp)) - row["mean_price_se4_median"]))
    if worst > 1e-9:
        die(f"CHECK FAILED: re-drawn mean SE4 price differs from data/sim/summary.pqt for {setup} "
            f"by up to {worst:.2e} EUR/MWh (the draws are not the simulation's)")
    return (f"check ok: {setup[2]}: re-drawn period-mean SE4 price matches data/sim/summary.pqt "
            f"(mean and median over K = {sim.K} draws, all {len(res)} pct; max diff {worst:.1e})")


# ---- bill ---------------------------------------------------------------------------------
def electricity_cost_sek(sum_lp_eur: np.ndarray | float, kwh: float, b: dict) -> np.ndarray:
    """(sum load_kWh * spot_EUR/MWh / 1000 * FX + kWh * markup) * (1 + VAT), SEK."""
    spot = np.asarray(sum_lp_eur) / 1000.0 * b["eur_sek"]
    return (spot + kwh * b["markup_ore_kwh"] / 100.0) * (1 + b["vat"])


def other_costs_sek(kwh: float, b: dict) -> dict:
    """Energy tax, grid fee and the supplier's fixed fee for the month, incl. VAT (the parts
    the counterfactual does not change)."""
    v = 1 + b["vat"]
    tax = kwh * b["energy_tax_ore_kwh"] / 100.0 * v
    grid_fixed = b["grid_fixed_sek_month"] * v
    grid_var = kwh * b["grid_transfer_ore_kwh"] / 100.0 * v
    supplier_fixed = b["supplier_fee_sek_month"] * v
    return {"energy_tax_sek": tax, "grid_fixed_sek": grid_fixed, "grid_transfer_sek": grid_var,
            "supplier_fee_sek": supplier_fixed,
            "total_sek": tax + grid_fixed + grid_var + supplier_fixed}


def round_to(x: float, step: float) -> float:
    return float(np.floor(x / step + 0.5) * step)


# ---- main ---------------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--no-fetch", action="store_true", help="use cached raw data only")
    args = ap.parse_args()
    t0 = time.time()
    P = tomllib.loads(PARAMS.read_text())
    m0 = P["model"]
    pumps = P["heat_pumps"]
    b = P["bill"]
    points = P["temperature"]["points"]
    pop = population(points, P["temperature"]["population_year"], args.no_fetch)
    weights = {p["name"]: pop[p["kommun_code"]] for p in points}
    yr = m0["reference_year"]
    ref_start, ref_end = dt.date(yr, 1, 1), dt.date(yr, 12, 31)
    t_ref_h = weighted_temperature(points, weights, ref_start, ref_end, refresh=False)
    # the archive refuses future dates; ERA5 itself lags about five days (gaps are dropped)
    fetch_end = min(STUDY_FETCH[1], dt.date.today())
    if args.no_fetch:   # newest cached chunk
        cached = sorted(RAW_T.glob(f"{points[0]['name'].lower()}_{STUDY_FETCH[0]}_*.json"))
        if not cached:
            die("no cached study-period temperature (run without --no-fetch)")
        fetch_end = dt.date.fromisoformat(cached[-1].stem.rsplit("_", 1)[1])
    t_now_h = weighted_temperature(points, weights, STUDY_FETCH[0], fetch_end,
                                   refresh=not args.no_fetch)

    # reference year on a local-calendar QH grid
    ts_ref = qh_grid(dt.datetime(yr, 1, 1, tzinfo=TZ), dt.datetime(yr + 1, 1, 1, tzinfo=TZ))
    temp_ref = to_qh(t_ref_h, ts_ref)
    # ERA5 in GMT ends at Dec 31 23:00 UTC; the local year ends 1 h earlier, and starts 1 h
    # earlier (Dec 31 23:00 UTC of yr-1): hold the first value for that hour.
    def fill(v):
        return pl.Series(v).fill_nan(None).fill_null(strategy="backward").to_numpy()
    temp_ref = fill(temp_ref)
    soil_ref = fill(to_qh(t_ref_h, ts_ref, "soil_c"))

    # sensitivity grid: (label, model overrides). The heat demand is always re-calibrated.
    S = P["sensitivity"]
    sens_models = [("central", {})]
    for bt in S["balance_temp_c"]:
        sens_models.append((f"balance_temp_{bt:g}C", {"balance_temp_c": bt}))
    for s in S["dhw_share_of_heat"]:
        sens_models.append((f"dhw_share_{s:g}", {"dhw_share_of_heat": s}))
    for name in S["heat_pumps"]:
        sens_models.append((f"heat_pump_{name}", {"heat_pump": name}))
    for tot in S["calibration_total_kwh_year"]:
        sens_models.append((f"calibration_total_{tot:g}_kwh",
                            {"calibration": {"total_kwh_year": tot}}))
    for hh in S["household_kwh_year"]:
        sens_models.append((f"household_{hh:g}_kwh", {"household_kwh_year": hh}))
    for name, v in S.items():           # named variants: [sensitivity.<name>] tables
        if isinstance(v, dict):
            sens_models.append((name, json.loads(json.dumps(v))))
    sens_models.append(("flat_household_shape", {"household_hour_shape": [1.0] * 24}))
    sens_models.append(("daily_mean_temperature", {"_daily_mean": True}))

    # simulation grid and the bill month on it
    in_scope, df = sim_inputs()
    ts = df["ts_utc"]
    month_start = dt.datetime(*BILL_MONTH, 1, tzinfo=TZ)
    month_end = dt.datetime(BILL_MONTH[0] + BILL_MONTH[1] // 12, BILL_MONTH[1] % 12 + 1, 1, tzinfo=TZ)
    ts_month = qh_grid(month_start, month_end)
    in_month = ts.is_in(ts_month.implode()).to_numpy()
    if int(in_month.sum()) != len(ts_month):
        die(f"the simulation grid has {int(in_month.sum())} of the {len(ts_month)} QH of the bill "
            "month: cannot price the whole month")
    days = len(ts_month) // 96
    temp = to_qh(t_now_h, ts)
    soil = to_qh(t_now_h, ts, "soil_c")
    if np.isnan(temp[in_month]).any():
        die("temperature does not cover the bill month")
    temp_daily = (pl.DataFrame({"d": ts.dt.convert_time_zone("Europe/Stockholm").dt.date(), "t": temp})
                  .with_columns(pl.col("t").mean().over("d"))["t"].to_numpy())
    temp_ref_daily = (pl.DataFrame({"d": ts_ref.dt.convert_time_zone("Europe/Stockholm").dt.date(),
                                    "t": temp_ref}).with_columns(pl.col("t").mean().over("d"))["t"]
                      .to_numpy())

    loads: dict[str, dict] = {}
    cals: dict[str, dict] = {}
    for label, over in sens_models:
        daily_mean = over.pop("_daily_mean", False)
        mm = resolve_model(m0, pumps, **over)
        tr, tn = (temp_ref_daily, temp_daily) if daily_mean else (temp_ref, temp)
        cal = calibrate(tr, soil_ref, ts_ref, mm)
        # calibration identity: the calibration pump reproduces the statistic exactly
        cal_c = cal | {"c_kwh_per_kh": cal["c_kwh_per_kh"] / cal["area_scale"],
                       "d_kwh_heat_per_qh": cal["d_kwh_heat_per_qh"] / cal["area_scale"]}
        ref_c = load_kwh(tr, soil_ref, ts_ref, mm, cal_c, mm["calibration"]["heat_pump"])
        tot_c = mm["calibration"]["total_kwh_year"]
        if abs(float(ref_c["load_kwh"].sum()) - tot_c) > 1e-6 * tot_c:
            die(f"calibration failed for {label}")
        ld = load_kwh(np.nan_to_num(tn, nan=0.0), np.nan_to_num(soil, nan=0.0), ts, mm, cal)
        for k in ld:
            ld[k] = np.where(np.isnan(tn), np.nan, ld[k])
        ref = load_kwh(tr, soil_ref, ts_ref, mm, cal)
        cal["heat_pump"] = mm["heat_pump"]["name"]
        cal["calib_heat_pump"] = mm["calibration"]["heat_pump"]["name"]
        cal["calib_total_kwh"] = tot_c
        cal["floor_area_m2"] = mm["floor_area_m2"]
        cal["calib_floor_area_m2"] = mm["calibration"]["floor_area_m2"]
        cal["household_kwh_year"] = mm["household_kwh_year"]
        cal["ref_total_kwh"] = float(ref["load_kwh"].sum())
        cal["ref_hp_kwh"] = float(ref["heat_pump_kwh"].sum())
        cal["ref_spf"] = cal["ref_heat_kwh"] / cal["ref_hp_kwh"]
        cal["ref_backup_share_of_heat"] = float(ref["backup_heat_kwh"].sum()) / cal["ref_heat_kwh"]
        cal["ref_month_share"] = monthly_shares(ts_ref, ref["load_kwh"])
        cal["nov_backup_heat_kwh"] = float(np.nansum(np.where(in_month, ld["backup_heat_kwh"], 0)))
        loads[label], cals[label] = ld, cal

    central = loads["central"]
    w_central = np.where(in_month, central["load_kwh"], 0.0)
    kwh_month = float(w_central.sum())

    # area consumption profile (eSett SE4 consumption) for the monthly-average contract
    cons = (df.select("ts_utc").join(pl.read_parquet(sim.ESETT_HISTORY)
                                     .select("ts_utc", "se4_consumption_mw"), on="ts_utc", how="left")
            ["se4_consumption_mw"].to_numpy().astype(float))
    if np.isnan(cons[in_month]).any():
        die("eSett SE4 consumption has gaps in the bill month")
    weights = {"load": w_central,
               "flat": in_month.astype(float),
               "area_profile": np.where(in_month, cons, 0.0)}
    for label, ld in loads.items():
        if label != "central":
            weights[f"load:{label}"] = np.where(in_month, ld["load_kwh"], 0.0)

    page = sim.HEADLINES["central_excl"]
    capped = sim.HEADLINES["capped"]
    site_src = json.loads(SIM_SITE.read_text())
    if tuple(site_src["headlines"]["central_excl"].values()) != page:
        die(f"data/sim/site.json central_excl {site_src['headlines']['central_excl']} != {page}")
    checks = [fx_check(b, args.no_fetch)]
    res_page, n_counted = draws(in_scope, df, page, sim.PCTS, weights)
    checks.append(check_against_sim(res_page, page, n_counted))
    res_cap, _ = draws(in_scope, df, capped, sim.PCTS,
                       {"load": weights["load"], "flat": weights["flat"],
                        "area_profile": weights["area_profile"]})
    checks.append(check_against_sim(res_cap, capped, n_counted))
    # step 14: named sensitivity beta (the step-11 central), page setup otherwise
    sens_setup = (page[0], page[1], sim.beta_label(sim.BETA_SENSITIVITY))
    res_sens, _ = draws(in_scope, df, sens_setup, sim.PCTS, {"load": weights["load"]})
    checks.append(check_against_sim(res_sens, sens_setup, n_counted))
    SENS_NAME = f"beta_{sens_setup[2]}"

    se4 = df["price_se4_eur_mwh"].to_numpy().astype(float)
    actual_lp = float(se4 @ w_central)                 # same op as in draws()
    # pct 0: every draw must give the actual-price bill exactly
    for name, res in (("page", res_page), ("capped", res_cap)):
        if not (np.array_equal(res[0]["load"], np.full(sim.K, actual_lp))
                and np.array_equal(sim.reduction(se4 - df["price_se3_eur_mwh"].to_numpy(),
                                                 np.zeros_like(se4), sim.BETA_CENTRAL),
                                   np.zeros_like(se4))):
            die(f"CHECK FAILED: {name} pct 0 does not reproduce the actual-price bill exactly")
    checks.append("check ok: pct 0 reproduces the actual-price bill exactly (every draw, page "
                  "and capped rules)")
    # monotone: each draw's cost falls (weakly) with pct (nested subsets, beta >= 0)
    for name, res in (("page", res_page), ("capped", res_cap), (SENS_NAME, res_sens)):
        prev = None
        for pct in sim.PCTS:
            cur = res[pct]["load"]
            if prev is not None and (cur > prev + 1e-6).any():
                die(f"CHECK FAILED: {name}: a draw's bill rises from pct {pct - 1} to {pct}")
            prev = cur
    checks.append(f"check ok: every draw's November bill is non-increasing in pct (page, capped, {SENS_NAME})")
    # the larger sensitivity beta can only lower each draw's bill (same draws)
    if any((res_sens[p]["load"] > res_page[p]["load"] + 1e-6).any() for p in sim.PCTS):
        die(f"CHECK FAILED: {SENS_NAME} bill above the page model's in some draw")
    checks.append(f"check ok: every draw's bill with {SENS_NAME} is <= the page model's (same draws)")

    other = other_costs_sek(kwh_month, b)
    rows = []
    for name, res in (("page", res_page), ("capped", res_cap), (SENS_NAME, res_sens)):
        for pct in sim.PCTS:
            r = res[pct]
            cost = electricity_cost_sek(r["load"], kwh_month, b)
            rows.append({"setup": name, "pct": pct, "n_parks": r["_n_parks"],
                         "kwh": kwh_month,
                         "load_weighted_price_eur_mwh_median": float(np.median(r["load"])) / kwh_month,
                         "electricity_cost_sek_median": float(np.median(cost)),
                         "electricity_cost_sek_p5": float(np.quantile(cost, 0.05)),
                         "electricity_cost_sek_p95": float(np.quantile(cost, 0.95)),
                         "electricity_cost_sek_mean": float(cost.mean()),
                         "whole_bill_sek_median": float(np.median(cost)) + other["total_sek"]})
    bill = pl.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    bill.with_columns(pl.col(pl.Float64).round(3)).write_csv(OUT / "bill.csv")

    # per-draw file (page model, capped, sensitivity beta): load-weighted November sum and the cost
    dr = []
    for name, res in (("page", res_page), ("capped", res_cap), (SENS_NAME, res_sens)):
        for pct in sim.PCTS:
            lp = res[pct]["load"]
            dr.append(pl.DataFrame({
                "setup": name, "pct": pct, "draw": np.arange(sim.K, dtype=np.int16),
                "sum_load_x_price_eur_mwh_kwh": lp,
                "electricity_cost_sek": electricity_cost_sek(lp, kwh_month, b)}))
    meta = {b"made_by": b"tools/household-bill", b"readme": b"data/household/README.md"}
    pq.write_table(pl.concat(dr).to_arrow().replace_schema_metadata(meta),
                   OUT / "bill_draws.pqt", compression="zstd")

    # load file (central model) on the simulation grid, where temperature exists
    ok = ~np.isnan(temp)
    load_df = pl.DataFrame({"ts_utc": ts.filter(pl.Series(ok)), "temp_c": temp[ok],
                            "soil_temp_c": soil[ok],
                            "household_kwh": central["household_kwh"][ok],
                            "heat_pump_kwh": central["heat_pump_kwh"][ok],
                            "load_kwh": central["load_kwh"][ok],
                            "cop_space_heat": central["cop_space_heat"][ok]})
    pq.write_table(load_df.to_arrow().replace_schema_metadata(meta), OUT / "load.pqt",
                   compression="zstd")

    # sensitivities: load model variants (page model, pct 0/25/50/100) and contract types
    sens = []
    for label in loads:
        key = "load" if label == "central" else f"load:{label}"
        kwh_l = float(weights[key].sum())
        row = {"kind": "load_model", "variant": label, "nov_kwh": kwh_l,
               "heat_pump": cals[label]["heat_pump"],
               "calibration": f"{cals[label]['calib_heat_pump']} "
                              f"{cals[label]['calib_total_kwh']:.0f} kWh "
                              f"{cals[label]['calib_floor_area_m2']:g} m2",
               "floor_area_m2": cals[label]["floor_area_m2"],
               "ref_year_heat_kwh": cals[label]["ref_heat_kwh"],
               "ref_year_total_kwh": cals[label]["ref_total_kwh"],
               "ref_year_nov_share": cals[label]["ref_month_share"][11],
               "ref_year_spf": cals[label]["ref_spf"],
               "ref_year_backup_share_of_heat": cals[label]["ref_backup_share_of_heat"],
               "nov_backup_heat_kwh": cals[label]["nov_backup_heat_kwh"]}
        for pct in (0, 25, 50, 100):
            c = float(np.median(electricity_cost_sek(res_page[pct][key], kwh_l, b)))
            row[f"cost_sek_pct{pct:03d}"] = c
        sens.append(row)
    for setup_name, res in (("page", res_page), ("capped", res_cap)):
        for contract in ("load", "flat", "area_profile"):
            row = {"kind": f"contract:{setup_name}", "variant": contract, "nov_kwh": kwh_month}
            wsum = float(weights[contract].sum())
            for pct in (0, 25, 50, 100):
                avg_price = res[pct][contract] / wsum              # EUR/MWh per draw
                cost = electricity_cost_sek(avg_price * kwh_month, kwh_month, b)
                row[f"cost_sek_pct{pct:03d}"] = float(np.median(cost))
                row[f"price_eur_mwh_pct{pct:03d}"] = float(np.median(avg_price))
            sens.append(row)
    for mk in P["sensitivity"]["markup_ore_kwh"]:
        bm = b | {"markup_ore_kwh": mk}
        row = {"kind": "markup", "variant": f"{mk:g} öre/kWh", "nov_kwh": kwh_month}
        for pct in (0, 25, 50, 100):
            row[f"cost_sek_pct{pct:03d}"] = float(np.median(
                electricity_cost_sek(res_page[pct]["load"], kwh_month, bm)))
        sens.append(row)
    sens_df = pl.DataFrame(sens, infer_schema_length=None)
    sens_df.with_columns(pl.col(pl.Float64).round(4)).write_csv(OUT / "sensitivity.csv")

    out = {"generated_by": "tools/household-bill", "readme": "data/household/README.md",
           "month": f"{BILL_MONTH[0]}-{BILL_MONTH[1]:02d}", "days": days,
           "setup": {"production_case": page[0], "variant": page[1], "rule": page[2]},
           "capped_setup": {"production_case": capped[0], "variant": capped[1], "rule": capped[2]},
           "k_draws": sim.K, "statistic": "median over draws of each draw's November cost",
           "kwh": kwh_month, "actual_load_weighted_price_eur_mwh": actual_lp / kwh_month,
           "actual_mean_price_eur_mwh": float(se4[in_month].mean()),
           "params": {k: b[k] for k in ("eur_sek", "markup_ore_kwh", "vat", "energy_tax_ore_kwh",
                                       "grid_fixed_sek_month", "grid_transfer_ore_kwh",
                                       "supplier_fee_sek_month")}
           | {"heat_pump": cals["central"]["heat_pump"],
              # the air-to-water house's modelled electricity on the reference year
              "total_kwh_year": cals["central"]["ref_total_kwh"],
              "household_kwh_year": m0["household_kwh_year"],
              "heat_kwh_year": cals["central"]["ref_heat_kwh"],
              "spf": cals["central"]["ref_spf"],
              "calibration_statistic": m0["calibration"]["statistic"],
              "calibration_heat_pump": cals["central"]["calib_heat_pump"],
              "calibration_total_kwh_year": m0["calibration"]["total_kwh_year"],
              "floor_area_m2": m0["floor_area_m2"],
              "calibration_floor_area_m2": m0["calibration"]["floor_area_m2"],
              "calibration_heat_kwh_year": cals["central"]["calib_heat_kwh"],
              "calibration_spf": cals["central"]["calib_spf"],
              "reference_year": yr, "balance_temp_c": m0["balance_temp_c"]},
           "other_costs": other,
           "pct": list(sim.PCTS),
           "electricity_cost_sek": bill.filter(pl.col("setup") == "page")
           .sort("pct")["electricity_cost_sek_median"].to_list(),
           "electricity_cost_sek_p5": bill.filter(pl.col("setup") == "page")
           .sort("pct")["electricity_cost_sek_p5"].to_list(),
           "electricity_cost_sek_p95": bill.filter(pl.col("setup") == "page")
           .sort("pct")["electricity_cost_sek_p95"].to_list(),
           "capped_electricity_cost_sek": bill.filter(pl.col("setup") == "capped")
           .sort("pct")["electricity_cost_sek_median"].to_list(),
           # step 14: the named sensitivity beta, page setup otherwise
           "sensitivity_setup": {"production_case": sens_setup[0], "variant": sens_setup[1],
                                 "rule": sens_setup[2]},
           "sensitivity_electricity_cost_sek": bill.filter(pl.col("setup") == SENS_NAME)
           .sort("pct")["electricity_cost_sek_median"].to_list(),
           "checks": checks}
    (OUT / "site.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    for c in checks:
        log(c)
    write_readme(P, out, bill, sens_df, cals["central"], central, ts, in_month, weights, pop,
                 time.time() - t0)
    log(f"wrote {OUT} in {time.time() - t0:.0f} s")


def monthly_shares(ts: pl.Series, kwh: np.ndarray) -> dict[int, float]:
    mo = ts.dt.convert_time_zone("Europe/Stockholm").dt.month().to_numpy()
    tot = kwh.sum()
    return {int(k): float(kwh[mo == k].sum() / tot) for k in range(1, 13)}


# ---- README -------------------------------------------------------------------------------
START, END = "<!-- results:start (written by tools/household-bill) -->", "<!-- results:end -->"


def md_table(header: list[str], rows: list[list]) -> str:
    return "\n".join(["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
                     + ["| " + " | ".join(str(x) for x in r) + " |" for r in rows])


def kr(x: float) -> str:
    return f"{x:,.0f}".replace(",", " ")


def write_readme(P, out, bill, sens_df, cal, central, ts, in_month, weights, pop, runtime):
    """Replace the results block of the hand-written data/household/README.md."""
    readme = OUT / "README.md"
    txt = readme.read_text()
    if START not in txt or END not in txt:
        die(f"{readme} lacks the results markers")
    m0, b = P["model"], P["bill"]
    pg = bill.filter(pl.col("setup") == "page").sort("pct")
    cp = bill.filter(pl.col("setup") == "capped").sort("pct")
    srule = out["sensitivity_setup"]["rule"]
    sp = bill.filter(pl.col("setup") == f"beta_{srule}").sort("pct")
    c0 = pg["electricity_cost_sek_median"][0]
    rows = []
    for pct in REPORT_PCTS:
        r = pg.row(pct, named=True)
        rc = cp.row(pct, named=True)
        rs = sp.row(pct, named=True)
        rows.append([f"{pct} %", r["n_parks"], f"{r['kwh']:.0f}",
                     f"{r['load_weighted_price_eur_mwh_median']:.1f}",
                     kr(r["electricity_cost_sek_median"]),
                     f"{(r['electricity_cost_sek_median'] / c0 - 1) * 100:+.1f} %",
                     f"{kr(r['electricity_cost_sek_p5'])}–{kr(r['electricity_cost_sek_p95'])}",
                     kr(r["whole_bill_sek_median"]),
                     kr(rc["electricity_cost_sek_median"]),
                     kr(rs["electricity_cost_sek_median"])])
    res = md_table(["built", "parks", "Nov kWh", "load-weighted SE4 €/MWh (p50)",
                    "electricity cost kr (p50)", "vs actual", "p5–p95 kr", "whole bill kr (p50)",
                    "capped 2.0 GW: electricity kr (p50)",
                    f"β {srule} (sensitivity): electricity kr (p50)"], rows)
    o = out["other_costs"]
    other = md_table(["part (incl. VAT)", "kr"], [
        ["energy tax", kr(o["energy_tax_sek"])], ["grid fee, fixed part", kr(o["grid_fixed_sek"])],
        ["grid fee, per kWh", kr(o["grid_transfer_sek"])],
        ["supplier fixed fee", kr(o["supplier_fee_sek"])], ["sum", kr(o["total_sek"])]])
    sh = cal["ref_month_share"]
    shares = md_table(["month"] + [str(k) for k in range(1, 13)],
                      [["share of the reference-year total"] + [f"{sh[k] * 100:.1f} %" for k in range(1, 13)]])
    lm = sens_df.filter(pl.col("kind") == "load_model")
    srows = [[r["variant"], r["heat_pump"], r["calibration"], f"{r['floor_area_m2']:g}",
              f"{r['ref_year_heat_kwh']:.0f}",
              f"{r['ref_year_total_kwh']:.0f}",
              f"{r['ref_year_nov_share'] * 100:.1f} %", f"{r['ref_year_spf']:.2f}",
              f"{r['nov_kwh']:.0f}", kr(r["cost_sek_pct000"]), kr(r["cost_sek_pct050"]),
              f"{(r['cost_sek_pct050'] / r['cost_sek_pct000'] - 1) * 100:+.1f} %",
              f"{(r['cost_sek_pct100'] / r['cost_sek_pct000'] - 1) * 100:+.1f} %"]
             for r in lm.iter_rows(named=True)]
    sens = md_table(["load model", "heat pump", "heat calibrated from", "house m²",
                     f"heat {m0['reference_year']} kWh",
                     f"el {m0['reference_year']} kWh", f"Nov share of {m0['reference_year']}",
                     "SPF (heat/el)",
                     "Nov 2026 kWh", "cost 0 % kr", "cost 50 % kr", "50 % vs 0 %",
                     "100 % vs 0 %"], srows)
    crows = []
    for r in sens_df.filter(pl.col("kind").str.starts_with("contract")).iter_rows(named=True):
        crows.append([r["kind"].split(":")[1], r["variant"]]
                     + [f"{r[f'price_eur_mwh_pct{p:03d}']:.1f} / {kr(r[f'cost_sek_pct{p:03d}'])}"
                        for p in (0, 25, 50, 100)])
    contracts = md_table(["setup", "price weighting", "0 % (€/MWh / kr)", "25 %", "50 %", "100 %"],
                         crows)
    mrows = [[r["variant"]] + [kr(r[f"cost_sek_pct{p:03d}"]) for p in (0, 25, 50, 100)]
             + [kr(r["cost_sek_pct000"] - r["cost_sek_pct050"]),
                f"{(r['cost_sek_pct050'] / r['cost_sek_pct000'] - 1) * 100:+.1f} %"]
             for r in sens_df.filter(pl.col("kind") == "markup").iter_rows(named=True)]
    markups = md_table(["markup (excl. VAT)", "0 % kr", "25 %", "50 %", "100 %",
                        "saving at 50 % kr", "50 % vs 0 %"], mrows)
    hp = central["heat_pump_kwh"][in_month].sum()
    hh = central["household_kwh"][in_month].sum()
    tm = np.nanmean(np.where(in_month, central["cop_space_heat"], np.nan))
    block = f"""{START}

Last run: {dt.date.today()} ({runtime:.0f} s). Population weights (SCB {P['temperature']['population_year']}):
{', '.join(f"{p['name']} {pop[p['kommun_code']]:,}".replace(',', ' ') for p in P['temperature']['points'])}.

### November 2026 bill (page model: central production, without Aurora, β {out['setup']['rule']}, uncapped; median over {out['k_draws']} draws)

{res}

- November: {out['kwh']:.0f} kWh ({hh:.0f} household, {hp:.0f} heat pump; mean space-heat COP {tm:.2f}).
- Actual SE4 November: plain mean {out['actual_mean_price_eur_mwh']:.1f} €/MWh, load-weighted
  {out['actual_load_weighted_price_eur_mwh']:.1f} €/MWh.
- Electricity cost = Σ load × (spot × {b['eur_sek']} SEK/EUR + {b['markup_ore_kwh']} öre/kWh) × {1 + b['vat']:.2f}.
- Whole bill = electricity cost + the parts below (they do not change with the counterfactual):

{other}

### Reference year {m0['reference_year']}: calibration and monthly shares of the central (air-to-water) house

{shares}

Calibration: a {cal['calib_heat_pump']} heat pump in the statistic's house uses {cal['calib_total_kwh']:.0f} kWh
({m0['calibration']['statistic']}), of which {cal['calib_hp_kwh']:.0f} kWh heat pump and
{cal['household_kwh_year']:.0f} kWh hushållsel; its seasonal performance factor is {cal['calib_spf']:.2f}.
That gives the statistic's house ({cal['calib_floor_area_m2']:g} m²) a heat demand of {cal['calib_heat_kwh']:.0f} kWh
({cal['calib_heat_kwh'] / cal['calib_floor_area_m2']:.0f} kWh/m²). The model villa has {cal['floor_area_m2']:g} m² (× {cal['area_scale']:.4f}):
space heat coefficient {cal['c_kwh_per_kh']:.4f} kWh heat per K·h,
hot water {cal['d_kwh_heat_per_qh'] * cal['ref_n_qh']:.0f} kWh heat per year, total heat {cal['ref_heat_kwh']:.0f} kWh.

The same heat with the {cal['heat_pump']} pump (central): heat-pump electricity {cal['ref_hp_kwh']:.0f} kWh,
seasonal performance factor (heat / heat-pump electricity) **{cal['ref_spf']:.2f}**, annual total
**{cal['ref_total_kwh']:.0f} kWh** incl. hushållsel ({cal['ref_total_kwh'] / cal['calib_total_kwh'] * 100 - 100:+.1f} % vs the
ground-source statistic's house).

### Sensitivity: load model (page model; heat demand re-calibrated per variant; pump swaps keep the heat demand)

{sens}

### Sensitivity: contract type (median over draws; price and electricity cost for the central load)

`load` = per-QH variable price (the headline); `flat` = plain November average price;
`area_profile` = average weighted by SE4 consumption (eSett), the usual basis of a
"månadspris" contract.

{contracts}

### Sensitivity: supplier markup (central load, page model; central is {b['markup_ore_kwh']} öre/kWh)

The markup adds the same kr to both bills, so the saving in kr does not change; only the
level and the percentage do.

{markups}

### Checks

{chr(10).join('- ' + c for c in out['checks'])}

{END}"""
    pre, rest = txt.split(START, 1)
    post = rest.split(END, 1)[1]
    readme.write_text(pre + block + post)


if __name__ == "__main__":
    main()
