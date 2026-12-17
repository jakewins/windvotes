"""Validation of micro-Euphemia.  Writes data/micro-euphemia/validation_<spec>_*.pqt and
validation_summary.md.

Curve specs (SPECS): standin (synthetic, FB-machinery test), 15b-dr (15B curves + 15B's
price-responsive demand, 15B's proposed central), 15b-supply (15B curves, demand_mw fixed),
and the slope sensitivities 15b-{dr,supply}-x0.5 / -x2.

  (0)   15B curve-implied price at the observed NP, no network (curve_check_15b.pqt)
  (i)   baseline (added = 0) over all QHs with FB data: prices, SE3/SE4 NP and hub-flow /
        absorber deviations from JAO NP0
  (ii)  step-5 facts: binding rows and SE3/SE4 response to added SE4 0..3000 MW, three peak QHs
  (iii) monotonicity / response on random QHs: own and cross price effects, dNP_SE4/da at
        0->200 MW, how often SE3/SE4 clear at or near the curve floor under added wind
  (iv)  added SE4 MW to reach SE3+1 and spread <= 10, vs step-5 headroom and step-14 beta
  (v)   absorption-cap sensitivity (cap in {inf, 1000, 250, 0} MW)

Usage: uv run --package micro-euphemia micro-euphemia-validate [--specs a,b] [--parts ...]
       [--n-mono 300] [--n-cmp 300] [--procs 8]
Without --specs/--parts the default PLAN runs.
"""

from __future__ import annotations

import argparse
import math
import random
import time
from collections import defaultdict
from datetime import datetime
from multiprocessing import get_context

import numpy as np
import polars as pl

from . import curves as C
from .api import HUBS_OF_INTEREST, clear_qh
from .fbdata import ABSORBERS, EXTERNAL, ROOT, UTC, all_qh_timestamps, cet_day
from .model import ModelParams
from .prices import source_label


def Pool(n):
    """spawn: fork is unsafe once polars' thread pool has run in the parent (workers
    deadlock), and forkserver (the 3.14 default) needs a unix socket, which the sandbox blocks.
    Each worker loads its own caches (JAO days, prices, curves)."""
    return get_context("spawn").Pool(n)


OUT = ROOT / "data/micro-euphemia"
FACT_QH = [datetime(2026, 12, 4, 15, 45, tzinfo=UTC), datetime(2026, 11, 9, 16, 15, tzinfo=UTC),
           datetime(2026, 11, 10, 7, 30, tzinfo=UTC)]
BETA_14 = 0.011
MONO_GRID = [0, 200] + list(range(250, 3001, 250))
MONO_TOL = 1e-6
FLOOR_TOL = 0.5           # "near floor": price <= lowest supply-step price + this

SPECS = {
    "standin": dict(curves="standin"),
    "15b-dr": dict(curves="15b", variant="curves", dr=True),
    "15b-supply": dict(curves="15b", variant="curves", dr=False),
    "15b-dr-x0.5": dict(curves="15b", variant="curves_slope_x0.5", dr=True),
    "15b-dr-x2": dict(curves="15b", variant="curves_slope_x2", dr=True),
    "15b-supply-x0.5": dict(curves="15b", variant="curves_slope_x0.5", dr=False),
    "15b-supply-x2": dict(curves="15b", variant="curves_slope_x2", dr=False),
}
LABEL = {
    "standin": "STAND-IN synthetic curves (FB-machinery test)",
    "15b-dr": "15B curves + price-responsive demand (15B's proposed central)",
    "15b-supply": "15B curves, price-taking demand (demand_mw)",
    "15b-dr-x0.5": "15B slope x0.5, with DR", "15b-dr-x2": "15B slope x2, with DR",
    "15b-supply-x0.5": "15B slope x0.5, supply only", "15b-supply-x2": "15B slope x2, supply only",
}
PLAN = {
    "standin": ["i", "ii", "iii", "iv"],
    "15b-dr": ["0", "i", "ii", "iii", "iv", "v"],
    "15b-supply": ["i", "ii", "iii", "iv"],
    "15b-dr-x0.5": ["i", "ii"], "15b-dr-x2": ["i", "ii"],
    "15b-supply-x0.5": ["i", "ii"], "15b-supply-x2": ["i", "ii"],
}
# price-responsive neighbours (neighbour_response="linear"), k calibrated in nrcal.py on target
# (a) mean dNP_SE4/da(0->200 MW) = 0.72 -> NR_K_CAL (research/15c-micro-euphemia.md §H)
NR_K_CAL = 3500.0
for _lab, _k in (("nr0", 0.0), ("nrcal", NR_K_CAL), ("nrhalf", NR_K_CAL / 2), ("nrx2", NR_K_CAL * 2)):
    SPECS[f"15b-dr-{_lab}"] = dict(curves="15b", variant="curves", dr=True,
                                   prm=ModelParams(neighbour_response="linear", nr_k=_k))
    LABEL[f"15b-dr-{_lab}"] = f"15B curves + DR, price-responsive neighbours k = {_k:g}"
    PLAN[f"15b-dr-{_lab}"] = ["ii", "iii", "iv"] + (["i"] if _lab == "nrcal" else [])

# round 1 (review-15c-1): two-sided responsive neighbours + far-zone nodes + curtailable added
# wind.  Elasticities from respcal.py (validation_resp_calibration_<set>.json); RESP_SET picks
# the central target set.
RESP_SET = "Dp"


def resp_e(tset: str = RESP_SET) -> dict:
    import json
    f = OUT / f"validation_resp_calibration_{tset}.json"
    if f.exists():
        return json.loads(f.read_text())["e_cal"]
    return {"hydro": 10.0, "dk": 3.0, "cont": 50.0, "small": 1.5}


def _resp(scale=1.0, tset=RESP_SET, **kw):
    e = {g: v * scale for g, v in resp_e(tset).items()}
    return ModelParams(neighbour_response="responsive", resp_e=e, **kw)


for _lab, _kw in (("resp", dict(prm=_resp())),
                  ("resp-e0.5", dict(prm=_resp(0.5))), ("resp-e2", dict(prm=_resp(2.0))),
                  ("resp-B", dict(prm=_resp(tset="B"))),
                  ("resp-cap", dict(prm=_resp(ext_gap="cap"))),
                  ("resp-slope0.5", dict(prm=_resp(), variant="curves_slope_x0.5")),
                  ("resp-slope2", dict(prm=_resp(), variant="curves_slope_x2"))):
    SPECS[f"15b-dr-{_lab}"] = dict(curves="15b", variant=_kw.pop("variant", "curves"), dr=True, **_kw)
    LABEL[f"15b-dr-{_lab}"] = f"15B + DR, responsive neighbours ({_lab})"
    PLAN[f"15b-dr-{_lab}"] = (["i", "ii", "iii", "iv"] if _lab in ("resp", "resp-B")
                              else ["ii", "iii", "iv"] if _lab.startswith("resp-e") or _lab == "resp-cap"
                              else ["i", "ii"])

# round 2 (review-15c-2): central = ModelParams() defaults (KS/SP free, ext_gap "stuck",
# realised link caps + outages, depth-scaled elasticities, flow-calibrated e_dk/e_cont).
def _r2(scale=1.0, **kw):
    e = {g: v * scale for g, v in ModelParams().resp_e.items()}
    return ModelParams(resp_e=e, **kw)


for _lab, _kw, _parts in (
        ("r2", dict(prm=_r2()), ["i", "ii", "iii", "iv"]),
        ("r2-ksfixed", dict(prm=_r2(hourly_blocks="fixed")), ["ii", "iii", "iv"]),
        ("r2-e0.25", dict(prm=_r2(0.25)), ["ii", "iii", "iv"]),
        ("r2-e4", dict(prm=_r2(4.0)), ["ii", "iii", "iv"]),
        ("r2-e0.5", dict(prm=_r2(0.5)), ["ii", "iii", "iv"]),
        ("r2-e2", dict(prm=_r2(2.0)), ["ii", "iii", "iv"]),
        ("r2-extcap", dict(prm=_r2(ext_gap="cap")), ["ii", "iii", "iv"]),
        ("r2-extwedge", dict(prm=_r2(ext_gap="wedge", link_caps="none")), ["ii", "iii", "iv"])):
    SPECS[f"15b-dr-{_lab}"] = dict(curves="15b", variant="curves", dr=True, **_kw)
    LABEL[f"15b-dr-{_lab}"] = f"15B + DR, round-2 model ({_lab})"
    PLAN[f"15b-dr-{_lab}"] = _parts

# round 3 (review-15c-3): central = ModelParams() defaults (PL in "cont", LT/EE floor 14,
# hour-level gate for KS/FS/SwePol, +-7-day realised link caps, gap-tested outages).
for _lab, _kw, _parts in (
        ("r3", dict(prm=ModelParams()), ["i", "ii", "iv"]),
        ("r3-s0.25", dict(prm=ModelParams(resp_scale=0.25)), ["iv"]),
        ("r3-s4", dict(prm=ModelParams(resp_scale=4.0)), ["iv"]),
        ("r3-s0.5", dict(prm=ModelParams(resp_scale=0.5)), ["iv"]),
        ("r3-s2", dict(prm=ModelParams(resp_scale=2.0)), ["iv"]),
        ("r3-ksfixed", dict(prm=ModelParams(hourly_blocks="fixed")), ["iv"]),
        ("r3-extcap", dict(prm=ModelParams(ext_gap="cap")), ["iv"]),
        ("r3-qhgate", dict(prm=ModelParams(hourly_gate="qh")), ["iv"]),
        ("r3-periodcaps", dict(prm=ModelParams(link_caps="realised")), ["iv"])):
    SPECS[f"15b-dr-{_lab}"] = dict(curves="15b", variant="curves", dr=True, **_kw)
    LABEL[f"15b-dr-{_lab}"] = f"15B + DR, round-3 model ({_lab})"
    PLAN[f"15b-dr-{_lab}"] = _parts

HUB_ERR = ("SE4_BC", "SE4_NB", "SE4_SP", "SE3_SWL", "SE3_KS", "SE3_FS", "DK2_KO")


def _clear(spec, ts, added):
    return clear_qh(ts, added, **SPECS[spec])


def _q(s: pl.Series) -> dict:
    s = s.drop_nulls().drop_nans()
    a = s.abs()
    if a.len() == 0:
        return {"n": 0}
    return {"n": a.len(), "mean_signed": float(s.mean()), "mean_abs": float(a.mean()),
            "p50": float(a.quantile(.5)), "p90": float(a.quantile(.9)),
            "p99": float(a.quantile(.99)), "max": float(a.max())}


def _fmt(d: dict, unit: str = "") -> str:
    if not d.get("n"):
        return "n=0"
    return (f"n={d['n']}, mean(signed) {d['mean_signed']:.3g}, mean|.| {d['mean_abs']:.3g}, "
            f"p50 {d['p50']:.3g}, p90 {d['p90']:.3g}, p99 {d['p99']:.3g}, max {d['max']:.3g} {unit}")


def _dist_row(s: pl.Series) -> str:
    s = s.cast(pl.Float64).drop_nulls().drop_nans()
    fin = s.filter(s.is_finite())
    if fin.len() == 0:
        return f"n={s.len()} (none finite)"
    qs = [fin.quantile(q) for q in (.1, .25, .5, .75, .9)]
    return (f"n={s.len()} (finite {fin.len()}), mean {fin.mean():.0f}, p10/25/50/75/90 "
            + "/".join(f"{q:.0f}" for q in qs))


# --------------------------------------------------------------------------- (0)

def curve_check_15b() -> pl.DataFrame:
    _, _, idx, _, _, _ = C._load_15b()
    rows = []
    for (ts, z) in idx:
        for dr in (True, False):
            c = C.curve_15b(ts, z, dr=dr)
            lo, hi = C.clearing_interval(c, c.np_anchor_mw)
            rows.append({"ts_utc": ts, "zone": z, "dr": dr, "p_obs": c.p_anchor, "p_lo": lo,
                         "p_hi": hi})
    df = pl.DataFrame(rows).with_columns(
        inside=(pl.col("p_lo") <= pl.col("p_obs") + 1e-6) & (pl.col("p_obs") <= pl.col("p_hi") + 1e-6),
        mid_err=(pl.col("p_lo") + pl.col("p_hi")) / 2 - pl.col("p_obs"),
        width=pl.col("p_hi") - pl.col("p_lo"))
    df.write_parquet(OUT / "curve_check_15b.pqt")
    return df


# --------------------------------------------------------------------------- (i)

def _baseline_day(args):
    spec, ts_list = args
    out = []
    for ts in ts_list:
        t0 = time.perf_counter()
        r = _clear(spec, ts, {})
        row = {"ts_utc": ts, "status": r["status"], "runtime_s": time.perf_counter() - t0}
        if r["status"] == "ok":
            f = r["dualfit"]
            row |= {k: r[k] for k in ("price_se3", "price_se4", "p_obs_se3", "p_obs_se4",
                                      "dual_price_se3", "dual_price_se4", "net_position_se3",
                                      "net_position_se4", "np0_se3", "np0_se4")}
            row |= {"range_lo_se4": r["price_range_se4"][1], "range_hi_se4": r["price_range_se4"][0],
                    "range_lo_se3": r["price_range_se3"][1], "range_hi_se3": r["price_range_se3"][0],
                    "dual_source": f["source"], "mu_pub_max_dev": f["mu_pub_max_dev"],
                    "fit_stage1": f["stage1"], "fit_stage2": f["stage2"],
                    "n_binding_np0": f["n_binding_np0"],
                    "fit_max_nordic_resid": max([abs(v) for k, v in f["resid"].items()
                                                 if "_" not in k and k not in ("SE3", "SE4")] or [0]),
                    "fit_max_hvdc_kkt": max(f["hvdc_kkt_viol"].values()),
                    "binding_np0": "; ".join(f"{n} ({m:.1f})" for n, m in f["binding_np0"][:4]),
                    "binding": "; ".join(f"{n} ({m:.1f})" for n, _, m in r["binding"][:4]),
                    "absorbed_total_mw": sum(abs(v) for v in r["absorbed_mw"].values()),
                    "circulation_fixed": ",".join(r["circulation_fixed"]),
                    "curve_source": r["curve_source"],
                    "gates_closed": r["gates"]["closed"], "gates_wedged": r["gates"]["wedged"],
                    "gates_closed_list": "; ".join(f"{a}:{b}" for a, b in r["gates"]["closed_list"]),
                    "max_fb_dual": r["max_fb_dual"], "dual_flag": r["dual_flag"]}
            for h in HUB_ERR:
                row[f"err_np_{h}"] = r["hub_delta"][h]
            ab = r["absorbed_mw"]
            k = max(ab, key=lambda h: abs(ab[h]))
            row["absorbed_max_hub"], row["absorbed_max_mw"] = k, ab[k]
        out.append(row)
    return out


def _by_day(ts_list):
    g = defaultdict(list)
    for ts in ts_list:
        g[cet_day(ts)].append(ts)
    return [g[d] for d in sorted(g)]


def baseline(spec: str, procs: int) -> pl.DataFrame:
    ts_all = all_qh_timestamps()
    with Pool(procs) as pool:
        res = pool.map(_baseline_day, [(spec, d) for d in _by_day(ts_all)])
    df = pl.DataFrame([r for d in res for r in d], infer_schema_length=None)
    df = df.with_columns(
        err_price_se3=pl.col("price_se3") - pl.col("p_obs_se3"),
        err_price_se4=pl.col("price_se4") - pl.col("p_obs_se4"),
        err_np_se3=pl.col("net_position_se3") - pl.col("np0_se3"),
        err_np_se4=pl.col("net_position_se4") - pl.col("np0_se4"))
    df = df.with_columns(err_max_price=pl.max_horizontal(pl.col("err_price_se3").abs(),
                                                         pl.col("err_price_se4").abs()))
    df.write_parquet(OUT / f"validation_{spec}_baseline.pqt")
    return df


# --------------------------------------------------------------------------- (ii)

def facts(spec: str) -> pl.DataFrame:
    rows = []
    for ts in FACT_QH:
        for a in range(0, 3001, 100):
            r = _clear(spec, ts, {"SE4": a})
            if r["status"] != "ok":
                rows.append({"ts_utc": ts, "added_se4_mw": a, "status": r["status"]})
                continue
            rows.append({"ts_utc": ts, "added_se4_mw": a, "status": "ok",
                         "price_se3": r["price_se3"], "price_se4": r["price_se4"],
                         "net_position_se3": r["net_position_se3"],
                         "net_position_se4": r["net_position_se4"],
                         "curve_floor_se4": r["curve_floor_se4"],
                         "absorbed": "; ".join(f"{k} {v:.0f}" for k, v in r["absorbed_mw"].items()
                                               if abs(v) > 1),
                         "hub_np": "; ".join(f"{k} {v:.0f}" for k, v in r["hub_np"].items()),
                         "binding": "; ".join(f"{n} [{t}] ({m:.1f})" for n, t, m in r["binding"])})
    df = pl.DataFrame(rows, infer_schema_length=None)
    df.write_parquet(OUT / f"validation_{spec}_facts.pqt")
    return df


# --------------------------------------------------------------------------- (iii)

def _mono_qh(args):
    spec, ts = args
    rows = []
    for zone in ("SE4", "SE3"):
        for a in MONO_GRID:
            r = _clear(spec, ts, {zone: a})
            if r["status"] != "ok":
                rows.append({"ts_utc": ts, "zone_added": zone, "added_mw": a, "status": r["status"]})
                continue
            rows.append({"ts_utc": ts, "zone_added": zone, "added_mw": a, "status": "ok",
                         "price_se3": r["price_se3"], "price_se4": r["price_se4"],
                         "p_obs_se3": r["p_obs_se3"], "p_obs_se4": r["p_obs_se4"],
                         "net_position_se3": r["net_position_se3"],
                         "net_position_se4": r["net_position_se4"],
                         "curve_floor_se3": r["curve_floor_se3"],
                         "curve_floor_se4": r["curve_floor_se4"],
                         "spill_se3_mw": r["spill_lol_se3"][0], "spill_se4_mw": r["spill_lol_se4"][0],
                         "curtailed_se3_mw": r["curtailed_mw_se3"],
                         "curtailed_se4_mw": r["curtailed_mw_se4"], "dual_flag": r["dual_flag"],
                         "absorbed_total_mw": sum(abs(v) for v in r["absorbed_mw"].values()),
                         "binding": "; ".join(n for n, _, _ in r["binding"][:6])})
    # review-2 M5: does SE4 rise when SE3 parks are added on top of SE4 parks?
    for a4 in (1000.0, 2000.0):
        for a3 in (0.0, 2000.0, 4000.0):
            r = _clear(spec, ts, {"SE3": a3, "SE4": a4})
            if r["status"] == "ok":
                rows.append({"ts_utc": ts, "zone_added": f"SE3@SE4={a4:g}", "added_mw": a3,
                             "status": "ok", "price_se3": r["price_se3"], "price_se4": r["price_se4"]})
    return rows


def monotonicity(spec: str, n: int, procs: int, seed: int = 1) -> pl.DataFrame:
    ts_all = all_qh_timestamps()
    sample = sorted(random.Random(seed).sample(ts_all, n))
    with Pool(procs) as pool:
        res = pool.map(_mono_qh, [(spec, t) for t in sample], chunksize=4)
    df = pl.DataFrame([r for d in res for r in d], infer_schema_length=None).sort(
        "ts_utc", "zone_added", "added_mw")
    df.filter(pl.col("zone_added").str.starts_with("SE3@")).write_parquet(
        OUT / f"validation_{spec}_cross_se3_on_se4.pqt")
    df = df.filter(~pl.col("zone_added").str.starts_with("SE3@"))
    g = ("ts_utc", "zone_added")
    df = df.with_columns(
        d_price_se3=pl.col("price_se3").diff().over(g),
        d_price_se4=pl.col("price_se4").diff().over(g),
        d_np_se4=pl.col("net_position_se4").diff().over(g),
        d_np_se3=pl.col("net_position_se3").diff().over(g),
        near_floor_se3=pl.col("price_se3") <= pl.col("curve_floor_se3") + FLOOR_TOL,
        near_floor_se4=pl.col("price_se4") <= pl.col("curve_floor_se4") + FLOOR_TOL)
    df.write_parquet(OUT / f"validation_{spec}_monotonicity.pqt")
    return df


# --------------------------------------------------------------------------- (iv)

def _needed(spec, ts, target_fn, hi=20000.0, tol=10.0):
    """Smallest added SE4 MW with target_fn(result) true (bisection; assumes monotone).
    A failed solve inside the bisection aborts with status 'solve_failed:<status>'."""
    r0 = _clear(spec, ts, {"SE4": 0.0})
    if r0["status"] != "ok":
        return None, r0["status"], None
    if target_fn(r0):
        return 0.0, "ok", r0
    rh = _clear(spec, ts, {"SE4": hi})
    if rh["status"] != "ok":
        return None, f"solve_failed:{rh['status']}", None
    if not target_fn(rh):
        return math.inf, "not_reached", rh
    lo, best = 0.0, rh
    while hi - lo > tol:
        mid = (lo + hi) / 2
        rm = _clear(spec, ts, {"SE4": mid})
        if rm["status"] != "ok":
            return None, f"solve_failed:{rm['status']}", None
        if target_fn(rm):
            hi, best = mid, rm
        else:
            lo = mid
    return hi, "ok", best


def _cmp_qh(args):
    spec, ts = args
    a1, s1, _ = _needed(spec, ts, lambda r: r["price_se4"] <= r["price_se3"] + 1.0)
    a10, s10, r10 = _needed(spec, ts, lambda r: r["price_se4"] - r["price_se3"] <= 10.0)
    out = {"ts_utc": ts, "status": s1 if s1 == s10 else f"{s1}/{s10}",
           "model_mw_to_se3_plus_1": a1, "model_mw_to_spread_10": a10}
    r = _clear(spec, ts, {})
    for a in (500, 1000, 2000, 3000):
        ra = _clear(spec, ts, {"SE4": float(a)})
        if ra["status"] == "ok" and r["status"] == "ok":
            out[f"d_se4_{a}"] = ra["price_se4"] - r["price_se4"]
            out[f"d_se3_{a}"] = ra["price_se3"] - r["price_se3"]
            out[f"spread_{a}"] = ra["price_se4"] - ra["price_se3"]
    if r["status"] == "ok":
        out |= {"spread0": r["price_se4"] - r["price_se3"],
                "binding0": "; ".join(n for n, _, _ in r["binding"][:4])}
    if r10 is not None and a10 not in (None, math.inf):
        out |= {"price_se4_at_spread_10": r10["price_se4"], "price_se3_at_spread_10": r10["price_se3"],
                "near_floor_at_spread_10": bool(r10["price_se4"] <= r10["curve_floor_se4"] + FLOOR_TOL
                                                or r10["price_se3"] <= r10["curve_floor_se3"] + FLOOR_TOL),
                "binding_at_spread_10": "; ".join(n for n, _, _ in r10["binding"][:4]),
                "absorbed_at_spread_10": "; ".join(f"{k} {v:.0f}" for k, v in r10["absorbed_mw"].items()
                                                   if abs(v) > 1)}
    return out


def step5_compare(spec: str, n: int, procs: int, seed: int = 2) -> pl.DataFrame:
    h = pl.read_parquet(ROOT / "data/market/headroom.pqt").filter(pl.col("expensive"))
    ts_fb = set(all_qh_timestamps())
    cand = [t.astimezone(UTC) for t in h["ts_utc"].to_list() if t.astimezone(UTC) in ts_fb]
    sample = sorted(random.Random(seed).sample(cand, min(n, len(cand))))
    with Pool(procs) as pool:
        res = pool.map(_cmp_qh, [(spec, t) for t in sample], chunksize=2)
    df = pl.DataFrame(res, infer_schema_length=None)
    hh = h.select("ts_utc", "headroom_mw", "export_headroom_fb_mw", "price_se4_minus_se3_eur_mwh"
                  ).with_columns(pl.col("ts_utc").dt.convert_time_zone("UTC"))
    df = df.with_columns(pl.col("ts_utc").dt.convert_time_zone("UTC")).join(hh, on="ts_utc", how="left")
    df = df.with_columns(
        beta14_to_spread_10_mw=(pl.col("price_se4_minus_se3_eur_mwh") - 10).clip(lower_bound=0) / BETA_14,
        beta14_to_se3_mw=pl.col("price_se4_minus_se3_eur_mwh") / BETA_14)
    df.write_parquet(OUT / f"validation_{spec}_step5cmp.pqt")
    return df


# --------------------------------------------------------------------------- (v) caps

CAPS = (math.inf, 1000.0, 250.0, 0.0)


def _caps_qh(args):
    spec, ts = args
    rows = []
    for cap in CAPS:
        rr = {}
        for a in (0, 200, 1000, 2000):
            r = clear_qh(ts, {"SE4": a}, cap=cap, **SPECS[spec])
            if r["status"] != "ok":
                break
            rr[a] = r
        if len(rr) < 4:
            rows.append({"ts_utc": ts, "cap_mw": cap, "status": "failed"})
            continue
        rows.append({"ts_utc": ts, "cap_mw": cap, "status": "ok",
                     "price_se3_0": rr[0]["price_se3"], "price_se4_0": rr[0]["price_se4"],
                     "dnp_se4_0_200": (rr[200]["net_position_se4"] - rr[0]["net_position_se4"]) / 200,
                     **{f"price_se3_{a}": rr[a]["price_se3"] for a in (200, 1000, 2000)},
                     **{f"price_se4_{a}": rr[a]["price_se4"] for a in (200, 1000, 2000)},
                     **{f"np_se4_{a}": rr[a]["net_position_se4"] for a in (0, 1000, 2000)}})
    return rows


def caps(spec: str, n: int, procs: int, seed: int = 1) -> pl.DataFrame:
    """Absorption-cap sensitivity (design §4.4) on the first n QHs of the (iii) sample plus
    the three fact QHs."""
    ts_all = all_qh_timestamps()
    sample = sorted(random.Random(seed).sample(ts_all, 300))[:: max(1, 300 // n)][:n] + FACT_QH
    with Pool(procs) as pool:
        res = pool.map(_caps_qh, [(spec, t) for t in sample], chunksize=2)
    df = pl.DataFrame([r for d in res for r in d], infer_schema_length=None)
    df = df.with_columns(fact=pl.col("ts_utc").is_in(FACT_QH))
    df.write_parquet(OUT / f"validation_{spec}_caps.pqt")
    return df


# --------------------------------------------------------------------------- summary

def summarize(spec, done: dict) -> list[str]:
    L = [f"## `{spec}`: {LABEL[spec]}", ""]
    if "0" in done:
        df = done["0"]
        L += ["### (0) 15B curve alone at the observed NP (no network)", "",
              "| zone | DR | n | p_obs inside step-curve clearing interval | mean abs(mid - p_obs) | p99 | max | n width > 1 |",
              "|---|---|---|---|---|---|---|---|"]
        for (z, dr), g in sorted(df.group_by("zone", "dr"), key=lambda t: (t[0][0], t[0][1])):
            e = g["mid_err"].abs()
            L.append(f"| {z} | {dr} | {g.height} | {g['inside'].mean():.3f} | {e.mean():.2f} | "
                     f"{e.quantile(.99):.2f} | {e.max():.2f} | {(g['width'] > 1).sum()} |")
        L.append("")
    if "i" in done:
        df = done["i"]
        ok = df.filter(pl.col("status") == "ok")
        L += ["### (i) Baseline, added = 0", "",
              f"QHs: {df.height}; status: "
              + ", ".join(f"{s} {c}" for s, c in df.group_by("status").len().sort("status").iter_rows())
              + "; dual source: "
              + ", ".join(f"{s} {c}" for s, c in ok.group_by("dual_source").len().sort("dual_source").iter_rows()),
              "", "| quantity | error distribution (model − observed) |", "|---|---|",
              f"| SE3 price (EUR/MWh) | {_fmt(_q(ok['err_price_se3']))} |",
              f"| SE4 price (EUR/MWh) | {_fmt(_q(ok['err_price_se4']))} |",
              f"| NP SE3 (MW) | {_fmt(_q(ok['err_np_se3']))} |",
              f"| NP SE4 (MW) | {_fmt(_q(ok['err_np_se4']))} |"]
        for h in HUB_ERR:
            L.append(f"| hub NP {h} (MW) | {_fmt(_q(ok[f'err_np_{h}']))} |")
        L += [f"| sum abs(absorbed), all absorbers + external hubs (MW) | {_fmt(_q(ok['absorbed_total_mw']))} |",
              "",
              f"- QHs with abs price error > 0.01 / 1 / 5 EUR/MWh: "
              f"{(ok['err_max_price'] > 0.01).sum()} / {(ok['err_max_price'] > 1).sum()} / "
              f"{(ok['err_max_price'] > 5).sum()}; with any absorber/external moved > 1 MW: "
              f"{(ok['absorbed_total_mw'] > 1).sum()}",
              f"- dual fit stage 1 (SE3+SE4 residual) > 1e-3: {(ok['fit_stage1'] > 1e-3).sum()}; "
              f"max abs(mu - mu_published): {_fmt(_q(ok['mu_pub_max_dev']), 'EUR/MWh')}",
              f"- dual: max other-Nordic price residual {_fmt(_q(ok['fit_max_nordic_resid']), 'EUR/MWh')}",
              f"- dual: max internal-HVDC KKT violation (ATC-line rent / ramping; closes that "
              f"direction) {_fmt(_q(ok['fit_max_hvdc_kkt']), 'EUR/MWh')}",
              f"- HVDC/external gates per QH: closed mean {ok['gates_closed'].mean():.2f} "
              f"(QHs with any closure {(ok['gates_closed'] > 0).sum()}), wedged mean "
              f"{ok['gates_wedged'].mean():.2f}; QHs with an FB row dual > 1e4: "
              f"{int(ok['dual_flag'].sum())}",
              f"- runtime per QH (prepare + solve + 4 price solves): mean "
              f"{ok['runtime_s'].mean():.3f} s, p90 {ok['runtime_s'].quantile(.9):.3f} s", "",
              "Worst 15 QHs by max abs price error:", "",
              "| ts_utc | p_obs SE3/SE4 | model SE3/SE4 | range SE3 | range SE4 | NP err SE3/SE4 | dual | binding at NP0 (mu) |",
              "|---|---|---|---|---|---|---|---|"]
        for r in ok.sort("err_max_price", descending=True).head(15).iter_rows(named=True):
            L.append(f"| {r['ts_utc']:%Y-%m-%d %H:%M} | {r['p_obs_se3']:.2f}/{r['p_obs_se4']:.2f} | "
                     f"{r['price_se3']:.2f}/{r['price_se4']:.2f} | "
                     f"[{r['range_lo_se3']:.2f}, {r['range_hi_se3']:.2f}] | "
                     f"[{r['range_lo_se4']:.2f}, {r['range_hi_se4']:.2f}] | "
                     f"{r['err_np_se3']:.1f}/{r['err_np_se4']:.1f} | {r['dual_source']} | "
                     f"{r['binding_np0']} |")
        L.append("")
    if "ii" in done:
        df = done["ii"].filter(pl.col("status") == "ok")
        L += ["### (ii) Step-5 facts: added SE4 MW 0..3000", ""]
        for ts in FACT_QH:
            g = df.filter(pl.col("ts_utc") == ts).sort("added_se4_mw")
            if g.height == 0:
                L.append(f"- {ts:%Y-%m-%d %H:%M} UTC: no result")
                continue
            r0 = g.row(0, named=True)
            r2 = g.filter(pl.col("added_se4_mw") == 200)
            dnp = ((r2["net_position_se4"][0] - r0["net_position_se4"]) / 200) if r2.height else float("nan")
            sel = g.filter(pl.col("added_se4_mw").is_in([0, 200, 500, 1000, 1500, 2000, 3000]))
            L += [f"**{ts:%Y-%m-%d %H:%M} UTC** — binding at 0: {r0['binding']}. "
                  f"dNP_SE4/da (0->200 MW) = {dnp:.2f}", "",
                  "| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |",
                  "|---|---|---|---|---|---|---|"]
            for r in sel.iter_rows(named=True):
                L.append(f"| {r['added_se4_mw']} | {r['price_se3']:.2f} | {r['price_se4']:.2f} | "
                         f"{r['price_se4'] - r['price_se3']:.2f} | {r['net_position_se3']:.0f} | "
                         f"{r['net_position_se4']:.0f} | {r['absorbed']} |")
            L.append("")
    if "iii" in done:
        df = done["iii"].filter(pl.col("status") == "ok")
        nfail = done["iii"].filter(pl.col("status") != "ok").height
        L += ["### (iii) Response on random QHs", "",
              f"{df['ts_utc'].n_unique()} QHs, added {MONO_GRID} MW, one zone at a time "
              f"(failed solves: {nfail}).", ""]
        dd = df.drop_nulls("d_price_se4")
        for zone, own, cross in (("SE4", "d_price_se4", "d_price_se3"),
                                 ("SE3", "d_price_se3", "d_price_se4")):
            g = dd.filter(pl.col("zone_added") == zone)
            vo = g.filter(pl.col(own) > MONO_TOL)
            vc = g.filter(pl.col(cross) > MONO_TOL)
            L.append(f"- added {zone}: own-price increases {vo.height} of {g.height} steps "
                     f"(max {vo[own].max() or 0:.3g}); cross-price increases {vc.height} steps in "
                     f"{vc['ts_utc'].n_unique()} QHs (max {vc[cross].max() or 0:.3g}, median "
                     f"{vc[cross].median() or 0:.3g} EUR/MWh per grid step)")
        s4 = df.filter(pl.col("zone_added") == "SE4")
        b0 = s4.filter(pl.col("added_mw") == 0).select("ts_utc", pl.col("price_se3").alias("q3"),
                                                        pl.col("price_se4").alias("q4"))
        for amw in (1000, 2000):
            x = s4.filter(pl.col("added_mw") == amw).join(b0, on="ts_utc").with_columns(
                d3=pl.col("price_se3") - pl.col("q3"))
            pk = x.filter(pl.col("q4") > 300)
            L.append(f"- SE3 change at added SE4 +{amw} MW: rises > 1 EUR/MWh in "
                     f"{(x['d3'] > 1).sum()} of {x.height} QHs, falls > 1 in {(x['d3'] < -1).sum()}; "
                     f"mean {x['d3'].mean():.1f}; peak QHs (SE4 > 300 at 0, n={pk.height}): mean "
                     f"{pk['d3'].mean() if pk.height else float('nan'):.1f}, rises > 1 in {(pk['d3'] > 1).sum()}")
        a0 = s4.filter(pl.col("added_mw") == 0).select("ts_utc", "net_position_se4", "price_se4")
        a2 = s4.filter(pl.col("added_mw") == 200).select("ts_utc", pl.col("net_position_se4").alias("np200"))
        j = a0.join(a2, on="ts_utc").with_columns(
            dnp=(pl.col("np200") - pl.col("net_position_se4")) / 200)
        hi = j.filter(pl.col("price_se4") > 200)
        L += ["", f"- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): "
              f"all {j.height} QHs mean {j['dnp'].mean():.2f}, p10/50/90 "
              f"{j['dnp'].quantile(.1):.2f}/{j['dnp'].median():.2f}/{j['dnp'].quantile(.9):.2f}; "
              f"QHs with SE4 > 200 EUR/MWh ({hi.height}): mean {hi['dnp'].mean() if hi.height else float('nan'):.2f}, "
              f"median {hi['dnp'].median() if hi.height else float('nan'):.2f}", ""]
        if "curtailed_se4_mw" in df.columns:
            L.append(f"- QHs x steps with an FB row dual > 1e4: {int(df['dual_flag'].sum())} of {df.height}")
        cf = OUT / f"validation_{spec}_cross_se3_on_se4.pqt"
        if cf.exists():
            x = pl.read_parquet(cf)
            for a4 in (1000.0, 2000.0):
                g = x.filter(pl.col("zone_added") == f"SE3@SE4={a4:g}")
                b = g.filter(pl.col("added_mw") == 0).select("ts_utc", pl.col("price_se4").alias("p0"))
                for a3 in (2000.0, 4000.0):
                    j = g.filter(pl.col("added_mw") == a3).join(b, on="ts_utc").with_columns(
                        d=pl.col("price_se4") - pl.col("p0"))
                    if j.height:
                        L.append(f"- M5: SE4 rises > 1 EUR/MWh when +{a3:g} MW SE3 is added on top of "
                                 f"+{a4:g} MW SE4: {(j['d'] > 1).mean():.1%} of {j.height} QHs "
                                 f"(> 5: {(j['d'] > 5).mean():.1%}; mean change {j['d'].mean():.1f})")
        L += ["| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW | added wind curtailed > 1 MW (share; mean MW) |",
              "|---|---|---|---|---|---|---|"]
        for zone in ("SE4", "SE3"):
            for a in (500, 1000, 2000, 3000):
                g = df.filter((pl.col("zone_added") == zone) & (pl.col("added_mw") == a))
                if g.height == 0:
                    continue
                cc = f"curtailed_{zone.lower()}_mw"
                cu = (f"{(g[cc] > 1).mean():.1%}; {g[cc].mean():.0f}" if cc in g.columns else "n/a")
                L.append(f"| {a} ({zone}) | {g['near_floor_se4'].mean():.1%} | "
                         f"{(g['price_se4'] <= 0).mean():.1%} | {g['near_floor_se3'].mean():.1%} | "
                         f"{(g['price_se3'] <= 0).mean():.1%} | {(g['spill_se4_mw'] > 1).mean():.1%} | {cu} |")
        L.append("")
    if "v" in done:
        df = done["v"].filter(pl.col("status") == "ok")
        smp = df.filter(~pl.col("fact"))
        L += ["### (v) Absorption-cap sensitivity (cap per absorber / external hub, MW)", "",
              f"{smp['ts_utc'].n_unique()} sample QHs + the 3 fact QHs. Means over the sample "
              "(change vs added 0, EUR/MWh):", "",
              "| cap | dNP_SE4/da 0->200 | dSE4 +1000 | dSE3 +1000 | dSE4 +2000 | dSE3 +2000 |",
              "|---|---|---|---|---|---|"]
        for cap in CAPS:
            g = smp.filter(pl.col("cap_mw") == cap)
            if g.height == 0:
                continue
            L.append(f"| {cap:g} | {g['dnp_se4_0_200'].mean():.2f} | "
                     f"{(g['price_se4_1000'] - g['price_se4_0']).mean():.1f} | "
                     f"{(g['price_se3_1000'] - g['price_se3_0']).mean():.1f} | "
                     f"{(g['price_se4_2000'] - g['price_se4_0']).mean():.1f} | "
                     f"{(g['price_se3_2000'] - g['price_se3_0']).mean():.1f} |")
        L += ["", "Fact QHs (SE3 / SE4 price at added SE4 0 / 1000 / 2000 MW):", "",
              "| QH | cap | SE3 | SE4 |", "|---|---|---|---|"]
        for r in df.filter(pl.col("fact")).sort("ts_utc", "cap_mw").iter_rows(named=True):
            L.append(f"| {r['ts_utc']:%Y-%m-%d %H:%M} | {r['cap_mw']:g} | "
                     f"{r['price_se3_0']:.0f} / {r['price_se3_1000']:.0f} / {r['price_se3_2000']:.0f} | "
                     f"{r['price_se4_0']:.0f} / {r['price_se4_1000']:.0f} / {r['price_se4_2000']:.0f} |")
        L.append("")
    if "iv" in done:
        df = done["iv"]
        L += ["### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)", "",
              "status: " + ", ".join(f"{s} {c}" for s, c in df.group_by("status").len().sort("status").iter_rows()),
              "", "| quantity | distribution (MW) |", "|---|---|"]
        for c in ("model_mw_to_se3_plus_1", "model_mw_to_spread_10", "headroom_mw",
                  "export_headroom_fb_mw", "beta14_to_spread_10_mw", "beta14_to_se3_mw"):
            if c in df.columns:
                L.append(f"| {c} | {_dist_row(df[c])} |")
        if "d_se4_1000" in df.columns:
            L += ["", "15D headline metrics (expensive QHs, added SE4 only):", "",
                  "| added SE4 | mean dSE4 (EUR/MWh) | mean dSE3 | share with spread <= 10 (removed) |",
                  "|---|---|---|---|"]
            for a in (500, 1000, 2000, 3000):
                if f"d_se4_{a}" in df.columns:
                    L.append(f"| +{a} MW | {df[f'd_se4_{a}'].mean():.1f} | {df[f'd_se3_{a}'].mean():.1f} | "
                             f"{(df[f'spread_{a}'] <= 10).mean():.1%} |")
        if "near_floor_at_spread_10" in df.columns:
            L.append(f"\nspread <= 10 reached with SE3 or SE4 near its curve floor: "
                     f"{int(df['near_floor_at_spread_10'].fill_null(False).sum())} QHs")
        both = df.filter(pl.col("model_mw_to_spread_10").cast(pl.Float64).is_finite()
                         & (pl.col("beta14_to_spread_10_mw") > 0))
        if both.height > 2:
            m = both["model_mw_to_spread_10"].cast(pl.Float64).to_numpy()
            b = both["beta14_to_spread_10_mw"].to_numpy()
            L.append(f"\nfinite & beta>0 ({both.height} QHs): corr(model, beta-14) {np.corrcoef(m, b)[0, 1]:.2f}; "
                     f"median ratio model/beta-14 {np.median(m / b):.2f}; implied mean beta "
                     f"(spread-10)/MW = {np.median((both['price_se4_minus_se3_eur_mwh'].to_numpy() - 10) / np.maximum(m, 1)):.4f} (median)")
        L.append("")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--specs", default=None, help="comma list; default: all in PLAN")
    ap.add_argument("--parts", default=None, help="comma list of 0,i,ii,iii,iv; default: PLAN")
    ap.add_argument("--n-mono", type=int, default=300)
    ap.add_argument("--n-cmp", type=int, default=300)
    ap.add_argument("--n-caps", type=int, default=100)
    ap.add_argument("--procs", type=int, default=8)
    ap.add_argument("--append", action="store_true", help="append to validation_summary.md")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    specs = a.specs.split(",") if a.specs else list(PLAN)
    prev = (OUT / "validation_summary.md").read_text().rstrip("\n").split("\n") if a.append else None
    md = prev + [""] if prev else ["# micro-Euphemia validation", "",
          f"Generated {datetime.now(UTC):%Y-%m-%d %H:%M} UTC by `micro-euphemia-validate`. "
          f"Prices: {source_label()}. Parquet: data/micro-euphemia/validation_<spec>_*.pqt. "
          f"Errors are model − observed (JAO NP0, Nord Pool prices).", ""]
    for spec in specs:
        if spec != "standin" and not C.have_15b(SPECS[spec].get("variant", "curves")):
            md += [f"## `{spec}` — curve files missing, skipped", ""]
            continue
        parts = a.parts.split(",") if a.parts else PLAN[spec]
        done = {}
        t = time.time()
        if "0" in parts and spec.startswith("15b"):
            done["0"] = curve_check_15b()
        if "i" in parts:
            done["i"] = baseline(spec, a.procs)
        if "ii" in parts:
            done["ii"] = facts(spec)
        if "iii" in parts:
            done["iii"] = monotonicity(spec, a.n_mono, a.procs)
        if "iv" in parts:
            done["iv"] = step5_compare(spec, a.n_cmp, a.procs)
        if "v" in parts:
            done["v"] = caps(spec, a.n_caps, a.procs)
        print(f"{spec}: done in {time.time() - t:.0f} s", flush=True)
        md += summarize(spec, done)
        (OUT / "validation_summary.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
