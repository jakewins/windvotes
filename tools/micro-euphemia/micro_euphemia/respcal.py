"""Calibrate the "responsive" neighbour elasticities e_g (MW per EUR/MWh) by simulated method
of moments (review-1 M4).

Model moments, per QH, are symmetric secants over +-300 MW of added wind (15b-dr curves):
  m_np4  = dNP_SE4/da_SE4           m_p4 = dSE4/da_SE4        m_p3 = dSE3/da_SE4
  m_p3o  = dSE3/da_SE3 (own wind)   (spread = m_p4 - m_p3 and the flow split: validation only)
Target sets (EUR/MWh per MW; data/market/beta_history.csv sign: beta = -coefficient):
  A  step 13a/14 controlled rows, pooled_2021_2026 / lag24_spread_gt30:
       c13:se4_wind se3 -0.0124 [-0.030, 0.006], se4 -0.0157 [-0.037, 0.005];
       c13:se3_wind se3 -0.0194 [-0.028, -0.012]; NP_SE4 +0.72 (15B: 0.63-0.81).
       Price moments over the lag24_spread_gt30 QHs of the sample.
  B  review-5 B2 (DE-wind controlled, 63 days): NP +0.70 [0.57, 0.89], SE4 -0.064 [-0.093,
       -0.047], SE3 -0.035 [-0.057, -0.022]; SE3 own wind -0.024 [-0.030, -0.017] (15B).
       All sampled QHs.
Loss = sum(((m - t) / half-CI)^2).  Parameters are e_small, then e_dk >= e_small and
e_cont >= e_dk (ordering imposed), and e_hydro, all on a log scale; Nelder-Mead.
Calibration sample: random Oct-Nov QHs; hold-out: random December QHs.

Usage: uv run --package micro-euphemia python -m micro_euphemia.respcal [--n 200] [--set A|B]
Writes data/micro-euphemia/validation_resp_calibration_<set>.json and the per-QH moments.
"""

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
TARGETS = {
    "A": {"m_np4": (0.72, 0.09), "m_p4": (-0.0157, 0.021), "m_p3": (-0.0124, 0.018),
          "m_p3o": (-0.0194, 0.008), "filter": "lag24"},
    "B": {"m_np4": (0.70, 0.16), "m_p4": (-0.064, 0.023), "m_p3": (-0.035, 0.0175),
          "m_p3o": (-0.024, 0.0065), "filter": "all"},
    # C (round 1, proposed central): 2SLS with the forecast-based SE4 wind proxy as instrument,
    # Oct-Nov 2026, day + hour FE, controls incl. DE wind (targets.py --iv;
    # targets_regression_iv.csv).  DA positions clear on forecasts, so OLS on metered wind is
    # attenuated: NP_SE4 OLS 0.69 -> IV 0.86.  SE3 own wind: c13:se3_wind lag24 (no IV).
    "C": {"m_np4": (0.861, 0.145), "m_p4": (-0.0546, 0.033), "m_p3": (-0.0341, 0.034),
          "m_p3o": (-0.0194, 0.008), "filter": "all"},
    # D (round 1, central): the controlled price moments of A (c13, lag24) with the IV
    # (attenuation-corrected) NP_SE4 moment of C; used with --prior.  B2 and IV price moments
    # are weather-confounded (IV gives DE -0.028 EUR/MWh per MW of SE4 wind, not causal).
    "D": {"m_np4": (0.861, 0.145), "m_p4": (-0.0157, 0.021), "m_p3": (-0.0124, 0.018),
          "m_p3o": (-0.0194, 0.008), "filter": "lag24"},
    # F (round 2, central): the FLOW SPLIT identifies e_dk vs e_cont (review-2 M1/M3), which the
    # price moments cannot.  Oct-Nov OLS (targets.py; day + hour FE, DE wind controlled):
    # Kontek export +0.285 [-0.013, 0.453], Oresund SE4->DK2 +0.174 [-0.003, 0.292], Baltic
    # Cable export +0.026 [-0.043, 0.105] per MW of SE4 wind.  Only e_dk, e_cont are free
    # (--free dk,cont); hydro and small stay at their assumed values.  Prices and NP: checks.
    "F": {"m_flow_kontek": (0.285, 0.233), "m_flow_oresund": (0.174, 0.148),
          "m_flow_bc": (0.026, 0.074), "filter": "all"},
    # FIV: the same with the IV flow responses (forecast-proxy instrument), Oct-Nov
    "FIV": {"m_flow_kontek": (0.477, 0.366), "m_flow_oresund": (0.248, 0.319),
            "m_flow_bc": (0.040, 0.116), "filter": "all"},
}
# weak log-normal prior on the elasticities (MW per EUR/MWh), used with --prior: order-of-
# magnitude depths, sd = ln(4) (a factor 4 either way costs 1 loss unit):
#   cont 500 (DE-LU ~58 GW: ~1-3 EUR/MWh per GW of residual load), dk 50, small 20 (LT/EE
#   ~1-1.5 GW), hydro 300 (Nordic reservoir hydro re-schedules readily)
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
                    help="groups to calibrate; the others stay at --base (round 2: dk,cont)")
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
            L += 10.0 * math.log(e["dk"] / e["cont"]) ** 2     # ordering e_cont >= e_dk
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
    # in-sample per-QH moments and hold-out (December)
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
