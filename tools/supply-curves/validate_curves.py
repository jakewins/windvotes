"""Out-of-sample validation of the supply-curve SHAPE (slope), by "curve transfer".

For a test QH t and a horizon h, take the curve anchored at s = t - h (observed flexible
output and price at s), update everything that is observed at t and is not the answer:
price-taking output (wind, solar, other, nuclear), demand D_t and the DA net position NP_t,
and keep the DA adjustment r_s of the anchor. Solve S_t(p) = D_t + NP_t for p and compare
with the observed p_t. The revealed-supply functions g_k and lambda are estimated on the
training folds only; flexible-output bounds are computed with the test fold masked.
Folds: 5, by calendar week (week index mod 5), so test days are held out in 7-day blocks.

Baseline: persistence (p_t = p_s). A curve that is too flat predicts too little price change,
one that is too steep too much; the regression of the observed change on the predicted change
(slope b) is ~1 when the curve slope is right.

Writes data/supply-curves/validation.csv (per zone, horizon, variant) and
data/supply-curves/validation_qh.pqt (per test QH predictions, central variant).

Run: uv run --package supply-curves validate-curves
"""
from __future__ import annotations

import numpy as np
import polars as pl

from curves_lib import (FLEX, ROOT, ZONES, DemandResponse, add_umm, estimate, flex_bounds,
                        flex_cum, invert, iv_slope, load_zone_qh, price_grid)

OUT = ROOT / "data/supply-curves"
HORIZONS = {"1h": 4, "4h": 16, "24h": 96, "7d": 672}
# variants: multiplier on the OLS-NNLS shape; "iv" = 2SLS-scaled (the published curves)
MULTS = [0.5, 2.0]  # multipliers on the 2SLS-scaled lambda (slope x0.5 and x2)


def predict(x, idx_t, idx_s, rvs, bounds, grid, dr, oracle_r=False):
    floor = (x["pt_wind_mw"] + x["pt_solar_mw"] + x["pt_other_mw"].clip(lower_bound=0)
             + x["nuclear_mw"]).to_numpy()
    r = x["r_mw"].to_numpy()
    p = x["price_eur_mwh"].to_numpy()
    target = (x["demand_mw"] + x["net_position_mw"]).to_numpy()
    rr = r[idx_t] if oracle_r else r[idx_s]
    cum = np.repeat((floor[idx_t] + rr)[:, None], grid.size, axis=1)
    for k in FLEX:
        q = x[f"{k}_mw"].to_numpy()
        lo, hi, lo2 = bounds[k]
        cum += flex_cum(rvs[k], grid, q[idx_s], p[idx_s], lo[idx_t], hi[idx_t], lo2[idx_t])
    # demand response: flexible demand at t is taken at the anchor's price (p_t is the answer)
    cum += dr.e * np.clip(grid, 0.0, dr.p_max)[None, :]
    tgt = target[idx_t] - dr.accepted(p[idx_s]) + dr.e * dr.p_max
    cum = np.maximum.accumulate(cum, axis=1)
    phat = invert(grid, cum, tgt)
    oob = (tgt <= cum[:, 0]) | (tgt >= cum[:, -1])
    return phat, oob


def metrics(p_t, p_s, phat):
    e = phat - p_t
    e0 = p_s - p_t
    dp, dhat = p_t - p_s, phat - p_s
    b = float(dhat @ dp / (dhat @ dhat)) if (dhat @ dhat) > 0 else np.nan
    return {"n": len(p_t), "mae": float(np.mean(np.abs(e))), "median_ae": float(np.median(np.abs(e))),
            "p90_ae": float(np.quantile(np.abs(e), 0.9)), "rmse": float(np.sqrt(np.mean(e ** 2))),
            "bias": float(np.mean(e)), "mae_persistence": float(np.mean(np.abs(e0))),
            "rmse_persistence": float(np.sqrt(np.mean(e0 ** 2))),
            "skill_mae": float(1 - np.mean(np.abs(e)) / np.mean(np.abs(e0))),
            "b_obs_on_pred_change": b,
            "corr_change": float(np.corrcoef(dp, dhat)[0, 1]) if np.std(dhat) > 0 else np.nan}


def main() -> None:
    d = add_umm(load_zone_qh())
    grid = price_grid()
    rows, qh_rows = [], []
    for zone in ZONES:
        x = d.filter(pl.col("zone") == zone).sort("ts_utc")
        T = x.height
        week = ((x["day"] - x["day"].min()).dt.total_days() // 7).to_numpy()
        fold = week % 5
        p = x["price_eur_mwh"].to_numpy()
        for f in range(5):
            test = fold == f
            train = x.filter(pl.Series(~test))
            base = {k: estimate(train, zone, k, n_boot=0) for k in FLEX}
            bounds = {k: flex_bounds(x, k, mask_out=test) for k in FLEX}
            e = iv_slope(train, zone, "demand_mw", n_boot=0)[0]
            dr = DemandResponse(max(-e, 0.0), float(train["price_eur_mwh"].quantile(0.99)))
            dr0 = DemandResponse(0.0, dr.p_max)
            variants = {"iv": (base, dr), "iv_no_dr": (base, dr0)}
            for m in MULTS:
                variants[f"iv_x{m:g}"] = ({k: estimate(train, zone, k, n_boot=0,
                                                       lam_override=m * base[k].lam)
                                           for k in FLEX}, dr)
            for hname, h in HORIZONS.items():
                idx_t = np.flatnonzero(test)
                idx_t = idx_t[idx_t - h >= 0]
                idx_s = idx_t - h
                for vname, (rvs, drv) in variants.items():
                    for mode in ("da", "oracle_q"):
                        phat, oob = predict(x, idx_t, idx_s, rvs, bounds, grid, drv,
                                            oracle_r=mode == "oracle_q")
                        for i, t in enumerate(idx_t):
                            rows.append((zone, hname, vname, mode, f, int(t), p[t],
                                         p[idx_s[i]], phat[i], bool(oob[i])))
    v = pl.DataFrame(rows, schema=["zone", "horizon", "variant", "mode", "fold", "t", "p_obs", "p_anchor",
                                   "p_pred", "out_of_curve"], orient="row")
    out = []
    for (zone, hname, vname, mode), g in v.group_by(["zone", "horizon", "variant", "mode"]):
        for subset, gg in (("all", g), ("p_obs>300", g.filter(pl.col("p_obs") > 300)),
                           ("abs_change>50", g.filter((pl.col("p_obs") - pl.col("p_anchor")).abs() > 50))):
            if gg.height < 20:
                continue
            m = metrics(gg["p_obs"].to_numpy(), gg["p_anchor"].to_numpy(), gg["p_pred"].to_numpy())
            out.append({"zone": zone, "horizon": hname, "variant": vname, "mode": mode,
                        "subset": subset,
                        "share_out_of_curve": gg["out_of_curve"].mean(), **m})
    res = pl.DataFrame(out).sort("zone", "mode", "subset", "horizon", "variant")
    res.write_csv(OUT / "validation.csv", float_precision=4)
    ts = {z: d.filter(pl.col("zone") == z).sort("ts_utc")["ts_utc"] for z in ZONES}
    vq = v.filter(pl.col("variant") == "iv")
    vq = pl.concat([vq.filter(pl.col("zone") == z).with_columns(
        ts_utc=ts[z].gather(vq.filter(pl.col("zone") == z)["t"])) for z in ZONES])
    vq.drop("t").write_parquet(OUT / "validation_qh.pqt")
    with pl.Config(tbl_rows=200, tbl_cols=20, tbl_width_chars=250):
        print(res.filter(pl.col("subset") == "all").select(
            "zone", "mode", "horizon", "variant", "n", "mae", "median_ae", "mae_persistence", "skill_mae",
            "b_obs_on_pred_change", "corr_change", "share_out_of_curve"))
        print(res.filter(pl.col("subset") != "all", pl.col("variant") == "iv").select(
            "zone", "mode", "subset", "horizon", "variant", "n", "mae", "mae_persistence", "skill_mae",
            "b_obs_on_pred_change"))


if __name__ == "__main__":
    main()
