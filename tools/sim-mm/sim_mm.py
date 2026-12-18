"""Step 15D: refused SE3 + SE4 wind parks cleared with micro-Euphemia (research/15d-comparison.md)."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
import time
from dataclasses import dataclass, field, replace
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import polars as pl

import simulate_parks_built as sim

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "sim-mm"
WORK = OUT / "work"
SE3_PRODUCTION = ROOT / "data" / "vetoed-production-se3.pqt"
SE3_PARKS_CSV = ROOT / "data" / "vetoed-production-se3-parks.csv"
BARSEBACK = ROOT / "data" / "market" / "barseback.json"
RINGHALS = ROOT / "data" / "market" / "ringhals12.json"
# Energiforsk/Profu comparison (research/review-energiforsk.md): generic SE4 offshore wind on the
# observed DK2 offshore profile, as Profu's report 2026:1213 (Tabell 1, fn 13)
DK_PQT = ROOT / "data" / "market" / "dk.pqt"
SE4_LOAD = (ROOT / "data" / "market" / "se4_prodcons_esett.pqt", ROOT / "data" / "market" / "se4_prodcons.pqt")
CUBE_BUILDS = ("combined", "se3_only", "se4_only")   # runs with build orders, pct and draws
TZ = ZoneInfo("Europe/Stockholm")

SEED_MM = 20261217            # combined SE3+SE4 build orders: default_rng([SEED_MM, 0])
PRODUCTION_CASE = "central"   # onshore x1, offshore x1.171 (sim.PRODUCTION_CASES), both zones
SE4_VARIANT = "excl_uncertain_zone"   # page central: Aurora excluded
EXPENSIVE = sim.EXPENSIVE_SPREAD_EUR_MWH   # SE4 - SE3 > 10 EUR/MWh (strict)
BETA = sim.BETA_CENTRAL       # 0.011, page model
FLOOR_EUR_MWH = -2.0          # 15B price-taking floor / added-wind bid
CURTAIL_TOL_MW = 1.0
# micro-Euphemia validated range (research/15c-micro-euphemia.md "Current model")
VALID_SE3_MW = 5500.0
VALID_SE4_MW = 3800.0


@dataclass
class Run:
    name: str
    build: str
    k: int
    pcts: tuple[int, ...]
    params: tuple[str, ...] = ()
    note: str = ""
    se3_fit: bool = False
    anchor: str | None = None     # run whose pct-0 model prices anchor this run (default: its own)
    capacities_mw: tuple[int, ...] = ()   # generic_se4_offshore runs only: nameplate MW per case


def barseback_param() -> str:
    """Both Barsebäck reactors at full net output in every QH, SE4, bid at the 15B price-taking
    floor like existing nuclear (data/supply-curves/README.md)."""
    mw = json.loads(BARSEBACK.read_text())["net_mw_total"]
    return f"extra_supply=SE4:{mw:g}:{FLOOR_EUR_MWH:g}"


def ringhals_grid_param() -> str:
    """Where Ringhals 1-2 sit in the grid: on the CNECs in data/market/ringhals12.json
    `grid.extra_supply_ptdf` their output loads the line like an injection in the named zone (SE4's
    side of Snitt 3), not like the SE3 average (sourced there)."""
    g = json.loads(RINGHALS.read_text())["grid"]["extra_supply_ptdf"]
    return "extra_supply_ptdf=" + ";".join(f"{x['cnec']}@{x['like_zone']}" for x in g)


def plants_params(*plants: str) -> tuple[str, ...]:
    """Closed reactors back at full net output in every QH, bid at the 15B price-taking floor:
    "barseback" (SE4, data/market/barseback.json) and/or "ringhals" (Ringhals 1-2, SE3, with their place in
    the grid, data/market/ringhals12.json)."""
    blocks, extra = [], []
    for pl_ in plants:
        if pl_ == "barseback":
            blocks.append(f"SE4:{json.loads(BARSEBACK.read_text())['net_mw_total']:g}:{FLOOR_EUR_MWH:g}")
        elif pl_ == "ringhals":
            blocks.append(f"SE3:{json.loads(RINGHALS.read_text())['net_mw_total']:g}:{FLOOR_EUR_MWH:g}")
            extra.append(ringhals_grid_param())
        else:
            raise ValueError(pl_)
    return ("extra_supply=" + ";".join(blocks), *extra)


PCTS_MAIN = tuple(range(0, 101, 5))
PCTS_BAND = (0, 10, 25, 50, 75, 100)
RUNS = {r.name: r for r in [
    Run("central_combined", "combined", 50, PCTS_MAIN,
        note="central: SE3+SE4 counted parks, one nested build order over both"),
    Run("central_combined_barseback", "combined", 50, PCTS_MAIN, (barseback_param(),),
        note="central_combined's build orders plus Barsebäck 1+2 at full net output (page toggle)",
        anchor="central_combined"),
    # step 17: Ringhals 1-2 back (with their place in the grid), alone and with Barsebäck;
    # K = 20 (a first look; the page's runs use 100): the first 20 of central_combined's orders
    Run("central_combined_ringhals", "combined", 20, PCTS_MAIN, plants_params("ringhals"),
        note="central_combined's first 20 build orders plus Ringhals 1+2 at full net output, on "
             "SE4's side of Snitt 3 (page toggle)", anchor="central_combined"),
    Run("central_combined_barseback_ringhals", "combined", 20, PCTS_MAIN,
        plants_params("barseback", "ringhals"),
        note="as central_combined_ringhals plus Barsebäck 1+2 (page toggle, both on)",
        anchor="central_combined"),
    Run("central_se4_only", "se4_only", 50, PCTS_MAIN,
        note="SE4 parks only, the first K of data/sim's own build orders (beta-model draws)"),
    Run("smoke_combined", "combined", 2, (0, 50, 100), note="smoke test of the pipeline only"),
    Run("profu_se4_offshore", "generic_se4_offshore", 1, (), capacities_mw=(650, 1300),
        note=("Energiforsk/Profu 2026:1213 like-for-like: generic offshore wind of 650 / 1 300 MW "
              "nameplate in SE4 only (nothing in SE3), on the observed DK2 offshore profile "
              "(data/market/dk.pqt) normalised by its maximum in the period; `sim-mm compare`")),
    Run("se3_only", "se3_only", 20, PCTS_BAND,
        note="SE3 parks only (cross effect of SE3 wind on SE4; decomposition)"),
    Run("se3fit_combined", "combined", 20, PCTS_BAND, se3_fit=True,
        note="SE3 production x cf_se3_fitted_level/cf (~1.257; 15A sensitivity, SE3 fleet fit)"),
    Run("resp_x0.25_combined", "combined", 20, PCTS_BAND, ("resp_scale=0.25",),
        note="neighbour elasticities x0.25"),
    Run("resp_x4_combined", "combined", 20, PCTS_BAND, ("resp_scale=4",),
        note="neighbour elasticities x4"),
    Run("ksfixed_combined", "combined", 20, PCTS_BAND, ("hourly_blocks=fixed",),
        note="Konti-Skan and SwePol held at observed (hourly blocks fixed)"),
    Run("resp_x0.25_se4_only", "se4_only", 20, PCTS_BAND, ("resp_scale=0.25",),
        note="neighbour elasticities x0.25"),
    Run("resp_x4_se4_only", "se4_only", 20, PCTS_BAND, ("resp_scale=4",),
        note="neighbour elasticities x4"),
    Run("ksfixed_se4_only", "se4_only", 20, PCTS_BAND, ("hourly_blocks=fixed",),
        note="Konti-Skan and SwePol held at observed (hourly blocks fixed)"),
]}


def log(msg: str) -> None:
    print(msg, flush=True)


def k_file(name: str) -> Path:
    return WORK / f"points_{name}.k.json"


def resolved(r: Run) -> Run:
    f = k_file(r.name)
    return replace(r, k=int(json.loads(f.read_text())["k"])) if f.exists() else r


def die(msg: str) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def m_of(pct: int, n: int) -> int:
    # round half up, as data/sim
    return int(np.floor(pct / 100 * n + 0.5))


@dataclass
class Inputs:
    ts: pl.Series                      # UTC QH starts
    se3: np.ndarray                    # EUR/MWh
    se4: np.ndarray
    se4_slugs: list[str]
    se4_kinds: list[str]
    se4_nameplate: np.ndarray
    P4: np.ndarray                     # n4 x T MW
    se3_slugs: list[str]
    se3_kinds: list[str]
    se3_nameplate: np.ndarray
    P3: np.ndarray                     # n3 x T
    se3_fit_ratio: np.ndarray          # n3: cf_se3_fitted_level / cf
    notes: list[str] = field(default_factory=list)


def load_inputs() -> Inputs:
    """SE4: data/sim's grid and parks (household_bill.sim_inputs), Aurora excluded; SE3: data/vetoed-production-se3*."""
    import household_bill as hb
    in_scope, df = hb.sim_inputs()
    mult = sim.PRODUCTION_CASES[PRODUCTION_CASE]
    se4p = [p for p in in_scope if p.slug not in sim.UNCERTAIN_ZONE]
    s4 = [p.slug for p in se4p]
    k4 = [p.kind for p in se4p]
    P4 = np.vstack([df[s].to_numpy().astype(float) for s in s4]) * np.array([mult[k] for k in k4])[:, None]
    np4 = np.array([p.nameplate_mw for p in se4p])

    csv3 = pl.read_csv(SE3_PARKS_CSV).filter(pl.col("counted")).sort("slug")
    s3 = csv3["slug"].to_list()
    k3 = csv3["kind"].to_list()
    bad = set(k3) - set(mult)
    if bad:
        die(f"SE3 kinds without a production multiplier: {bad}")
    prod3 = pl.read_parquet(SE3_PRODUCTION).filter(pl.col("slug").is_in(s3))
    wide3 = prod3.pivot(on="slug", index="ts_utc", values="production_mw")
    missing = set(s3) - set(wide3.columns)
    if missing:
        die(f"SE3 counted parks without production: {sorted(missing)}")
    j = df.select("ts_utc").join(wide3, on="ts_utc", how="left")
    if j.select(pl.any_horizontal(pl.all().is_null())).to_series().any():
        die("SE3 production does not cover the data/sim QH grid")
    P3 = np.vstack([j[s].to_numpy().astype(float) for s in s3]) * np.array([mult[k] for k in k3])[:, None]
    if not (np.isfinite(P3).all() and np.isfinite(P4).all() and (P3 >= 0).all() and (P4 >= 0).all()):
        die("non-finite or negative production")
    overlap = set(s3) & set(s4)
    if overlap:
        die(f"slug in both zones: {overlap}")
    ts = df["ts_utc"]
    if ts.dtype.time_zone != "UTC" or not (ts.diff().drop_nulls() == dt.timedelta(minutes=15)).all():
        die("data/sim grid is not a contiguous UTC QH grid")
    notes = [f"SE4: {len(s4)} parks ({sum(k == 'offshore' for k in k4)} offshore), "
             f"{np4.sum() / 1000:.2f} GW nameplate (data/sim {SE4_VARIANT}; Aurora excluded)",
             f"SE3: {len(s3)} counted parks ({sum(k == 'offshore' for k in k3)} offshore), "
             f"{csv3['nameplate_mw'].sum() / 1000:.2f} GW nameplate",
             f"grid: {len(ts)} QH, {ts[0]} .. {ts[-1]} (UTC QH starts)"]
    ratio = (csv3["cf_se3_fitted_level"] / csv3["cf"]).to_numpy().astype(float)
    order_hash = hashlib.sha256(("\n".join(s4) + "\n--\n" + "\n".join(s3)).encode()).hexdigest()[:16]
    notes.append(f"combined park list (SE4 then SE3, build orders index into it) sha256[:16] "
                 f"{order_hash}: SE4 {', '.join(s4)}; SE3 {', '.join(s3)}")
    return Inputs(ts, df["price_se3_eur_mwh"].to_numpy().astype(float),
                  df["price_se4_eur_mwh"].to_numpy().astype(float),
                  s4, k4, np4, P4, s3, k3, csv3["nameplate_mw"].to_numpy().astype(float), P3,
                  ratio, notes)


def orders_for(build: str, inp: Inputs, k: int) -> tuple[np.ndarray, np.ndarray]:
    """combined: SE4 parks (data/sim order) then SE3 (slug order), one permutation per draw;
    se4_only: data/sim's own excl_uncertain_zone orders (first k)."""
    n4, n3 = len(inp.se4_slugs), len(inp.se3_slugs)
    if build == "combined":
        orders = sim.build_orders(n4 + n3, np.random.default_rng([SEED_MM, 0]))[:k]
        is3 = np.r_[np.zeros(n4, bool), np.ones(n3, bool)]
    elif build == "se3_only":
        orders = sim.build_orders(n3, np.random.default_rng([SEED_MM, 1]))[:k]
        is3 = np.ones(n3, bool)
    elif build == "se4_only":
        vi = sim.VARIANTS.index(SE4_VARIANT)
        orders = sim.build_orders(n4, np.random.default_rng([sim.SEED, vi]))[:k]
        is3 = np.zeros(n4, bool)
    else:
        die(f"unknown build {build}")
    return orders, is3


def added(inp: Inputs, build: str, orders: np.ndarray, is3: np.ndarray, pct: int,
          se3_fit: bool = False):
    P3 = inp.P3 * inp.se3_fit_ratio[:, None] if se3_fit else inp.P3
    n = orders.shape[1]
    m = m_of(pct, n)
    S = sim.subset_matrix(orders, m)
    if build == "combined":
        A4 = S[:, ~is3] @ inp.P4
        A3 = S[:, is3] @ P3
    elif build == "se3_only":
        A3 = S @ P3
        A4 = np.zeros_like(A3)
    else:
        A4 = S @ inp.P4
        A3 = np.zeros_like(A4)
    return A3, A4, m


def cmd_points(args) -> None:
    inp = load_inputs()
    for n_ in inp.notes:
        log(n_)
    WORK.mkdir(parents=True, exist_ok=True)
    if args.k is not None and not args.runs:
        die("--k needs explicit run names (it would otherwise change every run's K)")
    if args.k is not None and not 1 <= args.k <= sim.K:
        die(f"--k must be in 1..{sim.K} (sim.build_orders makes {sim.K} orders)")
    runs = [RUNS[r] for r in (args.runs or RUNS)]
    if args.k is not None:
        runs = [replace(r, k=args.k) for r in runs]
    T = len(inp.ts)
    for r in runs:
        if r.build == "generic_se4_offshore":
            generic_points(r, inp, args.limit_qh)
            continue
        orders, is3 = orders_for(r.build, inp, r.k)
        parts = []
        for pct in r.pcts:
            A3, A4, m = added(inp, r.build, orders, is3, pct, r.se3_fit)
            kk = 1 if m == 0 else r.k         # pct 0: draw 0 only
            parts.append(pl.DataFrame({
                "ts_utc": np.tile(inp.ts.to_numpy(), kk),
                "pct": np.full(kk * T, pct, np.int16),
                "draw": np.repeat(np.arange(kk, dtype=np.int16), T),
                "added_mw_se3": A3[:kk].ravel(),
                "added_mw_se4": A4[:kk].ravel(),
            }))
        pts = pl.concat(parts).with_columns(pl.col("ts_utc").dt.replace_time_zone("UTC"))
        if args.limit_qh:
            keep = inp.ts.head(args.limit_qh).implode()
            pts = pts.filter(pl.col("ts_utc").is_in(keep))
        path = WORK / f"points_{r.name}.pqt"
        pts.sort("ts_utc", "pct", "draw").write_parquet(path, compression="zstd")
        k_file(r.name).write_text(json.dumps({"run": r.name, "k": r.k}) + "\n")
        log(f"{r.name}: {pts.height} points ({r.k} draws, pcts {r.pcts[0]}..{r.pcts[-1]} "
            f"[{len(r.pcts)}], {pts['ts_utc'].n_unique()} QH) -> {path.relative_to(ROOT)}")


def dk2_offshore_profile(inp: Inputs) -> tuple[np.ndarray, dict]:
    """Capacity factor per QH of the grid: observed DK2 offshore wind (Energinet, data/market/dk.pqt)
    divided by its maximum over the period, Profu's "normerad och skalad" DK2 profile. Interior gaps
    are interpolated linearly; the file ends before the grid does (2026-12-14 07:00 UTC), so the
    last QHs carry the last value (counted in the meta)."""
    dk = pl.read_parquet(DK_PQT, columns=["ts_utc", "dk2_wind_offshore_mw"])
    d = pl.DataFrame({"ts_utc": inp.ts}).join(dk, on="ts_utc", how="left")
    raw = d["dk2_wind_offshore_mw"]
    n_null = int(raw.null_count())
    last_ok = int(np.flatnonzero(raw.is_not_null().to_numpy())[-1])
    n_tail = len(raw) - 1 - last_ok
    x = raw.interpolate().fill_null(strategy="forward").fill_null(strategy="backward").to_numpy().astype(float)
    if not np.isfinite(x).all() or (x < -1).any() or n_null > 200:
        die(f"DK2 offshore profile: {n_null} missing QH or bad values")
    x = np.maximum(x, 0.0)
    cap = float(x.max())
    if not 800 < cap < 1300:
        die(f"DK2 offshore maximum {cap:.0f} MW is implausible (installed about 1 GW)")
    cf = x / cap
    return cf, {"source": "data/market/dk.pqt dk2_wind_offshore_mw (Energinet ElectricityProdex5MinRealtime)",
                "normalised_by_mw": cap, "cf_mean": float(cf.mean()), "n_qh_missing": n_null,
                "n_qh_filled_after_end_of_file": n_tail,
                "fill": "interior gaps interpolated linearly; QHs after the file's end carry its last value"}


def generic_points(r: Run, inp: Inputs, limit_qh: int | None) -> None:
    cf, meta = dk2_offshore_profile(inp)
    T = len(inp.ts)
    caps = (0, *r.capacities_mw)
    pts = pl.DataFrame({
        "ts_utc": np.tile(inp.ts.to_numpy(), len(caps)),
        "capacity_mw": np.repeat(np.array(caps, np.int32), T),
        "added_mw_se3": np.zeros(len(caps) * T),
        "added_mw_se4": np.concatenate([c_ * cf for c_ in caps]),
    }).with_columns(pl.col("ts_utc").dt.replace_time_zone("UTC"))
    if limit_qh:
        pts = pts.filter(pl.col("ts_utc").is_in(inp.ts.head(limit_qh).implode()))
    path = WORK / f"points_{r.name}.pqt"
    pts.sort("ts_utc", "capacity_mw").write_parquet(path, compression="zstd")
    k_file(r.name).write_text(json.dumps({"run": r.name, "k": 1, "profile": meta}) + "\n")
    log(f"{r.name}: {pts.height} points (capacities {caps} MW, DK2 offshore CF {meta['cf_mean']:.3f}) "
        f"-> {path.relative_to(ROOT)}")


def model_code_hash() -> str:
    """sha256[:16] of the micro-Euphemia source, so an anchored run can check its anchor's code."""
    h = hashlib.sha256()
    for f in sorted((ROOT / "tools" / "micro-euphemia" / "micro_euphemia").glob("*.py")):
        h.update(f.name.encode() + b"\0" + f.read_bytes())
    return h.hexdigest()[:16]


def cmd_run(args) -> None:
    r = RUNS[args.run]
    pin = WORK / f"points_{r.name}.pqt"
    pout = WORK / f"out_{r.name}.pqt"
    cmd = [str(Path(sys.executable).parent / "micro-euphemia-batch"), str(pin), str(pout), "-j", str(args.workers)]
    for p in r.params:
        cmd += ["--param", p]
    log(" ".join(cmd))
    t0 = time.time()
    rc = subprocess.call(cmd)
    log(f"{r.name}: exit {rc} after {time.time() - t0:.0f} s")
    (WORK / f"out_{r.name}.runtime.json").write_text(json.dumps(
        {"run": r.name, "exit": rc, "seconds": time.time() - t0, "cmd": cmd,
         "params": list(r.params), "model_code_sha256": model_code_hash(),
         "finished": dt.datetime.now(dt.timezone.utc).isoformat()}))
    sys.exit(rc)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("points")
    a.add_argument("runs", nargs="*")
    a.add_argument("--limit-qh", type=int, default=None)
    a.add_argument("--k", type=int, default=None,
                   help="draws (build orders) for the named runs; default Run.k (central 50)")
    a.set_defaults(fn=cmd_points)
    b = sub.add_parser("run")
    b.add_argument("run", choices=list(RUNS))
    b.add_argument("-j", "--workers", type=int, default=16)
    b.set_defaults(fn=cmd_run)
    c = sub.add_parser("aggregate")
    c.add_argument("runs", nargs="*")
    c.set_defaults(fn=cmd_aggregate)
    e = sub.add_parser("analyse")
    e.set_defaults(fn=cmd_analyse)
    f = sub.add_parser("compare", help="Energiforsk/Profu like-for-like (run profu_se4_offshore)")
    f.set_defaults(fn=cmd_compare)
    args = ap.parse_args()
    args.fn(args)


def finished(name: str) -> bool:
    f = WORK / f"out_{name}.runtime.json"
    return f.exists() and json.loads(f.read_text())["exit"] == 0


OUT_COLS = ["ts_utc", "pct", "draw", "added_mw_se3", "added_mw_se4", "price_se3_eur_mwh",
            "price_se4_eur_mwh", "near_floor_se3", "near_floor_se4", "curtailed_mw_se3",
            "curtailed_mw_se4", "displaced_floor_supply_mw_se3", "displaced_floor_supply_mw_se4",
            "spill_se3", "spill_se4", "lol_se3", "lol_se4", "status"]


@dataclass
class Cube:
    run: Run
    A3: np.ndarray
    A4: np.ndarray
    M3: np.ndarray
    M4: np.ndarray
    floor3: np.ndarray
    floor4: np.ndarray
    curt3: np.ndarray
    curt4: np.ndarray
    disp3: np.ndarray
    disp4: np.ndarray
    guard: np.ndarray
    ok: np.ndarray
    status_counts: dict
    n3: np.ndarray
    n4: np.ndarray
    gw3: np.ndarray           # nameplate GW
    gw4: np.ndarray


def load_cube(r: Run, inp: Inputs) -> Cube:
    r = resolved(r)
    path = WORK / f"out_{r.name}.pqt"
    if not path.exists():
        die(f"{path} missing: run `sim-mm run {r.name}` first")
    T, K, P = len(inp.ts), r.k, len(r.pcts)
    d = pl.read_parquet(path, columns=OUT_COLS)
    grid = pl.DataFrame({"ts_utc": inp.ts, "t": np.arange(T, dtype=np.int64)})
    d = d.join(grid, on="ts_utc", how="left")
    if d["t"].null_count():
        die(f"{r.name}: output QHs not on the grid")
    pidx = {p_: i for i, p_ in enumerate(r.pcts)}
    pi = d["pct"].replace_strict(pidx, return_dtype=pl.Int64).to_numpy()
    dr = d["draw"].to_numpy().astype(np.int64)
    t = d["t"].to_numpy()
    cnt = np.zeros((P, K, T), np.int32)
    np.add.at(cnt, (pi, dr, t), 1)
    exp_cnt = np.ones((P, K, T), np.int32)
    exp_cnt[0, 1:, :] = 0
    if r.pcts[0] != 0 or not (cnt == exp_cnt).all():
        kd = int(d["draw"].max()) + 1
        die(f"{r.name}: point set is not exactly one point per (pct, draw, QH)"
            + (f"; out has {kd} draws, points say K = {K} (re-run `sim-mm run {r.name}`)" if kd != K else ""))

    def cube(col, dtype=float):
        a = np.zeros((P, K, T), dtype)
        a[pi, dr, t] = d[col].to_numpy().astype(dtype)
        a[0, 1:, :] = a[0, 0, :]
        return a
    st = d["status"].to_numpy().astype(str)
    status_counts = {str(k_): int(v) for k_, v in zip(*np.unique(st, return_counts=True))}
    bad = set(status_counts) - {"ok", "no_fb_data"}
    if bad:
        die(f"{r.name}: unexpected statuses {bad}")
    okp = np.zeros(T, bool)
    allok = np.ones(T, bool)
    np.logical_and.at(allok, t, st == "ok")
    okp[:] = allok
    c = Cube(r, cube("added_mw_se3"), cube("added_mw_se4"), cube("price_se3_eur_mwh"),
             cube("price_se4_eur_mwh"), cube("near_floor_se3", bool), cube("near_floor_se4", bool),
             cube("curtailed_mw_se3") > CURTAIL_TOL_MW, cube("curtailed_mw_se4") > CURTAIL_TOL_MW,
             cube("displaced_floor_supply_mw_se3") > CURTAIL_TOL_MW,
             cube("displaced_floor_supply_mw_se4") > CURTAIL_TOL_MW,
             cube("spill_se3", bool) | cube("spill_se4", bool) | cube("lol_se3", bool)
             | cube("lol_se4", bool),
             okp, status_counts, *([None] * 4))
    orders, is3 = orders_for(r.build, inp, K)
    n3, n4, gw3, gw4 = (np.zeros((P, K)) for _ in range(4))
    np_ = np.r_[inp.se4_nameplate, inp.se3_nameplate] if r.build == "combined" else (
        inp.se3_nameplate if r.build == "se3_only" else inp.se4_nameplate)
    for i, pct in enumerate(r.pcts):
        A3, A4, m = added(inp, r.build, orders, is3, pct, r.se3_fit)
        # BLAS thread count changes summation order (1e-9 MW level)
        if not (np.allclose(A3, c.A3[i], rtol=0, atol=1e-6) and np.allclose(A4, c.A4[i], rtol=0, atol=1e-6)):
            die(f"{r.name}: added MW in the output differ from the build orders at pct {pct}")
        S = sim.subset_matrix(orders, m).astype(bool)
        n3[i], n4[i] = (S & is3).sum(1), (S & ~is3).sum(1)
        gw3[i] = (S * (np_ * is3)).sum(1) / 1000
        gw4[i] = (S * (np_ * ~is3)).sum(1) / 1000
    c.n3, c.n4, c.gw3, c.gw4 = n3, n4, gw3, gw4
    return c


def q(a, p_, axis=0):
    return np.quantile(a, p_, axis=axis)


def day_index(ts: pl.Series):
    loc = ts.dt.convert_time_zone(str(TZ)).dt.date()
    days = loc.unique(maintain_order=True)
    starts = np.r_[0, np.flatnonzero(loc.to_numpy()[1:] != loc.to_numpy()[:-1]) + 1]
    return days, starts


def daily_max(x: np.ndarray, valid: np.ndarray, starts: np.ndarray) -> np.ndarray:
    y = np.where(valid, x, -np.inf)
    return np.maximum.reduceat(y, starts, axis=-1)


def bill_weights(inp: Inputs):
    import household_bill as hb
    import tomllib
    load = pl.read_parquet(hb.OUT / "load.pqt").select("ts_utc", "load_kwh")
    loc = inp.ts.dt.convert_time_zone(str(TZ))
    in_month = ((loc.dt.year() == hb.BILL_MONTH[0]) & (loc.dt.month() == hb.BILL_MONTH[1])).to_numpy()
    w = (pl.DataFrame({"ts_utc": inp.ts}).join(load, on="ts_utc", how="left")["load_kwh"]
         .fill_null(0.0).to_numpy())
    w = np.where(in_month, w, 0.0)
    if in_month.sum() != 2880 or (w[in_month] <= 0).any():
        die("the bill month is not fully covered by data/household/load.pqt")
    b = tomllib.loads(hb.PARAMS.read_text())["bill"]
    kwh = float(w.sum())
    return w, kwh, b, lambda s_: hb.electricity_cost_sek(s_, kwh, b)


def anchor_model(c: Cube, inp: Inputs) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(M3, M4, ok) at pct 0 of the run's anchor: its own pct 0, or for an anchored run (Barsebäck)
    the anchor run's pct 0, so the counterfactual is measured from the actual system."""
    r = c.run
    if r.anchor is None:
        return c.M3[0, 0], c.M4[0, 0], c.ok
    path = WORK / f"out_{r.anchor}.pqt"
    if not finished(r.anchor) or not path.exists():
        die(f"{r.name} is anchored on {r.anchor}: run that first")
    rt = {n_: json.loads((WORK / f"out_{n_}.runtime.json").read_text()) for n_ in (r.name, r.anchor)}
    h = {n_: x.get("model_code_sha256") for n_, x in rt.items()}
    if None in h.values() or h[r.name] != h[r.anchor]:
        die(f"{r.name} and its anchor {r.anchor} were cleared with different (or unrecorded) "
            f"micro-Euphemia code {h}: re-run both")
    if rt[r.name].get("params") != list(r.params) or rt[r.anchor].get("params") != list(RUNS[r.anchor].params):
        die(f"{r.name} / {r.anchor}: run params differ from RUNS (e.g. data/market/barseback.json changed): re-run")
    d = (pl.scan_parquet(path).filter(pl.col("pct") == 0).select(OUT_COLS).collect()
         .join(pl.DataFrame({"ts_utc": inp.ts, "t": np.arange(len(inp.ts))}), on="ts_utc", how="inner")
         .sort("t"))
    if d.height != len(inp.ts) or not (d["t"].to_numpy() == np.arange(len(inp.ts))).all() \
            or (d["added_mw_se3"].abs().max() or 0) > 0 or (d["added_mw_se4"].abs().max() or 0) > 0:
        die(f"{r.anchor}: pct 0 is not one zero-wind point per QH")
    ok = d["status"].to_numpy().astype(str) == "ok"
    if not np.array_equal(ok, c.ok):
        die(f"{r.name}: QHs with status ok differ from its anchor {r.anchor}")
    return (d["price_se3_eur_mwh"].to_numpy().astype(float),
            d["price_se4_eur_mwh"].to_numpy().astype(float), ok)


def cmd_aggregate(args) -> None:
    t0 = time.time()
    inp = load_inputs()
    T = len(inp.ts)
    se3, se4 = inp.se3, inp.se4
    spread = se4 - se3
    days, starts = day_index(inp.ts)
    w, kwh, bill_p, cost = bill_weights(inp)
    runs = [r for r in RUNS.values() if finished(r.name) and not r.name.startswith("smoke")
            and r.build in CUBE_BUILDS]
    if args.runs:
        bad = [n_ for n_ in args.runs if RUNS[n_].build not in CUBE_BUILDS]
        if bad:
            die(f"{bad}: not a build-order run; use `sim-mm compare`")
        names = list(args.runs)
        for n_ in args.runs:      # summary.pqt is rewritten: keep an anchored run's anchor in it
            a_ = RUNS[n_].anchor
            if a_ and a_ not in names:
                names.insert(names.index(n_), a_)
        runs = [RUNS[n_] for n_ in names]
    log(f"runs: {[r.name for r in runs]}")
    OUT.mkdir(parents=True, exist_ok=True)
    summary_rows, daily_frames, pct_frames, checks = [], [], {}, list(inp.notes)
    actual_bill = float(cost(se4 @ w))
    for r in runs:
        c = load_cube(r, inp)
        r = c.run
        B3, B4, ok = anchor_model(c, inp)
        n_ok = int(ok.sum())
        # anchored: actual + (model at pct - model at 0 [of the anchor run]); excluded QHs keep actual
        D3 = np.where(ok, c.M3 - B3, 0.0)
        D4 = np.where(ok, c.M4 - B4, 0.0)
        p3 = se3 + D3
        p4 = se4 + D4
        pb = se4 - sim.reduction(spread, c.A4, BETA)
        pb = np.where(ok, pb, se4)
        if not np.array_equal(pb[0, 0], se4):
            die("beta at pct 0 does not reproduce the actual price")
        if r.anchor is not None:      # beta has no Barsebäck: its columns would look like results
            pb = np.full_like(pb, np.nan)
        base_err3 = B3[ok] - se3[ok]
        base_err4 = B4[ok] - se4[ok]
        exp0 = (spread[ok] > EXPENSIVE)
        n_exp0 = int(exp0.sum())
        dvalid = np.add.reduceat(ok.astype(int), starts)
        dm4 = daily_max(p4, ok, starts)
        dm3 = daily_max(p3, ok, starts)
        dmb = daily_max(pb, ok, starts)
        a4max = daily_max(se4, ok, starts)
        a3max = daily_max(se3, ok, starts)
        outside = (c.A3 > VALID_SE3_MW) | (c.A4 > VALID_SE4_MW)
        bill = cost(p4 @ w)
        billb = cost(pb @ w)
        if r.anchor is None and not np.allclose(bill[0], actual_bill, rtol=0, atol=1e-6):
            die("pct 0 bill differs from the actual-price bill")
        for i, pct in enumerate(r.pcts):
            P4, P3, PB = p4[i][:, ok], p3[i][:, ok], pb[i][:, ok]
            mp4, mp3, mpb = P4.mean(1), P3.mean(1), PB.mean(1)
            exp_after = (P4 - P3) > EXPENSIVE
            removed = 1 - exp_after.sum(1) / n_exp0
            removed_b = 1 - ((PB - se3[ok]) > EXPENSIVE).sum(1) / n_exp0
            removed_fix = 1 - ((P4 - se3[ok]) > EXPENSIVE).sum(1) / n_exp0   # beta's definition
            new_exp = (exp_after & ~exp0).sum(1)
            dvi = dvalid > 0
            row = {
                "run": r.name, "build": r.build, "params": " ".join(r.params) or "central",
                "anchor": r.anchor or r.name,
                "pct": pct, "k_draws": r.k, "n_qh": n_ok, "n_qh_excluded": T - n_ok,
                "n_parks_se3_mean": float(c.n3[i].mean()), "n_parks_se4_mean": float(c.n4[i].mean()),
                "built_gw_se3_mean": float(c.gw3[i].mean()), "built_gw_se4_mean": float(c.gw4[i].mean()),
                "added_mw_se3_mean": float(c.A3[i][:, ok].mean()),
                "added_mw_se4_mean": float(c.A4[i][:, ok].mean()),
                "added_mw_se3_max": float(c.A3[i][:, ok].max()),
                "added_mw_se4_max": float(c.A4[i][:, ok].max()),
                "share_points_outside_validated": float(outside[i][:, ok].mean()),
                "mean_price_se4_eur_mwh": float(mp4.mean()),
                "mean_price_se4_median_eur_mwh": float(np.median(mp4)),
                "mean_price_se4_p5_eur_mwh": float(q(mp4, .05)),
                "mean_price_se4_p95_eur_mwh": float(q(mp4, .95)),
                "mean_price_se3_eur_mwh": float(mp3.mean()),
                "mean_price_se3_median_eur_mwh": float(np.median(mp3)),
                "mean_price_se4_raw_model_eur_mwh": float(c.M4[i][:, ok].mean()),
                "mean_price_se3_raw_model_eur_mwh": float(c.M3[i][:, ok].mean()),
                "mean_price_se4_beta_eur_mwh": float(mpb.mean()),
                "mean_price_se4_beta_median_eur_mwh": float(np.median(mpb)),
                "n_expensive_before": n_exp0,
                "share_expensive_qh_removed": float(removed.mean()),
                "share_expensive_qh_removed_median": float(np.median(removed)),
                "share_expensive_qh_removed_beta": float(removed_b.mean()),
                "share_expensive_qh_removed_vs_actual_se3": float(removed_fix.mean()),
                "n_newly_expensive_mean": float(new_exp.mean()),
                "mean_daily_max_se4_p50_eur_mwh": float(np.median(dm4[i][:, dvi], 0).mean()),
                "mean_daily_max_se4_beta_p50_eur_mwh": float(np.median(dmb[i][:, dvi], 0).mean()),
                "mean_daily_max_se3_p50_eur_mwh": float(np.median(dm3[i][:, dvi], 0).mean()),
                "share_qhdraw_near_floor_se4": float(c.floor4[i][:, ok].mean()),
                "share_qhdraw_near_floor_se3": float(c.floor3[i][:, ok].mean()),
                "share_qhdraw_curtailed_se4": float(c.curt4[i][:, ok].mean()),
                "share_qhdraw_curtailed_se3": float(c.curt3[i][:, ok].mean()),
                "share_qhdraw_displaced_floor_se4": float(c.disp4[i][:, ok].mean()),
                "share_qhdraw_displaced_floor_se3": float(c.disp3[i][:, ok].mean()),
                "share_qhdraw_se4_up_1eur": float((P4 > se4[ok] + 1).mean()),
                "share_qhdraw_se3_up_1eur": float((P3 > se3[ok] + 1).mean()),
                "share_qhdraw_se4_below_se3": float((P4 < P3 - 0.01).mean()),
                "n_guard_points": int(c.guard[i][:, ok].sum()),
                "nov_bill_sek_median": float(np.median(bill[i])),
                "nov_bill_sek_p5": float(q(bill[i], .05)), "nov_bill_sek_p95": float(q(bill[i], .95)),
                "nov_bill_beta_sek_median": float(np.median(billb[i])),
                "nov_bill_actual_sek": actual_bill, "nov_kwh": kwh,
                "baseline_err_se3_mean_eur_mwh": float(base_err3.mean()),
                "baseline_err_se4_mean_eur_mwh": float(base_err4.mean()),
                "baseline_err_se4_absmax_eur_mwh": float(np.abs(base_err4).max()),
            }
            summary_rows.append(row)
            daily_frames.append(pl.DataFrame({
                "run": r.name, "pct": np.full(len(days), pct, np.int16), "day_local": days,
                "n_qh": dvalid, "price_se4_actual_max_eur_mwh": a4max,
                "price_se3_actual_max_eur_mwh": a3max,
                "price_se4_max_p5_eur_mwh": q(dm4[i], .05), "price_se4_max_p50_eur_mwh": np.median(dm4[i], 0),
                "price_se4_max_p95_eur_mwh": q(dm4[i], .95),
                "price_se3_max_p50_eur_mwh": np.median(dm3[i], 0),
                "price_se4_beta_max_p50_eur_mwh": np.median(dmb[i], 0)}))
            f32 = lambda a: np.round(a, 2).astype(np.float32)   # noqa: E731
            pct_frames.setdefault(pct, []).append(pl.DataFrame({
                "run": r.name, "ts_utc": inp.ts, "qh_ok": ok,
                "price_se4_actual_eur_mwh": f32(se4), "price_se3_actual_eur_mwh": f32(se3),
                "price_se4_p5_eur_mwh": f32(q(p4[i], .05)), "price_se4_p50_eur_mwh": f32(np.median(p4[i], 0)),
                "price_se4_mean_eur_mwh": f32(p4[i].mean(0)), "price_se4_p95_eur_mwh": f32(q(p4[i], .95)),
                "price_se3_p5_eur_mwh": f32(q(p3[i], .05)), "price_se3_p50_eur_mwh": f32(np.median(p3[i], 0)),
                "price_se3_mean_eur_mwh": f32(p3[i].mean(0)), "price_se3_p95_eur_mwh": f32(q(p3[i], .95)),
                "price_se4_beta_p50_eur_mwh": f32(np.median(pb[i], 0)),
                "share_draws_expensive": ((p4[i] - p3[i]) > EXPENSIVE).mean(0).astype(np.float32),
                "share_draws_expensive_beta": ((pb[i] - se3) > EXPENSIVE).mean(0).astype(np.float32),
                "added_mw_se3_median": np.round(np.median(c.A3[i], 0)).astype(np.float32),
                "added_mw_se4_median": np.round(np.median(c.A4[i], 0)).astype(np.float32),
                "share_draws_near_floor_se4": c.floor4[i].mean(0).astype(np.float32),
                "share_draws_near_floor_se3": c.floor3[i].mean(0).astype(np.float32),
                "share_draws_curtailed_se4": c.curt4[i].mean(0).astype(np.float32),
                "share_draws_curtailed_se3": c.curt3[i].mean(0).astype(np.float32),
                "share_draws_outside_validated": outside[i].mean(0).astype(np.float32),
                "share_draws_se4_up_1eur": (p4[i] > se4 + 1).mean(0).astype(np.float32),
            }))
        if (np.diff(c.A3, axis=0) < -1e-6).any() or (np.diff(c.A4, axis=0) < -1e-6).any():
            die(f"{r.name}: added MW not nested in pct")
        checks.append(f"{r.name}: {r.k} draws x {len(r.pcts)} pct x {T} QH; status {c.status_counts}; "
                      f"{T - n_ok} QH excluded (no_fb_data); added MW equal to the build orders; nested; "
                      + ("pct 0 bill = actual; " if r.anchor is None else f"anchored on {r.anchor} pct 0; ")
                      + f"baseline model - actual SE3 "
                      f"{base_err3.mean():+.3f} / SE4 {base_err4.mean():+.3f} EUR/MWh mean, "
                      f"SE4 |max| {np.abs(base_err4).max():.2f}")
        log(checks[-1])
        del c, D3, D4, p3, p4, pb
    summary = pl.DataFrame(summary_rows)
    summary.write_parquet(OUT / "summary.pqt", compression="zstd")
    summary.write_csv(OUT / "summary.csv", float_precision=4)
    pl.concat(daily_frames).write_parquet(OUT / "daily_max.pqt", compression="zstd")
    for pct, fr in pct_frames.items():
        pl.concat(fr).write_parquet(OUT / f"pct_{pct:03d}.pqt", compression="zstd")
    (OUT / "checks.txt").write_text("\n".join(checks) + "\n")
    beta_check(inp)
    (OUT / "tables.md").write_text(tables(summary, pl.concat(daily_frames)))
    log(f"aggregate done in {time.time() - t0:.0f} s")


def cmd_analyse(args) -> None:
    inp = load_inputs()
    se3, se4 = inp.se3, inp.se4
    spread = se4 - se3
    days, starts = day_index(inp.ts)
    out = ["# data/sim-mm analysis (generated by `sim-mm analyse`; do not edit)\n"]
    peak_rows, contrib_rows, cross_rows, perg_rows = [], [], [], []
    keep: dict = {}
    for name in ("central_se4_only", "central_combined", "se3_only", "se3fit_combined",
                 "resp_x0.25_combined", "resp_x4_combined", "ksfixed_combined",
                 "resp_x0.25_se4_only", "resp_x4_se4_only", "ksfixed_se4_only"):
        r = RUNS[name]
        if not finished(name):
            continue
        c = load_cube(r, inp)
        r = c.run
        ok = c.ok
        p4 = se4 + np.where(ok, c.M4 - c.M4[0:1], 0.0)
        p3 = se3 + np.where(ok, c.M3 - c.M3[0:1], 0.0)
        pb = se4 - sim.reduction(spread, c.A4, BETA)
        dm4 = daily_max(p4, ok, starts)
        dmb = daily_max(pb, ok, starts)
        a4 = daily_max(se4, ok, starts)
        for pct in (25, 50, 100):
            if pct not in r.pcts:
                continue
            i = r.pcts.index(pct)
            drop = (se4 - p4[i])[:, ok]
            dropb = (se4 - pb[i])[:, ok]
            fl = c.floor4[i][:, ok]
            outv = ((c.A3[i] > VALID_SE3_MW) | (c.A4[i] > VALID_SE4_MW))[:, ok]
            exp0 = spread[ok] > EXPENSIVE
            contrib_rows.append([name, pct, f"{drop.mean():.1f}", f"{dropb.mean():.1f}",
                                 f"{100 * (drop * fl).sum() / drop.sum():.0f} %",
                                 f"{100 * (drop * outv).sum() / drop.sum():.0f} %",
                                 f"{drop[~outv].mean():.1f}" if (~outv).any() else "-",
                                 f"{dropb[~outv].mean():.1f}" if (~outv).any() else "-",
                                 f"{drop[:, exp0].mean():.1f}", f"{drop[:, ~exp0].mean():.1f}"])
            up = (p4[i] - se4)[:, ok]
            cross_rows.append([name, pct, f"{100 * (up > 1).mean():.2f} %",
                               f"{100 * (up > 1).any(0).mean():.1f} %", f"{up.max():.1f}",
                               f"{(se3 - p3[i])[:, ok].mean():.1f}"])
            if name in ("central_se4_only", "central_combined") and pct in (50, 100):
                order = np.argsort(-a4)[:6]
                for d_ in sorted(order):
                    peak_rows.append([name, pct, str(days[int(d_)]), f"{a4[d_]:.0f}",
                                      f"{np.median(dm4[i][:, d_]):.0f}", f"{np.median(dmb[i][:, d_]):.0f}"])
        if r.build == "se4_only":
            A = c.A4[1:][:, :, ok].ravel()
            d_mm = (se4 - p4[1:])[:, :, ok].ravel()
            d_b = (se4 - pb[1:])[:, :, ok].ravel()
            ex = np.broadcast_to(spread[ok] > EXPENSIVE, c.A4[1:][:, :, ok].shape).ravel()
            for lo, hi in ((0, 500), (500, 1000), (1000, 2000), (2000, 3000), (3000, 4000),
                           (4000, 6000), (6000, 1e9)):
                m = (A >= lo) & (A < hi)
                me = m & ex
                perg_rows.append([name, f"{lo / 1000:g}–{hi / 1000:g}" if hi < 1e9 else f">{lo / 1000:g}",
                                  f"{m.mean() * 100:.1f} %", f"{d_mm[m].mean():.1f}", f"{d_b[m].mean():.1f}",
                                  f"{d_mm[me].mean():.1f}", f"{d_b[me].mean():.1f}"])
        if name in ("central_se4_only", "central_combined"):
            keep[name] = (c.A3, c.A4, p4, ok, r.pcts)
        del c, p4, p3, pb
    if len(keep) == 2:
        A3c, A4c, p4c, ok, pc_ = keep["central_combined"]
        _, A4s, p4s, _, _ = keep["central_se4_only"]
        T = len(se4)
        rows = []
        for pct in (10, 25, 50, 75, 100):
            i = pc_.index(pct)
            match = np.empty_like(p4c[i])
            for t in np.flatnonzero(ok):
                x = A4s[:, :, t].ravel()
                o = np.argsort(x, kind="stable")
                match[:, t] = np.interp(A4c[i, :, t], x[o], p4s[:, :, t].ravel()[o])
            dc = (se4 - p4c[i])[:, ok]
            dm_ = (se4 - match)[:, ok]
            inr = ((A3c[i] <= VALID_SE3_MW) & (A4c[i] <= VALID_SE4_MW))[:, ok]
            rows.append([pct, f"{dm_.mean():.1f}", f"{dc.mean():.1f}",
                         f"{100 * (dc.mean() - dm_.mean()) / dc.mean():.0f} %",
                         f"{100 * inr.mean():.0f} %",
                         f"{100 * (dc[inr].mean() - dm_[inr].mean()) / dc[inr].mean():.0f} %"
                         if inr.any() else "-"])
        out.append("## SE3 add-on at matched SE4 MW (combined draws; SE4-only response interpolated "
                   "at each draw's own SE4 MW)\n")
        out.append(md(["%", "SE4 drop from the draw's SE4 parks alone", "SE4 drop combined",
                       "share from SE3 parks", "points in validated range",
                       "share from SE3 parks, in-range points"], rows))
    out.append("## Where the SE4 price drop comes from (EUR/MWh, mean over QH x draws)\n")
    out.append("floor = QH-draws where the mm SE4 price ends within 0.5 of the -2 floor; "
               "outside = added SE3 > 5.5 GW or SE4 > 3.8 GW (15C validated range).\n")
    out.append(md(["run", "%", "SE4 drop mm", "SE4 drop beta", "share of mm drop in floor QH-draws",
                   "share of mm drop outside validated range", "mm drop, in-range points only",
                   "beta drop, in-range points only", "mm drop, expensive QH", "mm drop, other QH"],
                  contrib_rows))
    out.append("## SE4 price drop by added SE4 MW (SE4-only runs; all pct > 0 pooled)\n")
    out.append(md(["run", "added SE4 GW", "share of QH-draws", "mm drop all QH", "beta drop all QH",
                   "mm drop expensive QH", "beta drop expensive QH"], perg_rows))
    out.append("## SE4 rises (SE3 wind raising SE4) and SE3 drop\n")
    out.append(md(["run", "%", "QH-draws with SE4 > actual + 1", "QH with any draw > +1",
                   "max SE4 rise", "SE3 mean drop mm"], cross_rows))
    out.append("## Six highest actual SE4 daily max days: actual vs p50 of daily max\n")
    out.append(md(["run", "%", "day", "actual", "mm p50", "beta p50 (same draws)"], peak_rows))
    (OUT / "analysis.md").write_text("\n".join(out))
    log((OUT / "analysis.md").read_text())


PROFU_RUN = "profu_se4_offshore"


def cmd_compare(args) -> None:
    """Writes data/sim-mm/profu_se4_offshore.json from work/out_profu_se4_offshore.pqt: per
    capacity, the anchored change of the period-mean SE4 (and SE3) price over the QHs with FB data,
    as data/sim-mm's other runs (model(capacity) - model(0); excluded QHs as everywhere)."""
    r = RUNS[PROFU_RUN]
    if not finished(r.name):
        die(f"run `sim-mm points {r.name}` and `sim-mm run {r.name}` first")
    inp = load_inputs()
    T = len(inp.ts)
    cf, meta = dk2_offshore_profile(inp)
    d = pl.read_parquet(WORK / f"out_{r.name}.pqt")
    caps = (0, *r.capacities_mw)
    if sorted(d["capacity_mw"].unique().to_list()) != sorted(caps) or d.height != len(caps) * T:
        die(f"{r.name}: output is not one point per (capacity, QH)")
    st = set(d["status"].unique().to_list())
    if st - {"ok", "no_fb_data"}:
        die(f"{r.name}: unexpected statuses {st}")
    grid = pl.DataFrame({"ts_utc": inp.ts, "t": np.arange(T)})
    by = {}
    for c_ in caps:
        x = d.filter(pl.col("capacity_mw") == c_).join(grid, on="ts_utc", how="inner").sort("t")
        if x.height != T:
            die(f"{r.name}: capacity {c_} does not cover the grid")
        if not np.allclose(x["added_mw_se4"].to_numpy(), c_ * cf, rtol=0, atol=1e-6) or x["added_mw_se3"].abs().max() > 0:
            die(f"{r.name}: added MW at {c_} differ from the DK2 profile (dk.pqt changed? re-run points/run)")
        by[c_] = x
    ok = (by[0]["status"] == "ok").to_numpy()
    for c_ in caps:
        if not np.array_equal((by[c_]["status"] == "ok").to_numpy(), ok):
            die(f"{r.name}: ok QHs differ between capacities")
    load = None
    for f in SE4_LOAD:
        L = pl.read_parquet(f, columns=["ts_utc", "consumption_mw"]).with_columns(pl.col("consumption_mw").cast(pl.Float64))
        j = grid.join(L, on="ts_utc", how="left").sort("t")["consumption_mw"]
        load = j if load is None else load.fill_null(j)
    n_load_fill = int(load.null_count())
    load = load.fill_null(strategy="forward").fill_null(strategy="backward").to_numpy()
    se3, se4 = inp.se3[ok], inp.se4[ok]
    w = load[ok]
    a4, a3, lw4 = float(se4.mean()), float(se3.mean()), float((se4 * w).sum() / w.sum())
    m40, m30 = by[0]["price_se4_eur_mwh"].to_numpy()[ok], by[0]["price_se3_eur_mwh"].to_numpy()[ok]
    cases = {}
    for c_ in r.capacities_mw:
        x = by[c_]
        A = x["added_mw_se4"].to_numpy()[ok]
        d4 = x["price_se4_eur_mwh"].to_numpy()[ok] - m40
        d3 = x["price_se3_eur_mwh"].to_numpy()[ok] - m30
        p4 = se4 + d4
        dnp = x["net_position_se4_mw"].to_numpy()[ok] - by[0]["net_position_se4_mw"].to_numpy()[ok]
        cases[str(c_)] = {
            "nameplate_mw": c_, "added_mw_se4_mean": float(A.mean()),
            "mean_price_se4_eur_mwh": float(p4.mean()), "delta_mean_price_se4_eur_mwh": float(d4.mean()),
            "share_drop_mean_price_se4": float(-d4.mean() / a4),
            "delta_loadweighted_price_se4_eur_mwh": float((d4 * w).sum() / w.sum()),
            "share_drop_loadweighted_price_se4": float(-(d4 * w).sum() / w.sum() / lw4),
            "delta_mean_price_se3_eur_mwh": float(d3.mean()),
            "value_factor_added": float(((p4 * A).sum() / A.sum()) / p4.mean()),
            "share_added_exported": float(dnp.sum() / A.sum()),
            "share_added_curtailed": float(x["curtailed_mw_se4"].to_numpy()[ok].sum() / A.sum()),
            "share_qh_near_floor_se4": float(x["near_floor_se4"].to_numpy()[ok].mean()),
        }
        if not d4.mean() < 0:
            die(f"{r.name}: {c_} MW does not lower the mean SE4 price")
    out = {
        "run": r.name, "note": r.note,
        "comparison": ("Energiforsk rapport 2026:1213 (Profu), +650 / +1 300 MW offshore wind in SE4, "
                       "years 2024 and 2025; their figures: data/market/energiforsk_2026_1213.json"),
        "profile": meta, "n_qh_used": int(ok.sum()), "n_qh_excluded": int(T - ok.sum()),
        "actual_mean_price_se4_eur_mwh": a4, "actual_mean_price_se3_eur_mwh": a3,
        "actual_loadweighted_price_se4_eur_mwh": lw4,
        "load": {"source": "data/market/se4_prodcons_esett.pqt consumption_mw, gaps from se4_prodcons.pqt",
                 "n_qh_filled": n_load_fill},
        "by_capacity": cases,
        "model_code_sha256": json.loads((WORK / f"out_{r.name}.runtime.json").read_text())["model_code_sha256"],
    }
    (OUT / f"{r.name}.json").write_text(json.dumps(out, indent=1) + "\n")
    for c_, v in cases.items():
        log(f"{r.name} {c_} MW: mean added {v['added_mw_se4_mean']:.0f} MW, SE4 "
            f"{v['delta_mean_price_se4_eur_mwh']:+.2f} EUR/MWh ({-100 * v['share_drop_mean_price_se4']:+.2f} %), "
            f"load-weighted {-100 * v['share_drop_loadweighted_price_se4']:+.2f} %, SE3 "
            f"{v['delta_mean_price_se3_eur_mwh']:+.2f}")
    log(f"wrote {(OUT / f'{r.name}.json').relative_to(ROOT)}")


def published_beta() -> dict[int, dict]:
    """data/sim page model (K = 2000, 6148 QH); data/household November bill median."""
    s = (pl.read_parquet(sim.OUT / "summary.pqt")
         .filter((pl.col("production_case") == PRODUCTION_CASE) & (pl.col("variant") == SE4_VARIANT)
                 & (pl.col("beta") == sim.beta_label(BETA))
                 & (pl.col("expensive_threshold_eur_mwh") == EXPENSIVE)))
    dm = pl.read_parquet(sim.OUT / "daily_max.pqt").filter(
        (pl.col("production_case") == PRODUCTION_CASE) & (pl.col("variant") == SE4_VARIANT)
        & (pl.col("beta") == sim.beta_label(BETA))).group_by("pct").agg(
        pl.col("price_se4_max_p50_eur_mwh").mean().alias("dm"))
    bill = pl.read_csv(ROOT / "data" / "household" / "bill.csv").filter(pl.col("setup") == "page")
    out = {}
    for r in s.iter_rows(named=True):
        pct = r["pct"]
        out[pct] = {"mean": r["mean_price_se4"], "removed": r["share_expensive_qh_removed"],
                    "dm": dm.filter(pl.col("pct") == pct)["dm"][0],
                    "bill": bill.filter(pl.col("pct") == pct)["electricity_cost_sek_median"][0]}
    return out


def md(header, rows) -> str:
    return "\n".join(["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
                      + ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]) + "\n"


def tables(S: pl.DataFrame, daily: pl.DataFrame) -> str:
    def row(run, pct):
        x = S.filter((pl.col("run") == run) & (pl.col("pct") == pct))
        return x.row(0, named=True) if x.height else None
    f1 = lambda v: f"{v:.1f}"            # noqa: E731
    pc = lambda v: f"{100 * v:.1f} %"    # noqa: E731
    kr = lambda v: f"{v:,.0f}".replace(",", " ")   # noqa: E731
    pub = published_beta()
    out = ["# data/sim-mm tables (generated by tools/sim-mm aggregate; do not edit)\n",
           "Prices EUR/MWh. mm = micro-Euphemia (anchored: actual + model change). beta = the page "
           "rule (0.011, SE3 fixed) on the **same draws**. Means are over the 6116 QH with FB data "
           "(the 32 QH of 2026-11-06 excluded); the bill keeps the actual price in those QH. "
           "`published` = data/sim / data/household (K = 2000, 6148 QH).\n"]
    pcts = [p_ for p_ in (0, 10, 25, 50, 75, 100)]
    for run, title in (("central_se4_only", "SE4 parks only (data/sim's build orders, first K)"),
                       ("central_combined", "SE3 + SE4 parks, one build order over both")):
        rows = []
        for pct in PCTS_MAIN if run.startswith("central") else pcts:
            r = row(run, pct)
            if r is None:
                continue
            pb = pub.get(pct, {})
            rows.append([pct, f1(r["built_gw_se3_mean"]), f1(r["built_gw_se4_mean"]),
                         f1(r["added_mw_se3_mean"] / 1000), f1(r["added_mw_se4_mean"] / 1000),
                         f1(r["mean_price_se4_eur_mwh"]), f1(r["mean_price_se4_beta_eur_mwh"]),
                         f1(pb.get("mean", float("nan"))) if run == "central_se4_only" else "",
                         f1(r["mean_price_se3_eur_mwh"]),
                         f1(r["mean_daily_max_se4_p50_eur_mwh"]), f1(r["mean_daily_max_se4_beta_p50_eur_mwh"]),
                         f1(pb.get("dm", float("nan"))) if run == "central_se4_only" else "",
                         pc(r["share_expensive_qh_removed"]), pc(r["share_expensive_qh_removed_vs_actual_se3"]),
                         pc(r["share_expensive_qh_removed_beta"]),
                         kr(r["nov_bill_sek_median"]), kr(r["nov_bill_beta_sek_median"]),
                         kr(pb.get("bill", float("nan"))) if run == "central_se4_only" else ""])
        out.append(f"## {run}: {title}, K = {S.filter(pl.col('run') == run)['k_draws'][0] if rows else '-'}\n")
        out.append(md(["%", "built GW SE3", "built GW SE4", "added GW SE3 (mean)", "added GW SE4 (mean)",
                       "SE4 mean mm", "SE4 mean beta", "SE4 mean published", "SE3 mean mm",
                       "daily max SE4 mm", "daily max beta", "daily max published",
                       "expensive removed mm (mm SE3)", "expensive removed mm (actual SE3, beta's definition)",
                       "expensive removed beta",
                       "Nov bill kr mm", "Nov bill kr beta", "Nov bill kr published"], rows))
    rows = []
    for pct in PCTS_MAIN:
        c_, s_ = row("central_combined", pct), row("central_se4_only", pct)
        if c_ is None or s_ is None or pct == 0:
            continue
        base = row("central_se4_only", 0)["mean_price_se4_eur_mwh"]
        d_c, d_s = base - c_["mean_price_se4_eur_mwh"], base - s_["mean_price_se4_eur_mwh"]
        b0 = c_["nov_bill_actual_sek"]
        rows.append([pct, f1(d_s), f1(d_c), pc((d_c - d_s) / d_c) if d_c else "",
                     kr(b0 - s_["nov_bill_sek_median"]), kr(b0 - c_["nov_bill_sek_median"]),
                     f1(c_["added_mw_se4_mean"] / 1000), f1(s_["added_mw_se4_mean"] / 1000)])
    out.append("## SE3 add-on: SE4 price drop, combined vs SE4-only (same %, mm)\n")
    out.append(md(["%", "SE4 drop SE4-only", "SE4 drop combined", "share of combined drop from SE3 parks",
                   "bill saving SE4-only kr", "bill saving combined kr",
                   "added GW SE4 combined", "added GW SE4 SE4-only"], rows))
    rows = []
    for run in RUNS:
        if run.startswith("smoke"):
            continue
        for pct in (25, 50, 100):
            r = row(run, pct)
            if r is None:
                continue
            rows.append([run, pct, r["k_draws"], f1(r["mean_price_se4_eur_mwh"]),
                         f1(r["mean_price_se3_eur_mwh"]), f1(r["mean_daily_max_se4_p50_eur_mwh"]),
                         pc(r["share_expensive_qh_removed"]), kr(r["nov_bill_sek_median"]),
                         f1(r["mean_price_se4_beta_eur_mwh"])])
    out.append("## All runs at 25 / 50 / 100 %\n")
    out.append(md(["run", "%", "K", "SE4 mean mm", "SE3 mean mm", "daily max SE4 mm",
                   "expensive removed mm", "Nov bill kr mm", "SE4 mean beta (same draws)"], rows))
    rows = []
    for run in ("central_combined", "central_se4_only", "se3_only"):
        for pct in (10, 25, 50, 75, 100):
            r = row(run, pct)
            if r is None:
                continue
            rows.append([run, pct, pc(r["share_points_outside_validated"]),
                         pc(r["share_qhdraw_near_floor_se4"]), pc(r["share_qhdraw_near_floor_se3"]),
                         pc(r["share_qhdraw_curtailed_se4"]), pc(r["share_qhdraw_curtailed_se3"]),
                         pc(r["share_qhdraw_displaced_floor_se4"]), pc(r["share_qhdraw_se4_up_1eur"]),
                         pc(r["share_qhdraw_se4_below_se3"]), f1(r["n_newly_expensive_mean"]),
                         r["n_guard_points"]])
    out.append("## Flags (share of QH x draws)\n")
    out.append(md(["run", "%", "outside validated range", "SE4 near floor", "SE3 near floor",
                   "SE4 added wind curtailed", "SE3 added wind curtailed",
                   "SE4 floor supply displaced", "SE4 up > 1 EUR", "SE4 below SE3",
                   "newly expensive QH (mean)", "spill/lol points"], rows))
    return "\n".join(out)


def beta_check(inp: Inputs) -> None:
    vi = sim.VARIANTS.index(SE4_VARIANT)
    orders = sim.build_orders(len(inp.se4_slugs), np.random.default_rng([sim.SEED, vi]))
    s = (pl.read_parquet(sim.OUT / "summary.pqt")
         .filter((pl.col("production_case") == PRODUCTION_CASE) & (pl.col("variant") == SE4_VARIANT)
                 & (pl.col("beta") == sim.beta_label(BETA))
                 & (pl.col("expensive_threshold_eur_mwh") == EXPENSIVE)))
    spread = inp.se4 - inp.se3
    worst = 0.0
    for pct in PCTS_MAIN:
        A = sim.subset_matrix(orders, m_of(pct, len(inp.se4_slugs))) @ inp.P4
        mp = (inp.se4 - sim.reduction(spread, A, BETA)).mean(1)
        ref = s.filter(pl.col("pct") == pct)["mean_price_se4"][0]
        worst = max(worst, abs(mp.mean() - ref))
    if worst > 1e-9:
        die(f"beta check failed: se4_only orders do not reproduce data/sim ({worst})")
    msg = (f"beta check: data/sim's 2000 build orders (excl_uncertain_zone) reproduce "
           f"data/sim/summary.pqt mean SE4 at every pct of the grid (max diff {worst:.1e}); "
           f"se4_only uses their first K")
    with open(OUT / "checks.txt", "a") as f:
        f.write(msg + "\n")
    log(msg)


if __name__ == "__main__":
    main()
