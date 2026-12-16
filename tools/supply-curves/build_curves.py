"""Build data/supply-curves/{curves,demand,observed}.pqt and estimates.csv.

Run: uv run --package supply-curves build-curves
(inputs: supply-curves-inputs and fetch-umm must have run; see README)
"""
from __future__ import annotations

import json
from dataclasses import replace

import numpy as np
import polars as pl

from curves_lib import (FLEX, P_FLOOR, ROOT, ZONES, DemandResponse, add_umm, estimate,
                        flex_bounds, flex_cum, invert, iv_slope, load_zone_qh, price_grid)

OUT = ROOT / "data/supply-curves"
SLOPE_VARIANTS = (0.5, 2.0)


def dr_steps(dr: DemandResponse) -> list[tuple[float, float]]:
    """Buy bids, descending price: 1 EUR/MWh steps; the bid at price c covers (c-1, c]."""
    n = int(np.ceil(dr.p_max))
    return [(float(c), dr.e * (min(dr.p_max, c) - (c - 1))) for c in range(n, 0, -1)]


def dr_steps_accepted(dr: DemandResponse, p: float) -> float:
    return float(sum(q for c, q in dr_steps(dr) if c >= p - 1e-9))


REF_ZONE = {"SE4": "se3", "SE3": "se2"}  # upstream neighbour whose price is the "decoupling" target


def zone_curves(x: pl.DataFrame, zone: str, rvs: dict, dr: DemandResponse
                ) -> tuple[pl.DataFrame, dict, pl.DataFrame]:
    grid0 = price_grid()
    pr = pl.read_parquet(ROOT / "data/market/prices.pqt")
    ref = x.select("ts_utc").join(pr.select("ts_utc", pl.col(f"price_{REF_ZONE[zone]}_eur_mwh")
                                            .alias("ref")), on="ts_utc", how="left")["ref"].to_numpy()
    T = x.height
    p_obs = x["price_eur_mwh"].to_numpy()
    floor = {"wind": x["pt_wind_mw"].to_numpy(), "solar": x["pt_solar_mw"].to_numpy(),
             "other": x["pt_other_mw"].to_numpy(), "nuclear": x["nuclear_mw"].to_numpy()}
    r = x["r_mw"].to_numpy()
    flex = {}
    for k in FLEX:
        lo, hi, lo2 = flex_bounds(x, k)
        flex[k] = (x[f"{k}_mw"].to_numpy(), lo, hi, lo2)
    ts = x["ts_utc"].to_list()
    rows_ts, rows_step, rows_p, rows_q, rows_t = [], [], [], [], []
    target = x["demand_mw"].to_numpy() + x["net_position_mw"].to_numpy()
    check_step = np.empty(T)
    vertical = np.zeros(T, bool)
    diag = {k: np.full(T, np.nan) for k in (
        "p_clear_lo", "p_clear_hi", "slope_mw_per_eur", "p_minus_250mw", "p_minus_500mw",
        "p_minus_1000mw", "p_minus_2000mw", "supply_max_mw", "supply_at_floor_mw",
        "ref_price_eur_mwh", "mw_to_ref_price", "slope_supply_only_mw_per_eur",
        "p_minus_500mw_supply_only", "mw_to_ref_price_supply_only", "insample_err_with_dr")}
    neg_r_spill = 0
    for i in range(T):
        g = np.unique(np.append(grid0, p_obs[i]))
        comps: list[tuple[str, np.ndarray]] = []
        for name, v in floor.items():
            comps.append((name, np.full(g.size, max(v[i], 0.0))))
        for k in FLEX:
            q, lo, hi, lo2 = flex[k]
            comps.append((k, flex_cum(rvs[k], g, q[i:i + 1], p_obs[i:i + 1],
                                      lo[i:i + 1], hi[i:i + 1], lo2[i:i + 1])[0]))
        if r[i] > 0:
            comps.append(("da_adjustment", np.full(g.size, r[i])))
        names = [c[0] for c in comps]
        cum = np.vstack([c[1] for c in comps])                       # (K, G)
        inc = np.diff(np.concatenate([np.zeros((len(comps), 1)), cum], axis=1), axis=1)
        inc = np.maximum(inc, 0.0)
        if r[i] < 0:   # shift left: remove |r| from the cheapest supply first (pro rata per level)
            need = -r[i]
            for j in range(g.size):
                lvl = inc[:, j].sum()
                if lvl <= 0:
                    continue
                take = min(need, lvl)
                inc[:, j] *= (1 - take / lvl)
                need -= take
                if j > 0 and take > 0:
                    neg_r_spill += 1
                if need <= 1e-9:
                    break
        tot = inc.sum(axis=0).cumsum()
        # clearing interval of the step curve at fixed NP: [lowest price whose cumulative
        # supply reaches the target, highest price whose cumulative is still <= target]
        j = int(np.searchsorted(tot, target[i] - 1e-6, side="left"))
        p_lo = g[j] if j < g.size else np.inf
        j2 = int(np.searchsorted(tot, target[i] + 1e-6, side="right"))
        p_hi = g[j2] if j2 < g.size else np.inf
        check_step[i] = 0.0 if p_lo - 1e-9 <= p_obs[i] <= p_hi + 1e-9 else (
            p_lo - p_obs[i] if p_obs[i] < p_lo else p_obs[i] - p_hi)
        vertical[i] = p_lo < p_obs[i] - 1e-6  # local supply flat in quantity below p_obs
        diag["p_clear_lo"][i], diag["p_clear_hi"][i] = p_lo, p_hi
        # net curve incl. price-responsive demand (central): S(p) + e*clip(p, 0, pmax) against
        # D_inflex + e*pmax + NP  (equivalent to S(p) - F(p) = D_inflex + NP)
        gg = np.unique(np.concatenate([g, [0.0, dr.p_max]]))
        tot_s = np.interp(gg, g, tot)
        tot_n = tot_s + dr.e * np.clip(gg, 0.0, dr.p_max)
        tgt_n = target[i] - dr.accepted(p_obs[i]) + dr.e * dr.p_max
        diag["insample_err_with_dr"][i] = invert(gg, tot_n[None, :], np.array([tgt_n]))[0] - p_obs[i] \
            if not vertical[i] else 0.0
        for nm, cur, tg in (("", tot_n, tgt_n), ("_supply_only", tot_s, target[i])):
            a, b = np.interp([p_obs[i] - 25, p_obs[i] + 25], gg, cur)
            if nm:
                diag["slope_supply_only_mw_per_eur"][i] = (b - a) / 50.0
                diag["p_minus_500mw_supply_only"][i] = invert(gg, cur[None, :], np.array([tg - 500]))[0]
            else:
                diag["slope_mw_per_eur"][i] = (b - a) / 50.0
                for dq in (250, 500, 1000, 2000):
                    diag[f"p_minus_{dq}mw"][i] = invert(gg, cur[None, :], np.array([tg - dq]))[0]
            # extra price-taking injection (MW, at fixed NP) that brings the zone down to the
            # upstream neighbour's price (SE4 -> SE3, SE3 -> SE2); 0 if already at or below it
            diag[f"mw_to_ref_price{nm}"][i] = max(0.0, tg - float(np.interp(ref[i], gg, cur))) \
                if ref[i] < p_obs[i] else 0.0
        diag["supply_max_mw"][i] = tot[-1]
        diag["supply_at_floor_mw"][i] = tot[0]
        diag["ref_price_eur_mwh"][i] = ref[i]
        kk, jj = np.nonzero(inc > 0.0)  # keep every positive step (review L1)
        order = np.lexsort((kk, jj))
        kk, jj = kk[order], jj[order]
        rows_ts.extend([ts[i]] * len(kk))
        rows_step.extend(range(len(kk)))
        rows_p.extend(g[jj].tolist())
        rows_q.extend(inc[kk, jj].tolist())
        rows_t.extend([names[a] for a in kk])
    df = pl.DataFrame({"ts_utc": rows_ts, "zone": zone, "step": rows_step,
                       "price_eur_mwh": rows_p, "quantity_mw": rows_q, "tech": rows_t},
                      schema={"ts_utc": pl.Datetime("us", "UTC"), "zone": pl.String,
                              "step": pl.Int32, "price_eur_mwh": pl.Float64,
                              "quantity_mw": pl.Float64, "tech": pl.String})
    err_s = check_step
    stats = {"zone": zone, "n_qh": T,
             "insample_step_max_abs_err": float(np.nanmax(np.abs(err_s))),
             "insample_step_n_err_gt_0.01": int((np.abs(err_s) > 0.01).sum()),
             "n_observed_point_on_vertical_segment": int(vertical.sum()),
             "insample_with_dr_max_abs_err": float(np.nanmax(np.abs(diag["insample_err_with_dr"]))),
             "n_negative_r_beyond_floor": int(neg_r_spill),
             "rows": df.height}
    dg = pl.DataFrame({"ts_utc": x["ts_utc"], "zone": zone, "price_eur_mwh": p_obs,
                       "target_mw": target, "vertical_at_observed": vertical, **diag})
    return df, stats, dg


def main() -> None:
    d = add_umm(load_zone_qh())
    est_rows, curves, stats, diags = [], [], [], []
    variants: dict[float, list] = {}
    drs: dict[str, DemandResponse] = {}
    for zone in ZONES:
        x = d.filter(pl.col("zone") == zone).sort("ts_utc")
        rvs = {k: estimate(x, zone, k) for k in FLEX}
        e, e_lo, e_hi = iv_slope(x, zone, "demand_mw")
        dr = DemandResponse(e=max(-e, 0.0), p_max=float(x["price_eur_mwh"].quantile(0.99)))
        drs[zone] = dr
        est_rows.append({"zone": zone, "tech": "demand_response", "n_qh": x.height,
                         "iv_slope_mw_per_eur": e, "iv_ci_lo": e_lo, "iv_ci_hi": e_hi,
                         "knots_eur_mwh": json.dumps([0.0, round(dr.p_max, 2)])})
        print(f"{zone} demand: IV {e:.2f} [{e_lo:.2f}, {e_hi:.2f}] -> DR density {dr.e:.2f} MW/EUR "
              f"over 0..{dr.p_max:.0f}")
        for k, rv in rvs.items():
            est_rows.append({"zone": zone, "tech": k, "n_qh": rv.n,
                             "ols_slope_mw_per_eur": rv.ols_lin, "iv_slope_mw_per_eur": rv.iv_lin,
                             "iv_ci_lo": rv.iv_ci[0], "iv_ci_hi": rv.iv_ci[1],
                             "first_stage_f": rv.first_stage_f, "lambda": rv.lam,
                             "knots_eur_mwh": json.dumps([round(v, 2) for v in rv.knots]),
                             "segment_slopes_mw_per_eur_scaled": json.dumps(
                                 [round(rv.lam * v, 3) for v in rv.slopes])})
            print(f"{zone} {k}: OLS {rv.ols_lin:.2f}  IV {rv.iv_lin:.2f} "
                  f"[{rv.iv_ci[0]:.2f}, {rv.iv_ci[1]:.2f}] F={rv.first_stage_f:.0f} lam={rv.lam:.2f}")
        c, s, dg = zone_curves(x, zone, rvs, dr)
        diags.append(dg)
        curves.append(c)
        for m in SLOPE_VARIANTS:   # sensitivity: flexible slopes x m (same anchor and bounds)
            rv_m = {k: replace(rv, lam=rv.lam * m) for k, rv in rvs.items()}
            cm, sm, _ = zone_curves(x, zone, rv_m, dr)
            variants.setdefault(m, []).append(cm)
            print(f"  slope x{m:g}: {sm}")
        stats.append(s)
        print(s)
    OUT.mkdir(parents=True, exist_ok=True)
    pl.concat(curves).sort("zone", "ts_utc", "step").write_parquet(OUT / "curves.pqt")
    for m, cs in variants.items():
        pl.concat(cs).sort("zone", "ts_utc", "step").write_parquet(
            OUT / f"curves_slope_x{m:g}.pqt")
    pl.DataFrame(est_rows).write_csv(OUT / "estimates.csv")
    # inflexible demand = observed minus the DR bids accepted at the observed price, computed
    # from the bid steps themselves (bids priced >= p_obs are accepted), review L2
    d = d.with_columns(demand_inflexible_mw=pl.struct("zone", "price_eur_mwh", "demand_mw").map_batches(
        lambda st: pl.Series([
            r["demand_mw"] - dr_steps_accepted(drs[r["zone"]], r["price_eur_mwh"])
            for r in st.to_list()]), return_dtype=pl.Float64))
    d.select("ts_utc", "zone", "demand_mw", "demand_inflexible_mw", "cons_outlier").write_parquet(
        OUT / "demand.pqt")
    # price-responsive demand bids (same every QH): 1 EUR/MWh steps from p_max down to 0
    steps = []
    for zone, dr in drs.items():
        for j, (pp, qq) in enumerate(dr_steps(dr)):
            steps.append({"zone": zone, "step": j, "price_eur_mwh": pp, "quantity_mw": qq})
    pl.DataFrame(steps).write_parquet(OUT / "demand_steps.pqt")
    d.select("ts_utc", "zone", "price_eur_mwh", "net_position_mw", "np_source",
             (pl.col("r_mw")).alias("da_adjustment_mw")).write_parquet(OUT / "observed.pqt")
    pl.concat(diags).write_parquet(OUT / "diagnostics.pqt")
    (OUT / "build_stats.json").write_text(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
