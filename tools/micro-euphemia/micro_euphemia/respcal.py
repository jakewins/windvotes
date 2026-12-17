"""Calibrate the "responsive" neighbour elasticities by simulated method of moments (research/15c-micro-euphemia.md)."""

from __future__ import annotations

import argparse
import json
import math
import random
from multiprocessing import get_context

import numpy as np
import polars as pl
from scipy.optimize import minimize

from .api import clear_qh
from .fbdata import ROOT, all_qh_timestamps, cet_day
from .model import ModelParams
from .nrcal import lag24_spread

OUT = ROOT / "data/micro-euphemia"
DA = 300.0
# moments: secants over +-DA MW per MW added; values are (target, half-CI) coefficients
# (EUR/MWh per MW); beta_history.csv beta = -coefficient
TARGETS = {
    # beta_history.csv pooled_2021_2026 / lag24_spread_gt30, c13 controls; NP from 15B (0.63-0.81)
    "A": {"m_np4": (0.72, 0.09), "m_p4": (-0.0157, 0.021), "m_p3": (-0.0124, 0.018),
          "m_p3o": (-0.0194, 0.008), "filter": "lag24"},
    # review-5 B2, DE-wind controlled, 63 days; SE3 own wind from 15B
    "B": {"m_np4": (0.70, 0.16), "m_p4": (-0.064, 0.023), "m_p3": (-0.035, 0.0175),
          "m_p3o": (-0.024, 0.0065), "filter": "all"},
    # 2SLS, forecast SE4 wind instrument, Oct-Nov 2026 (targets_regression_iv.csv); SE3 own as A
    "C": {"m_np4": (0.861, 0.145), "m_p4": (-0.0546, 0.033), "m_p3": (-0.0341, 0.034),
          "m_p3o": (-0.0194, 0.008), "filter": "all"},
    # A's price moments with C's IV NP moment
    "D": {"m_np4": (0.861, 0.145), "m_p4": (-0.0157, 0.021), "m_p3": (-0.0124, 0.018),
          "m_p3o": (-0.0194, 0.008), "filter": "lag24"},
    # Oct-Nov OLS flow responses per MW SE4 wind (targets.py; day + hour FE, DE wind controlled)
    "F": {"m_flow_kontek": (0.285, 0.233), "m_flow_oresund": (0.174, 0.148),
          "m_flow_bc": (0.026, 0.074), "filter": "all"},
    # F with IV flow responses
    "FIV": {"m_flow_kontek": (0.477, 0.366), "m_flow_oresund": (0.248, 0.319),
            "m_flow_bc": (0.040, 0.116), "filter": "all"},
}
# log-normal prior (MW per EUR/MWh), sd ln 4: cont ~ DE-LU 58 GW at 1-3 EUR/MWh per GW;
# small ~ LT/EE 1-1.5 GW; hydro: Nordic reservoir hydro
PRIOR = {"cont": 500.0, "dk": 50.0, "small": 20.0, "hydro": 300.0}
PRIOR_SD = math.log(4.0)


def params_from_x(x) -> dict:
    e_small = math.exp(x[0])
    e_dk = e_small * (1 + math.exp(x[1]))
    e_cont = e_dk * (1 + math.exp(x[2]))
    e_hydro = math.exp(x[3])
    return {"hydro": e_hydro, "dk": e_dk, "cont": e_cont, "small": e_small}


def x_from_params(e: dict) -> list:
    return [math.log(e["small"]), math.log(max(e["dk"] / e["small"] - 1, 1e-3)),
            math.log(max(e["cont"] / e["dk"] - 1, 1e-3)), math.log(e["hydro"])]


def prm_for(e: dict, **kw) -> ModelParams:
    return ModelParams(neighbour_response="responsive", resp_e=dict(e), **kw)


def _flows(r):
    hn = r["hub_np"]
    return {"swl": -hn["SE3_SWL"], "kontek": -hn["DK2_KO"], "bc": -hn["SE4_BC"],
            "nb": -hn["SE4_NB"], "oresund": -(hn["DK2"] + hn["DK2_KO"] + hn["DK2_SB"])}


def qh_moments(args):
    ts, e, kw = args
    prm = prm_for(e, **kw)
    res = {}
    for z in ("SE4", "SE3"):
        for sgn in (-1, 1):
            r = clear_qh(ts, {z: sgn * DA}, curves="15b", dr=True, prm=prm)
            if r["status"] != "ok":
                return {"ts_utc": ts, "status": r["status"]}
            res[(z, sgn)] = r
    m, p = res[("SE4", 1)], res[("SE4", -1)]
    out = {"ts_utc": ts, "status": "ok",
           "m_np4": (m["net_position_se4"] - p["net_position_se4"]) / (2 * DA),
           "m_p4": (m["price_se4"] - p["price_se4"]) / (2 * DA),
           "m_p3": (m["price_se3"] - p["price_se3"]) / (2 * DA),
           "m_p3o": (res[("SE3", 1)]["price_se3"] - res[("SE3", -1)]["price_se3"]) / (2 * DA),
           "m_np3o": (res[("SE3", 1)]["net_position_se3"] - res[("SE3", -1)]["net_position_se3"]) / (2 * DA),
           "lag24": lag24_spread(ts),
           "curtailed_plus": m["curtailed_mw_se4"], "dual_flag": m["dual_flag"] or p["dual_flag"]}
    fm, fp = _flows(m), _flows(p)
    for k in fm:
        out[f"m_flow_{k}"] = (fm[k] - fp[k]) / (2 * DA)
    out["m_spread"] = out["m_p4"] - out["m_p3"]
    return out


class Evaluator:
    def __init__(self, sample, procs=8, kw=None):
        self.sample = sample
        self.pool = get_context("spawn").Pool(procs)
        self.kw = kw or {}
        self.log = []

    def moments(self, e) -> pl.DataFrame:
        res = self.pool.map(qh_moments, [(t, e, self.kw) for t in self.sample], chunksize=4)
        return pl.DataFrame(res, infer_schema_length=None).filter(pl.col("status") == "ok")

    def close(self):
        self.pool.close()


def agg(df: pl.DataFrame, flt: str) -> dict:
    d = df.filter(pl.col("lag24") > 30) if flt == "lag24" else df
    cols = [c for c in df.columns if c.startswith("m_")]
    out = {c: float(d[c].mean()) for c in cols}
    out["m_np4_all"] = float(df["m_np4"].mean())
    out["n"] = d.height
    return out


def prior_loss(e: dict) -> float:
    return sum(((math.log(e[g]) - math.log(PRIOR[g])) / PRIOR_SD) ** 2 for g in PRIOR)


def loss(mom: dict, tset: str) -> float:
    T = TARGETS[tset]
    L = 0.0
    for k, th in T.items():
        if k == "filter":
            continue
        t, hw = th
        v = mom["m_np4_all"] if k == "m_np4" else mom[k]
        L += ((v - t) / hw) ** 2
    return L


def sample_ts(months, n, seed):
    ts = [t for t in all_qh_timestamps() if cet_day(t).month in months]
    return sorted(random.Random(seed).sample(ts, n))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="A")
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--procs", type=int, default=8)
    ap.add_argument("--maxfev", type=int, default=60)
    ap.add_argument("--prior", action="store_true")
    ap.add_argument("--free", default="hydro,dk,cont,small",
                    help="groups to calibrate; others stay at --base")
    ap.add_argument("--base", default="hydro=174.92,dk=40.77,cont=478.92,small=13.96")
    a = ap.parse_args()
    tset = a.set
    flt = TARGETS[tset]["filter"]
    cal = sample_ts((10, 11), a.n, seed=11)
    ev = Evaluator(cal, a.procs)
    hist = []

    free = a.free.split(",")
    base = {k: float(v) for k, v in (it.split("=") for it in a.base.split(","))}

    def to_e(x):
        if len(free) == 4:
            return params_from_x(x)
        e = dict(base)
        for g, v in zip(free, x):
            e[g] = math.exp(v)
        return e

    def f(x):
        e = to_e(x)
        mom = agg(ev.moments(e), flt)
        L = loss(mom, tset) + (prior_loss({g: e[g] for g in free} | {g: PRIOR[g] for g in PRIOR if g not in free}) if a.prior else 0.0)
        if "dk" in free and "cont" in free and e["cont"] < e["dk"]:
            L += 10.0 * math.log(e["dk"] / e["cont"]) ** 2
        hist.append({"x": list(map(float, x)), "e": e, "loss": L, **mom})
        print(f"{len(hist):3d} L={L:7.3f} e={ {k: round(v, 2) for k, v in e.items()} } "
              f"np4={mom['m_np4_all']:.3f} p4={mom['m_p4']:.4f} p3={mom['m_p3']:.4f} "
              f"p3o={mom['m_p3o']:.4f} spread={mom['m_spread']:.4f} KO={mom['m_flow_kontek']:.3f} "
              f"OR={mom['m_flow_oresund']:.3f} BC={mom['m_flow_bc']:.3f}", flush=True)
        return L

    if len(free) == 4:
        x0 = x_from_params(dict(PRIOR) if a.prior else {"hydro": 10.0, "dk": 3.0, "cont": 50.0, "small": 1.5})
    else:
        x0 = [math.log(base[g]) for g in free]
    nd = len(x0)
    r = minimize(f, x0, method="Nelder-Mead",
                 options={"maxfev": a.maxfev, "xatol": 0.05, "fatol": 0.01,
                          "initial_simplex": np.array([x0] + [list(np.array(x0) + 1.2 * np.eye(nd)[i])
                                                              for i in range(nd)])})
    best = min(hist, key=lambda h: h["loss"])
    ev.close()
    e = best["e"]
    tag = tset + ("p" if a.prior else "") + ("" if len(free) == 4 else "_" + "-".join(free))
    out = {"set": tset, "prior": bool(a.prior), "e_cal": e, "loss": best["loss"],
           "prior_loss": prior_loss(e), "free": free, "in_sample": best, "history": hist}
    for name, months, seed in (("octnov", (10, 11), 11), ("dec", (12,), 12)):
        smp = cal if name == "octnov" else sample_ts(months, a.n, seed)
        ev = Evaluator(smp, a.procs)
        df = ev.moments(e)
        ev.close()
        df.write_parquet(OUT / f"validation_resp_moments_{tag}_{name}.pqt")
        out[name] = {"all": agg(df, "all"), "lag24": agg(df, "lag24")}
        from .links import is_out
        nd_out = df.with_columns(pl.col("ts_utc").map_elements(lambda t: is_out("NO2_ND", t),
                                                                return_dtype=pl.Boolean).alias("nd_out"))
        for lab, flt_ in (("norned_out", True), ("norned_in", False)):
            sub = nd_out.filter(pl.col("nd_out") == flt_)
            if sub.height:
                out[name][lab] = agg(sub.drop("nd_out"), "all")
    (OUT / f"validation_resp_calibration_{tag}.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: out[k] for k in ("set", "e_cal", "loss", "octnov", "dec")}, indent=1, default=str))


if __name__ == "__main__":
    main()
