"""Step 7d: write site/data/*.json, the website's only data source.

Usage:
    uv run --package export-site-data export-site-data [--final]

Step 15E (user 2026-12-17): the page shows the micro-Euphemia model, data/sim-mm run
central_combined, through data/sim-mm-site/site.json (tools/sim-mm-site: the page-facing
extract plus one run per refuser group). The beta model (data/sim) is no longer read.

Reads data/sim-mm-site/site.json, data/market/*.pqt (step 5; se3_prodcons.pqt and
nuclear_capacity_se3.json for the SE3 nuclear numbers), data/wind-parks/*.toml and
INDEX.md (step 2), data/wind-parks-se3/*.toml (15A), data/vetoed-production-parks.csv and
data/vetoed-production-se3-parks.csv (step 4, 15A), data/household/site.json (step 12: the
model heat-pump villa; its bill per pct now comes from data/sim-mm-site), data/market/barseback.json
(step 16).
Writes into site/data/:

    sim.json  market.json  parks.json  household.json  display.json  manifest.json
    downloads/parks.csv  downloads/sim-summary.csv  downloads/daily-max.csv

Every key read from data/sim-mm-site goes through `req()`, which stops the export with the full
key path when it is missing: if the model output changes, fix the mapping here, never in the
site JS.

Provisional inputs are exported (marked `provisional: true`, and the page shows a banner).
`--final` refuses to export when anything is provisional, for a release build.

display.json (editorial pass 4, user 2026-12-16) holds the EUR/SEK rate the page uses to show
prices in kr/kWh: the latest Riksbank SEKEURPMI daily observation, fetched over TLS (verified)
from the SWEA API. `--no-fetch` reuses the rate already recorded in site/data/display.json, so
a rebuild is reproducible. The model and every exported price stay in EUR/MWh.
Editorial pass 5: display.json also holds `vat` (the household model's 25 %, Skatteverket
[SKV-MOMS]); the page shows prices incl. VAT: kr/kWh = EUR/MWh x eur_sek x (1 + vat) / 1000.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx
import polars as pl
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
OUT = SITE / "data"
SITE_CONFIG = SITE / "site.config.json"

# step 15E: the page's model (micro-Euphemia, data/sim-mm central_combined, page extract)
MM_SITE_JSON = ROOT / "data" / "sim-mm-site" / "site.json"
MM_RUN = "central_combined"
MODEL_PROVISIONAL = False          # signed off by the user 2026-12-18; True shows the "Preliminära siffror" banner
PCT_STEP = 5                       # the model's pct grid (the slider's step)
PRICES = ROOT / "data" / "market" / "prices.pqt"
HEADROOM = ROOT / "data" / "market" / "headroom.pqt"
# the method's "Hösten" paragraph: SE3 nuclear (eSett production; installed MW from SvK, sourced)
SE3_PRODCONS = ROOT / "data" / "market" / "se3_prodcons.pqt"
NUCLEAR_CAPACITY = ROOT / "data" / "market" / "nuclear_capacity_se3.json"
# step 16: the "Om Barsebäck hade varit igång" toggle (facts always; the run's block in
# data/sim-mm-site/site.json `barseback` only after sim-mm run central_combined_barseback)
BARSEBACK = ROOT / "data" / "market" / "barseback.json"
BB_RUN = "central_combined_barseback"
# step 17: Ringhals 1-2 (placed in the grid), alone and with Barsebäck; each
# toggle scenario is a site.json block with the same shape, read on the page with the key prefix
# "<key>/" (sim.json / household.json)
RINGHALS = ROOT / "data" / "market" / "ringhals12.json"
SCEN_RUNS = {"barseback": BB_RUN, "ringhals": "central_combined_ringhals",
             "barseback_ringhals": "central_combined_barseback_ringhals"}
SCEN_PLANTS = {"barseback": ("barseback",), "ringhals": ("ringhals",),
               "barseback_ringhals": ("barseback", "ringhals")}
# the method's Energiforsk/Profu paragraph: their figures (hand-entered, sourced) and our model's
# number for the same build (data/sim-mm-site/site.json `energiforsk`, sim-mm run profu_se4_offshore)
ENERGIFORSK = ROOT / "data" / "market" / "energiforsk_2026_1213.json"
PARKS_DIR = ROOT / "data" / "wind-parks"
INDEX_MD = PARKS_DIR / "INDEX.md"
# step 15E: the parks table lists both zones (TOMLs are the source of truth for SE3)
PARKS_DIRS = {"SE4": PARKS_DIR, "SE3": ROOT / "data" / "wind-parks-se3"}
PROD_PARKS_CSVS = {"SE4": ROOT / "data" / "vetoed-production-parks.csv",
                   "SE3": ROOT / "data" / "vetoed-production-se3-parks.csv"}
PRODUCTIONS = [ROOT / "data" / "vetoed-production.pqt", ROOT / "data" / "vetoed-production-se3.pqt"]
# SE3 parks left out of the model because their zone is uncertain (leaning SE2; 15A lead
# decision, in_scope = false in their TOMLs, pending user sign-off)
UNCERTAIN_ZONE_SE3 = ("sylen", "gavle-ost")
HOUSEHOLD_JSON = ROOT / "data" / "household" / "site.json"     # step 12
HOUSEHOLD_PARAMS = ROOT / "data" / "household" / "params.toml"
# Editorial pass 4: the display rate for kr/kWh (presentation only; the model is in EUR/MWh)
FX_SERIES = "SEKEURPMI"
FX_LATEST_URL = f"https://api.riksbank.se/swea/v1/Observations/Latest/{FX_SERIES}"
FX_SOURCE = "Sveriges Riksbank, SWEA API, series SEKEURPMI (SEK per EUR, daily fixing)"
FX_PLAUSIBLE = (8.0, 15.0)      # SEK per EUR; outside this the fetch is treated as broken
FX_MAX_AGE_DAYS = 7             # warn if the latest observation is older than this
DISPLAY_JSON = OUT / "display.json"
# Editorial pass 5 (user 2026-12-16): prices on the page include VAT. The rate is the household
# model's `vat` (data/household/params.toml), sourced from Skatteverket [SKV-MOMS]; the source
# row is read from data/household/README.md so the page cites the same source as the bill.
HOUSEHOLD_README = ROOT / "data" / "household" / "README.md"
VAT_SOURCE_ID = "SKV-MOMS"
# Step 12: kr on the page are rounded to this step (no false precision), kWh to KWH_STEP.
NB_PCT = 50          # the method's neighbour-response sentence (household.json neighbour_band)
KR_STEP = 10
KWH_STEP = 10

TZ = ZoneInfo("Europe/Stockholm")
# A day counts as "lower" only if its bar is at least this much below the actual daily max
# (step 7e review M1: at low pct, drops of cents would otherwise count).
DAY_LOWER_BY_EUR_MWH = 5.0
# "Vems nej?" groups (step 15E): TOML rejection.decided_by, over the parks of both zones
VEMS_GROUPS = ("municipality", "courts_and_county", "government")

WARNINGS: list[str] = []


def warn(msg: str) -> None:
    WARNINGS.append(msg)
    print(f"WARNING: {msg}", file=sys.stderr, flush=True)


def die(msg: str) -> None:
    sys.exit(f"export-site-data: {msg}")


def req(d, *path, src="data/sim-mm-site/site.json"):
    """d[path[0]][path[1]]... or stop with the full key path (plan review B2)."""
    cur = d
    for i, k in enumerate(path):
        if not isinstance(cur, dict) or k not in cur:
            die(f"missing key {'.'.join(map(str, path[: i + 1]))!r} in {src} "
                f"(have: {sorted(cur)[:20] if isinstance(cur, dict) else type(cur).__name__}). "
                f"Fix the mapping in tools/export-site-data/export_site_data.py.")
        cur = cur[k]
    return cur


def r(x, nd):
    if x is None:
        return None
    v = round(float(x), nd)
    return int(v) if nd == 0 else v


def rl(xs, nd):
    return [r(x, nd) for x in xs]


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def git(*args) -> str:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                              check=True).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""


def parse_utc(s: str) -> dt.datetime:
    t = dt.datetime.fromisoformat(s)
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


def period_block(start_utc: str, end_utc: str, n_qh: int) -> dict:
    s, e = parse_utc(start_utc), parse_utc(end_utc)  # end exclusive
    return {"start_utc": s.isoformat(), "end_utc": e.isoformat(), "n_qh": n_qh,
            "first_day_local": s.astimezone(TZ).date().isoformat(),
            "last_day_local": (e - dt.timedelta(minutes=15)).astimezone(TZ).date().isoformat()}


# ---- sim.json (step 15E: the micro-Euphemia model) ----------------------------------------
def pkeys(grid):
    return [str(p) for p in grid]


def build_sim(src: dict) -> dict:
    """The page's single model (step 15E, user 2026-12-17): data/sim-mm run central_combined
    (SE3 + SE4 cleared per QH with micro-Euphemia, one nested build order over all parks of both
    zones), as extracted for the page by tools/sim-mm-site. Per-pct blocks are objects keyed by
    the pct (the slider's value) on the model's grid."""
    w = "data/sim-mm-site/site.json"
    if req(src, "run", src=w) != MM_RUN:
        die(f"{w} is for run {src.get('run')}, the page shows {MM_RUN}")
    grid = req(src, "pct_grid", src=w)
    if grid != list(range(0, 101, PCT_STEP)):
        die(f"{w} pct grid {grid} is not 0..100 in steps of {PCT_STEP}")
    K = pkeys(grid)
    bp = req(src, "by_pct", src=w)
    if sorted(bp, key=int) != K:
        die(f"{w} by_pct keys {list(bp)} are not the pct grid")
    pk = req(src, "parks", src=w)
    base = req(src, "baseline", src=w)
    t0, t1 = req(base, "period_utc", src=w)
    n_used, n_excl = req(base, "n_qh_used", src=w), req(base, "n_qh_excluded", src=w)
    out = {
        "schema_version": 2,
        # step 15E: the model has pending sign-offs (15B demand response, 15C Konti-Skan/SwePol
        # and neighbour elasticities, 15A SE3 production level and out-of-scope parks), so the
        # page keeps its "Preliminära siffror" banner until they are signed off
        "provisional": MODEL_PROVISIONAL,
        "model": {"name": "micro-Euphemia", "run": MM_RUN, "source": w,
                  "readme": "data/sim-mm/README.md, data/sim-mm-site/README.md"},
        "period": {**period_block(t0, t1, req(base, "full_grid_n_qh", src=w)),
                   "n_qh_used": n_used, "n_qh_excluded": n_excl},
        "k_draws": req(src, "provenance", "k_draws", src=w),
        "pct_grid": grid, "pct_step": PCT_STEP, "pct": {k: int(k) for k in K},
        "build": {
            "n_parks": req(pk, "n_parks", src=w), "n_parks_se3": req(pk, "n_se3", src=w),
            "n_parks_se4": req(pk, "n_se4", src=w), "total_gw": r(req(pk, "gw_total", src=w), 2),
            "total_gw_se3": r(req(pk, "gw_se3", src=w), 2), "total_gw_se4": r(req(pk, "gw_se4", src=w), 2),
            "n_parks_at_pct": {k: req(bp, k, "n_parks", src=w) for k in K},
            "n_parks_se3_at_pct_mean": {k: r(req(bp, k, "n_parks_se3_mean", src=w), 1) for k in K},
            "n_parks_se4_at_pct_mean": {k: r(req(bp, k, "n_parks_se4_mean", src=w), 1) for k in K},
            "mean_gw_at_pct": {k: r(req(bp, k, "built_gw_se3_mean", src=w)
                                    + req(bp, k, "built_gw_se4_mean", src=w), 2) for k in K},
        },
        "baseline": {
            "n_qh": n_used,
            "mean_price_se4_eur_mwh": r(req(base, "mean_price_se4_eur_mwh", src=w), 1),
            "mean_price_se3_eur_mwh": r(req(base, "mean_price_se3_eur_mwh", src=w), 1),
        },
        # median over draws of each draw's period mean (the page's statistic)
        "mean_price_se4_median": {k: r(req(bp, k, "mean_price_se4_median_eur_mwh", src=w), 1) for k in K},
        "mean_price_se3_median": {k: r(req(bp, k, "mean_price_se3_median_eur_mwh", src=w), 1) for k in K},
    }
    if out["build"]["n_parks"] != out["build"]["n_parks_se3"] + out["build"]["n_parks_se4"]:
        die(f"{w}: SE3 + SE4 parks do not add up")
    for k in K:
        if out["build"]["n_parks_at_pct"][k] != int(int(k) / 100 * out["build"]["n_parks"] + 0.5):
            die(f"{w}: n_parks at {k} % is not round-half-up of {out['build']['n_parks']}")
    mp = out["mean_price_se4_median"]
    if mp["0"] != out["baseline"]["mean_price_se4_eur_mwh"]:
        die("mean SE4 price at pct 0 is not the actual")
    if any(mp[b] > mp[a] for a, b in zip(K, K[1:])):
        die("the median mean SE4 price rises with pct")

    # who refused: one micro-Euphemia run per group (all of the group's parks in SE3 and SE4)
    rf = req(src, "refusers", src=w)
    groups = {}
    for g in VEMS_GROUPS:
        gs = req(rf, g, src=w)
        groups[g] = {"decided_by": gs["decided_by"], "n_parks": gs["n_parks"],
                     "n_se3": gs["n_se3"], "n_se4": gs["n_se4"], "total_gw": r(gs["total_gw"], 2),
                     "mean_price_se4_eur_mwh": r(gs["mean_price_se4_eur_mwh"], 1)}
    ga = req(rf, "all", src=w)
    al = {"n_parks": ga["n_parks"], "n_se3": ga["n_se3"], "n_se4": ga["n_se4"],
          "total_gw": r(ga["total_gw"], 2), "mean_price_se4_eur_mwh": r(ga["mean_price_se4_eur_mwh"], 1)}
    for g in [*groups.values(), al]:
        # from the rounded values, so the table's arithmetic adds up (editorial pass 4)
        g["delta_mean_price_se4_eur_mwh"] = r(g["mean_price_se4_eur_mwh"]
                                              - out["baseline"]["mean_price_se4_eur_mwh"], 1)
        if g["delta_mean_price_se4_eur_mwh"] > 0:
            die(f"Vems nej?: building parks raises the mean SE4 price ({g})")
    if sum(g["n_parks"] for g in groups.values()) != al["n_parks"]:
        die("refuser groups do not partition the model's parks")
    if al["n_parks"] != out["build"]["n_parks"] or al["mean_price_se4_eur_mwh"] != mp["100"]:
        die("Vems nej? total differs from the slider at 100 %")
    out["by_refuser"] = {"order": list(VEMS_GROUPS), "groups": groups, "all": al}

    # the method's extrapolation caveat (two numbers)
    out["caveat"] = {
        "pct_half": 50,
        "share_outside_validated_half": r(req(bp, "50", "share_points_outside_validated", src=w), 3),
        "pct_all": 100,
        # price within 0.5 EUR/MWh of the -2 EUR/MWh lowest supply step ("strax under noll")
        "share_near_zero_se4_all": r(req(bp, "100", "share_qhdraw_near_floor_se4", src=w), 3),
    }
    # the method's neighbour-response sentence (15C-2 sign-off): elasticities x0.25 and x4 at
    # 50 % built; the bill numbers are in household.json (neighbour_band)
    out["neighbour_band"] = {"pct": NB_PCT, "k_draws": req(src, "neighbour_band", "k_draws_x4", src=w)}
    out["daily_max"] = build_daily_max(src, out["period"], K)
    dm = out["daily_max"]
    # both sides are rounded to 0.1, so they may differ by one rounding step
    if any(abs(dm["mean_p50"][k] - r(req(bp, k, "mean_daily_max_se4_p50_eur_mwh", src=w), 1)) > 0.101
           for k in K):
        die("daily_max mean_p50 differs from the sim-mm summary")
    for key in SCEN_RUNS:
        if key not in src:
            continue
        out[key] = build_sim_scenario(key, src[key], out, K)
        # the chart's fixed y axis covers every scenario, so it does not jump on the toggle
        bd = out[key]["daily_max"]
        dm["axis_max_eur_mwh"] = max(dm["axis_max_eur_mwh"],
                                     *(v for k in K for v in bd["p50"][k] + bd["se3_p50"][k]))
    return out


def build_energiforsk(src: dict, sim: dict) -> dict | None:
    """Energiforsk rapport 2026:1213 (Profu) next to our model on the same build (+1 300 MW of
    offshore wind in SE4 only, DK2 offshore profile). The copy's words are guarded here:
    "drygt" (theirs > 9 % both years), "en mindre andel" (ours below theirs), "ungefär dubbelt så
    mycket" (our EUR/MWh drop 1.5-2.5x theirs), "tre till fyra gånger så dyr" (price level ratio,
    arithmetic and load-weighted, within 3-4)."""
    if "energiforsk" not in src:
        return None
    w, wf = "data/sim-mm-site/site.json energiforsk", "data/market/energiforsk_2026_1213.json"
    ef = json.loads(ENERGIFORSK.read_text())
    for k in ("report", "url_pdf", "added_mw", "by_year", "source_table", "zone"):
        req(ef, k, src=wf)
    if not ef["url_pdf"].startswith("https://energiforsk.se/") or ef["zone"] != "SE4":
        die(f"{wf}: url or zone")
    yrs = ef["by_year"]
    shares = [(y["reference_eur_mwh"] - y["scenario_eur_mwh"]) / y["reference_eur_mwh"] for y in yrs]
    drops = [y["reference_eur_mwh"] - y["scenario_eur_mwh"] for y in yrs]
    ours = req(src, "energiforsk", "by_capacity", str(ef["added_mw"]), src=w)
    if ours["nameplate_mw"] != ef["added_mw"]:
        die("Energiforsk comparison: our run's MW differ from theirs")
    o_share, o_drop = ours["share_drop_mean_price_se4"], -ours["delta_mean_price_se4_eur_mwh"]
    their_ref = sum(y["reference_eur_mwh"] for y in yrs) / len(yrs)
    ratio_drop = o_drop / (sum(drops) / len(drops))
    ratio_level = sim["baseline"]["mean_price_se4_eur_mwh"] / their_ref
    if not all(0.09 < x < 0.10 for x in shares):
        die(f"Energiforsk: their shares {shares} are not 'drygt 9 %'")
    if not 0 < o_share < min(shares):
        die(f"Energiforsk: our share {o_share} is not smaller than theirs")
    if not 1.5 <= ratio_drop <= 2.5:
        die(f"Energiforsk: our EUR/MWh drop is {ratio_drop:.2f}x theirs, not 'ungefär dubbelt'")
    if not 3 <= ratio_level <= 4:
        die(f"Energiforsk: price level ratio {ratio_level:.2f} is not 'tre till fyra gånger'")
    return {
        "theirs": {"report": ef["report"], "url_pdf": ef["url_pdf"], "source": wf,
                   "source_table": ef["source_table"], "added_mw": ef["added_mw"], "zone": ef["zone"],
                   "years": [y["year"] for y in yrs],
                   "pct_drop": [r(100 * x, 1) for x in shares],
                   "drop_eur_mwh": [r(x, 1) for x in drops],
                   "reference_eur_mwh": [y["reference_eur_mwh"] for y in yrs]},
        "ours": {"run": req(src, "energiforsk", "run", src=w), "added_mw": int(ours["nameplate_mw"]),
                 "pct_drop": r(100 * o_share, 1), "drop_eur_mwh": r(o_drop, 1)},
        "ratio_drop": r(ratio_drop, 2), "ratio_price_level": r(ratio_level, 2),
    }


# daily max per day may rise slightly with Barsebäck under flow-based coupling (cf. 15E); same
# tolerance as site/tests/check-numbers.mjs RISE for the wind-only bars
BB_DAY_RISE_EUR_MWH = 2.0
SCEN_ZONE = {"barseback": "SE4", "ringhals": "SE3"}   # build_plant_facts checks the files say the same


def build_sim_scenario(key: str, bb: dict, sim: dict, K: list[str]) -> dict:
    """A toggle scenario (step 16 Barsebäck, step 17 Ringhals 1-2 and both): its sim-mm run on the
    page's build orders (all of them, or the first k) plus the plant(s) at full net output every
    QH, anchored on the actual system, so pct 0 is the plant(s) alone. Same shapes as the
    wind-only blocks, so the page reads it with the key prefix "<key>/". With fewer draws than the
    page's run the medians come from other draws, so the wind-only comparisons only warn."""
    w = f"data/sim-mm-site/site.json {key}"
    run = SCEN_RUNS[key]
    if req(bb, "run", src=w) != run or req(bb, "anchor", src=w) != MM_RUN:
        die(f"{w}: run {bb.get('run')} anchored on {bb.get('anchor')}, expected {run} on {MM_RUN}")
    k_draws = bb.get("k_draws", sim["k_draws"])
    if k_draws > sim["k_draws"]:
        die(f"{w}: {k_draws} draws, more than the page's {sim['k_draws']}")
    strict = k_draws == sim["k_draws"]
    check = die if strict else warn
    bp = req(bb, "by_pct", src=w)
    if sorted(bp, key=int) != K:
        die(f"{w} by_pct keys {list(bp)} are not the pct grid")
    dm, wdm = req(bb, "daily_max", src=w), sim["daily_max"]
    D = wdm["n_days"]
    p50 = {k: rl(req(dm, "p50_se4", k, src=w), 1) for k in K}
    s3 = {k: rl(req(dm, "p50_se3", k, src=w), 1) for k in K}
    if any(len(p50[k]) != D or len(s3[k]) != D for k in K):
        die(f"{w} daily_max arrays are not one value per day of the page's {D} days")
    mp = {k: r(req(bp, k, "mean_price_se4_median_eur_mwh", src=w), 1) for k in K}
    if any(mp[b] > mp[a] for a, b in zip(K, K[1:])):
        die(f"{w}: the median mean SE4 price rises with pct")
    if mp["0"] > sim["mean_price_se4_median"]["0"]:
        die(f"{w}: the mean SE4 price with the plant(s) alone is above the actual one")
    if any(mp[k] > sim["mean_price_se4_median"][k] for k in K):
        check(f"{w}: the median mean SE4 price is above the wind-only one")
    # a plant outside SE4 (Ringhals, SE3) can raise SE4's price in single QHs under flow-based
    # coupling (step 17: on 2026-11-12 with Ringhals as plain SE3 supply too), so a day above the
    # wind-only one only warns; Barsebäck sits in SE4 itself and keeps the strict check
    day_check = check if all(SCEN_ZONE[p_] == "SE4" for p_ in SCEN_PLANTS[key]) else warn
    for k in K:
        for i in range(D):
            if p50[k][i] > wdm["p50"][k][i] + BB_DAY_RISE_EUR_MWH:
                day_check(f"{w}: SE4 daily max at {k} %, {wdm['days'][i]} is more than "
                      f"{BB_DAY_RISE_EUR_MWH} EUR/MWh above the wind-only one")
    mean = lambda a: sum(a) / len(a)   # noqa: E731
    plants = req(bb, "plants", src=w) if key != "barseback" else [
        {"plant": "barseback", "zone": req(bb, "zone", src=w), "net_mw_total": req(bb, "net_mw_total", src=w),
         "source": req(bb, "source", src=w)}]
    if tuple(x["plant"] for x in plants) != SCEN_PLANTS[key]:
        die(f"{w}: plants {[x['plant'] for x in plants]} != {SCEN_PLANTS[key]}")
    out = {"run": run, "anchor": MM_RUN, "k_draws": k_draws,
           "plants": [{"plant": x["plant"], "zone": x["zone"], "net_mw_total": x["net_mw_total"],
                       **({"extra_supply_ptdf": x["extra_supply_ptdf"]} if "extra_supply_ptdf" in x else {})} for x in plants],
           **({"zone": plants[0]["zone"], "net_mw_total": plants[0]["net_mw_total"],
               "source": plants[0]["source"]} if key == "barseback" else {}),
           "mean_price_se4_median": mp,
           "daily_max": {"p50": p50, "se3_p50": s3,
                         "mean_p50": {k: r(mean(p50[k]), 1) for k in K},
                         "mean_se3_p50": {k: r(mean(req(dm, "p50_se3", k, src=w)), 1) for k in K}}}
    if any(abs(out["daily_max"]["mean_p50"][k]
               - r(req(bp, k, "mean_daily_max_se4_p50_eur_mwh", src=w), 1)) > 0.101 for k in K):
        die(f"{w}: daily_max mean_p50 differs from its by_pct summary")
    if any(out["daily_max"]["mean_p50"][b] > out["daily_max"]["mean_p50"][a] for a, b in zip(K, K[1:])):
        warn(f"{w}: the mean daily max rises with pct somewhere")
    return out


def build_daily_max(src: dict, period: dict, K: list[str]) -> dict:
    """The centrepiece chart: per local day the actual SE4/SE3 daily max, and per pct the p50
    across draws of each draw's daily max, for SE4 (bars) and SE3 (line, moves with the slider)."""
    w = "data/sim-mm-site/site.json daily_max"
    dm = req(src, "daily_max")
    days = req(dm, "days", src=w)
    D = len(days)
    if days[0] != period["first_day_local"] or days[-1] != period["last_day_local"]:
        die(f"daily_max days {days[0]}..{days[-1]} do not match the period {period}")
    se4, se3 = rl(req(dm, "actual_se4", src=w), 1), rl(req(dm, "actual_se3", src=w), 1)
    p50 = {k: rl(req(dm, "p50_se4", k, src=w), 1) for k in K}
    s3 = {k: rl(req(dm, "p50_se3", k, src=w), 1) for k in K}
    if any(len(p50[k]) != D or len(s3[k]) != D for k in K) or len(se4) != D or len(se3) != D:
        die("daily_max arrays have the wrong shape")
    if p50["0"] != se4 or s3["0"] != se3:
        die("daily_max p50 at pct 0 is not the actual daily max")
    mean = lambda a: sum(a) / len(a)   # noqa: E731
    return {"tz": req(dm, "tz", src=w), "statistic": req(dm, "statistic", src=w),
            "n_days": D, "days": days, "n_qh": req(dm, "n_qh", src=w),
            "actual_se4": se4, "actual_se3": se3,
            "mean_actual_se4": r(mean(se4), 1), "mean_actual_se3": r(mean(se3), 1),
            "max_actual_se4": max(se4),
            # the chart's fixed y axis covers every value drawn at any pct
            "axis_max_eur_mwh": max([*se4, *se3, *(v for k in K for v in p50[k] + s3[k])]),
            "mean_p50": {k: r(mean(p50[k]), 1) for k in K},
            "mean_se3_p50": {k: r(mean(req(dm, "p50_se3", k, src=w)), 1) for k in K},
            "mean_drop": {k: r(mean(se4) - mean(p50[k]), 1) for k in K},
            "lower_by_eur_mwh": DAY_LOWER_BY_EUR_MWH,
            "n_days_lower": {k: sum(a - b >= DAY_LOWER_BY_EUR_MWH - 1e-9 for a, b in zip(se4, p50[k]))
                             for k in K},
            "p50": p50, "se3_p50": s3}


# ---- household.json (step 12; step 15E: the bill from the micro-Euphemia run) --------------
def rnd(x: float, step: int) -> int:
    return int(step * round(float(x) / step))


def build_household(sim: dict, mm: dict) -> dict:
    """The November bill of the model villa: the median over draws of each draw's November
    electricity cost from the page's model run (data/sim-mm-site bill, computed with
    tools/household-bill's electricity_cost_sek), rounded to KR_STEP. The house, its load and the
    other costs come from data/household/site.json (step 12)."""
    w = "data/household/site.json"
    if not HOUSEHOLD_JSON.exists():
        die(f"{w} not found: run step 12 (household-bill) first")
    src = json.loads(HOUSEHOLD_JSON.read_text())
    wm = "data/sim-mm-site/site.json bill"
    bill = req(mm, "bill", src=wm)
    K = pkeys(sim["pct_grid"])
    cost = {k: req(mm, "by_pct", k, "nov_bill_sek_median", src=wm) for k in K}
    if abs(cost["0"] - req(src, "electricity_cost_sek", src=w)[0]) > 0.01 \
            or abs(req(bill, "actual_sek", src=wm) - cost["0"]) > 0.01:
        die(f"{wm}: the bill at pct 0 is not the actual bill of {w}")
    if abs(req(bill, "kwh", src=wm) - req(src, "kwh", src=w)) > 1e-3 \
            or req(bill, "month", src=wm) != req(src, "month", src=w):
        die(f"{wm}: kWh or month differ from {w}")
    if any(cost[b] > cost[a] + 1e-9 for a, b in zip(K, K[1:])):
        die(f"{wm}: the electricity cost rises with pct")
    other = req(src, "other_costs", "total_sek", src=w)
    par = req(src, "params", src=w)
    if abs(req(bill, "eur_sek", src=wm) - par["eur_sek"]) > 1e-9:
        die(f"{wm}: EUR/SEK differs from {w}")
    cost_kr = {k: rnd(c, KR_STEP) for k, c in cost.items()}
    scen = {}
    for key in SCEN_RUNS:
        if key not in sim:
            continue
        # step 16/17: the bill with the plant(s); the saving is against the actual bill
        wb = f"data/sim-mm-site/site.json {key}"
        bcost = {k: req(mm, key, "by_pct", k, "nov_bill_sek_median", src=wb) for k in K}
        bkr = {k: rnd(c, KR_STEP) for k, c in bcost.items()}
        if bkr["0"] > cost_kr["0"]:
            die(f"{wb}: the bill with the plant(s) alone is above the actual bill")
        if any(bkr[k] > cost_kr[k] for k in K):
            (die if sim[key]["k_draws"] == sim["k_draws"] else warn)(
                f"{wb}: the bill is above the wind-only bill at {[k for k in K if bkr[k] > cost_kr[k]]} %")
        if any(bcost[b] > bcost[a] + 1e-9 for a, b in zip(K, K[1:])):
            warn(f"{wb}: the bill rises with pct somewhere")
        scen[key] = {"electricity_cost_kr": bkr,
                     "saving_kr": {k: cost_kr["0"] - c for k, c in bkr.items()},
                     "whole_bill_kr": {k: rnd(c + other, KR_STEP) for k, c in bcost.items()}}
    # neighbour-response band (15C-2 sign-off, method sentence): the November bill at NB_PCT with
    # neighbour elasticities x0.25 / x4 vs the central run on the same draws, rounded to KR_STEP.
    # The copy says "lower ... higher", so the signs are checked.
    wn = "data/sim-mm-site/site.json neighbour_band"
    nb = req(mm, "neighbour_band", "by_pct", str(NB_PCT), src=wn)
    lo, hi = req(nb, "bill_delta_sek_x0.25", src=wn), req(nb, "bill_delta_sek_x4", src=wn)
    if not (lo <= -KR_STEP / 2 and hi >= KR_STEP / 2):    # also: never "ungefär 0 kr"
        die(f"{wn} at {NB_PCT} %: x0.25 {lo} / x4 {hi}; the copy assumes lower / higher")
    return {
        "schema_version": 2,
        "model_run": sim["model"]["run"], "k_draws": sim["k_draws"],
        "neighbour_band": {"pct": NB_PCT, "bill_lower_kr_x0_25": rnd(-lo, KR_STEP),
                           "bill_higher_kr_x4": rnd(hi, KR_STEP)},
        "month": req(src, "month", src=w), "days": req(src, "days", src=w),
        # the bill's year, for the copy ("novemberräkning 2026"); month is "YYYY-MM"
        "year": int(req(src, "month", src=w)[:4]),
        "kr_step": KR_STEP,
        "kwh": rnd(req(src, "kwh", src=w), KWH_STEP),
        "electricity_cost_kr": cost_kr,
        # change vs the actual bill, kr (rounded values, so the page's arithmetic adds up)
        "saving_kr": {k: cost_kr["0"] - c for k, c in cost_kr.items()},
        "whole_bill_kr": {k: rnd(c + other, KR_STEP) for k, c in cost.items()},
        "other_costs_kr": rnd(other, KR_STEP),
        "actual_load_weighted_price_eur_mwh": r(req(src, "actual_load_weighted_price_eur_mwh", src=w), 1),
        "actual_mean_price_eur_mwh": r(req(src, "actual_mean_price_eur_mwh", src=w), 1),
        # step 12b: the air-to-water house's modelled electricity (reference year), and the
        # ground-source statistic its heat demand is calibrated from
        "total_kwh_year": rnd(par["total_kwh_year"], 100),
        "household_kwh_year": rnd(par["household_kwh_year"], 100),
        "calibration_total_kwh_year": rnd(par["calibration_total_kwh_year"], 100),
        "heat_kwh_year": rnd(par["heat_kwh_year"], 1000),
        "spf": r(par["spf"], 1),
        "calibration_spf": r(par["calibration_spf"], 1),
        # review 12b: heated area of the model villa (average småhus) and of the statistic's houses
        "floor_area_m2": rnd(par["floor_area_m2"], 1),
        "calibration_floor_area_m2": rnd(par["calibration_floor_area_m2"], 1),
        "reference_year": par["reference_year"],
        "eur_sek": r(par["eur_sek"], 2),
        "markup_ore_kwh": r(par["markup_ore_kwh"], 1),
        "vat": par["vat"],
        "energy_tax_ore_kwh": r(par["energy_tax_ore_kwh"], 1),
        "grid_transfer_ore_kwh": r(par["grid_transfer_ore_kwh"], 1),
        "grid_fixed_kr_month": r(par["grid_fixed_sek_month"], 0),
        "supplier_fee_kr_month": r(par["supplier_fee_sek_month"], 0),
        "balance_temp_c": r(par["balance_temp_c"], 0),
        **scen,
    }


# ---- display.json (editorial pass 4) ------------------------------------------------------
def fetch_fx() -> dict:
    """The latest Riksbank SEKEURPMI daily observation. httpx verifies TLS (certifi); never
    disable that. Stops on anything that does not look like one recent, plausible rate."""
    try:
        resp = httpx.get(FX_LATEST_URL, timeout=60,
                         headers={"User-Agent": "windvotes research (non-commercial)"})
        resp.raise_for_status()
        obs = resp.json()
    except (httpx.HTTPError, ValueError) as e:
        die(f"Riksbank {FX_SERIES} fetch failed ({e}); use --no-fetch to keep the recorded rate")
    if not isinstance(obs, dict) or not isinstance(obs.get("value"), (int, float)) \
            or not isinstance(obs.get("date"), str):
        die(f"Riksbank {FX_SERIES}: unexpected answer {obs!r}")
    day = dt.date.fromisoformat(obs["date"])
    today = dt.datetime.now(TZ).date()
    if day > today:
        die(f"Riksbank {FX_SERIES} observation is dated in the future ({day})")
    if (today - day).days > FX_MAX_AGE_DAYS:
        warn(f"Riksbank {FX_SERIES} latest observation is {day}, {(today - day).days} days old")
    if not FX_PLAUSIBLE[0] < obs["value"] < FX_PLAUSIBLE[1]:
        die(f"Riksbank {FX_SERIES} {obs['value']} is outside {FX_PLAUSIBLE}")
    return {"eur_sek": float(obs["value"]), "date": day.isoformat(), "series": FX_SERIES,
            "source": FX_SOURCE, "url": FX_LATEST_URL,
            "fetched_utc": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()}


def build_display(no_fetch: bool) -> dict:
    """The rate the page converts EUR/MWh to kr/kWh with (kr/kWh = EUR/MWh x eur_sek / 1000).
    Presentation only: the model, sim.json and the downloads stay in EUR/MWh."""
    if no_fetch:
        if not DISPLAY_JSON.exists():
            die(f"--no-fetch: {DISPLAY_JSON.relative_to(ROOT)} has no recorded rate; run without it once")
        fx = req(json.loads(DISPLAY_JSON.read_text()), "fx", src="site/data/display.json")
        for k in ("eur_sek", "date", "series", "source", "url"):
            req(fx, k, src="site/data/display.json fx")
        if fx["series"] != FX_SERIES or not isinstance(fx["eur_sek"], (int, float)) \
                or isinstance(fx["eur_sek"], bool) \
                or not FX_PLAUSIBLE[0] < fx["eur_sek"] < FX_PLAUSIBLE[1]:
            die(f"site/data/display.json fx is not a plausible {FX_SERIES} rate: {fx}")
        try:
            day = dt.date.fromisoformat(fx["date"])
        except (TypeError, ValueError):
            die(f"site/data/display.json fx.date {fx['date']!r} is not an ISO date")
        if day > dt.datetime.now(TZ).date():
            die(f"site/data/display.json fx.date {day} is in the future")
    else:
        fx = fetch_fx()
    return {"schema_version": 1, "fx": fx, "vat": build_vat(),
            "note": "Prices on the page are EUR/MWh x fx.eur_sek x (1 + vat.rate) / 1000 = kr/kWh "
                    "incl. VAT. The model and the downloads are in EUR/MWh excl. VAT."}


def build_vat() -> dict:
    """The VAT rate the page adds to every displayed price (editorial pass 5): the household
    model's `vat` in data/household/params.toml, with its Skatteverket source row from
    data/household/README.md. Not fetched, so --no-fetch re-reads it too."""
    w = "data/household/params.toml"
    try:
        par = tomllib.loads(HOUSEHOLD_PARAMS.read_text())
    except (OSError, tomllib.TOMLDecodeError) as e:
        die(f"{w}: {e}")
    rate = None
    for sec in par.values():
        if isinstance(sec, dict) and "vat" in sec:
            if rate is not None:
                die(f"{w}: more than one `vat`")
            rate = sec["vat"]
    if not isinstance(rate, (int, float)) or isinstance(rate, bool) or not 0 < rate < 0.5:
        die(f"{w}: `vat` {rate!r} is not a plausible VAT rate")
    hh = json.loads(HOUSEHOLD_JSON.read_text()) if HOUSEHOLD_JSON.exists() else {}
    hh_vat = hh.get("params", {}).get("vat")
    if hh_vat is not None and abs(hh_vat - rate) > 1e-12:
        die(f"{w} vat {rate} differs from data/household/site.json params.vat {hh_vat}: re-run step 12")
    m = re.search(rf"^\| {VAT_SOURCE_ID} \| ([^|]+?) \| (https://\S+) \| ([^|]+?) \|$",
                  HOUSEHOLD_README.read_text(), re.M)
    if not m:
        die(f"data/household/README.md has no source row {VAT_SOURCE_ID}")
    return {"rate": float(rate), "source_id": VAT_SOURCE_ID, "source": m.group(1).strip(),
            "url": m.group(2), "quote": m.group(3).strip(), "from": f"{w} vat"}


# ---- market.json --------------------------------------------------------------------------
def build_market() -> dict:
    h = pl.read_parquet(HEADROOM, columns=["ts_utc", "coupled_to_se3", "coupled_to_continent"])
    p = pl.read_parquet(PRICES, columns=["ts_utc", "price_se3_eur_mwh", "price_se4_eur_mwh"])
    d = h.join(p, on="ts_utc", how="inner").sort("ts_utc")
    if d.height != h.height:
        warn(f"market: {h.height - d.height} headroom QH have no price row")
    n = d.height
    se3, cont = d["coupled_to_se3"], d["coupled_to_continent"]
    classes = {
        "both_equal": (se3 & cont).sum() / n,
        "continent_only": (~se3 & cont).sum() / n,
        "se3_only": (se3 & ~cont).sum() / n,
        "between": (~se3 & ~cont).sum() / n,
    }
    if abs(sum(classes.values()) - 1) > 1e-9:
        die("market classes do not sum to 1")
    n_days = d["ts_utc"].dt.convert_time_zone("Europe/Stockholm").dt.date().n_unique()
    t0, t1 = d["ts_utc"][0], d["ts_utc"][-1] + dt.timedelta(minutes=15)
    return {
        "schema_version": 1,
        "period": period_block(t0.isoformat(), t1.isoformat(), n),
        "classes": {k: r(v, 3) for k, v in classes.items()},
        "share_same_as_continent": r(cont.sum() / n, 3),
        "n_days": n_days,
        "mean_price_se4_eur_mwh": r(d["price_se4_eur_mwh"].mean(), 1),
        "mean_price_se3_eur_mwh": r(d["price_se3_eur_mwh"].mean(), 1),
    }


def build_nuclear_se3(period: dict) -> dict:
    """SE3 nuclear for the method's "Hösten" paragraph: the mean eSett production over the
    page's (the model's) period, and the installed capacity from SvK Kraftbalansen (hand-entered,
    sourced, in data/market/nuclear_capacity_se3.json)."""
    w = "data/market/nuclear_capacity_se3.json"
    cap = json.loads(NUCLEAR_CAPACITY.read_text())
    mw = req(cap, "installed_mw", src=w)
    for k in ("source", "url", "as_of"):
        req(cap, k, src=w)
    if not isinstance(mw, (int, float)) or not 5000 < mw < 9000:
        die(f"{w}: installed_mw {mw!r} is implausible for Swedish nuclear")
    t0, t1 = parse_utc(period["start_utc"]), parse_utc(period["end_utc"])
    d = (pl.read_parquet(SE3_PRODCONS, columns=["ts_utc", "prod_nuclear_mw"])
         .filter((pl.col("ts_utc") >= t0) & (pl.col("ts_utc") < t1)))
    n_null = d["prod_nuclear_mw"].null_count()
    if d.height != period["n_qh"] or n_null:
        die(f"data/market/se3_prodcons.pqt: {d.height} QH ({n_null} without nuclear) in the page "
            f"period, expected {period['n_qh']} complete")
    mean_mw = d["prod_nuclear_mw"].mean()
    if not 0 < mean_mw < mw:
        die(f"SE3 nuclear mean {mean_mw:.0f} MW is not between 0 and the installed {mw} MW")
    return {"mean_gw": r(mean_mw / 1000, 2), "n_qh": d.height,
            "source_production": "data/market/se3_prodcons.pqt prod_nuclear_mw (eSett EXP16)",
            "installed_mw": mw, "installed_gw": r(mw / 1000, 2),
            "installed_as_of": cap["as_of"], "installed_source": cap["source"],
            "installed_url": cap["url"]}


def build_barseback_facts() -> dict:
    """Step 16: Barsebäck 1 and 2 for the method paragraph (IAEA PRIS, SSM; hand-entered,
    sourced, in data/market/barseback.json)."""
    return build_plant_facts(BARSEBACK, SCEN_ZONE["barseback"], (400, 800), dt.date(2010, 1, 1))


def build_ringhals_facts() -> dict:
    """Step 17: Ringhals 1 and 2 for the method paragraph (IAEA PRIS; hand-entered, sourced, in
    data/market/ringhals12.json), with their place in the grid (`grid`)."""
    out = build_plant_facts(RINGHALS, SCEN_ZONE["ringhals"], (700, 1000), dt.date(2021, 1, 1))
    w = "data/market/ringhals12.json"
    g = req(json.loads(RINGHALS.read_text()), "grid", src=w)
    xp = req(g, "extra_supply_ptdf", src=w)
    if not xp or any(not str(req(x, "cnec", src=w)).strip() or req(x, "like_zone", src=w) not in ("SE3", "SE4")
                     for x in xp):
        die(f"{w}: grid.extra_supply_ptdf needs CNEC names and a like_zone SE3/SE4")
    if not req(g, "sources", src=w) or any(not str(x.get("url", "")).startswith("https://") for x in g["sources"]):
        die(f"{w}: every grid source needs an https URL")
    out["grid"] = {"extra_supply_ptdf": [{"cnec": x["cnec"], "like_zone": x["like_zone"]} for x in xp],
                   "n_cnecs": len(xp), "like_zone": xp[0]["like_zone"],
                   "sources": [{"source": x["source"], "url": x["url"]} for x in g["sources"]]}
    return out


def build_plant_facts(path: Path, zone: str, mw_range: tuple, shut_before: dt.date) -> dict:
    w = str(path.relative_to(ROOT))
    bb = json.loads(path.read_text())
    if req(bb, "zone", src=w) != zone:
        die(f"{w}: zone {bb['zone']!r} is not {zone}")
    total, units = req(bb, "net_mw_total", src=w), req(bb, "units", src=w)
    if not isinstance(units, list) or len(units) != 2:
        die(f"{w}: expected two units")
    out_units = []
    for u in units:
        for k in ("name", "net_mw", "gross_mw", "commercial_operation", "shutdown"):
            req(u, k, src=w)
        if not mw_range[0] <= u["net_mw"] <= u["gross_mw"] <= mw_range[1]:
            die(f"{w}: {u['name']} net {u['net_mw']} / gross {u['gross_mw']} MW is implausible")
        try:
            c0, c1 = dt.date.fromisoformat(u["commercial_operation"]), dt.date.fromisoformat(u["shutdown"])
        except (TypeError, ValueError):
            die(f"{w}: {u['name']} dates are not ISO dates")
        if not dt.date(1970, 1, 1) < c0 < c1 < shut_before:
            die(f"{w}: {u['name']} commercial operation {c0} / shutdown {c1} are implausible")
        out_units.append({"name": u["name"], "net_mw": u["net_mw"], "shutdown": u["shutdown"],
                          "shutdown_year": c1.year, "commercial_operation_year": c0.year})
    if sum(u["net_mw"] for u in units) != total:
        die(f"{w}: units do not add up to net_mw_total {total}")
    srcs = req(bb, "sources", src=w)
    if not srcs or any(not str(x.get("url", "")).startswith("https://") for x in srcs):
        die(f"{w}: every source needs an https URL")
    return {"zone": zone, "net_mw_total": total, "units": out_units, "source": w,
            "sources": [{"source": x["source"], "url": x["url"]} for x in srcs]}


# ---- parks.json ---------------------------------------------------------------------------
INDEX_COLS = ["n", "slug", "name", "kind", "kommun", "lan", "latlon", "turbines", "mw",
              "refused_by", "year", "stage", "confidence", "site_group", "counted", "source"]


def read_index() -> dict[str, dict]:
    rows, in_table = {}, False
    for line in INDEX_MD.read_text().splitlines():
        if line.startswith("## Index"):
            in_table = True
            continue
        if in_table and rows and (line.startswith("## ") or line.startswith("### ")):
            break
        if not (in_table and line.startswith("| ") and re.match(r"\|\s*\d+\s*\|", line)):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != len(INDEX_COLS):
            warn(f"INDEX.md row with {len(cells)} cells skipped: {line[:60]}")
            continue
        row = dict(zip(INDEX_COLS, cells))
        row["slug"] = row["slug"].strip("`")
        rows[row["slug"]] = row
    if not rows:
        die("no rows parsed from data/wind-parks/INDEX.md")
    return rows


def num_or_none(s: str):
    m = re.match(r"\s*(\d+(?:\.\d+)?)", s or "")
    return float(m.group(1)) if m else None


def index_refuser(s: str):
    s = s.lower()
    for k in ("municipality", "government", "county_board", "court"):
        if s.startswith(k):
            return k
    return None


REFUSER_GROUP = {"municipality": "municipality", "government": "state",
                 "county_board": "court_county", "court": "court_county", None: "unknown"}


def first_url(s: str):
    m = re.search(r"https?://\S+", s or "")
    return m.group(0).rstrip(").,") if m else None


def park_from_index(row: dict) -> dict:
    lat = lon = None
    m = re.match(r"\s*(-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?)", row["latlon"])
    if m:
        lat, lon = float(m.group(1)), float(m.group(2))
    refused = index_refuser(row["refused_by"])
    t = num_or_none(row["turbines"])
    return {
        "name": row["name"], "kind": row["kind"], "kommun": row["kommun"], "lan": row["lan"],
        "lat": lat, "lon": lon, "precision_km": None,
        "mw": num_or_none(row["mw"]), "mw_is_estimate": None,
        "turbines": int(t) if t is not None else None,
        "refused_by": refused, "decision_body": None,
        "year": int(row["year"]) if row["year"].isdigit() else None,
        "grounds": None, "stage": row["stage"] or None,
        "counted": row["counted"] == "yes",
        "site_group": None if row["site_group"] in ("–", "-", "") else row["site_group"],
        "bidding_zone": "SE4",
        "source_url": first_url(row["source"]), "source_title": None,
        "data_source": "index", "review_verdict": None,
    }


def park_from_toml(t: dict) -> dict:
    loc, cap, rej = t.get("location", {}), t.get("capacity", {}), t.get("rejection", {})
    ov = t.get("overlap")
    srcs = t.get("sources", [])
    src = next((s for s in srcs if any(x.startswith("rejection") for x in s.get("supports", []))),
               srcs[0] if srcs else {})
    date = rej.get("decision_date")
    return {
        "name": t["name"], "kind": t["kind"], "kommun": t.get("municipality"),
        "lan": t.get("county"), "lat": loc.get("lat"), "lon": loc.get("lon"),
        "precision_km": loc.get("precision_km"),
        "mw": cap.get("nameplate_mw"), "mw_is_estimate": cap.get("is_estimate"),
        "turbines": cap.get("turbine_count"),
        "refused_by": rej.get("decided_by"), "decision_body": rej.get("decision_body"),
        "year": date.year if isinstance(date, (dt.date, dt.datetime)) else None,
        "grounds": rej.get("grounds"), "stage": rej.get("stage"),
        "counted": (bool(ov.get("counted", True)) if ov else True) and t.get("in_scope", True),
        "site_group": ov.get("site_group") if ov else None,
        "bidding_zone": t.get("bidding_zone"),
        "source_url": src.get("url"), "source_title": src.get("title"),
        "data_source": "toml", "review_verdict": t.get("review", {}).get("verdict"),
        "lead_decision": t.get("lead_decision"), "in_scope": t.get("in_scope", True),
    }


def build_parks(mm: dict, repo_url: str) -> tuple[dict, list[Path]]:
    """Every refused project in SE4 (data/wind-parks) and SE3 (data/wind-parks-se3), one row per
    slug. Step 15E: `model_status` says whether the park is in the page's model (the parks of
    data/sim-mm-site, i.e. sim-mm's combined set) and, if not, why."""
    from simulate_parks_built import UNCERTAIN_ZONE  # single source of truth (step 6)

    index = read_index()
    prod = {}
    for zone, f in PROD_PARKS_CSVS.items():
        for row in csv.DictReader(f.open()):
            prod[(zone, row["slug"])] = row
    inputs = [INDEX_MD, *PROD_PARKS_CSVS.values()]
    model = {}
    for zone in ("SE3", "SE4"):
        for p in req(mm, "parks", f"slugs_{zone.lower()}", src="data/sim-mm-site/site.json"):
            model[p["slug"]] = (zone, p["nameplate_mw"])
    parks = []
    for zone, pdir in PARKS_DIRS.items():
        tomls = {}
        for f in sorted(pdir.glob("*.toml")):
            try:
                tomls[f.stem] = tomllib.loads(f.read_text())
                inputs.append(f)
            except (tomllib.TOMLDecodeError, UnicodeDecodeError) as e:
                warn(f"{f.relative_to(ROOT)} does not parse ({e}); using INDEX.md for it" if zone == "SE4"
                     else f"{f.relative_to(ROOT)} does not parse ({e}); left out")
        slugs = sorted(set(index) | set(tomls)) if zone == "SE4" else sorted(tomls)
        for slug in slugs:
            if slug in tomls:
                try:
                    p = park_from_toml(tomls[slug])
                except KeyError as e:
                    warn(f"{slug}.toml lacks {e}")
                    if zone != "SE4" or slug not in index:
                        continue
                    p = park_from_index(index[slug])
            else:
                p = park_from_index(index[slug])
            if p["bidding_zone"] != zone:
                die(f"{slug}: bidding_zone {p['bidding_zone']} in {pdir.relative_to(ROOT)}")
            pr = prod.get((zone, slug))
            p["slug"] = slug
            p["mw_sim"] = r(float(pr["nameplate_mw"]), 1) if pr else None
            p["mw_sim_basis"] = pr["nameplate_basis"] if pr else None
            p["mean_mw_q4"] = r(float(pr["mean_mw"]), 0) if pr else None
            if pr and p["mw_is_estimate"] is None:
                p["mw_is_estimate"] = " x " in pr["nameplate_basis"]
            if pr and p["data_source"] == "toml" and p["mw"] is not None \
                    and abs(float(p["mw"]) - float(pr["nameplate_mw"])) > 0.05:
                warn(f"{slug}: TOML nameplate {p['mw']} MW != production run "
                     f"{pr['nameplate_mw']} MW (step 4 not re-run yet)")
            p["uncertain_zone"] = slug in UNCERTAIN_ZONE or slug in UNCERTAIN_ZONE_SE3
            p["in_sim"] = slug in model
            if p["in_sim"]:
                mz, mmw = model[slug]
                if mz != zone or p["mw_sim"] is None or abs(mmw - p["mw_sim"]) > 0.05:
                    die(f"{slug}: model has it in {mz} at {mmw} MW, the park data say {zone} / {p['mw_sim']} MW")
                p["model_status"] = "yes"
            elif p["uncertain_zone"]:
                p["model_status"] = "uz"
            elif not p.get("in_scope", True):
                p["model_status"] = "out_of_scope"
            elif not p["counted"]:
                p["model_status"] = "not_counted"
            else:
                p["model_status"] = "no_data"
            p["refuser_group"] = REFUSER_GROUP.get(p["refused_by"], "unknown")
            ld = p.get("lead_decision") or ""
            p["provisional"] = (p["data_source"] == "index" or p["review_verdict"] is None
                                or (p["review_verdict"] == "disputed" and not ld)
                                or "NEEDS SIGN-OFF" in ld.upper() or "PENDING USER SIGN-OFF" in ld.upper())
            p["toml_url"] = (f"{repo_url}/blob/main/{pdir.relative_to(ROOT)}/{slug}.toml"
                             if p["data_source"] == "toml"
                             else f"{repo_url}/blob/main/data/wind-parks/INDEX.md")
            parks.append(p)
    missing = set(model) - {p["slug"] for p in parks if p["in_sim"]}
    if missing:
        die(f"parks in the model without a park row: {sorted(missing)}")

    # sort: in the model first, then counted, then by model MW desc, then name
    parks.sort(key=lambda p: (not p["in_sim"], not p["counted"], -(p["mw_sim"] or p["mw"] or 0), p["name"]))

    counted = [p for p in parks if p["counted"]]
    in_model = [p for p in parks if p["in_sim"]]

    def gw(ps):
        return r(sum(p["mw_sim"] or 0 for p in ps) / 1000, 2)

    by_ref = {}
    for g in ("municipality", "state", "court_county", "unknown"):
        ps = [p for p in counted if p["refuser_group"] == g]
        by_ref[g] = {"n": len(ps), "turbines": sum(p["turbines"] or 0 for p in ps),
                     "gw": gw([p for p in ps if p["in_sim"]])}
    z = lambda ps, zone: [p for p in ps if p["bidding_zone"] == zone]   # noqa: E731
    totals = {
        "rows": len(parks), "counted": len(counted),
        "counted_se4": len(z(counted, "SE4")), "counted_se3": len(z(counted, "SE3")),
        "turbines_counted": sum(p["turbines"] or 0 for p in counted),
        "n_counted_turbines_unknown": sum(p["turbines"] is None for p in counted),
        "n_counted_not_in_model": len(counted) - len(in_model),
        "n_in_model": len(in_model), "gw_in_model": gw(in_model),
        "n_in_model_se4": len(z(in_model, "SE4")), "gw_in_model_se4": gw(z(in_model, "SE4")),
        "n_in_model_se3": len(z(in_model, "SE3")), "gw_in_model_se3": gw(z(in_model, "SE3")),
        "n_from_toml": sum(p["data_source"] == "toml" for p in parks),
        "n_provisional": sum(p["provisional"] for p in parks),
        "by_refuser": by_ref,
    }
    if any(not p["counted"] for p in in_model):
        die("a park in the model is not counted")
    out = {"schema_version": 2,
           "provisional": any(p["provisional"] for p in parks),
           "totals": totals, "parks": parks}
    return out, inputs


# ---- downloads ----------------------------------------------------------------------------
PARK_CSV_COLS = ["slug", "name", "bidding_zone", "kind", "kommun", "lan", "lat", "lon", "mw",
                 "mw_sim", "mw_is_estimate", "turbines", "refused_by", "decision_body", "year",
                 "grounds", "stage", "counted", "in_scope", "site_group", "uncertain_zone",
                 "in_sim", "model_status", "mean_mw_q4", "provisional", "data_source",
                 "source_url", "toml_url"]


def write_downloads(sim: dict, mm: dict, household: dict, parks: dict) -> None:
    """Derived data only, in EUR/MWh excl. VAT (the bill in SEK incl. VAT, unrounded)."""
    d = OUT / "downloads"
    d.mkdir(parents=True, exist_ok=True)
    with (d / "parks.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=PARK_CSV_COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(parks["parks"])
    K = pkeys(sim["pct_grid"])
    bp = mm["by_pct"]
    with (d / "sim-summary.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["model", "run", "pct", "n_parks", "n_parks_se3_mean", "n_parks_se4_mean",
                    "built_gw_se3_mean", "built_gw_se4_mean", "mean_price_se4_eur_mwh",
                    "mean_price_se4_median_eur_mwh", "mean_price_se3_eur_mwh",
                    "mean_price_se3_median_eur_mwh", "mean_daily_max_se4_p50_eur_mwh",
                    "mean_daily_max_se3_p50_eur_mwh", "nov_electricity_cost_sek_median"])
        for k in K:
            b = bp[k]
            w.writerow(["micro-Euphemia", MM_RUN, int(k), b["n_parks"],
                        *(round(b[c], 4) for c in (
                            "n_parks_se3_mean", "n_parks_se4_mean", "built_gw_se3_mean",
                            "built_gw_se4_mean", "mean_price_se4_eur_mwh",
                            "mean_price_se4_median_eur_mwh", "mean_price_se3_eur_mwh",
                            "mean_price_se3_median_eur_mwh", "mean_daily_max_se4_p50_eur_mwh",
                            "mean_daily_max_se3_p50_eur_mwh")),
                        round(b["nov_bill_sek_median"], 2)])
        for key in (k_ for k_ in SCEN_RUNS if k_ in mm):   # step 16/17: the toggles' runs
            for k in K:
                b = mm[key]["by_pct"][k]
                w.writerow(["micro-Euphemia", SCEN_RUNS[key], int(k), bp[k]["n_parks"],
                            *(round(b[c], 4) for c in (
                                "n_parks_se3_mean", "n_parks_se4_mean", "built_gw_se3_mean",
                                "built_gw_se4_mean", "mean_price_se4_eur_mwh",
                                "mean_price_se4_median_eur_mwh", "mean_price_se3_eur_mwh",
                                "mean_price_se3_median_eur_mwh", "mean_daily_max_se4_p50_eur_mwh",
                                "mean_daily_max_se3_p50_eur_mwh")),
                            round(b["nov_bill_sek_median"], 2)])
    dm = mm["daily_max"]
    # step 16/17: each toggle run's p50 series as extra columns, only when its block exists
    sdm = {key: mm[key]["daily_max"] for key in SCEN_RUNS if key in mm}
    with (d / "daily-max.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["pct", "day_local", "price_se4_actual_max_eur_mwh",
                    "price_se3_actual_max_eur_mwh", "price_se4_max_p50_eur_mwh",
                    "price_se4_max_p5_eur_mwh", "price_se4_max_p95_eur_mwh",
                    "price_se3_max_p50_eur_mwh",
                    *(c for key in sdm for c in (f"price_se4_max_p50_{key}_eur_mwh",
                                                 f"price_se3_max_p50_{key}_eur_mwh"))])
        for k in K:
            for j, day in enumerate(dm["days"]):
                w.writerow([int(k), day, *(round(x, 2) for x in (
                    dm["actual_se4"][j], dm["actual_se3"][j], dm["p50_se4"][k][j],
                    dm["p5_se4"][k][j], dm["p95_se4"][k][j], dm["p50_se3"][k][j],
                    *(v for x in sdm.values() for v in (x["p50_se4"][k][j], x["p50_se3"][k][j]))))])
    del household


def dump(name: str, obj) -> None:
    """Indented JSON (diffable), with lists of scalars kept on one line (smaller)."""
    txt = json.dumps(obj, ensure_ascii=False, indent=1)
    txt = re.sub(r'\[\s*([^\[\]{}"]*?)\s*\]',
                 lambda m: "[" + re.sub(r",\s+", ",", m.group(1)) + "]", txt)
    (OUT / name).write_text(txt + "\n")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--final", action="store_true",
                    help="refuse to export if any input is provisional (release build)")
    ap.add_argument("--no-fetch", action="store_true",
                    help="reuse the EUR/SEK rate recorded in site/data/display.json "
                         "(reproducible rebuild; no network)")
    args = ap.parse_args()

    cfg = json.loads(SITE_CONFIG.read_text())
    repo_url = cfg["repo_url"].rstrip("/")
    OUT.mkdir(parents=True, exist_ok=True)

    if not MM_SITE_JSON.exists():
        die(f"{MM_SITE_JSON.relative_to(ROOT)} not found: run tools/sim-mm-site first")
    mm = json.loads(MM_SITE_JSON.read_text())
    sim = build_sim(mm)
    market = build_market()
    if market["period"]["n_qh"] != sim["period"]["n_qh"]:
        warn(f"market ({market['period']['n_qh']} QH) and the model ({sim['period']['n_qh']} QH) "
             "cover different periods")
    market["nuclear_se3"] = build_nuclear_se3(sim["period"])
    market["barseback"] = build_barseback_facts()
    market["ringhals"] = build_ringhals_facts()
    ef = build_energiforsk(mm, sim)
    if ef:
        sim["energiforsk"] = ef
    for key in (k_ for k_ in SCEN_RUNS if k_ in sim):
        for x in sim[key]["plants"]:
            f = market[x["plant"]]
            if (x["net_mw_total"], x["zone"]) != (f["net_mw_total"], f["zone"]) or \
                    x.get("extra_supply_ptdf", f.get("grid", {}).get("extra_supply_ptdf")) != f.get("grid", {}).get("extra_supply_ptdf"):
                die(f"data/sim-mm-site/site.json {key} and {f['source']} differ in MW, zone or grid")
    parks, park_inputs = build_parks(mm, repo_url)
    t = parks["totals"]
    b = sim["build"]
    if (t["n_in_model"], t["n_in_model_se3"], t["n_in_model_se4"]) != (b["n_parks"], b["n_parks_se3"], b["n_parks_se4"]) \
            or abs(t["gw_in_model"] - b["total_gw"]) > 0.011:
        die(f"parks.json ({t['n_in_model']} parks, {t['gw_in_model']} GW) and the model "
            f"({b['n_parks']}, {b['total_gw']} GW) disagree")
    household = build_household(sim, mm)
    display = build_display(args.no_fetch)

    prod_prov = False
    for f in PRODUCTIONS:
        meta = pq.read_schema(f).metadata or {}
        prod_prov |= meta.get(b"provisional", b"false").lower() in (b"true", b"1")

    provisional = {"sim": sim["provisional"], "parks": parks["provisional"],
                   "vetoed_production": prod_prov}
    if args.final and any(provisional.values()):
        die(f"--final: provisional inputs {provisional}; refusing to export")

    for name, obj in (("sim.json", sim), ("market.json", market), ("parks.json", parks),
                      ("household.json", household), ("display.json", display)):
        dump(name, obj)
    # step 15E: wind-spread.json (the beta model's estimate) is no longer part of the page
    (OUT / "wind-spread.json").unlink(missing_ok=True)
    write_downloads(sim, mm, household, parks)

    inputs = [MM_SITE_JSON, PRICES, HEADROOM, SE3_PRODCONS, NUCLEAR_CAPACITY, BARSEBACK, RINGHALS, ENERGIFORSK, *PRODUCTIONS, HOUSEHOLD_JSON, HOUSEHOLD_PARAMS,
              *park_inputs]
    tracked = set(git("ls-files", "--", *[str(p.relative_to(ROOT)) for p in inputs]).splitlines())
    dirty = set(git("status", "--porcelain", "--", *[str(p.relative_to(ROOT)) for p in inputs])
                .replace("?? ", "   ").split())
    manifest = {
        "schema_version": 2,
        "generated_by": "tools/export-site-data",
        "git_head": git("rev-parse", "HEAD"),
        "model": sim["model"],
        "provisional": provisional,
        "any_provisional": any(provisional.values()),
        "warnings": WARNINGS,
        # editorial pass 4: the display rate (also in display.json)
        "fx": {k: display["fx"][k] for k in ("eur_sek", "date", "series", "source")},
        # editorial pass 5: the VAT rate added to displayed prices (also in display.json)
        "vat": {k: display["vat"][k] for k in ("rate", "source_id", "source")},
        "inputs": [{"path": str(p.relative_to(ROOT)), "sha256": sha256(p),
                    "committed": str(p.relative_to(ROOT)) in tracked
                    and str(p.relative_to(ROOT)) not in dirty}
                   for p in inputs],
    }
    dump("manifest.json", manifest)
    print(f"export-site-data: wrote {OUT.relative_to(ROOT)}/ "
          f"(provisional: {', '.join(k for k, v in provisional.items() if v) or 'none'}; "
          f"{len(WARNINGS)} warnings)", file=sys.stderr)


if __name__ == "__main__":
    main()
