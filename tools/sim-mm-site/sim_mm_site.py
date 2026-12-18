"""Step 15E: page-facing extract of the micro-Euphemia Monte Carlo -> data/sim-mm-site/site.json."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import io
import json
import subprocess
import sys
import time
import tomllib
from pathlib import Path

import numpy as np
import polars as pl

import sim_mm as sm

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "sim-mm-site"
WORK = OUT / "work"
RUN = "central_combined"
BARSEBACK_RUN = "central_combined_barseback"   # page toggle; optional (absent -> no toggle)
# step 17: the page's scenario blocks (key -> run, plants); each optional (absent -> no block)
SCENARIOS = {
    "barseback": (BARSEBACK_RUN, ("barseback",)),
    "ringhals": ("central_combined_ringhals", ("ringhals",)),
    "barseback_ringhals": ("central_combined_barseback_ringhals", ("barseback", "ringhals")),
}
SE4_TOML = ROOT / "data" / "wind-parks"
SE3_TOML = ROOT / "data" / "wind-parks-se3"
PROFU_JSON = sm.OUT / "profu_se4_offshore.json"   # sim-mm compare; optional (Energiforsk comparison)
BAND_RUNS = {"x0.25": "resp_x0.25_combined", "x4": "resp_x4_combined"}
BAND_PCTS = (25, 50, 100)

# group index = the `pct` column of the refuser points (int16)
GROUPS = [
    ("baseline", None),
    ("municipality", ["municipality"]),
    ("courts_and_county", ["county_board", "court"]),
    ("government", ["government"]),
    ("all", None),
]
FMT = 4


def log(msg: str) -> None:
    print(msg, flush=True)


def die(msg: str) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def r4(x):
    return round(float(x), FMT)


def read_sim_mm(name: str) -> tuple[pl.DataFrame, str, str]:
    path = sm.OUT / name
    for attempt in range(5):
        try:
            b = path.read_bytes()
            df = pl.read_parquet(io.BytesIO(b))
            return df, hashlib.sha256(b).hexdigest(), f"data/sim-mm/{name} (working tree)"
        except Exception as e:
            log(f"read {name} failed ({e}); retry {attempt + 1}")
            time.sleep(10)
    b = subprocess.run(["git", "show", f"HEAD:data/sim-mm/{name}"], cwd=ROOT, capture_output=True,
                       check=True).stdout
    return pl.read_parquet(io.BytesIO(b)), hashlib.sha256(b).hexdigest(), f"git HEAD:data/sim-mm/{name}"


def decided_by(zone: str, slug: str) -> str:
    p = (SE4_TOML if zone == "SE4" else SE3_TOML) / f"{slug}.toml"
    if not p.exists():
        die(f"no TOML for {zone} park {slug} ({p})")
    rej = tomllib.loads(p.read_text()).get("rejection", {})
    if "decided_by" not in rej:
        die(f"{p}: no [rejection] decided_by")
    return rej["decided_by"]


def n_parks(inp: sm.Inputs) -> int:
    return len(inp.se4_slugs) + len(inp.se3_slugs)


def classify(inp: sm.Inputs) -> tuple[dict, list[dict], list[dict]]:
    parks = {"SE4": [], "SE3": []}
    for zone, slugs, npl in (("SE4", inp.se4_slugs, inp.se4_nameplate),
                             ("SE3", inp.se3_slugs, inp.se3_nameplate)):
        for s, mw in zip(slugs, npl):
            db = decided_by(zone, s)
            grp = [g for g, vals in GROUPS if vals and db in vals]
            if len(grp) != 1:
                die(f"{zone} park {s}: decided_by {db!r} not in exactly one group ({grp})")
            parks[zone].append({"slug": s, "nameplate_mw": float(mw), "decided_by": db, "group": grp[0]})
    masks = {}
    for g, vals in GROUPS:
        if vals is None:
            continue
        masks[g] = (np.array([p["group"] == g for p in parks["SE4"]]),
                    np.array([p["group"] == g for p in parks["SE3"]]))
    m4 = sum(m[0].astype(int) for m in masks.values())
    m3 = sum(m[1].astype(int) for m in masks.values())
    if not ((m4 == 1).all() and (m3 == 1).all()):
        die("refuser groups do not partition the parks")
    if len(parks["SE4"]) + len(parks["SE3"]) != n_parks(inp):
        die(f"expected {n_parks(inp)} parks, got {len(parks['SE4'])} + {len(parks['SE3'])}")
    return masks, parks["SE4"], parks["SE3"]


def refuser_points(inp: sm.Inputs, masks: dict) -> pl.DataFrame:
    T = len(inp.ts)
    orders, is3 = sm.orders_for("combined", inp, 1)
    A3all, A4all, m = sm.added(inp, "combined", orders, is3, 100)
    if m != n_parks(inp):
        die(f"pct 100 is not all {n_parks(inp)} parks")
    cols = []
    for gi, (g, _) in enumerate(GROUPS):
        if g == "baseline":
            a3, a4 = np.zeros(T), np.zeros(T)
        elif g == "all":
            a3, a4 = A3all[0], A4all[0]
        else:
            k4, k3 = masks[g]
            a4 = k4.astype(float) @ inp.P4
            a3 = k3.astype(float) @ inp.P3
        cols.append(pl.DataFrame({
            "ts_utc": inp.ts, "pct": np.full(T, gi, np.int16), "draw": np.zeros(T, np.int16),
            "added_mw_se3": a3, "added_mw_se4": a4}))
    pts = pl.concat(cols).with_columns(pl.col("ts_utc").dt.replace_time_zone("UTC"))
    return pts.sort("ts_utc", "pct", "draw")


def run_refusers(pts: pl.DataFrame, rerun: bool) -> pl.DataFrame:
    WORK.mkdir(parents=True, exist_ok=True)
    pin, pout = WORK / "refusers_points.pqt", WORK / "refusers_out.pqt"
    same = pin.exists() and pl.read_parquet(pin).equals(pts)
    if rerun or not same or not pout.exists():
        pts.write_parquet(pin, compression="zstd")
        cmd = [str(Path(sys.executable).parent / "micro-euphemia-batch"), str(pin), str(pout), "-j", "8"]
        log(" ".join(cmd))
        t0 = time.time()
        rc = subprocess.call(cmd)
        log(f"micro-euphemia-batch exit {rc} after {time.time() - t0:.0f} s")
        if rc:
            die("micro-euphemia-batch failed")
    else:
        log(f"reusing {pout.relative_to(ROOT)} (points unchanged)")
    out = pl.read_parquet(pout, columns=["ts_utc", "pct", "draw", "added_mw_se3", "added_mw_se4",
                                         "price_se3_eur_mwh", "price_se4_eur_mwh", "status"])
    out = out.sort("ts_utc", "pct", "draw")
    if not out.select("ts_utc", "pct", "draw", "added_mw_se3", "added_mw_se4").equals(
            pts.select("ts_utc", "pct", "draw", "added_mw_se3", "added_mw_se4")):
        die("refuser output rows do not match the points")
    out.with_columns(pl.col("pct").replace_strict({i: g for i, (g, _) in enumerate(GROUPS)},
                                                  return_dtype=pl.String).alias("group")).write_parquet(
        WORK / "refusers_prices.pqt", compression="zstd")
    return out


def plant_facts(plant: str) -> dict:
    f = {"barseback": sm.BARSEBACK, "ringhals": sm.RINGHALS}[plant]
    x = json.loads(f.read_text())
    out = {"plant": plant, "zone": x["zone"], "net_mw_total": x["net_mw_total"],
           "source": str(f.relative_to(ROOT))}
    if "grid" in x:
        out["extra_supply_ptdf"] = x["grid"]["extra_supply_ptdf"]
    return out


def scenario_block(key, summ_all, dm_all, srow, days, keys, checks) -> dict | None:
    """A page toggle scenario (step 16 Barsebäck, step 17 Ringhals 1-2 and both): its run on RUN's
    build orders (the same K, or the first K of them), anchored on RUN's pct 0 (the actual
    system), so pct 0 is the plant(s) alone. None if the run is not in summary.pqt."""
    run, plants = SCENARIOS[key]
    rb = sm.RUNS[run]
    S = summ_all.filter(pl.col("run") == run).sort("pct")
    if S.height == 0:
        checks.append(f"{run}: not in summary.pqt; site.json has no {key} block")
        return None
    if S["pct"].to_list() != list(rb.pcts) or list(rb.pcts) != list(sm.RUNS[RUN].pcts):
        die(f"{run}: pct grid {S['pct'].to_list()} != {RUN}'s")
    if "anchor" not in S.columns or set(S["anchor"]) != {RUN}:
        die(f"{run}: not anchored on {RUN} (re-run sim-mm aggregate)")
    if set(S["params"]) != {" ".join(rb.params)}:
        die(f"{run}: summary params {set(S['params'])} != current {rb.params} "
            f"(data/market/{{barseback,ringhals12}}.json changed after the run?)")
    b = {int(x["pct"]): x for x in S.iter_rows(named=True)}
    ks = {int(x["k_draws"]) for p_, x in b.items() if p_ > 0}
    if len(ks) != 1:
        die(f"{run}: k_draws {ks} differ across pcts")
    k = ks.pop()
    same_k = all(x["k_draws"] == srow[p_]["k_draws"] for p_, x in b.items())
    if same_k:
        for pct, x in b.items():
            for col, tol in (("n_parks_se3_mean", 1e-9), ("n_parks_se4_mean", 1e-9), ("built_gw_se3_mean", 1e-9),
                             ("built_gw_se4_mean", 1e-9), ("added_mw_se3_mean", 1e-6), ("added_mw_se4_mean", 1e-6)):
                if abs(x[col] - srow[pct][col]) > tol:
                    die(f"{run} pct {pct} {col} != {RUN}: not the same build orders")
        checks.append(f"{run}: same pct grid, k_draws and build orders (parks, GW, added MW per "
                      f"pct) as {RUN}; anchored on {RUN} pct 0")
    else:
        # fewer draws: sim-mm points makes draw d's order from the same seed for any K, so these
        # are RUN's first k orders; their means differ from RUN's (all K) by sampling only
        if not all(x["k_draws"] <= srow[p_]["k_draws"] for p_, x in b.items()):
            die(f"{run}: more draws than {RUN}: run it with --k at most {RUN}'s")
        checks.append(f"{run}: same pct grid as {RUN}, its first {k} build orders (of "
                      f"{int(srow[50]['k_draws'])}); anchored on {RUN} pct 0")
    # 1e-3: finite-difference price noise (micro-euphemia PRICE_TOL); with fewer draws the medians
    # come from other draws, so only pct 0 (no draws) is compared
    up = [p_ for p_ in b if (same_k or p_ == 0)
          and b[p_]["mean_price_se4_eur_mwh"] > srow[p_]["mean_price_se4_eur_mwh"] + 1e-3]
    if up:
        die(f"{run}: mean SE4 above {RUN} at pct {up}")
    D = dm_all.filter(pl.col("run") == run).sort("pct", "day_local")
    dmx = {k_: {} for k_ in ("p50_se4", "p50_se3", "p5_se4", "p95_se4")}
    for pct in rb.pcts:
        dp = D.filter(pl.col("pct") == pct)
        if dp["day_local"].to_list() != days:
            die(f"{run}: daily_max days differ at pct {pct}")
        for k_, col in (("p50_se4", "price_se4_max_p50_eur_mwh"), ("p50_se3", "price_se3_max_p50_eur_mwh"),
                        ("p5_se4", "price_se4_max_p5_eur_mwh"), ("p95_se4", "price_se4_max_p95_eur_mwh")):
            dmx[k_][str(pct)] = [r4(v) for v in dp[col]]
    facts = [plant_facts(x) for x in plants]
    checks.append(f"{run}: mean SE4 at pct 0 / 50 / 100 {b[0]['mean_price_se4_eur_mwh']:.2f} / "
                  f"{b[50]['mean_price_se4_eur_mwh']:.2f} / {b[100]['mean_price_se4_eur_mwh']:.2f} EUR/MWh "
                  f"(without: {srow[0]['mean_price_se4_eur_mwh']:.2f} / {srow[50]['mean_price_se4_eur_mwh']:.2f} / "
                  f"{srow[100]['mean_price_se4_eur_mwh']:.2f}); bill median pct 0 / 50 "
                  f"{b[0]['nov_bill_sek_median']:.0f} / {b[50]['nov_bill_sek_median']:.0f} SEK")
    out = {
        "run": run, "anchor": RUN, "params": list(rb.params), "k_draws": k,
        "plants": facts,
        "by_pct": {str(p_): {k_: r4(b[p_][k_]) for k_ in keys} for p_ in rb.pcts},
        "daily_max": dmx,
    }
    if plants == ("barseback",):     # step 16 fields, read by tools/export-site-data
        out.update(zone=facts[0]["zone"], net_mw_total=facts[0]["net_mw_total"], source=facts[0]["source"])
    return out


def profu_block(a4m: float, n_ok: int, checks: list) -> dict | None:
    """The method's Energiforsk/Profu comparison: sim-mm run profu_se4_offshore (generic SE4
    offshore wind on the DK2 profile, nothing in SE3), from data/sim-mm/profu_se4_offshore.json."""
    if not PROFU_JSON.exists():
        checks.append("profu_se4_offshore: no data/sim-mm/profu_se4_offshore.json; site.json has no energiforsk block")
        return None
    p = json.loads(PROFU_JSON.read_text())
    if p.get("n_qh_used") != n_ok or abs(p["actual_mean_price_se4_eur_mwh"] - a4m) > 1e-6:
        die("profu_se4_offshore.json is on another QH set than the page's run (re-run sim-mm compare)")
    if p.get("model_code_sha256") != sm.model_code_hash():
        die("profu_se4_offshore was cleared with other micro-Euphemia code: re-run it")
    keys = ("nameplate_mw", "added_mw_se4_mean", "delta_mean_price_se4_eur_mwh", "share_drop_mean_price_se4",
            "share_drop_loadweighted_price_se4", "delta_mean_price_se3_eur_mwh")
    by = {k_: {kk: r4(v[kk]) for kk in keys} for k_, v in p["by_capacity"].items()}
    checks.append("profu_se4_offshore: " + "; ".join(
        f"{k_} MW SE4 {v['delta_mean_price_se4_eur_mwh']:+.2f} EUR/MWh ({-100 * v['share_drop_mean_price_se4']:.2f} %)"
        for k_, v in by.items()) + "; same QH set and baseline as the page's run")
    return {"run": p["run"], "source": "data/sim-mm/profu_se4_offshore.json", "zone": "SE4",
            "profile": p["profile"]["source"], "by_capacity": by}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--rerun", action="store_true", help="re-clear the refuser points")
    args = ap.parse_args()
    t0 = time.time()
    checks: list[str] = []
    inp = sm.load_inputs()
    T = len(inp.ts)
    se3, se4 = inp.se3, inp.se4
    w, kwh, bill_p, cost = sm.bill_weights(inp)
    actual_bill = float(cost(se4 @ w))
    r = sm.RUNS[RUN]

    summ_all, sha_sum, src_sum = read_sim_mm("summary.pqt")
    dm_all, sha_dm, src_dm = read_sim_mm("daily_max.pqt")
    S = summ_all.filter(pl.col("run") == RUN).sort("pct")
    D = dm_all.filter(pl.col("run") == RUN).sort("pct", "day_local")
    if S["pct"].to_list() != list(r.pcts):
        die(f"summary pct grid {S['pct'].to_list()} != {list(r.pcts)}")
    srow = {int(x["pct"]): x for x in S.iter_rows(named=True)}

    masks, parks4, parks3 = classify(inp)
    pts = refuser_points(inp, masks)
    out = run_refusers(pts, args.rerun)
    G = len(GROUPS)
    M3 = out["price_se3_eur_mwh"].to_numpy().reshape(T, G).T
    M4 = out["price_se4_eur_mwh"].to_numpy().reshape(T, G).T
    st = out["status"].to_numpy().astype(str).reshape(T, G).T
    if set(np.unique(st)) - {"ok", "no_fb_data"}:
        die(f"unexpected statuses {set(np.unique(st))}")
    ok = (st == "ok").all(0)
    n_ok = int(ok.sum())

    log("loading the central_combined cube ...")
    c = sm.load_cube(r, inp)
    if not np.array_equal(c.ok, ok):
        die("refuser ok QHs differ from central_combined's")
    exc_days = set(inp.ts.filter(pl.Series(~ok)).dt.convert_time_zone(str(sm.TZ)).dt.date().to_list())
    if n_ok != 6116 or exc_days != {dt.date(2026, 11, 6)}:
        die(f"unexpected exclusion: {n_ok} ok, excluded days {exc_days}")
    checks.append(f"QH: {T} on the grid, {n_ok} used (status ok for every point), {T - n_ok} excluded "
                  f"(no_fb_data, all on 2026-11-06 local); same QH set as {RUN}")
    for zone, Mg, Mc in (("SE3", M3, c.M3), ("SE4", M4, c.M4)):
        d0 = np.abs(Mg[0][ok] - Mc[0, 0][ok]).max()
        d1 = np.abs(Mg[G - 1][ok] - Mc[-1, 0][ok]).max()
        if d0 > 1e-6 or d1 > 1e-6:
            die(f"{zone}: refuser baseline/all differ from {RUN} pct 0 / pct 100 ({d0}, {d1})")
        checks.append(f"{zone} model prices: refuser baseline = {RUN} pct 0 (max |diff| {d0:.1e}), "
                      f"refuser all = {RUN} pct 100 draw 0 (max |diff| {d1:.1e}) on the {n_ok} QH")

    # anchored as sim_mm.cmd_aggregate
    p4 = se4 + np.where(ok, c.M4 - c.M4[0:1], 0.0)
    i50 = r.pcts.index(50)

    bill_c = cost(p4 @ w)
    if abs(float(np.median(bill_c[i50])) - srow[50]["nov_bill_sek_median"]) > 1e-6:
        die("central bill median at pct 50 from the cube != summary.pqt")
    s100 = srow[100]
    band = {"source": "data/sim-mm/summary.pqt runs " + ", ".join(BAND_RUNS.values()),
            "definition": ("band run's nov_bill_sek_median minus the central run's median over the "
                           "same first k_draws draws (same build orders); SEK incl. VAT"),
            "by_pct": {}}
    for lab, run in BAND_RUNS.items():
        B = summ_all.filter(pl.col("run") == run).sort("pct")
        if B.height == 0:
            die(f"summary.pqt has no rows for {run}")
        brow = {int(x["pct"]): x for x in B.iter_rows(named=True)}
        kb = int(B["k_draws"][0])
        if kb > c.run.k:
            die(f"{run}: k_draws {kb} > central {c.run.k}")
        for col in ("n_parks_se3_mean", "n_parks_se4_mean", "built_gw_se3_mean", "built_gw_se4_mean"):
            if abs(brow[100][col] - s100[col]) > 1e-9:
                die(f"{run} pct 100 {col} {brow[100][col]} != {RUN} {s100[col]}: the band run was made "
                    f"on another park list; re-run it (sim-mm points/run/aggregate {run})")
        band[f"k_draws_{lab}"] = kb
        for pct in BAND_PCTS:
            central_same = float(np.median(bill_c[r.pcts.index(pct), :kb]))
            d = band["by_pct"].setdefault(str(pct), {})
            d[f"central_same_draws_sek_{lab}"] = r4(central_same)
            d[f"bill_sek_{lab}"] = r4(brow[pct]["nov_bill_sek_median"])
            d[f"bill_delta_sek_{lab}"] = r4(brow[pct]["nov_bill_sek_median"] - central_same)
    checks.append("neighbour band at pct 50: bill delta x0.25 {:+.1f} SEK, x4 {:+.1f} SEK (same draws)".format(
        band["by_pct"]["50"]["bill_delta_sek_x0.25"], band["by_pct"]["50"]["bill_delta_sek_x4"]))
    del c, p4, bill_c

    a4m, a3m = float(se4[ok].mean()), float(se3[ok].mean())
    refusers = {}
    gw4_tot, gw3_tot = inp.se4_nameplate.sum() / 1000, inp.se3_nameplate.sum() / 1000
    for gi, (g, vals) in enumerate(GROUPS):
        if g == "baseline":
            continue
        d4 = np.where(ok, M4[gi] - M4[0], 0.0)
        d3 = np.where(ok, M3[gi] - M3[0], 0.0)
        q4, q3 = se4 + d4, se3 + d3
        if g == "all":
            k4, k3 = np.ones(len(parks4), bool), np.ones(len(parks3), bool)
            db = sorted({v for _, vv in GROUPS if vv for v in vv})
        else:
            k4, k3 = masks[g]
            db = vals
        refusers[g] = {
            "decided_by": db, "n_parks": int(k4.sum() + k3.sum()), "n_se3": int(k3.sum()),
            "n_se4": int(k4.sum()),
            "total_gw": r4((inp.se4_nameplate[k4].sum() + inp.se3_nameplate[k3].sum()) / 1000),
            "gw_se3": r4(inp.se3_nameplate[k3].sum() / 1000), "gw_se4": r4(inp.se4_nameplate[k4].sum() / 1000),
            "mean_price_se4_eur_mwh": float(q4[ok].mean()),
            "delta_mean_price_se4_eur_mwh": float(q4[ok].mean() - a4m),
            "mean_price_se3_eur_mwh": float(q3[ok].mean()),
            "delta_mean_price_se3_eur_mwh": float(q3[ok].mean() - a3m),
            "nov_bill_sek": float(cost(q4 @ w)),
            "nov_bill_delta_sek": float(cost(q4 @ w) - actual_bill),
        }
    ref100 = srow[100]["mean_price_se4_eur_mwh"]
    d_all = abs(refusers["all"]["mean_price_se4_eur_mwh"] - ref100)
    if d_all > 1e-6:
        die(f"anchored all mean SE4 {refusers['all']['mean_price_se4_eur_mwh']} != summary pct 100 {ref100}")
    checks.append(f"refuser all: anchored mean SE4 {refusers['all']['mean_price_se4_eur_mwh']:.6f} = summary "
                  f"pct 100 mean_price_se4_eur_mwh (|diff| {d_all:.1e})")
    sub = [g for g in refusers if g != "all"]
    sn = sum(refusers[g]["n_parks"] for g in sub)
    sgw = sum((inp.se4_nameplate[masks[g][0]].sum() + inp.se3_nameplate[masks[g][1]].sum()) for g in sub) / 1000
    if sn != n_parks(inp) or abs(sgw - (gw4_tot + gw3_tot)) > 1e-9:
        die("group n / GW do not sum to the total")
    checks.append(f"refuser groups partition the {n_parks(inp)} parks by [rejection] decided_by; n "
                  f"{' + '.join(str(refusers[g]['n_parks']) for g in sub)} = {n_parks(inp)}, GW sum = "
                  f"{gw4_tot + gw3_tot:.4f}")
    for g in refusers:
        dd = refusers[g]["delta_mean_price_se4_eur_mwh"]
        checks.append(f"refuser {g}: delta mean SE4 {dd:+.4f} EUR/MWh "
                      + ("(lowers SE4)" if dd < 0 else "WARNING: raises mean SE4"))
    for g in refusers:
        for k_ in ("mean_price_se4_eur_mwh", "delta_mean_price_se4_eur_mwh", "mean_price_se3_eur_mwh",
                   "delta_mean_price_se3_eur_mwh", "nov_bill_sek", "nov_bill_delta_sek"):
            refusers[g][k_] = r4(refusers[g][k_])
    sum_d = sum(refusers[g]["delta_mean_price_se4_eur_mwh"] for g in sub)
    checks.append(f"info: sum of the three group SE4 deltas {sum_d:+.4f} vs all "
                  f"{refusers['all']['delta_mean_price_se4_eur_mwh']:+.4f} EUR/MWh (not additive: the "
                  f"price response is non-linear)")

    keys = ["n_parks_se3_mean", "n_parks_se4_mean", "built_gw_se3_mean", "built_gw_se4_mean",
            "mean_price_se4_eur_mwh", "mean_price_se4_median_eur_mwh", "mean_price_se3_eur_mwh",
            "mean_price_se3_median_eur_mwh", "mean_daily_max_se4_p50_eur_mwh",
            "mean_daily_max_se3_p50_eur_mwh", "nov_bill_sek_median", "nov_bill_sek_p5",
            "nov_bill_sek_p95", "share_qhdraw_near_floor_se4", "share_qhdraw_near_floor_se3",
            "share_points_outside_validated", "added_mw_se3_mean",
            "added_mw_se4_mean"]
    by_pct = {}
    for pct in r.pcts:
        x = srow[pct]
        by_pct[str(pct)] = {"n_parks": sm.m_of(pct, n_parks(inp)), **{k_: r4(x[k_]) for k_ in keys}}
    if abs(srow[0]["nov_bill_sek_median"] - actual_bill) > 1e-6:
        die("pct 0 bill median != actual bill")
    checks.append(f"bill: pct 0 median {srow[0]['nov_bill_sek_median']:.4f} = actual {actual_bill:.4f} SEK")
    if abs(srow[0]["mean_price_se4_eur_mwh"] - a4m) > 1e-9 or abs(srow[0]["mean_price_se3_eur_mwh"] - a3m) > 1e-9:
        die("summary pct 0 means != actual means over the used QH")
    checks.append(f"pct 0 mean SE4 / SE3 = actual over the {n_ok} QH ({a4m:.4f} / {a3m:.4f})")
    k_draws = int(S["k_draws"][0])

    days = D.filter(pl.col("pct") == 0)["day_local"].to_list()
    if any((b - a).days != 1 for a, b in zip(days, days[1:])):
        die("daily_max days are not consecutive")
    d0 = D.filter(pl.col("pct") == 0)
    act4 = d0["price_se4_actual_max_eur_mwh"].to_numpy()
    act3 = d0["price_se3_actual_max_eur_mwh"].to_numpy()
    if not (np.array_equal(d0["price_se4_max_p50_eur_mwh"].to_numpy(), act4)
            and np.array_equal(d0["price_se3_max_p50_eur_mwh"].to_numpy(), act3)):
        die("daily max p50 at pct 0 != actual")
    p50_4, p50_3, p5_4, p95_4 = {}, {}, {}, {}
    for pct in r.pcts:
        dp = D.filter(pl.col("pct") == pct)
        if dp["day_local"].to_list() != days:
            die(f"daily_max days differ at pct {pct}")
        p50_4[str(pct)] = [r4(v) for v in dp["price_se4_max_p50_eur_mwh"]]
        p50_3[str(pct)] = [r4(v) for v in dp["price_se3_max_p50_eur_mwh"]]
        p5_4[str(pct)] = [r4(v) for v in dp["price_se4_max_p5_eur_mwh"]]
        p95_4[str(pct)] = [r4(v) for v in dp["price_se4_max_p95_eur_mwh"]]
    checks.append(f"daily max: {len(days)} consecutive local days {days[0]} .. {days[-1]}; "
                  f"pct 0 p50 SE4 and SE3 equal the actual daily max exactly")
    loc = inp.ts.dt.convert_time_zone(str(sm.TZ)).dt.date().to_numpy()
    nov6 = loc == np.datetime64("2026-11-06")
    full4, full3 = float(se4[nov6].max()), float(se3[nov6].max())
    di = days.index(dt.date(2026, 11, 6))
    if int(nov6.sum()) != 96 or full4 != act4[di] or full3 != act3[di]:
        die(f"2026-11-06: full-day max {full4}/{full3} ({nov6.sum()} QH) != 64-QH {act4[di]}/{act3[di]}")
    checks.append(f"2026-11-06: actual daily max over all 96 QH (SE4 {full4:.2f}, SE3 {full3:.2f}) equals "
                  f"the max over the {int(d0['n_qh'][di])} QH used")

    scen = {k_: scenario_block(k_, summ_all, dm_all, srow, days, keys, checks) for k_ in SCENARIOS}
    energiforsk = profu_block(a4m, n_ok, checks)

    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    me_commit = subprocess.run(["git", "log", "-1", "--format=%H", "--", "tools/micro-euphemia"], cwd=ROOT,
                               capture_output=True, text=True).stdout.strip()
    site = {
        "run": RUN,
        "pct_grid": list(r.pcts),
        "by_pct": by_pct,
        "baseline": {
            "mean_price_se4_eur_mwh": r4(a4m), "mean_price_se3_eur_mwh": r4(a3m),
            "n_qh_used": n_ok, "n_qh_excluded": T - n_ok,
            "full_grid_mean_price_se4_eur_mwh": r4(se4.mean()),
            "full_grid_mean_price_se3_eur_mwh": r4(se3.mean()), "full_grid_n_qh": T,
            "period_utc": [str(inp.ts[0]), str(inp.ts[-1] + dt.timedelta(minutes=15))],
        },
        "refusers": refusers,
        "neighbour_band": band,
        "daily_max": {
            "tz": str(sm.TZ),
            "statistic": ("per draw, the max over the local day's used QH of the anchored price; then "
                          "p5 / p50 / p95 over the draws (pct 0: the actual daily max)"),
            "days": [d.isoformat() for d in days],
            "n_qh": [int(v) for v in d0["n_qh"]],
            "actual_se4": [r4(v) for v in act4], "actual_se3": [r4(v) for v in act3],
            "p50_se4": p50_4, "p50_se3": p50_3, "p5_se4": p5_4, "p95_se4": p95_4,
        },
        **{k_: v for k_, v in scen.items() if v},
        **({"energiforsk": energiforsk} if energiforsk else {}),
        "bill": {"month": "2026-11", "kwh": r4(kwh), "actual_sek": r4(actual_bill),
                 "eur_sek": bill_p["eur_sek"], "markup_ore_kwh": bill_p["markup_ore_kwh"],
                 "vat": bill_p["vat"]},
        "parks": {
            "n_parks": len(parks4) + len(parks3), "n_se3": len(parks3), "n_se4": len(parks4),
            "gw_se3": r4(gw3_tot), "gw_se4": r4(gw4_tot), "gw_total": r4(gw3_tot + gw4_tot),
            "slugs_se4": parks4, "slugs_se3": parks3,
        },
        "provenance": {
            "run": RUN, "k_draws": k_draws, "repo_commit": commit,
            "micro_euphemia_commit": me_commit,
            "sources": [
                {"file": src_sum, "sha256": sha_sum},
                {"file": src_dm, "sha256": sha_dm},
                {"file": "data/sim-mm/work/out_central_combined.pqt", "use": "cube for checks"},
                *([{"file": "data/sim-mm/profu_se4_offshore.json",
                    "sha256": hashlib.sha256(PROFU_JSON.read_bytes()).hexdigest()}] if energiforsk else []),
                {"file": "data/sim-mm-site/work/refusers_prices.pqt",
                 "sha256": hashlib.sha256((WORK / "refusers_prices.pqt").read_bytes()).hexdigest()},
            ],
            "generated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "checks": checks,
        },
    }
    (OUT / "site.json").write_text(json.dumps(site, indent=1, ensure_ascii=False) + "\n")
    for line in checks:
        log(line)
    log(f"wrote {(OUT / 'site.json').relative_to(ROOT)} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
