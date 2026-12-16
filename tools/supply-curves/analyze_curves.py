"""Slope checks and peak-day analysis for the 15B supply curves.

Writes data/supply-curves/slope_checks.csv and data/supply-curves/peak_qh.csv, prints tables.

Slope checks (per zone, day+hour FE and week+hour FE):
- own-zone wind decomposition: regress price, net position, flexible output, demand and the
  DA adjustment on observed own-zone wind. Implied flexible-supply slope = d(flex)/dW / dp/dW
  (an IV slope with own wind as the instrument), compared with the curve's mean local slope.
- reduced-form price response to own wind, dp/dW, and what the curve implies for it given the
  observed net-position response: dp/dW_implied = -(1 - dNP/dW - dD/dW... ) / slope (see README).
- comparison with the step-14 beta (0.011 EUR/MWh per MW on the SE4-SE3 spread).
Run: uv run --package supply-curves analyze-curves
"""
from __future__ import annotations

import numpy as np
import polars as pl

from curves_lib import ROOT, ZONES, add_umm, demean2, load_zone_qh

OUT = ROOT / "data/supply-curves"
PEAKS = ["2026-12-04 16:45", "2026-11-09 17:15", "2026-11-10 08:30"]


def wind_decomposition(d: pl.DataFrame, dg: pl.DataFrame) -> pl.DataFrame:
    rows = []
    for zone in ZONES:
        x = d.filter(pl.col("zone") == zone).join(
            dg.select("ts_utc", "zone", "slope_mw_per_eur", "slope_supply_only_mw_per_eur"),
            on=["ts_utc", "zone"])
        x = x.with_columns(flex_mw=pl.col("hydro_mw") + pl.col("thermal_mw"),
                           week=pl.col("ts_utc").dt.week().cast(pl.String))
        _, inv = np.unique(x["day"].cast(pl.String).to_numpy(), return_inverse=True)
        groups = [np.flatnonzero(inv == i) for i in range(inv.max() + 1)]
        for fe in ("day", "week"):
            g1 = x["day" if fe == "day" else "week"].cast(pl.String).to_numpy()
            g2 = x["hod"].to_numpy()
            W = demean2(x["pt_wind_mw"].to_numpy(), g1, g2)
            ys = {c: demean2(x[c].to_numpy(), g1, g2) for c in (
                "price_eur_mwh", "net_position_mw", "flex_mw", "hydro_mw", "thermal_mw",
                "nuclear_mw", "demand_mw", "r_mw")}
            coef = {c: float(W @ y / (W @ W)) for c, y in ys.items()}
            rng = np.random.default_rng(0)
            bp, bs = [], []
            for _ in range(500):
                s = np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))])
                bp.append(W[s] @ ys["price_eur_mwh"][s] / (W[s] @ W[s]))
                bs.append((W[s] @ ys["flex_mw"][s]) / (W[s] @ ys["price_eur_mwh"][s]))
            slope_iv_own = coef["flex_mw"] / coef["price_eur_mwh"]
            curve_slope = float(x["slope_mw_per_eur"].mean())          # incl. demand response
            curve_slope_s = float(x["slope_supply_only_mw_per_eur"].mean())
            # structural price response implied by the curve, given the OBSERVED response of the
            # net position (and of the DA-vs-metered gap and nuclear) to own wind:
            # (s + e) dp = dNP - (1 + dr) - dnuc
            num = coef["net_position_mw"] - 1 - coef["r_mw"] - coef["nuclear_mw"]
            # identity check: wind + flex + nuclear + r - D = NP  => dflex = dNP + dD - 1 - dnuc - dr
            d_flex_identity = (coef["net_position_mw"] + coef["demand_mw"] - 1
                               - coef["nuclear_mw"] - coef["r_mw"])
            rows.append({
                "zone": zone, "fe": f"{fe}+hour", "n_qh": x.height,
                "dprice_dwind_eur_mwh_per_mw": coef["price_eur_mwh"],
                "dprice_dwind_ci_lo": float(np.percentile(bp, 2.5)),
                "dprice_dwind_ci_hi": float(np.percentile(bp, 97.5)),
                "dnp_dwind": coef["net_position_mw"], "dflex_dwind": coef["flex_mw"],
                "dhydro_dwind": coef["hydro_mw"], "dthermal_dwind": coef["thermal_mw"],
                "dnuclear_dwind": coef["nuclear_mw"], "ddemand_dwind": coef["demand_mw"],
                "dr_dwind": coef["r_mw"], "dflex_identity": d_flex_identity,
                "slope_iv_own_wind_mw_per_eur": slope_iv_own,
                "slope_iv_own_wind_ci_lo": float(np.percentile(bs, 2.5)),
                "slope_iv_own_wind_ci_hi": float(np.percentile(bs, 97.5)),
                "curve_mean_local_slope_supply_only_mw_per_eur": curve_slope_s,
                "curve_mean_local_slope_net_of_dr_mw_per_eur": curve_slope,
                "dprice_dwind_structural_with_dr": num / curve_slope,
                "dprice_dwind_structural_supply_only": num / curve_slope_s,
                "fixed_np_dprice_dwind_with_dr": -1.0 / curve_slope,
                "fixed_np_dprice_dwind_supply_only": -1.0 / curve_slope_s,
            })
    return pl.DataFrame(rows)


def peaks(d: pl.DataFrame, dg: pl.DataFrame) -> pl.DataFrame:
    pr = pl.read_parquet(ROOT / "data/market/prices.pqt")
    c = pl.read_parquet(OUT / "curves.pqt")
    loc = pl.col("ts_utc").dt.convert_time_zone("Europe/Stockholm").dt.strftime("%Y-%m-%d %H:%M")
    rows = []
    for zone in ZONES:
        x = d.filter(pl.col("zone") == zone).with_columns(loc=loc).filter(pl.col("loc").is_in(PEAKS))
        for r in x.iter_rows(named=True):
            g = dg.filter(pl.col("zone") == zone, pl.col("ts_utc") == r["ts_utc"]).row(0, named=True)
            cc = c.filter(pl.col("zone") == zone, pl.col("ts_utc") == r["ts_utc"])
            above = cc.filter(pl.col("price_eur_mwh") > r["price_eur_mwh"])["quantity_mw"].sum()
            p = pr.filter(pl.col("ts_utc") == r["ts_utc"]).row(0, named=True)
            rows.append({
                "local_time": r["loc"], "zone": zone, "price_eur_mwh": r["price_eur_mwh"],
                "price_se3": p["price_se3_eur_mwh"], "price_dk2": p["price_dk2_eur_mwh"],
                "price_de_lu": p["price_de_lu_eur_mwh"], "price_lt": p["price_lt_eur_mwh"],
                "price_pl": p["price_pl_eur_mwh"],
                "demand_mw": r["demand_mw"], "net_position_mw": r["net_position_mw"],
                "wind_mw": r["pt_wind_mw"], "nuclear_mw": r["nuclear_mw"],
                "hydro_mw": r["hydro_mw"], "thermal_mw": r["thermal_mw"],
                "umm_out_thermal_mw": r["umm_out_thermal_mw"], "da_adjustment_mw": r["r_mw"],
                "supply_offered_above_price_mw": above,
                "local_slope_mw_per_eur": g["slope_mw_per_eur"],
                "vertical_at_observed": g["vertical_at_observed"],
                "p_if_minus_250mw": g["p_minus_250mw"], "p_if_minus_500mw": g["p_minus_500mw"],
                "p_if_minus_1000mw": g["p_minus_1000mw"], "p_if_minus_2000mw": g["p_minus_2000mw"],
            })
    return pl.DataFrame(rows)


def main() -> None:
    d = add_umm(load_zone_qh())
    dg = pl.read_parquet(OUT / "diagnostics.pqt")
    w = wind_decomposition(d, dg)
    w.write_csv(OUT / "slope_checks.csv", float_precision=5)
    pk = peaks(d, dg)
    pk.write_csv(OUT / "peak_qh.csv", float_precision=2)
    with pl.Config(tbl_rows=50, tbl_cols=40, tbl_width_chars=250, fmt_str_lengths=30):
        print(w.transpose(include_header=True, column_names=[f"{a}/{b}" for a, b in zip(w["zone"], w["fe"])]))
        print(pk.transpose(include_header=True, column_names=[f"{a} {b}" for a, b in zip(pk["zone"], pk["local_time"])]))
        # distribution of the curve-implied fixed-NP price drop by price band
        x = dg.with_columns(band=pl.col("price_eur_mwh").cut([50, 100, 200, 300, 500]))
        print(x.group_by("zone", "band").agg(
            pl.len(), pl.col("slope_mw_per_eur").median().alias("slope_med"),
            (pl.col("price_eur_mwh") - pl.col("p_minus_250mw")).median().alias("drop_250"),
            (pl.col("price_eur_mwh") - pl.col("p_minus_500mw")).median().alias("drop_500"),
            (pl.col("price_eur_mwh") - pl.col("p_minus_1000mw")).median().alias("drop_1000"),
            pl.col("vertical_at_observed").mean().alias("share_vertical")).sort("zone", "band"))


if __name__ == "__main__":
    main()


# --------------------------------------------------------------------------- robustness (review H1/H2)

def _cum_at(c: pl.DataFrame, p: float) -> float:
    return float(c.filter(pl.col("price_eur_mwh") <= p + 1e-9)["quantity_mw"].sum())


def variant_table() -> pl.DataFrame:
    """Per curve file (central, slope x0.5, x2) and DR on/off, using the published step files:
    (a) share of QH where removing 250 / 500 MW of residual demand at fixed NP takes the price to
    the floor (<= 0 EUR/MWh); (b) at the peak QHs, the MW of extra price-taking supply (fixed NP)
    that bring SE4 down to the SE3 price."""
    obs = pl.read_parquet(OUT / "observed.pqt")
    dem = pl.read_parquet(OUT / "demand.pqt")
    dst = pl.read_parquet(OUT / "demand_steps.pqt")
    pr = pl.read_parquet(ROOT / "data/market/prices.pqt").select("ts_utc", "price_se3_eur_mwh")
    loc = pl.col("ts_utc").dt.convert_time_zone("Europe/Stockholm").dt.strftime("%Y-%m-%d %H:%M")
    rows = []
    for fname in ("curves.pqt", "curves_slope_x0.5.pqt", "curves_slope_x2.pqt"):
        c = pl.read_parquet(OUT / fname)
        for dr in (True, False):
            # cumulative supply at price levels, per (ts, zone), vectorised on a coarse grid
            grid = np.array([0.0, *np.arange(2, 400, 2.0), *np.arange(400, 1001, 5.0)])
            for zone in ZONES:
                cz = c.filter(pl.col("zone") == zone).sort("ts_utc", "price_eur_mwh")
                o = obs.filter(pl.col("zone") == zone).join(
                    dem.filter(pl.col("zone") == zone), on=["ts_utc", "zone"]).sort("ts_utc")
                d = dst.filter(pl.col("zone") == zone)
                dp, dq = d["price_eur_mwh"].to_numpy(), d["quantity_mw"].to_numpy()
                ts = o["ts_utc"].to_list()
                g = cz.group_by("ts_utc", maintain_order=True).agg("price_eur_mwh", "quantity_mw")
                gp = dict(zip(g["ts_utc"].to_list(), zip(g["price_eur_mwh"].to_list(),
                                                          g["quantity_mw"].to_list())))
                pobs = o["price_eur_mwh"].to_numpy()
                base = (o["demand_inflexible_mw"] if dr else o["demand_mw"]).to_numpy() + \
                    o["net_position_mw"].to_numpy()
                p3 = o.join(pr, on="ts_utc", how="left")["price_se3_eur_mwh"].to_numpy()
                lt = o.with_columns(l=loc)["l"].to_list()
                hit = {250: 0, 500: 0}
                for i, t in enumerate(ts):
                    pp, qq = map(np.asarray, gp[t])
                    S = np.array([qq[pp <= x + 1e-9].sum() for x in grid])
                    Dflex = np.array([dq[dp >= x - 1e-9].sum() for x in grid]) if dr else 0.0
                    net = S - Dflex
                    for dqm in hit:
                        # price after removing dqm MW: lowest grid price with net >= base - dqm
                        j = np.searchsorted(net, base[i] - dqm - 1e-6)
                        if j == 0 or grid[min(j, grid.size - 1)] <= 0.0:
                            hit[dqm] += 1
                    if zone == "SE4" and lt[i] in PEAKS:
                        sp3 = np.interp(p3[i], grid, net)
                        rows.append({"file": fname, "dr": dr, "zone": zone, "local_time": lt[i],
                                     "price": pobs[i], "price_se3": p3[i],
                                     "mw_to_se3_fixed_np": max(0.0, base[i] - sp3)})
                for dqm, n in hit.items():
                    rows.append({"file": fname, "dr": dr, "zone": zone, "local_time": "ALL",
                                 "removed_mw": dqm, "share_qh_to_floor": n / len(ts)})
    return pl.DataFrame(rows, infer_schema_length=None)


def main_robust() -> None:
    t = variant_table()
    t.write_csv(OUT / "variants.csv", float_precision=3)
    with pl.Config(tbl_rows=100, tbl_width_chars=200):
        print(t)


if __name__ == "__main__" and False:
    main_robust()
