"""Step 13c: scoping estimate of what building refused SE3 wind would do to SE3 and SE4 prices.

Not a simulation of parks: the refused SE3 capacity from step 13b (data/se3-refused-rough.csv)
is scaled by a fraction (0/25/50/100 %, no random subsets) and given a capacity-factor profile:
onshore = actual SE3 eSett wind / SE3 installed wind capacity (Green Power Sweden Q4 2025,
4 555 MW in operation), offshore = the counted SE4 offshore parks of data/vetoed-production.pqt
(central production case, x1.171). The added SE3 MW act through the step-13a rule

    SE3_new = SE3 - min((SE3 - SE2)+, beta32 * added3)      (= SE2 + max(0, spread32 - b*added))

and SE4 is bracketed (review-13a H2): upper = SE4 falls by the same EUR as SE3; lower = SE4
falls with SE3 only where SE4 and SE3 are coupled (|SE4 - SE3| <= 0.5 EUR), else unchanged.
The SE4-parks counterfactual at the page's 50 % is the step-6 per-QH median (data/sim/pct_050,
central x excl_uncertain_zone x 0.016), and the same per-QH median re-drawn with the sim's own
build orders at beta 0.010/0.011 (checked against pct_050 and summary.pqt).

Writes research/13c-se3-effect.csv and prints the tables used in research/13c-se3-effect.md.
"""
from __future__ import annotations

import sys
import tomllib
from pathlib import Path

import numpy as np
import polars as pl
import simulate_parks_built as sim

ROOT = Path(__file__).resolve().parents[2]
SE3_CSV = ROOT / "data" / "se3-refused-rough.csv"
SE_ZONES = ROOT / "data" / "market-history" / "se_zones_q4_2026.pqt"
LOAD = ROOT / "data" / "household" / "load.pqt"
PARAMS = ROOT / "data" / "household" / "params.toml"
OUT_CSV = ROOT / "research" / "13c-se3-effect.csv"

# Window: the step-6 QH grid (starts 2026-10-11 22:00 UTC = local 2026-10-12 00:00) cut at the
# end of SE3 eSett wind (last valid local day 2026-12-11; 12-12..15 are nulled, 13a).
WINDOW_END_UTC = "2026-12-11 23:00:00"          # = 2026-12-12 00:00 Europe/Stockholm, exclusive
# Green Power Sweden, Kvartalsstatistik fjärde kvartalet 2025 (2026-02-19), chart "Fördelning av
# vindkraft per elområde": SE3 "I drift" 4 555 MW, "Under byggnation" 236 MW.
SE3_INSTALLED_MW = 4555.0
SE3_INSTALLED_HIGH_MW = 4555.0 + 236.0          # if all under construction were online in Q4 2026
SE3_OBSERVED_MAX_MW = 3870.0                    # 13a: max SE3 eSett wind, Q4 2021-2026
BETA32 = (0.010, 0.015, 0.020)
BETA32_CENTRAL = 0.015
BETA4 = (0.016, 0.011, 0.010)                   # page, reviewer-recommended, sim low
COUPLED_EUR = 0.5
FRACTIONS = (0.0, 0.25, 0.5, 1.0)
PCT_SE4 = 50
GAVLE = "gavle-ost"


def die(msg: str) -> None:
    sys.exit(f"CHECK FAILED: {msg}")


def capacities() -> dict[str, tuple[float, float]]:
    """(onshore MW, offshore MW) per case from the 13b CSV; columns already zero where a row is
    excluded from that case (overlaps, high-only rows, SE4-set rows)."""
    d = pl.read_csv(SE3_CSV)
    on = d.filter(pl.col("kind") == "onshore")
    off = d.filter(pl.col("kind").str.starts_with("offshore"))
    out = {c: (float(on[f"mw_{c}"].sum()), float(off[f"mw_{c}"].sum()))
           for c in ("low", "central", "high")}
    g = float(off.filter(pl.col("item") == GAVLE)["mw_high"].sum())
    out["high_no_gavle"] = (out["high"][0], out["high"][1] - g)
    return out


def sim_grid():
    """Step-6 grid exactly as simulate_parks_built.main() / household_bill.sim_inputs() build it."""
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


def se4_draws(in_scope, df, beta: float) -> np.ndarray:
    """K x T simulated SE4 price at pct 50, page setup (central, excl_uncertain_zone), uncapped
    partial rule with `beta`; the sim's own build orders and subsets."""
    vi = sim.VARIANTS.index("excl_uncertain_zone")
    idx = [i for i, p in enumerate(in_scope) if p.slug not in sim.UNCERTAIN_ZONE]
    mult = sim.PRODUCTION_CASES["central"]
    P = (np.vstack([df[in_scope[i].slug].to_numpy().astype(float) for i in idx])
         * np.array([mult[in_scope[i].kind] for i in idx])[:, None])
    se3 = df["price_se3_eur_mwh"].to_numpy().astype(float)
    se4 = df["price_se4_eur_mwh"].to_numpy().astype(float)
    n = len(idx)
    orders = sim.build_orders(n, np.random.default_rng([sim.SEED, vi]))
    m = int(np.floor(PCT_SE4 / 100 * n + 0.5))
    A = sim.subset_matrix(orders, m) @ P
    return se4[None, :] - sim.reduction((se4 - se3)[None, :], A, beta)


def se4_added(in_scope, df) -> np.ndarray:
    """K x T added SE4 MW at pct 50 (same parks, orders and production case as se4_draws);
    needed for the congestion-consistent lower bracket (review-13c H1)."""
    vi = sim.VARIANTS.index("excl_uncertain_zone")
    idx = [i for i, p in enumerate(in_scope) if p.slug not in sim.UNCERTAIN_ZONE]
    mult = sim.PRODUCTION_CASES["central"]
    P = (np.vstack([df[in_scope[i].slug].to_numpy().astype(float) for i in idx])
         * np.array([mult[in_scope[i].kind] for i in idx])[:, None])
    orders = sim.build_orders(len(idx), np.random.default_rng([sim.SEED, vi]))
    m = int(np.floor(PCT_SE4 / 100 * len(idx) + 0.5))
    return sim.subset_matrix(orders, m) @ P


def se4_cf(in_scope, df, kind: str) -> np.ndarray:
    """Capacity factor of the counted SE4 parks of `kind` (all counted, incl. Aurora), central
    production case, on the df grid."""
    mult = sim.PRODUCTION_CASES["central"][kind]
    ps = [p for p in in_scope if p.kind == kind]
    mw = sum(df[p.slug].to_numpy().astype(float) for p in ps) * mult
    return mw / sum(p.nameplate_mw for p in ps)


def main() -> None:
    caps = capacities()
    in_scope, df = sim_grid()
    se3_full = df["price_se3_eur_mwh"].to_numpy().astype(float)
    se4_full = df["price_se4_eur_mwh"].to_numpy().astype(float)

    # --- SE4-only counterfactual at 50 %: recompute and check against the sim's outputs --------
    pct50 = (pl.read_parquet(sim.OUT / f"pct_{PCT_SE4:03d}.pqt")
             .filter((pl.col("production_case") == "central")
                     & (pl.col("variant") == "excl_uncertain_zone") & (pl.col("beta") == "0.016"))
             .sort("ts_utc"))
    if not pct50["ts_utc"].equals(df["ts_utc"]):
        die("pct_050 grid != sim grid")
    summ = pl.read_parquet(sim.OUT / "summary.pqt").filter(
        (pl.col("production_case") == "central") & (pl.col("variant") == "excl_uncertain_zone")
        & (pl.col("pct") == PCT_SE4) & (pl.col("expensive_threshold_eur_mwh") == 10.0))
    draws = {b: se4_draws(in_scope, df, b) for b in BETA4}
    checks = []
    med16 = np.median(draws[0.016], axis=0)
    dmax = float(np.max(np.abs(med16 - pct50["price_se4_median_eur_mwh"].to_numpy())))
    if dmax > 0.0051:
        die(f"re-drawn per-QH median at 0.016 differs from pct_050 by {dmax}")
    checks.append(f"re-drawn per-QH median SE4 (beta 0.016, pct 50) = pct_050.pqt to {dmax:.4f} EUR "
                  "(pct files are rounded to 0.01)")
    for b in (0.016, 0.010):
        row = summ.filter(pl.col("beta") == sim.beta_label(b))
        mine = float(np.median(draws[b].mean(axis=1)))
        ref = float(row["mean_price_se4_median"][0])
        if abs(mine - ref) > 1e-6:
            die(f"beta {b}: median period-mean {mine} != summary {ref}")
        checks.append(f"beta {b}: median over draws of the period-mean SE4 price = summary.pqt "
                      f"({ref:.4f})")

    # --- window ----------------------------------------------------------------------------
    zones = pl.read_parquet(SE_ZONES).select("ts_utc", "se3_wind_mw")
    end = pl.lit(WINDOW_END_UTC).str.to_datetime(time_zone="UTC", time_unit="us")
    w = df.select("ts_utc").with_row_index("i").filter(pl.col("ts_utc") < end)
    w = w.join(zones, on="ts_utc", how="left").sort("ts_utc")
    if w["se3_wind_mw"].null_count():
        die("SE3 eSett wind has gaps inside the window")
    ii = w["i"].to_numpy()
    ts = w["ts_utc"]
    T = len(ii)
    se2 = df["price_se2_eur_mwh"].to_numpy().astype(float)[ii]
    se3 = se3_full[ii]
    se4 = se4_full[ii]
    se3_wind = w["se3_wind_mw"].to_numpy().astype(float)
    day_local = ts.dt.convert_time_zone(sim.DAY_TZ).dt.date().to_list()
    starts = np.array([0] + [i for i in range(1, T) if day_local[i] != day_local[i - 1]])
    nqh = np.diff(np.append(starts, T))
    if not set(nqh.tolist()) <= {92, 96, 100}:
        die(f"partial days in window: {set(nqh.tolist())}")
    days = len(starts)
    win = (f"{ts[0]} .. {WINDOW_END_UTC}+00:00 (UTC, end exclusive) = local days "
           f"{day_local[0]} .. {day_local[-1]}: {T} QH, {days} days")
    for b in BETA4:
        draws[b] = draws[b][:, ii]
    added4 = se4_added(in_scope, df)[:, ii]
    for b in BETA4:
        if np.max(np.abs(draws[b] - (se4 - sim.reduction((se4 - se3)[None, :], added4, b)))) > 1e-9:
            die("se4_added does not reproduce se4_draws")
    se4p = {b: np.median(draws[b], axis=0) for b in BETA4}   # per-QH p50 (as pct_050)
    se4p[0.016] = pct50["price_se4_median_eur_mwh"].to_numpy().astype(float)[ii]

    # household load, November
    P = tomllib.loads(PARAMS.read_text())["bill"]
    load = (ts.to_frame().join(pl.read_parquet(LOAD).select("ts_utc", "load_kwh"),
                               on="ts_utc", how="left")["load_kwh"].to_numpy())
    local_month = ts.dt.convert_time_zone(sim.DAY_TZ).dt.strftime("%Y-%m").to_numpy()
    nov = local_month == "2026-11"
    if int(nov.sum()) != 30 * 96 or np.isnan(load[nov]).any():
        die("November not fully covered by the window/load")
    wkwh = np.where(nov, load, 0.0)
    kwh = float(wkwh.sum())

    def bill(price: np.ndarray) -> np.ndarray:
        spot = (price @ wkwh) / 1000.0 * P["eur_sek"]
        return (spot + kwh * P["markup_ore_kwh"] / 100.0) * (1 + P["vat"])

    def dmax(price: np.ndarray) -> float:
        return float(np.maximum.reduceat(price, starts).mean())

    def stats(price: np.ndarray, pre: str) -> dict:
        return {f"{pre}_mean": float(price.mean()), f"{pre}_dmax": dmax(price),
                f"{pre}_bill_sek": float(bill(price))}

    sp32 = se3 - se2
    sp43 = se4 - se3
    coupled = np.abs(sp43) <= COUPLED_EUR
    checks.append(f"actual November bill {bill(se4):.3f} kr, {kwh:.3f} kWh "
                  "(data/household/bill.csv: 5679.878 kr, 1665.784 kWh)")
    if abs(bill(se4) - 5679.878) > 0.01:
        die("actual bill does not reproduce step 12")
    base = {"window": win, "n_qh": T, "days": days,
            "share_se3_above_se2": float((sp32 > 0).mean()),
            "share_se4_se3_coupled": float(coupled.mean()),
            "mean_spread32": float(sp32.mean()), "mean_spread43": float(sp43.mean()),
            "se3_wind_mean": float(se3_wind.mean()), "se3_wind_max": float(se3_wind.max())}
    base |= stats(se3, "se3") | stats(se4, "se4")
    for b in BETA4:
        base |= stats(se4p[b], f"se4parks_b{b}")
        base[f"se4parks_b{b}_coupled_share"] = float((np.abs(se4p[b] - se3) <= COUPLED_EUR).mean())

    cf_off_all = se4_cf(in_scope, df, "offshore")[ii]
    prof = {"esett": (se3_wind / SE3_INSTALLED_MW, cf_off_all),
            "esett_4791": (se3_wind / SE3_INSTALLED_HIGH_MW, cf_off_all),
            "se4parks": (se4_cf(in_scope, df, "onshore")[ii], cf_off_all)}
    for k, (on, off) in prof.items():
        base[f"cf_on_{k}"] = float(on.mean())
    base["cf_off"] = float(prof["esett"][1].mean())

    rows = []
    for pname, (cf_on, cf_off) in prof.items():
        for cname, (on_mw, off_mw) in caps.items():
            for f in FRACTIONS:
                added = f * (on_mw * cf_on + off_mw * cf_off)
                for b32 in BETA32:
                    for capped in (False, True):
                        eff = np.minimum(added, np.maximum(0.0, SE3_OBSERVED_MAX_MW - se3_wind)) \
                            if capped else added
                        d3 = sim.reduction(sp32, eff, b32)
                        se3n = se3 - d3
                        up = se4 - d3
                        lo = se4 - np.where(coupled, d3, 0.0)
                        open32 = sp32 > 0
                        r = {"profile": pname, "capacity": cname, "onshore_mw": on_mw,
                             "offshore_mw": off_mw, "fraction": f, "beta32": b32,
                             "capped": capped, "added3_mean_mw": float(added.mean()),
                             "added3_eff_mean_mw": float(eff.mean()),
                             "share_total_beyond_observed": float((se3_wind + added
                                                                   > SE3_OBSERVED_MAX_MW).mean()),
                             "share_floor_binds_of_open": float(
                                 ((b32 * eff >= sp32) & open32 & (added > 0)).sum()
                                 / max(1, open32.sum())),
                             "share_floor_binds_of_all": float(
                                 ((b32 * eff >= sp32) & open32 & (added > 0)).mean()),
                             "se3_drop_mean": float(d3.mean())}
                        r |= stats(se3n, "se3") | stats(up, "se4_upper") | stats(lo, "se4_lower")
                        for b4 in BETA4:
                            cu = se4p[b4] - d3
                            cl = se4p[b4] - np.where(np.abs(se4p[b4] - se3) <= COUPLED_EUR, d3, 0.0)
                            r |= stats(cu, f"comb_b{b4}_upper") | stats(cl, f"comb_b{b4}_lower")
                        rows.append(r)
    res = pl.DataFrame(rows)

    # per-draw (page statistic) cross-check, central capacity, beta32 0.015, esett profile
    xrows = []
    K = draws[0.016].shape[0]
    on_mw, off_mw = caps["central"]
    cf_on, cf_off = prof["esett"]
    for b4 in (0.016, 0.011):
        D = draws[b4]
        for f in (0.0, 0.5, 1.0):
            added = f * (on_mw * cf_on + off_mw * cf_off)
            for capped in (False, True):
                eff = np.minimum(added, np.maximum(0.0, SE3_OBSERVED_MAX_MW - se3_wind)) \
                    if capped else added
                d3 = sim.reduction(sp32, eff, BETA32_CENTRAL)
                se3n = se3 - d3
                for br in ("upper", "lower", "lower_cons"):
                    if br == "upper":
                        C = D - d3[None, :]
                    elif br == "lower":
                        C = D - np.where(np.abs(D - se3[None, :]) <= COUPLED_EUR, d3[None, :], 0.0)
                    else:
                        # review-13c H1: where SE3->SE4 was congested (actual SE4-SE3 > 0.5) SE4's
                        # own price is independent of SE3; the SE4 parks lower it by b4*added4 and
                        # the floor is now SE3_new. Coupled QH follow SE3; SE4 < SE3 unchanged.
                        C = np.where(sp43[None, :] > COUPLED_EUR,
                                     np.maximum(se3n[None, :], se4[None, :] - b4 * added4),
                                     np.where(sp43[None, :] >= -COUPLED_EUR, D - d3[None, :], D))
                    dm = np.maximum.reduceat(C, starts, axis=1)          # K x days
                    xrows.append({"beta4": b4, "fraction": f, "capped": capped, "bracket": br,
                                  "mean_price_median": float(np.median(C.mean(axis=1))),
                                  "mean_dmax_p50": float(np.median(dm, axis=0).mean()),
                                  "bill_median_sek": float(np.median(bill(C))),
                                  "bill_p5_sek": float(np.quantile(bill(C), 0.05)),
                                  "bill_p95_sek": float(np.quantile(bill(C), 0.95))})
    xres = pl.DataFrame(xrows)

    res.write_csv(OUT_CSV, float_precision=3)
    xres.write_csv(OUT_CSV.with_name("13c-se3-effect-perdraw.csv"), float_precision=3)
    pl.Config.set_tbl_rows(200)
    pl.Config.set_tbl_cols(40)
    pl.Config.set_tbl_width_chars(250)
    print("capacities (onshore, offshore MW):", caps)
    for c in checks:
        print("check ok:", c)
    for k, v in base.items():
        print(f"base {k}: {v}")
    print(f"K = {K}")
    tables(res, xres, base)


def pc(new: float, old: float) -> str:
    return f"{new:.1f} ({new / old - 1:+.0%})"


def tables(res: pl.DataFrame, xres: pl.DataFrame, base: dict) -> None:
    """The markdown tables of research/13c-se3-effect.md."""
    def sel(**kw):
        q = res
        for k, v in kw.items():
            q = q.filter(pl.col(k) == v)
        return q

    print("\n## T1 central capacity, beta32 0.015, onshore profile esett (SE3 parks only; SE4 parks 0 %)")
    print("| built | cap | added MW mean | total SE3 wind > 3.87 GW | floor binds (of SE3>SE2 QH) "
          "| SE3 mean | SE3 daily max | SE4 mean upper | SE4 mean lower | SE4 dmax upper | SE4 dmax lower |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for f in FRACTIONS:
        for c in (False, True):
            r = sel(profile="esett", capacity="central", beta32=BETA32_CENTRAL, fraction=f,
                    capped=c).row(0, named=True)
            print(f"| {f:.0%} | {'capped' if c else 'uncapped'} | {r['added3_mean_mw']:.0f} | "
                  f"{r['share_total_beyond_observed']:.0%} | {r['share_floor_binds_of_open']:.0%} | "
                  f"{pc(r['se3_mean'], base['se3_mean'])} | {pc(r['se3_dmax'], base['se3_dmax'])} | "
                  f"{pc(r['se4_upper_mean'], base['se4_mean'])} | {pc(r['se4_lower_mean'], base['se4_mean'])} | "
                  f"{pc(r['se4_upper_dmax'], base['se4_dmax'])} | {pc(r['se4_lower_dmax'], base['se4_dmax'])} |")

    for b4 in BETA4[:2]:
        s4m, s4d, s4b = (base[f"se4parks_b{b4}_{x}"] for x in ("mean", "dmax", "bill_sek"))
        print(f"\n## T2 combination with SE4 parks 50 % (per-QH p50, beta4 {b4}): SE4-only mean "
              f"{s4m:.1f}, dmax {s4d:.1f}, bill {s4b:.0f} kr; central cap, beta32 0.015, esett")
        print("| SE3 built | cap | SE4 mean upper | SE4 mean lower | SE4 dmax upper | SE4 dmax lower "
              "| bill upper kr | bill lower kr |")
        print("|---|---|---|---|---|---|---|---|")
        for f in FRACTIONS[1:]:
            for c in (False, True):
                r = sel(profile="esett", capacity="central", beta32=BETA32_CENTRAL, fraction=f,
                        capped=c).row(0, named=True)
                g = lambda br, x: r[f"comb_b{b4}_{br}_{x}"]
                print(f"| {f:.0%} | {'capped' if c else 'uncapped'} | {pc(g('upper','mean'), s4m)} | "
                      f"{pc(g('lower','mean'), s4m)} | {pc(g('upper','dmax'), s4d)} | "
                      f"{pc(g('lower','dmax'), s4d)} | {g('upper','bill_sek'):.0f} ({g('upper','bill_sek')/s4b-1:+.0%}) | "
                      f"{g('lower','bill_sek'):.0f} ({g('lower','bill_sek')/s4b-1:+.0%}) |")

    s4m = base["se4parks_b0.016_mean"]
    print("\n## T3 sweep at 50 % / 100 % SE3 built: SE3 mean, SE4 mean (SE3 parks only), and SE4 mean "
          "combined with SE4 parks 50 % (beta4 0.016), esett profile")
    print("| capacity | beta32 | SE3 built | cap | floor binds | SE3 mean | SE4 upper | SE4 lower "
          "| comb upper | comb lower |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for cap in ("low", "central", "high", "high_no_gavle"):
        for b32 in BETA32:
            for f in (0.5, 1.0):
                for c in (False, True):
                    r = sel(profile="esett", capacity=cap, beta32=b32, fraction=f,
                            capped=c).row(0, named=True)
                    print(f"| {cap} ({(r['onshore_mw'] + r['offshore_mw']) / 1000:.1f} GW) | {b32} | "
                          f"{f:.0%} | {'capped' if c else 'uncapped'} | "
                          f"{r['share_floor_binds_of_open']:.0%} | {pc(r['se3_mean'], base['se3_mean'])} | "
                          f"{pc(r['se4_upper_mean'], base['se4_mean'])} | "
                          f"{pc(r['se4_lower_mean'], base['se4_mean'])} | "
                          f"{pc(r['comb_b0.016_upper_mean'], s4m)} | {pc(r['comb_b0.016_lower_mean'], s4m)} |")

    print("\n## T4 onshore profile sensitivity (central capacity, beta32 0.015, 50 %)")
    print("| onshore profile | cap | added MW | SE3 mean | SE4 upper | comb upper | comb lower |")
    print("|---|---|---|---|---|---|---|")
    for prof in ("esett", "esett_4791", "se4parks"):
        for c in (False, True):
            r = sel(profile=prof, capacity="central", beta32=BETA32_CENTRAL, fraction=0.5,
                    capped=c).row(0, named=True)
            print(f"| {prof} | {'capped' if c else 'uncapped'} | {r['added3_mean_mw']:.0f} | "
                  f"{r['se3_mean']:.1f} | {r['se4_upper_mean']:.1f} | {r['comb_b0.016_upper_mean']:.1f} | "
                  f"{r['comb_b0.016_lower_mean']:.1f} |")

    print("\n## T5 per-draw (page statistic) cross-check, central cap, beta32 0.015, esett")
    print("| beta4 | SE3 built | cap | bracket | SE4 mean (median of draws) | mean daily max p50 "
          "| bill median kr [p5, p95] |")
    print("|---|---|---|---|---|---|---|")
    for r in xres.iter_rows(named=True):
        if r["fraction"] == 0 and (r["capped"] or r["bracket"] != "upper"):
            continue
        print(f"| {r['beta4']} | {r['fraction']:.0%} | {'capped' if r['capped'] else 'uncapped'} | "
              f"{r['bracket']} | {r['mean_price_median']:.1f} | {r['mean_dmax_p50']:.1f} | "
              f"{r['bill_median_sek']:.0f} [{r['bill_p5_sek']:.0f}, {r['bill_p95_sek']:.0f}] |")


if __name__ == "__main__":
    main()
