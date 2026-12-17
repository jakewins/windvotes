"""Calibrate the price-responsive-neighbour scale k (ModelParams.nr_k, neighbour_response =
"linear") on the 15b-dr spec.

Targets (per MW of added SE4 wind):
  (a) mean dNP_SE4/da over 0->200 MW on random QHs  ~ 0.72  (15B: observed 0.63-0.81, 0.74)
  (b) SE3 price response, QHs whose spread 24 h earlier > 30 EUR/MWh ("lag24_spread_gt30"):
      data -0.03 EUR/MWh per MW (beta_history.csv, pooled_2021_2026 c: 0.032; 2026: 0.049;
      with the c13 controls 0.012)
  (c) SE4-SE3 spread response on the same QHs: data -0.011 (page beta) .. -0.016
Model responses are secants over 0->500 MW (also 0->1000 reported).

Writes data/micro-euphemia/validation_15b-dr-nr_calibration.pqt (one row per k and QH).
Usage: uv run --package micro-euphemia python -m micro_euphemia.nrcal [--n 150] [--ks ...]
"""

from __future__ import annotations

import argparse
import random
from datetime import timedelta
from multiprocessing import get_context

import polars as pl

from .api import clear_qh
from .fbdata import ROOT, UTC, all_qh_timestamps
from .model import ModelParams
from .prices import prices_at

OUT = ROOT / "data/micro-euphemia"
GRID = (0, 200, 500, 1000)


def lag24_spread(ts):
    p = prices_at(ts - timedelta(hours=24))
    if p.get("se4") is None or p.get("se3") is None:
        return None
    return p["se4"] - p["se3"]


def _one(args):
    ts, k = args
    prm = ModelParams(neighbour_response="linear", nr_k=k)
    rr = {}
    for a in GRID:
        r = clear_qh(ts, {"SE4": a}, curves="15b", dr=True, prm=prm)
        if r["status"] != "ok":
            return {"ts_utc": ts, "k": k, "status": r["status"]}
        rr[a] = r
    out = {"ts_utc": ts, "k": k, "status": "ok", "lag24_spread": lag24_spread(ts)}
    for a in GRID:
        out[f"p3_{a}"] = rr[a]["price_se3"]
        out[f"p4_{a}"] = rr[a]["price_se4"]
        out[f"np4_{a}"] = rr[a]["net_position_se4"]
    return out


def run(ks, n, procs=8, seed=1) -> pl.DataFrame:
    ts_all = all_qh_timestamps()
    sample = sorted(random.Random(seed).sample(ts_all, 300))[: n]
    with get_context("spawn").Pool(procs) as pool:
        res = pool.map(_one, [(t, k) for k in ks for t in sample], chunksize=4)
    df = pl.DataFrame(res, infer_schema_length=None).filter(pl.col("status") == "ok")
    df = df.with_columns(
        dnp_0_200=(pl.col("np4_200") - pl.col("np4_0")) / 200,
        dp3_0_500=(pl.col("p3_500") - pl.col("p3_0")) / 500,
        dsp_0_500=((pl.col("p4_500") - pl.col("p3_500")) - (pl.col("p4_0") - pl.col("p3_0"))) / 500,
        dp3_0_1000=(pl.col("p3_1000") - pl.col("p3_0")) / 1000,
        dsp_0_1000=((pl.col("p4_1000") - pl.col("p3_1000")) - (pl.col("p4_0") - pl.col("p3_0"))) / 1000,
        dp4_0_500=(pl.col("p4_500") - pl.col("p4_0")) / 500)
    df.write_parquet(OUT / "validation_15b-dr-nr_calibration.pqt")
    return df


def summary(df: pl.DataFrame) -> pl.DataFrame:
    lag = pl.col("lag24_spread") > 30
    return df.group_by("k").agg(
        pl.len().alias("n"),
        pl.col("dnp_0_200").mean().alias("a_dnp_0_200"),
        pl.col("dp3_0_500").filter(lag).mean().alias("b_dp3_0_500_lag24"),
        pl.col("dsp_0_500").filter(lag).mean().alias("c_dspread_0_500_lag24"),
        pl.col("dp3_0_1000").filter(lag).mean().alias("b_dp3_0_1000_lag24"),
        pl.col("dsp_0_1000").filter(lag).mean().alias("c_dspread_0_1000_lag24"),
        pl.col("dp4_0_500").filter(lag).mean().alias("dp4_0_500_lag24"),
        lag.sum().alias("n_lag24")).sort("k")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ks", default="0,50,100,200,400,800,1600,3200")
    ap.add_argument("--n", type=int, default=150)
    ap.add_argument("--procs", type=int, default=8)
    a = ap.parse_args()
    df = run([float(k) for k in a.ks.split(",")], a.n, a.procs)
    with pl.Config(tbl_cols=20, tbl_width_chars=250, float_precision=4):
        print(summary(df))


if __name__ == "__main__":
    main()
