"""Step 7d: write site/data/*.json, the website's only data source.

Usage:
    uv run --package export-site-data export-site-data [--final]

Reads data/sim/site.json (step 6), data/market/*.pqt (step 5), data/market/beta_history.csv
and data/market-history/q4_*.pqt (steps 8/9/11: beta and measured SE4 wind range),
data/wind-parks/*.toml and INDEX.md (step 2), data/vetoed-production-parks.csv (step 4),
data/household/site.json (step 12: the November bill of a model heat-pump villa).
Writes into site/data/:

    sim.json  market.json  wind-spread.json  parks.json  household.json  display.json
    manifest.json
    downloads/parks.csv  downloads/sim-summary.csv  downloads/daily-max.csv

The site-facing shapes are defined in research/7c-site-plan.md section 2 (with the 7d
additions documented in tools/export-site-data/README.md). Every key read from step 6 goes
through `req()`, which stops the export with the full key path when it is missing: if step 6
changes its output, fix the mapping here, never in the site JS.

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

SIM_JSON = ROOT / "data" / "sim" / "site.json"
PRICES = ROOT / "data" / "market" / "prices.pqt"
HEADROOM = ROOT / "data" / "market" / "headroom.pqt"
# beta source (step 14, user decision 2026-12-16): tools/calibrate-headroom/history_beta.py
BETA_HISTORY = ROOT / "data" / "market" / "beta_history.csv"
# step 14: the constrained central spec with week FE and day FE instead of year FE (robustness
# line in the method text); "<spec>" is replaced by the central row's spec prefix
FE_VARIANT_SPECS = {"week": "c13_cons_weekfe:se4_wind", "day": "c13_cons_dayfe:se4_wind"}
HISTORY_DIR = ROOT / "data" / "market-history"     # q4_<YYYY>.pqt, eSett actual SE4 wind
PARKS_DIR = ROOT / "data" / "wind-parks"
INDEX_MD = PARKS_DIR / "INDEX.md"
PROD_PARKS_CSV = ROOT / "data" / "vetoed-production-parks.csv"
PRODUCTION = ROOT / "data" / "vetoed-production.pqt"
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
KR_STEP = 10
KWH_STEP = 10

TZ = ZoneInfo("Europe/Stockholm")
# Export config (plan 2.1): the beta sweep in ascending order (step 14, user decision
# 2026-12-16): central 0.011, 0.016 a named sensitivity (the step-11 central, SE3 wind pooled
# with the rest of Sweden). The export stops if step 6 ran another sweep.
BETAS = ("0.005", "0.011", "0.016", "0.022")
BETA_CENTRAL = "0.011"
BETA_SENSITIVITY = "0.016"
# the page quotes the sensitivity at this pct
SENS_PCT = 50
CASES = ("low", "central", "high")
THRESHOLDS = ("5", "10", "20")
# A day counts as "lower" on the page only if its bar is at least this much below the actual
# daily max (step 7e review M1: at low pct, drops of cents would otherwise count).
DAY_LOWER_BY_EUR_MWH = 5.0
# "Vems nej?" groups (step 7e review M3): the refuser groups without the uncertain-zone park,
# so they partition the page's park set (excl_uncertain_zone); key -> step 6 variant.
VEMS_GROUPS = (("municipality_only", ["municipality"]),
               ("courts_and_county", ["county_board", "court"]),
               ("government_only_excl_uncertain_zone", ["government"]))

WARNINGS: list[str] = []


def warn(msg: str) -> None:
    WARNINGS.append(msg)
    print(f"WARNING: {msg}", file=sys.stderr, flush=True)


def die(msg: str) -> None:
    sys.exit(f"export-site-data: {msg}")


def req(d, *path, src="data/sim/site.json"):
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


# ---- sim.json -----------------------------------------------------------------------------
def build_sim(src: dict) -> dict:
    """Map step 6's data/sim/site.json onto the site-facing shape (plan 2.1)."""
    if (tuple(req(src, "betas")) != BETAS or req(src, "beta_central") != BETA_CENTRAL
            or req(src, "beta_sensitivity") != BETA_SENSITIVITY):
        die(f"step 6 betas {req(src, 'betas')} / central {req(src, 'beta_central')} / sensitivity "
            f"{src.get('beta_sensitivity')} are not the export's {BETAS} / {BETA_CENTRAL} / "
            f"{BETA_SENSITIVITY}")

    def head(name):
        return {"case": req(src, "headlines", name, "production_case"),
                "variant": req(src, "headlines", name, "variant"),
                "beta": req(src, "headlines", name, "rule")}
    central = head("central")
    # the page's single model (step 7e): central beta and production, without Aurora, uncapped
    hero_central = head("central_excl")
    if hero_central["beta"] != BETA_CENTRAL:
        die(f"headlines.central_excl rule {hero_central['beta']!r} is not {BETA_CENTRAL}")
    # the method section's one capped comparison (step 11): same setup, cap on total SE4 wind
    capped = head("capped")
    cap_rule = capped["beta"]
    if (capped["case"], capped["variant"]) != (hero_central["case"], hero_central["variant"]):
        die(f"headlines.capped {capped} is not the page's setup {hero_central}")
    capped["cap_mw"] = r(req(src, "cap_levels", cap_rule), 0)

    pct = req(src, "pct")
    P = len(pct)
    if pct != list(range(P)) or P != 101:
        die(f"site.json pct axis is not 0..100 (len {P})")

    base = req(src, "baseline")
    n_qh = req(src, "baseline", "n_qh")
    out = {
        "schema_version": 1,
        "provisional": bool(req(src, "provisional")),
        "period": period_block(req(src, "baseline", "period_start_utc"),
                               req(src, "baseline", "period_end_utc"), n_qh),
        "expensive_threshold_eur_mwh": r(req(src, "expensive_spread_eur_mwh"), 1),
        "k_draws": req(src, "k_draws"),
        "observed_se4_wind_max_mw": r(req(src, "observed_se4_wind_max_mw"), 0),
        "pct": pct,
        "betas": list(BETAS),
        "beta_central": BETA_CENTRAL,
        "cases": list(CASES),
        "production_cases": req(src, "production_cases"),
        "capped": capped,
        "central": central,
        "hero_central": hero_central,
        "baseline": {
            "n_qh": n_qh,
            "n_expensive_qh": req(src, "baseline", "n_expensive"),
            "share_expensive_qh": r(req(src, "baseline", "share_expensive"), 3),
            "mean_price_se4_eur_mwh": r(req(src, "baseline", "mean_price_se4"), 1),
            "mean_price_se3_eur_mwh": r(req(src, "baseline", "mean_price_se3"), 1),
            "mean_spread_eur_mwh": r(req(src, "baseline", "mean_spread"), 1),
            "max_base_wind_mw": r(req(src, "baseline", "max_base_wind_mw"), 0),
            "p99_base_wind_mw": r(req(src, "baseline", "p99_base_wind_mw"), 0),
        },
        "variants": {},
    }
    del base

    variants = req(src, "variants")
    for v in ("all", "excl_uncertain_zone"):
        vs = req(src, "variants", v)
        vd = out["variants"][v] = {
            "n_parks": req(vs, "n_parks", src=f"site.json variants.{v}"),
            "total_gw": r(req(vs, "total_gw", src=f"site.json variants.{v}"), 2),
            "n_parks_at_pct": req(vs, "n_parks_at_pct", src=f"site.json variants.{v}"),
            "mean_gw": rl(req(vs, "mean_gw", src=f"site.json variants.{v}"), 2),
            "cases": {},
        }
        for c in CASES:
            cs = req(src, "variants", v, "cases", c)
            where = f"site.json variants.{v}.cases.{c}"
            cd = vd["cases"][c] = {
                "mean_added_mw": rl(req(cs, "mean_added_mw", src=where), 0),
                "share_qh_beyond_observed": rl(req(cs, "share_qh_beyond_observed", src=where), 3),
                "share_qh_total_beyond_observed":
                    rl(req(cs, "share_qh_total_beyond_observed", src=where), 3),
                "rules": {},
            }
            rules = list(BETAS) + [cap_rule]
            # binary / binary_step5 and the previous-estimate 0.0285 rule are not exported:
            # "binary" is algebraically the 0.0285 rule, so it is no check (review 6 H2).
            for b in rules:
                rs = req(src, "variants", v, "cases", c, "rules", b)
                w = f"{where}.rules.{b}"
                cd["rules"][b] = {
                    "share_removed": rl(req(rs, "share_removed", src=w), 3),
                    "share_removed_median": rl(req(rs, "share_removed_median", src=w), 3),
                    "share_removed_p5": rl(req(rs, "share_removed_p5", src=w), 3),
                    "share_removed_p95": rl(req(rs, "share_removed_p95", src=w), 3),
                    "mean_price_se4": rl(req(rs, "mean_price_se4", src=w), 1),
                    "mean_price_se4_median": rl(req(rs, "mean_price_se4_median", src=w), 1),
                    "mean_price_se4_p5": rl(req(rs, "mean_price_se4_p5", src=w), 1),
                    "mean_price_se4_p95": rl(req(rs, "mean_price_se4_p95", src=w), 1),
                }
                for k, arr in cd["rules"][b].items():
                    if len(arr) != P:
                        die(f"{w}.{k} has length {len(arr)}, expected {P}")
            for k in ("mean_added_mw", "share_qh_beyond_observed",
                      "share_qh_total_beyond_observed"):
                if len(cd[k]) != P:
                    die(f"{where}.{k} has length {len(cd[k])}, expected {P}")
    del variants
    for h in (capped, central, hero_central):
        if h["variant"] not in out["variants"] or h["case"] not in CASES:
            die(f"headline {h} names a variant/case that is not exported")

    # threshold table (plan 2.1, review M7). Since step 7e (user 2026-12-14: one model on the
    # page) it uses the page's model, hero_central. Step 6 only runs thresholds for the central
    # production case.
    tv, tb = hero_central["variant"], hero_central["beta"]
    if hero_central["case"] != "central":
        die(f"threshold_sensitivity is central-case only, hero_central is {hero_central}")
    table = []
    for thr in THRESHOLDS:
        ts = req(src, "threshold_sensitivity", tv, thr)
        arr = req(ts, tb, src=f"site.json threshold_sensitivity.{tv}.{thr}")
        n_before = req(ts, "n_expensive_before", src=f"site.json threshold_sensitivity.{tv}.{thr}")
        table.append({"threshold_eur_mwh": int(thr), "n_expensive_qh": n_before,
                      "share_expensive_qh": r(n_before / n_qh, 3),
                      "removed_pct50": r(arr[50], 3), "removed_pct100": r(arr[100], 3)})
    out["threshold_table"] = {"variant": tv, "beta": tb, "case": "central",
                              "rows": table}

    # cap-level sensitivity (step 11): the page's setup with each cap level (not on the page)
    hc, hv = capped["case"], capped["variant"]
    if not any(x.get("production_case") == hc and x.get("variant") == hv
               for x in req(src, "cap_sensitivity_for")):
        die(f"cap_sensitivity_for lacks the capped setup ({hc}, {hv})")
    crows = []
    for lbl, mw in sorted(req(src, "cap_levels").items(), key=lambda kv: kv[1]):
        w = f"site.json variants.{hv}.cases.{hc}.rules.{lbl}"
        rs = req(src, "variants", hv, "cases", hc, "rules", lbl)
        sr, mp = req(rs, "share_removed", src=w), req(rs, "mean_price_se4_median", src=w)
        crows.append({"rule": lbl, "cap_mw": r(mw, 0), "is_method": lbl == cap_rule,
                      "removed_pct25": r(sr[25], 3), "removed_pct50": r(sr[50], 3),
                      "removed_pct100": r(sr[100], 3), "mean_price_se4_median_pct50": r(mp[50], 1)})
    out["cap_table"] = {"case": hc, "variant": hv, "rows": crows}

    # who refused (review 6 H1; step 7e review M3): pct = 100 of each refuser group without
    # the uncertain-zone park, under the page's model; the total is the page's own 100 % row
    hcv, hcc, hcb = hero_central["variant"], hero_central["case"], hero_central["beta"]
    setups = req(src, "built_all_setups")
    got = (req(setups, "central", "production_case", src="site.json built_all_setups"),
           req(setups, "central", "rule", src="site.json built_all_setups"))
    if got != (hcc, hcb):
        die(f"built_all_setups.central is {got}, the page's model is {(hcc, hcb)}")
    groups = []
    for key, refusers in VEMS_GROUPS:
        vs = req(src, "variants", key)
        if vs.get("decided_by") != refusers:
            die(f"variants.{key}.decided_by is {vs.get('decided_by')}, expected {refusers}")
        ba = req(src, "built_all", key)
        w = f"site.json built_all.{key}"
        groups.append({
            "key": key, "n_parks": req(ba, "n_parks", src=w),
            "total_gw": r(req(ba, "total_gw", src=w), 2),
            "n_offshore": req(vs, "n_offshore", src=f"site.json variants.{key}"),
            "n_defence": req(vs, "grounds", src=f"site.json variants.{key}").get("defence", 0),
            "central": r(req(ba, "central", "share_removed", src=w), 3),
            "central_mean_price_se4": r(req(ba, "central", "mean_price_se4", src=w), 1)})
        # editorial pass 4: the change of the period-mean SE4 price vs the actual (the page's
        # Vems column), from the rounded values so the table's arithmetic adds up
        groups[-1]["delta_mean_price_se4_eur_mwh"] = r(
            groups[-1]["central_mean_price_se4"] - out["baseline"]["mean_price_se4_eur_mwh"], 1)
    ba_all = req(src, "built_all", hcv)
    if sum(g["n_parks"] for g in groups) != req(ba_all, "n_parks", src=f"site.json built_all.{hcv}"):
        die(f"refuser groups do not add up to variant {hcv}")
    out["by_refuser"] = {
        "variant": hcv, "groups": {g["key"]: g for g in groups},
        "order": [g["key"] for g in groups],
        "all": {"n_parks": ba_all["n_parks"], "total_gw": r(ba_all["total_gw"], 2),
                "central": r(req(ba_all, "central", "share_removed", src=f"site.json built_all.{hcv}"), 3),
                "central_mean_price_se4":
                    r(req(ba_all, "central", "mean_price_se4", src=f"site.json built_all.{hcv}"), 1)},
    }
    bra = out["by_refuser"]["all"]
    bra["delta_mean_price_se4_eur_mwh"] = r(
        bra["central_mean_price_se4"] - out["baseline"]["mean_price_se4_eur_mwh"], 1)
    for g in [*groups, bra]:
        if g["delta_mean_price_se4_eur_mwh"] > 0:
            die(f"Vems nej?: building parks raises the mean SE4 price ({g})")
    # the page's 100 % (the slider's last state) must be the "Vems nej?" total (M3)
    page = out["variants"][hcv]["cases"][hcc]["rules"][hcb]
    if (page["share_removed"][100] != out["by_refuser"]["all"]["central"]
            or page["mean_price_se4_median"][100] != out["by_refuser"]["all"]["central_mean_price_se4"]):
        die("Vems nej? total differs from the page's model at 100 %")
    # one-sentence comparison in the method section (step 7e review L4, step 11): the capped
    # rule's period-mean price at 50 % (median over draws), next to the page model's
    cc, cv = capped["case"], capped["variant"]
    out["method_compare"] = {
        "pct": 50, "case": cc, "variant": cv, "rule": cap_rule, "cap_mw": capped["cap_mw"],
        "capped_mean_price_se4": out["variants"][cv]["cases"][cc]["rules"][cap_rule]["mean_price_se4_median"][50],
        "page_mean_price_se4": page["mean_price_se4_median"][50],
        # all parks built (review-11 M2: at 100 % the uncapped result is mostly extrapolation)
        "pct_all": 100,
        "capped_mean_price_se4_all": out["variants"][cv]["cases"][cc]["rules"][cap_rule]["mean_price_se4_median"][100],
        "page_mean_price_se4_all": page["mean_price_se4_median"][100]}
    out["daily_max"] = build_daily_max(src, hero_central, out["period"])
    # step 14: the named sensitivity beta (the step-11 central) at SENS_PCT, page setup otherwise
    sens = out["variants"][hcv]["cases"][hcc]["rules"][BETA_SENSITIVITY]
    dms = req(src, "daily_max", "sensitivity")
    if dms.get("rule") != BETA_SENSITIVITY:
        die(f"site.json daily_max.sensitivity is for {dms.get('rule')}, not {BETA_SENSITIVITY}")
    D = out["daily_max"]["n_days"]
    se4_d = req(src, "daily_max", "actual_se4")
    sp50 = dms["p50"][SENS_PCT]
    if len(sp50) != D or any(a > b + 1e-9 for a, b in zip(sp50, req(src, "daily_max", "p50")[SENS_PCT])):
        die("daily_max.sensitivity p50 has the wrong length or lies above the page model")
    out["beta_sensitivity"] = {
        "beta": BETA_SENSITIVITY, "pct": SENS_PCT,
        "mean_price_se4_median": sens["mean_price_se4_median"][SENS_PCT],
        "page_mean_price_se4_median": page["mean_price_se4_median"][SENS_PCT],
        "daily_max_mean_p50": r(sum(sp50) / D, 1),
        "page_daily_max_mean_p50": out["daily_max"]["mean_p50"][SENS_PCT],
        "daily_max_mean_drop": r(sum(a - b for a, b in zip(se4_d, sp50)) / D, 1),
        "page_daily_max_mean_drop": out["daily_max"]["mean_drop"][SENS_PCT]}
    bsn = out["beta_sensitivity"]
    if not (bsn["mean_price_se4_median"] <= bsn["page_mean_price_se4_median"]
            and bsn["daily_max_mean_p50"] <= bsn["page_daily_max_mean_p50"]):
        die(f"beta {BETA_SENSITIVITY} does not lower the price at least as much as {BETA_CENTRAL}")
    return out


def build_daily_max(src: dict, hero_central: dict, period: dict) -> dict:
    """The page's centrepiece (step 7e): per local day, the actual SE4 daily max and the p50
    across draws of each draw's daily max, for pct 0..100, for the page's single model."""
    w = "site.json daily_max"
    dm = req(src, "daily_max")
    got = {"case": req(dm, "production_case", src=w), "variant": req(dm, "variant", src=w),
           "beta": req(dm, "rule", src=w)}
    if got != hero_central:
        die(f"daily_max is for {got}, the page's model (hero_central) is {hero_central}")
    days = req(dm, "days", src=w)
    D = len(days)
    if days[0] != period["first_day_local"] or days[-1] != period["last_day_local"]:
        die(f"daily_max days {days[0]}..{days[-1]} do not match the period {period}")
    se4, se3 = req(dm, "actual_se4", src=w), req(dm, "actual_se3", src=w)
    p50 = req(dm, "p50", src=w)
    if len(p50) != 101 or any(len(row) != D for row in p50) or len(se4) != D or len(se3) != D:
        die("daily_max arrays have the wrong shape")
    if p50[0] != se4:
        die("daily_max p50 at pct=0 is not the actual daily max")
    if any(b > a for lo, hi in zip(p50, p50[1:]) for a, b in zip(lo, hi)):
        die("daily_max p50 rises with pct")
    se4_r, p50_r = rl(se4, 1), [rl(row, 1) for row in p50]
    return {"case": got["case"], "variant": got["variant"], "beta": got["beta"],
            "tz": req(dm, "tz", src=w), "statistic": req(dm, "statistic", src=w),
            "n_days": D, "days": days, "n_qh": req(dm, "n_qh", src=w),
            "actual_se4": se4_r, "actual_se3": rl(se3, 1),
            "mean_actual_se4": r(sum(se4) / D, 1), "mean_actual_se3": r(sum(se3) / D, 1),
            "max_actual_se4": max(se4_r),
            "mean_p50": [r(sum(row) / D, 1) for row in p50],
            # mean over days of (actual - bar): the mean drop of the daily max
            "mean_drop": [r(sum(a - b for a, b in zip(se4, row)) / D, 1) for row in p50],
            # days where the (displayed, rounded) bar is at least DAY_LOWER_BY below the actual
            "lower_by_eur_mwh": DAY_LOWER_BY_EUR_MWH,
            "n_days_lower": [sum(a - b >= DAY_LOWER_BY_EUR_MWH - 1e-9 for a, b in zip(se4_r, row))
                             for row in p50_r],
            "p50": p50_r}


def page_sim(full: dict) -> dict:
    """sim.json as the page loads it (step 7e review L6): only the page's model and the blocks
    the page uses. The full grid stays in data/sim and downloads/sim-summary.csv."""
    hc = full["hero_central"]
    v = full["variants"][hc["variant"]]
    keep = ("schema_version", "provisional", "period", "expensive_threshold_eur_mwh", "k_draws",
            "observed_se4_wind_max_mw", "pct", "hero_central", "baseline", "threshold_table",
            "by_refuser", "method_compare", "daily_max", "beta_sensitivity")
    out = {k: full[k] for k in keep}
    cs = v["cases"][hc["case"]]
    out["variants"] = {hc["variant"]: {
        "n_parks": v["n_parks"], "total_gw": v["total_gw"], "n_parks_at_pct": v["n_parks_at_pct"],
        "mean_gw": v["mean_gw"],
        "cases": {hc["case"]: {
            "share_qh_total_beyond_observed": cs["share_qh_total_beyond_observed"],
            "rules": {hc["beta"]: cs["rules"][hc["beta"]]}}}}}
    return out


# ---- household.json (step 12) -------------------------------------------------------------
def rnd(x: float, step: int) -> int:
    return int(step * round(float(x) / step))


def build_household(sim: dict) -> dict:
    """The November bill of the model villa (data/household/site.json), rounded for the page:
    kr to KR_STEP, kWh to KWH_STEP. Same model as the page (hero_central) and the same K."""
    w = "data/household/site.json"
    if not HOUSEHOLD_JSON.exists():
        die(f"{w} not found: run step 12 (household-bill) first")
    src = json.loads(HOUSEHOLD_JSON.read_text())
    hc = sim["hero_central"]
    st = req(src, "setup", src=w)
    if (st["production_case"], st["variant"], st["rule"]) != (hc["case"], hc["variant"], hc["beta"]):
        die(f"{w} setup {st} is not the page's model {hc}")
    if req(src, "k_draws", src=w) != sim["k_draws"]:
        die(f"{w} k_draws differs from sim.json")
    cost = req(src, "electricity_cost_sek", src=w)
    if req(src, "pct", src=w) != sim["pct"] or len(cost) != 101:
        die(f"{w} pct axis is not sim.json's")
    if any(b > a + 1e-9 for a, b in zip(cost, cost[1:])):
        die(f"{w}: the electricity cost rises with pct")
    other = req(src, "other_costs", "total_sek", src=w)
    par = req(src, "params", src=w)
    cost_kr = [rnd(c, KR_STEP) for c in cost]
    # step 14: the named sensitivity beta, page setup otherwise
    ss = req(src, "sensitivity_setup", src=w)
    if (ss["production_case"], ss["variant"], ss["rule"]) != (hc["case"], hc["variant"], BETA_SENSITIVITY):
        die(f"{w} sensitivity_setup {ss} is not the page model with beta {BETA_SENSITIVITY}")
    scost = req(src, "sensitivity_electricity_cost_sek", src=w)
    if len(scost) != 101 or any(a > b + 1e-9 for a, b in zip(scost, cost)):
        die(f"{w}: the sensitivity bill is not 0..100 or lies above the page model's")
    s_kr = rnd(scost[SENS_PCT], KR_STEP)
    whole_kr = [rnd(c + other, KR_STEP) for c in cost]
    return {
        "schema_version": 1,
        "month": req(src, "month", src=w), "days": req(src, "days", src=w),
        # the bill's year, for the copy ("novemberräkning 2026"); month is "YYYY-MM"
        "year": int(req(src, "month", src=w)[:4]),
        "kr_step": KR_STEP,
        "kwh": rnd(req(src, "kwh", src=w), KWH_STEP),
        "electricity_cost_kr": cost_kr,
        # change vs the actual bill, kr (rounded values, so the page's arithmetic adds up)
        "saving_kr": [cost_kr[0] - c for c in cost_kr],
        "whole_bill_kr": whole_kr,
        "sensitivity": {"beta": BETA_SENSITIVITY, "pct": SENS_PCT, "electricity_cost_kr": s_kr,
                        "saving_kr": cost_kr[0] - s_kr},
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
    h = pl.read_parquet(HEADROOM, columns=["ts_utc", "coupled_to_se3", "coupled_to_continent",
                                           "expensive", "price_se4_minus_se3_eur_mwh"])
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
    # recheck the expensive flag against TASK.md's definition
    exp = d["price_se4_minus_se3_eur_mwh"] > 10
    if (exp != d["expensive"]).sum():
        die("headroom.pqt `expensive` disagrees with spread > 10")
    days = (d.with_columns(pl.col("ts_utc").dt.convert_time_zone("Europe/Stockholm")
                           .dt.date().alias("day"))
            .group_by("day").agg(pl.col("expensive").sum().alias("n_exp"), pl.len().alias("n"))
            .sort("day"))
    t0, t1 = d["ts_utc"][0], d["ts_utc"][-1] + dt.timedelta(minutes=15)
    return {
        "schema_version": 1,
        "period": period_block(t0.isoformat(), t1.isoformat(), n),
        "classes": {k: r(v, 3) for k, v in classes.items()},
        "share_same_as_continent": r(cont.sum() / n, 3),
        "n_expensive_qh": int(exp.sum()),
        "share_expensive_qh": r(exp.sum() / n, 3),
        "n_days": days.height,
        "n_days_without_expensive": int((days["n_exp"] == 0).sum()),
        "mean_price_se4_eur_mwh": r(d["price_se4_eur_mwh"].mean(), 1),
        "mean_price_se3_eur_mwh": r(d["price_se3_eur_mwh"].mean(), 1),
    }


# ---- wind-spread.json (step 14: constrained beta with SE3 wind controlled) ------------------
def bh_row(bh: pl.DataFrame, sample: str, filt: str, spec: str) -> dict:
    rows = bh.filter((pl.col("sample") == sample) & (pl.col("filter") == filt)
                     & (pl.col("spec") == spec))
    if rows.height != 1:
        die(f"data/market/beta_history.csv: {rows.height} rows for {(sample, filt, spec)} "
            "(run dk-history-beta)")
    return rows.row(0, named=True)


def build_wind_spread(sim: dict, src: dict) -> dict:
    """The page's beta and its CI: the beta_history.csv row named by step 6's beta_source
    (step 14: c13_cons:se4_wind, SE3 wind controlled, beta_SE4 >= beta_DK2 >= 0 and
    beta_SE3 <= 0, QHs whose spread 24 h earlier was > 30 EUR, pooled Q4 2021-2026 with year
    FE), its week/day-FE variants, and the named sensitivity row (step 6's
    beta_sensitivity_source). Plus the measured SE4 wind range: on that sample, and over all Q4
    2021-2026 in data/market-history (eSett actuals; measured quantities only, review-8 H2)."""
    bs = req(src, "beta_source")
    w = "data/market/beta_history.csv"
    bh = pl.read_csv(BETA_HISTORY)
    if "outcome" in bh.columns:   # step 10 added price-level rows (outcome se3 / se4)
        bh = bh.filter(pl.col("outcome") == "spread")
    row = bh_row(bh, req(bs, "sample"), req(bs, "filter"), req(bs, "spec"))
    m = re.fullmatch(r"lag24_spread_gt(\d+)", row["filter"])
    if not m:   # review-11 L4: the page's "> N €/MWh" comes from the filter, not a constant
        die(f"{w}: filter {row['filter']!r} is not lag24_spread_gt<N>; update the copy and export")
    lag_thr = int(m.group(1))
    c, lo, hi = (row["beta_eur_mwh_per_mw"], row["beta_lo_eur_mwh_per_mw"],
                 row["beta_hi_eur_mwh_per_mw"])
    lo3, hi3 = row["beta_lo_3day_eur_mwh_per_mw"], row["beta_hi_3day_eur_mwh_per_mw"]
    # 0.001, as data/sim's own check: 0.0105 rounds to the page's 0.011 (step 14)
    if abs(float(BETA_CENTRAL) - c) > 0.001:
        warn(f"sim beta {BETA_CENTRAL} differs from the {w} estimate {c:.5f}")
    if not lo < float(BETA_CENTRAL) < hi:
        warn(f"sim beta {BETA_CENTRAL} is outside the {w} CI [{lo:.4f}, {hi:.4f}]")
    # sweep ends: about the CI ends (low: 1-day low end; high: 3-day high end)
    if not (min(lo, lo3) <= float(BETAS[0]) < c < float(BETAS[-1]) <= max(hi, hi3)):
        warn(f"beta sweep {BETAS} is not inside the {w} CI [{min(lo, lo3):.4f}, {max(hi, hi3):.4f}]")
    # step 14: the same constrained spec with week FE and day FE (robustness line on the page)
    fe = {k: bh_row(bh, row["sample"], row["filter"], spec) for k, spec in FE_VARIANT_SPECS.items()}
    for k, fr in fe.items():
        if abs(fr["beta_eur_mwh_per_mw"] - c) > 0.003:
            warn(f"{k}-FE constrained beta {fr['beta_eur_mwh_per_mw']:.4f} is far from {c:.4f}")
    # step 14: the named sensitivity (the step-11 central, spec c)
    ss = req(src, "beta_sensitivity_source")
    sr = bh_row(bh, req(ss, "sample"), req(ss, "filter"), req(ss, "spec"))
    sc_, slo, shi = (sr["beta_eur_mwh_per_mw"], sr["beta_lo_eur_mwh_per_mw"],
                     sr["beta_hi_eur_mwh_per_mw"])
    if abs(float(BETA_SENSITIVITY) - sc_) > 0.001 or not sc_ > c:
        warn(f"sensitivity beta {BETA_SENSITIVITY} differs from {w} {ss} {sc_:.5f}, or is not "
             f"above the central {c:.5f}")
    hist = [pl.read_parquet(f, columns=["se4_wind_mw"])["se4_wind_mw"]
            for f in sorted(HISTORY_DIR.glob("q4_*.pqt"))]
    years = sorted(f.stem[3:] for f in HISTORY_DIR.glob("q4_*.pqt"))
    if not hist:
        die(f"no {HISTORY_DIR.relative_to(ROOT)}/q4_*.pqt")
    hmax = max(float(h.max()) for h in hist if h.drop_nulls().len())
    return {
        "schema_version": 1,
        "beta": {"central": r(c, 5), "ci95": [r(lo, 5), r(hi, 5)],
                 "ci95_3day": [r(lo3, 5), r(hi3, 5)],
                 # CI is approximate: the constrained estimate sits on a boundary (review-13a L4)
                 "ci_approximate": True,
                 "per_100mw_eur": r(c * 100, 2),
                 "per_100mw_eur_ci95": [r(lo * 100, 2), r(hi * 100, 2)],
                 # the rounded value the simulation uses (data/sim BETA_CENTRAL)
                 "page": BETA_CENTRAL, "page_per_100mw_eur": r(float(BETA_CENTRAL) * 100, 2)},
        "source": {"file": w, "sample": row["sample"], "filter": row["filter"], "spec": row["spec"],
                   "n_qh": row["n_qh"], "n_days": row["n_days"],
                   "first_year": int(years[0]), "last_year": int(years[-1])},
        "fe_variants": {k: {"spec": FE_VARIANT_SPECS[k], "central": r(fr["beta_eur_mwh_per_mw"], 5),
                            "per_100mw_eur": r(fr["beta_eur_mwh_per_mw"] * 100, 2)}
                        for k, fr in fe.items()},
        "sensitivity": {"beta": BETA_SENSITIVITY, "spec": sr["spec"], "central": r(sc_, 5),
                        "ci95": [r(slo, 5), r(shi, 5)],
                        "per_100mw_eur": r(float(BETA_SENSITIVITY) * 100, 2),
                        "n_qh": sr["n_qh"], "n_days": sr["n_days"]},
        "lag24_spread_gt_eur_mwh": lag_thr,
        "sample_max_se4_wind_mw": r(row["max_se4_wind_mw"], 0),
        "sample_p99_se4_wind_mw": r(row["p99_se4_wind_mw"], 0),
        "history_max_se4_wind_mw": r(hmax, 0),
        "observed_se4_wind_max_mw": sim["observed_se4_wind_max_mw"],   # one constant (M11)
    }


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


def build_parks(sim: dict, repo_url: str) -> tuple[dict, list[Path]]:
    from simulate_parks_built import UNCERTAIN_ZONE  # single source of truth (step 6)

    index = read_index()
    prod = {row["slug"]: row for row in csv.DictReader(PROD_PARKS_CSV.open())}
    inputs = [INDEX_MD, PROD_PARKS_CSV]
    tomls = {}
    for f in sorted(PARKS_DIR.glob("*.toml")):
        try:
            tomls[f.stem] = tomllib.loads(f.read_text())
            inputs.append(f)
        except (tomllib.TOMLDecodeError, UnicodeDecodeError) as e:
            warn(f"{f.name} does not parse ({e}); using INDEX.md for it")
    parks = []
    for slug in sorted(set(index) | set(tomls)):
        if slug in tomls:
            try:
                p = park_from_toml(tomls[slug])
            except KeyError as e:
                warn(f"{slug}.toml lacks {e}; using INDEX.md for it")
                if slug not in index:
                    continue
                p = park_from_index(index[slug])
        else:
            p = park_from_index(index[slug])
        pr = prod.get(slug)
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
        p["uncertain_zone"] = slug in UNCERTAIN_ZONE
        p["in_sim"] = bool(p["counted"] and pr is not None and p["bidding_zone"] == "SE4")
        p["refuser_group"] = REFUSER_GROUP.get(p["refused_by"], "unknown")
        p["provisional"] = (p["data_source"] == "index" or p["review_verdict"] is None
                            or (p["review_verdict"] == "disputed" and not p.get("lead_decision")))
        p["toml_url"] = (f"{repo_url}/blob/main/data/wind-parks/{slug}.toml"
                         if p["data_source"] == "toml"
                         else f"{repo_url}/blob/main/data/wind-parks/INDEX.md")
        parks.append(p)

    # sort: counted first, then by model MW desc, then name
    parks.sort(key=lambda p: (not p["counted"], -(p["mw_sim"] or p["mw"] or 0), p["name"]))

    counted = [p for p in parks if p["counted"]]
    in_sim = [p for p in parks if p["in_sim"]]
    in_sim_x = [p for p in in_sim if not p["uncertain_zone"]]

    def gw(ps):
        return r(sum(p["mw_sim"] or 0 for p in ps) / 1000, 2)

    by_ref = {}
    for g in ("municipality", "state", "court_county", "unknown"):
        ps = [p for p in counted if p["refuser_group"] == g]
        by_ref[g] = {"n": len(ps), "turbines": sum(p["turbines"] or 0 for p in ps),
                     "gw": gw([p for p in ps if p["in_sim"]])}
    totals = {
        "rows": len(parks), "counted": len(counted),
        "turbines_counted": sum(p["turbines"] or 0 for p in counted),
        "n_counted_turbines_unknown": sum(p["turbines"] is None for p in counted),
        "n_counted_not_in_sim": len(counted) - len(in_sim),
        "n_in_sim": len(in_sim), "n_in_sim_excl_uncertain_zone": len(in_sim_x),
        "gw_in_sim": gw(in_sim), "gw_in_sim_excl_uncertain_zone": gw(in_sim_x),
        "n_from_toml": sum(p["data_source"] == "toml" for p in parks),
        "n_provisional": sum(p["provisional"] for p in parks),
        "by_refuser": by_ref,
    }
    # consistency with the simulation (inputs are produced at different times)
    for v, ps in (("all", in_sim), ("excl_uncertain_zone", in_sim_x)):
        sv = sim["variants"][v]
        if sv["n_parks"] != len(ps) or abs(sv["total_gw"] - gw(ps)) > 0.011:
            warn(f"parks vs sim ({v}): parks.json has {len(ps)} parks / {gw(ps)} GW in the "
                 f"model, sim has {sv['n_parks']} / {sv['total_gw']} GW (re-run step 4/6)")
    out = {"schema_version": 1,
           "provisional": any(p["provisional"] for p in parks),
           "totals": totals, "parks": parks}
    return out, inputs


# ---- downloads ----------------------------------------------------------------------------
PARK_CSV_COLS = ["slug", "name", "kind", "kommun", "lan", "lat", "lon", "mw", "mw_sim",
                 "mw_is_estimate", "turbines", "refused_by", "decision_body", "year", "grounds",
                 "stage", "counted", "site_group", "uncertain_zone", "in_sim", "mean_mw_q4",
                 "provisional", "data_source", "source_url", "toml_url"]


def write_downloads(sim: dict, parks: dict) -> None:
    d = OUT / "downloads"
    d.mkdir(parents=True, exist_ok=True)
    with (d / "parks.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=PARK_CSV_COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(parks["parks"])
    with (d / "sim-summary.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["variant", "production_case", "rule", "pct", "n_parks", "mean_gw",
                    "share_removed_mean", "share_removed_median", "share_removed_p5",
                    "share_removed_p95", "mean_price_se4_eur_mwh",
                    "mean_price_se4_median_eur_mwh", "mean_added_mw",
                    "share_qh_beyond_observed", "share_qh_total_beyond_observed"])
        for v, vd in sim["variants"].items():
            for c, cd in vd["cases"].items():
                for b, rd in cd["rules"].items():
                    for i in sim["pct"]:
                        w.writerow([v, c, b, i, vd["n_parks_at_pct"][i], vd["mean_gw"][i],
                                    rd["share_removed"][i], rd["share_removed_median"][i],
                                    rd["share_removed_p5"][i], rd["share_removed_p95"][i],
                                    rd["mean_price_se4"][i], rd["mean_price_se4_median"][i],
                                    cd["mean_added_mw"][i],
                                    cd["share_qh_beyond_observed"][i],
                                    cd["share_qh_total_beyond_observed"][i]])
    dm = sim["daily_max"]
    src = json.loads(SIM_JSON.read_text())["daily_max"]     # p5/p95 are not in sim.json
    with (d / "daily-max.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["pct", "day_local", "price_se4_actual_max_eur_mwh",
                    "price_se3_actual_max_eur_mwh", "price_se4_max_p50_eur_mwh",
                    "price_se4_max_p5_eur_mwh", "price_se4_max_p95_eur_mwh"])
        for i in sim["pct"]:
            for j, day in enumerate(dm["days"]):
                w.writerow([i, day, src["actual_se4"][j], src["actual_se3"][j],
                            src["p50"][i][j], src["p5"][i][j], src["p95"][i][j]])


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

    if not SIM_JSON.exists():
        die(f"{SIM_JSON.relative_to(ROOT)} not found: run step 6 (simulate-parks-built) first")
    sim_full = build_sim(json.loads(SIM_JSON.read_text()))
    sim = page_sim(sim_full)
    market = build_market()
    if market["n_expensive_qh"] != sim["baseline"]["n_expensive_qh"] \
            or market["period"]["n_qh"] != sim["period"]["n_qh"]:
        warn(f"market ({market['n_expensive_qh']}/{market['period']['n_qh']} expensive QH) and "
             f"sim ({sim['baseline']['n_expensive_qh']}/{sim['period']['n_qh']}) disagree: "
             "re-run step 6 on the current market data")
    wind = build_wind_spread(sim, json.loads(SIM_JSON.read_text()))
    parks, park_inputs = build_parks(sim_full, repo_url)
    household = build_household(sim)
    display = build_display(args.no_fetch)

    prod_meta = pq.read_schema(PRODUCTION).metadata or {}
    prod_prov = prod_meta.get(b"provisional", b"false").lower() in (b"true", b"1")

    provisional = {"sim": sim["provisional"], "parks": parks["provisional"],
                   "vetoed_production": prod_prov}
    if args.final and any(provisional.values()):
        die(f"--final: provisional inputs {provisional}; refusing to export")

    for name, obj in (("sim.json", sim), ("market.json", market),
                      ("wind-spread.json", wind), ("parks.json", parks),
                      ("household.json", household), ("display.json", display)):
        dump(name, obj)
    write_downloads(sim_full, parks)

    inputs = [SIM_JSON, PRICES, HEADROOM, BETA_HISTORY,
              *sorted(HISTORY_DIR.glob("q4_*.pqt")), PRODUCTION, HOUSEHOLD_JSON, HOUSEHOLD_PARAMS,
              *park_inputs]
    tracked = set(git("ls-files", "--", *[str(p.relative_to(ROOT)) for p in inputs]).splitlines())
    dirty = set(git("status", "--porcelain", "--", *[str(p.relative_to(ROOT)) for p in inputs])
                .replace("?? ", "   ").split())
    manifest = {
        "schema_version": 1,
        "generated_by": "tools/export-site-data",
        "git_head": git("rev-parse", "HEAD"),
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
