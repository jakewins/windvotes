"""Step 6 (TASK.md): Monte Carlo over random subsets of the refused SE4 wind parks.

For pct in 0..100, draw K random subsets holding round(pct/100 * n_counted) of the counted
parks, add their counterfactual production to SE4 and apply the partial-decoupling rule
(decided 2026-12-13, JOURNAL.md):

    spread     = price_se4 - price_se3
    spread_new = max(0, spread - beta * added_mw)     (only where spread > 0)
    price_new  = price_se3 + spread_new

Variants: all counted parks, without the uncertain-zone park (Aurora), and one per refuser
group (municipality / government / courts and county boards; pct is then the share of that
group's parks). Cross-checks (central case only, summary/README; not on the page): binary
rules using headroom_alt_to_10_mw (step 5 review) and the rejected step 5 headroom_mw. Writes data/sim/ (pct_NNN.pqt, summary.csv/.pqt, daily_max.pqt, site.json, README.md).

Step 10 (exploratory, keep/revert test; not on the page): rule `se3_moves` lets SE3 fall too,
floored at SE2:
    SE3_new = max(min(SE2, SE3), SE3 - beta_se3 * added)
    SE4_new = SE3_new + max(0, spread - beta * added)   (spread > 0; else SE4 moves with SE3)
Its results go only to se3_moves.csv and daily_max_se3moves.pqt; the existing outputs are
unchanged.

Run: uv run --package simulate-parks-built simulate-parks-built
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import subprocess
import sys
import time
import tomllib
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import polars as pl
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]
PARKS_DIR = ROOT / "data" / "wind-parks"
PRICES = ROOT / "data" / "market" / "prices.pqt"     # Nord Pool DA, incl. SE2 (the SE3 floor)
HEADROOM_ALT = ROOT / "data" / "market" / "headroom_alt.pqt"
HEADROOM_STEP5 = ROOT / "data" / "market" / "headroom.pqt"
PRODUCTION = ROOT / "data" / "vetoed-production.pqt"
PARKS_CSV = ROOT / "data" / "vetoed-production-parks.csv"
OUT = ROOT / "data" / "sim"

# ---- configuration (documented in data/sim/README.md) -------------------------------------
K = 2000                                  # draws per pct (review 6 M4: 500 was too noisy)
SEED = 20261213                           # RNG seed; one stream of K build orders per variant
# beta, EUR/MWh per MW (user decision 2026-12-16, step 14, review-13a H1): the c13 spread
# regression with SE3 wind as its own regressor, fitted subject to beta_SE4 >= beta_DK2 >= 0 and
# beta_SE3 <= 0, on eSett actual wind, QHs whose spread 24 h earlier was > 30 EUR, pooled Q4
# 2021-2026 with year FE (tools/calibrate-headroom/history_beta.py -> data/market/beta_history.csv
# row pooled_2021_2026 / lag24_spread_gt30 / c13_cons:se4_wind, 0.0105 [0.0049, 0.0204]).
# Sweep: 0.005 (constrained CI low end), 0.011 (central), 0.016 (named sensitivity: the step-11
# central, spec (c) with SE3 wind pooled with the rest of Sweden), 0.022 (constrained 3-day CI
# high end).
BETAS = (0.005, 0.011, 0.016, 0.022)
BETA_CENTRAL = 0.011
BETA_HISTORY = ROOT / "data" / "market" / "beta_history.csv"
BETA_HISTORY_ROW = ("pooled_2021_2026", "lag24_spread_gt30", "c13_cons:se4_wind")
# Named sensitivity (step 14): the step-11 central beta, "SE3 pooled with the rest of Sweden".
BETA_SENSITIVITY = 0.016
BETA_SENSITIVITY_ROW = ("pooled_2021_2026", "lag24_spread_gt30", "c")
# Step 10: SE3 price LEVEL response per MW of SE4 wind, spec (c) on the same sample (outcome se3
# rows of beta_history.csv). Used only by the exploratory se3_moves rule.
BETA_SE3_CENTRAL = 0.032
BETA_SE3_ROW = ("pooled_2021_2026", "lag24_spread_gt30", "c")
SE3_MOVES_LABEL = "se3_moves"        # rule labels in se3_moves.csv: text, not numbers, so
SPREAD_ONLY_LABEL = "spread_only"    # CSV readers keep the column as a string
SE3_MOVES_FOR = {("central", "excl_uncertain_zone"), ("central", "all")}
# (label, beta_se3, mode). from_first: SE3 falls with every added MW (the user's rule).
# after_close: SE3 falls only with the MW left after the SE4-SE3 spread is closed
# (added - spread+/beta). NTC logic, a lower bound: under flow-based coupling SE3 can fall
# earlier (review-10 M1). se3_moves is the upper bound given beta_se3.
# se3_moves_b016: beta_se3 0.016 (~ the CI low end 0.0157 and the day-FE estimate 0.0156).
SE3_RULES = ((SPREAD_ONLY_LABEL, 0.0, "none"),
             (SE3_MOVES_LABEL, BETA_SE3_CENTRAL, "from_first"),
             ("se3_moves_b016", 0.016, "from_first"),
             ("se3_after_close", BETA_SE3_CENTRAL, "after_close"))
# The previous (step 5) estimate, kept as a sensitivity row only where the binary cross-check
# runs (central case, main variants): binary uses headroom_alt_to_10_mw = (spread-10)/0.0285.
PREV_BETA = 0.0285
EXPENSIVE_SPREAD_EUR_MWH = 10.0           # TASK.md "expensive QH": SE4 - SE3 > 10
# Observed range of total SE4 wind (step 11, review-8 H2/M4): actual SE4 wind never exceeded
# ~2.15 GW in six Q4s; the beta sample's max is ~1.9-2.1 GW. 2000 MW is the extrapolation line.
OBSERVED_SE4_WIND_MAX_MW = 2000.0
# Actual SE4 base wind for the cap and the extrapolation flags (review-8 M4): eSett (step 8,
# market-history, day-guarded), else Nord Pool SE4 actual wind, else the step-5 proxy.
ESETT_HISTORY = ROOT / "data" / "market-history" / "q4_2026.pqt"
NP_PRODCONS = ROOT / "data" / "market" / "se4_prodcons.pqt"
# Parks whose SE4 connection is uncertain. Aurora: latest point Vackamo (SE4), but stages
# could have gone to Ekhyddan/Gotland (SE3). Free-text bidding_zone_basis cannot be parsed
# reliably, so this is an explicit list. Stora Middelgrund was removed (lead, 2026-12-14,
# review 6 M5): its reviewed TOML cites the 2023 SvK connection at Kårarp (Laholm, SE4).
UNCERTAIN_ZONE = ("aurora",)
MAIN_VARIANTS = ("all", "excl_uncertain_zone")
# Refuser variants (lead, 2026-12-14, review 6 H1): the counted parks whose TOML
# rejection.decided_by is in the tuple. Together they partition the `all` set (checked).
REFUSER_VARIANTS = {"municipality_only": ("municipality",),
                    "government_only": ("government",),
                    "courts_and_county": ("county_board", "court")}
# Refuser variants without the uncertain-zone parks (step 7e review M3): together with the
# refuser groups that hold no uncertain-zone park they partition excl_uncertain_zone, so the
# page's "Vems nej?" uses the same park set as the slider. Appended last, so the RNG streams
# (seeded by variant index) of the earlier variants are unchanged.
REFUSER_VARIANTS_EXCL = {"government_only_excl_uncertain_zone": "government_only"}
VARIANTS = MAIN_VARIANTS + tuple(REFUSER_VARIANTS) + tuple(REFUSER_VARIANTS_EXCL)
# Production cases (step 4 review, research/review-4-production.md): per-kind multipliers on
# data/vetoed-production.pqt production_mw. central offshore x1.171 = NREL offshore loss only
# (validated against DK2 offshore actuals); low onshore x0.92 = VBK-gap / one-week noise;
# high = per-QH-alpha onshore (approximated as a scalar) and DK2-fitted offshore.
PRODUCTION_CASES = {
    "low": {"onshore": 0.92, "offshore": 1.0},
    "central": {"onshore": 1.0, "offshore": 1.171},
    "high": {"onshore": 1.15, "offshore": 1.25},
}
# Capped rule (method section only, step 11): trust beta only while total SE4 wind (actual
# base + added) stays inside the observed range:
#   reduction = min(spread+, CAP_BETA * min(added, max(0, cap - base_wind))).
CAP_BETA = BETA_CENTRAL
CAP_LABEL = "0.011_cap2000"
# Cap-level sensitivity: 2150 MW is the six-Q4 maximum of actual SE4 wind (2154 MW, 2025).
# CAP_LABEL runs for every (case, variant); the other levels for CAP_SENS_FOR only.
CAP_LEVELS = {CAP_LABEL: OBSERVED_SE4_WIND_MAX_MW, "0.011_cap2150": 2150.0}
CAP_SENS_FOR = {("low", "excl_uncertain_zone"), ("low", "all"),
                ("central", "excl_uncertain_zone"), ("central", "all")}
# Per-QH pct files are written only for these (case, variant) -> rules, to keep data/sim small
# and the run short (each (case, variant, rule) adds ~8 MB over the 101 files and a per-QH
# median over K draws per distinct subset size). summary.csv / site.json have the full grid.
PCT_FILE_RULES = {("central", "excl_uncertain_zone"): ("0.011", CAP_LABEL),
                  ("central", "all"): ("0.011",)}
# Expensive-threshold sensitivity (summary only, central production case); --thresholds.
DEFAULT_THRESHOLDS = (5.0, 10.0, 20.0)
# Site headlines (step 11). central_excl is the page's single model (central beta and
# production, without the uncertain-zone park, uncapped); capped is the method section's one
# comparison (same setup, cap 2000 MW).
HEADLINES = {"central": ("central", "all", "0.011"),
             "central_excl": ("central", "excl_uncertain_zone", "0.011"),
             "capped": ("central", "excl_uncertain_zone", CAP_LABEL)}
# "Built all of X" table (pct = 100 of each refuser variant) under these setups.
BUILT_ALL_SETUPS = {"central": ("central", "0.011"), "capped": ("central", CAP_LABEL)}
# Daily maximum SE4 price (user decision 2026-12-14, step 7e: the page's centrepiece chart).
# One setup only, the hero's "optimistic" model (= HEADLINES["central_excl"]). Statistic: per
# draw, the max of the simulated SE4 price over each local calendar day; then p5/p50/p95 of
# those daily maxima across the K draws (NOT the daily max of per-QH medians).
DAILY_MAX_HEADLINE = "central_excl"
DAILY_MAX_SETUP = HEADLINES[DAILY_MAX_HEADLINE]
# Step 14: the same daily-max statistic for the named sensitivity beta (same setup otherwise),
# so the page can say what 0.016 would give. Only the per-day p50 is kept.
DAILY_MAX_SENS_RULE = "0.016"
DAY_TZ = "Europe/Stockholm"
PCTS = range(0, 101)


def beta_label(b: float) -> str:
    """0.02 -> "0.020", 0.0285 -> "0.0285", 0.04 -> "0.040"."""
    s = f"{b:.4f}"
    return s[:-1] if s.endswith("0") else s


@dataclass
class Park:
    slug: str
    kind: str
    counted: bool
    zone: str
    source: str           # "toml" | "index"
    nameplate_mw: float = float("nan")
    decided_by: str | None = None   # TOML rejection.decided_by (INDEX refused_by fallback)
    grounds: str | None = None


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


# ---- inputs -------------------------------------------------------------------------------
def read_index() -> dict[str, dict]:
    """Main table of INDEX.md: slug -> {kind, counted}. Columns looked up by header."""
    out, hdr = {}, None
    for line in (PARKS_DIR / "INDEX.md").read_text().splitlines():
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if cols[:2] == ["#", "slug"]:
            hdr = cols
            continue
        m = re.match(r"^\|\s*\d+\s*\|\s*`([a-z0-9-]+)`\s*\|", line)
        if not m or hdr is None or len(cols) != len(hdr):
            continue
        r = dict(zip(hdr, cols))
        counted = {"yes": True, "no": False}.get(r.get("counted", "").lower())
        if counted is None:
            sys.exit(f"INDEX.md: {m.group(1)}: counted column is {r.get('counted')!r}")
        ref = r.get("refused by", "").lower()
        decided = next((k for k in ("municipality", "government", "county_board", "court")
                        if ref.startswith(k)), None)
        out[m.group(1)] = {"kind": r["kind"], "counted": counted, "decided_by": decided}
    if not out:
        sys.exit("INDEX.md: no rows parsed")
    return out


def read_parks() -> tuple[list[Park], list[str]]:
    notes: list[str] = []
    index = read_index()
    tomls = {}
    for p in sorted(PARKS_DIR.glob("*.toml")):
        d = tomllib.loads(p.read_text())
        tomls[d.get("slug", p.stem)] = d
    csv = pl.read_csv(PARKS_CSV)
    nameplate = dict(zip(csv["slug"], csv["nameplate_mw"]))
    parks = []
    for slug in sorted(set(index) | set(tomls)):
        if slug in tomls:
            d = tomls[slug]
            p = Park(slug, d["kind"], bool(d.get("overlap", {}).get("counted", True)) and d.get("in_scope", True),
                     d.get("bidding_zone", "SE4"), "toml",
                     decided_by=d.get("rejection", {}).get("decided_by"),
                     grounds=d.get("rejection", {}).get("grounds"))
            t_mw = d.get("capacity", {}).get("nameplate_mw")
            if t_mw is not None and slug in nameplate and abs(t_mw - nameplate[slug]) > 0.01 * t_mw:
                notes.append(f"WARNING {slug}: TOML nameplate {t_mw} MW != production run "
                             f"{nameplate[slug]} MW -> re-run compute-production")
        else:
            p = Park(slug, index[slug]["kind"], index[slug]["counted"], "SE4", "index",
                     decided_by=index[slug]["decided_by"])
        p.nameplate_mw = float(nameplate.get(slug, float("nan")))
        parks.append(p)
    n_t = sum(p.source == "toml" for p in parks)
    notes.append(f"counted flag source: {n_t} parks from TOML "
                 f"({', '.join(p.slug for p in parks if p.source == 'toml')}), "
                 f"{len(parks) - n_t} from INDEX.md")
    return parks, notes


def load_base_wind(df: pl.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Actual SE4 wind per QH of df (sorted ts_utc, has se4_wind_proxy_mw): eSett
    (market-history q4_2026.pqt, nulled on bad days), else Nord Pool prod_wind_mw
    (se4_prodcons.pqt), else the step-5 proxy (only where neither covers, e.g. the last day).
    Returns (MW, source label per QH)."""
    es = pl.read_parquet(ESETT_HISTORY).select("ts_utc", es_mw="se4_wind_mw")
    npw = pl.read_parquet(NP_PRODCONS).select("ts_utc", np_mw="prod_wind_mw")
    j = (df.select("ts_utc", "se4_wind_proxy_mw").join(es, on="ts_utc", how="left")
         .join(npw, on="ts_utc", how="left").sort("ts_utc"))
    if j.height != df.height or not j["ts_utc"].equals(df["ts_utc"]):
        sys.exit("CHECK FAILED: base wind join changed the QH grid")
    src = (j.select(pl.when(pl.col("es_mw").is_not_null()).then(pl.lit("esett"))
                    .when(pl.col("np_mw").is_not_null()).then(pl.lit("nordpool"))
                    .otherwise(pl.lit("proxy")).alias("s"))["s"].to_numpy())
    mw = j.select(pl.coalesce("es_mw", "np_mw", "se4_wind_proxy_mw"))[:, 0].to_numpy().astype(float)
    if not np.isfinite(mw).all() or (mw < -1e-9).any():
        sys.exit("CHECK FAILED: actual SE4 base wind has non-finite or negative values")
    return mw, src


def beta_row(key: tuple[str, str, str]) -> dict:
    """The spread row of data/market/beta_history.csv for (sample, filter, spec)."""
    if not BETA_HISTORY.exists():
        sys.exit(f"{BETA_HISTORY} missing: run `dk-history-beta` (tools/calibrate-headroom)")
    s, f, c = key
    bh = pl.read_csv(BETA_HISTORY)
    if "outcome" in bh.columns:          # step 10 added price-level rows (se3, se4)
        bh = bh.filter(pl.col("outcome") == "spread")
    row = bh.filter((pl.col("sample") == s) & (pl.col("filter") == f) & (pl.col("spec") == c))
    if row.height != 1:
        sys.exit(f"CHECK FAILED: beta_history.csv has {row.height} rows for {key}")
    return row.row(0, named=True)


def beta_history_check() -> str:
    """BETA_CENTRAL must be the rounded central estimate in data/market/beta_history.csv, and the
    named sensitivity BETA_SENSITIVITY the rounded estimate of its own row (step 14)."""
    r = beta_row(BETA_HISTORY_ROW)
    b = r["beta_eur_mwh_per_mw"]
    if abs(b - BETA_CENTRAL) > 0.001:
        sys.exit(f"CHECK FAILED: beta_history central {b:.4f} is not ~{BETA_CENTRAL} (re-decide beta)")
    if sorted(BETAS) != list(BETAS) or BETA_CENTRAL not in BETAS or BETA_SENSITIVITY not in BETAS:
        sys.exit("CHECK FAILED: BETAS must be ascending and contain BETA_CENTRAL and BETA_SENSITIVITY")
    if not r["beta_lo_eur_mwh_per_mw"] < BETA_CENTRAL < r["beta_hi_eur_mwh_per_mw"]:
        sys.exit("CHECK FAILED: BETA_CENTRAL is outside its own CI")
    rs = beta_row(BETA_SENSITIVITY_ROW)
    if abs(rs["beta_eur_mwh_per_mw"] - BETA_SENSITIVITY) > 0.001:
        sys.exit(f"CHECK FAILED: sensitivity beta {rs['beta_eur_mwh_per_mw']:.4f} is not "
                 f"~{BETA_SENSITIVITY}")
    if rs["n_qh"] < r["n_qh"]:
        sys.exit("CHECK FAILED: the c13 sample should be a subset of the spec (c) sample")
    return (f"check ok: BETA_CENTRAL {BETA_CENTRAL} = beta_history.csv {'/'.join(BETA_HISTORY_ROW)} "
            f"{b:.4f} [{r['beta_lo_eur_mwh_per_mw']:.4f}, {r['beta_hi_eur_mwh_per_mw']:.4f}] "
            f"(1-day blocks; 3-day [{r['beta_lo_3day_eur_mwh_per_mw']:.4f}, "
            f"{r['beta_hi_3day_eur_mwh_per_mw']:.4f}]; constrained fit, approximate CI), "
            f"{r['n_qh']} QH / {r['n_days']} days, "
            f"max actual SE4 wind on the sample {r['max_se4_wind_mw']:.0f} MW; sensitivity "
            f"BETA_SENSITIVITY {BETA_SENSITIVITY} = {'/'.join(BETA_SENSITIVITY_ROW)} "
            f"{rs['beta_eur_mwh_per_mw']:.4f} [{rs['beta_lo_eur_mwh_per_mw']:.4f}, "
            f"{rs['beta_hi_eur_mwh_per_mw']:.4f}], {rs['n_qh']} QH / {rs['n_days']} days")


def beta_se3_check() -> str:
    """BETA_SE3_CENTRAL must be the rounded SE3-level estimate (outcome se3) of spec (c) on the
    step-6 sample (BETA_SE3_ROW; the constrained central row has no level outcomes)."""
    s, f, c = BETA_SE3_ROW
    row = pl.read_csv(BETA_HISTORY).filter(
        (pl.col("sample") == s) & (pl.col("filter") == f) & (pl.col("spec") == c)
        & (pl.col("outcome") == "se3"))
    if row.height != 1:
        sys.exit(f"CHECK FAILED: beta_history.csv has {row.height} se3 rows for {BETA_SE3_ROW}")
    r = row.row(0, named=True)
    if abs(r["beta_eur_mwh_per_mw"] - BETA_SE3_CENTRAL) > 0.001:
        sys.exit(f"CHECK FAILED: beta_se3 {r['beta_eur_mwh_per_mw']:.4f} is not ~{BETA_SE3_CENTRAL}")
    return (f"check ok: BETA_SE3_CENTRAL {BETA_SE3_CENTRAL} = beta_history.csv "
            f"{'/'.join(BETA_SE3_ROW)}/se3 {r['beta_eur_mwh_per_mw']:.4f} "
            f"[{r['beta_lo_eur_mwh_per_mw']:.4f}, {r['beta_hi_eur_mwh_per_mw']:.4f}]")


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


def git_head() -> str:
    try:
        h = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
                           capture_output=True, text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--",
                                "data/market", "data/wind-parks", "data/vetoed-production.pqt",
                                "tools/simulate-parks-built"],
                               capture_output=True, text=True, check=True).stdout.strip()
        return h + (" (inputs/tool uncommitted or modified)" if dirty else "")
    except Exception:  # noqa: BLE001
        return "unknown"


# ---- the rule -----------------------------------------------------------------------------
def reduction(spread: np.ndarray, added: np.ndarray, beta: float) -> np.ndarray:
    """EUR/MWh taken off SE4: min(max(spread,0), beta*added). Subtracting from price_se4
    (rather than computing se3 + spread_new) makes added = 0 reproduce price_se4 bit-exactly.
    Where spread <= 0 (SE4 at/below SE3) nothing changes."""
    return np.minimum(np.maximum(spread, 0.0), beta * added)


def build_orders(n: int, rng: np.random.Generator) -> np.ndarray:
    """K random permutations of the n parks ("build orders"). The subset for pct is the first
    m parks of each order, so every pct sees K uniform random m-subsets, and the subsets are
    nested across pct (common random numbers): each draw is monotone in pct and the slider
    curve has no sampling jitter between adjacent pcts."""
    return np.argsort(rng.random((K, n)), axis=1)


def subset_matrix(orders: np.ndarray, m: int) -> np.ndarray:
    """K x n 0/1 matrix of the first m parks of each order."""
    s = np.zeros(orders.shape)
    np.put_along_axis(s, orders[:, :m], 1.0, axis=1)
    return s


def q(x: np.ndarray, p: float) -> float:
    return float(np.quantile(x, p))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--thresholds", default=",".join(f"{t:g}" for t in DEFAULT_THRESHOLDS),
                    help="expensive-spread thresholds (EUR/MWh) for the central production "
                         f"case sensitivity; must include {EXPENSIVE_SPREAD_EUR_MWH:g}")
    args = ap.parse_args()
    thresholds_central = tuple(sorted({float(x) for x in args.thresholds.split(",")}
                                      | {EXPENSIVE_SPREAD_EUR_MWH}))
    t0 = time.time()
    parks, notes = read_parks()
    prod = pl.read_parquet(PRODUCTION)
    prod_meta = pq.read_schema(PRODUCTION).metadata or {}
    provisional = prod_meta.get(b"provisional", b"false").decode() == "true"
    have_prod = set(prod["slug"].unique())

    in_scope = []
    for p in parks:
        if not p.counted:
            continue
        if p.zone != "SE4":
            notes.append(f"dropped {p.slug}: bidding_zone = {p.zone} in TOML")
        elif p.slug not in have_prod:
            notes.append(f"dropped {p.slug}: counted but no production in vetoed-production.pqt")
        elif not np.isfinite(p.nameplate_mw):
            notes.append(f"dropped {p.slug}: no nameplate in vetoed-production-parks.csv")
        else:
            in_scope.append(p)
    for s in UNCERTAIN_ZONE:
        if s not in {p.slug for p in in_scope}:
            notes.append(f"note: uncertain-zone park {s} is not in the counted set")
    for n_ in notes:
        log(n_)

    slugs = [p.slug for p in in_scope]
    wide = (prod.filter(pl.col("slug").is_in(slugs))
            .pivot(on="slug", index="ts_utc", values="production_mw"))
    mkt = (pl.read_parquet(PRICES).select("ts_utc", "price_se2_eur_mwh", "price_se3_eur_mwh",
                                          "price_se4_eur_mwh")
           .join(pl.read_parquet(HEADROOM_ALT).select("ts_utc", "headroom_alt_to_10_mw",
                                                      "se4_wind_proxy_mw",
                                                      "price_se4_minus_se3_eur_mwh"),
                 on="ts_utc", how="left")
           .join(pl.read_parquet(HEADROOM_STEP5).select("ts_utc", "headroom_mw"),
                 on="ts_utc", how="left"))
    df = mkt.join(wide, on="ts_utc", how="inner").drop_nulls().sort("ts_utc")
    n_dropped = mkt.height - df.height
    if df.height == 0:
        sys.exit("no QH with both market and production data")
    ts = df["ts_utc"]
    se3 = df["price_se3_eur_mwh"].to_numpy().astype(float)
    se4 = df["price_se4_eur_mwh"].to_numpy().astype(float)
    se2 = df["price_se2_eur_mwh"].to_numpy().astype(float)
    # step 10: room for SE3 to fall before it reaches SE2 (0 where SE3 is already at/below SE2)
    se3_room = np.maximum(0.0, se3 - se2)
    spread = se4 - se3
    if not np.allclose(spread, df["price_se4_minus_se3_eur_mwh"].to_numpy(), atol=1e-6):
        sys.exit("headroom_alt spread does not match prices.pqt")
    h10 = df["headroom_alt_to_10_mw"].to_numpy().astype(float)
    proxy = df["se4_wind_proxy_mw"].to_numpy().astype(float)
    base_wind, base_src = load_base_wind(df)          # actual SE4 wind (step 11, review-8 M4)
    beta_note = beta_history_check()
    log(beta_note)
    se3_note = beta_se3_check()
    log(se3_note)
    h5 = df["headroom_mw"].to_numpy().astype(float)
    P_all = np.vstack([df[s].to_numpy().astype(float) for s in slugs])   # parks x T
    T = len(ts)
    expensive0 = spread > EXPENSIVE_SPREAD_EUR_MWH
    n_exp0 = int(expensive0.sum())
    log(f"period {ts[0]} .. {ts[-1]}: {T} QH ({n_dropped} market QH without production), "
        f"{n_exp0} expensive; {len(in_scope)} counted parks")
    # local calendar days (ts is sorted): index of each day's first QH, for maximum.reduceat
    day_local = ts.dt.convert_time_zone(DAY_TZ).dt.date().to_list()
    day_starts = np.array([0] + [i for i in range(1, T) if day_local[i] != day_local[i - 1]])
    days = [day_local[i] for i in day_starts]
    if len(set(days)) != len(days):
        sys.exit("CHECK FAILED: local days are not contiguous in ts order")
    day_n_qh = np.diff(np.append(day_starts, T))
    if not set(day_n_qh.tolist()) <= {92, 96, 100}:
        bad = [(str(days[i]), int(n)) for i, n in enumerate(day_n_qh) if n not in (92, 96, 100)]
        sys.exit(f"CHECK FAILED: partial local days in the period {bad}; the daily max needs "
                 "whole days (trim the period or drop the edge days)")
    actual_dmax_se4 = np.maximum.reduceat(se4, day_starts)
    actual_dmax_se3 = np.maximum.reduceat(se3, day_starts)
    daily: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}   # pct -> (p5, p50, p95)
    daily_sens: dict[int, np.ndarray] = {}     # step 14: pct -> p50 per day, beta DAILY_MAX_SENS_RULE
    se3m_rows: list[dict] = []                 # step 10: se3_moves.csv
    se3m_daily: dict[int, tuple] = {}          # step 10: pct -> (se4 p5/p50/p95, se3 p5/p50/p95)
    se3m_stats = {"max_se4_above_spread_only": -np.inf, "n_se3_floor_binds": 0,
                  "max_spread_diff": 0.0, "n_cells": 0}
    daily_notes: list[str] = []

    OUT.mkdir(parents=True, exist_ok=True)
    rows = []                       # summary
    pct_frames: dict[int, list[pl.DataFrame]] = {pct: [] for pct in PCTS}
    var_info = {}
    n_exp = {thr: int((spread > thr).sum()) for thr in thresholds_central}
    rooms = {lbl: np.maximum(0.0, lvl - base_wind) for lbl, lvl in CAP_LEVELS.items()}
    for vi, variant in enumerate(VARIANTS):
        if variant in REFUSER_VARIANTS:
            idx = [i for i, p in enumerate(in_scope)
                   if p.decided_by in REFUSER_VARIANTS[variant]]
        elif variant in REFUSER_VARIANTS_EXCL:
            idx = [i for i, p in enumerate(in_scope)
                   if p.decided_by in REFUSER_VARIANTS[REFUSER_VARIANTS_EXCL[variant]]
                   and p.slug not in UNCERTAIN_ZONE]
        else:
            idx = [i for i, p in enumerate(in_scope)
                   if variant == "all" or p.slug not in UNCERTAIN_ZONE]
        mw = np.array([in_scope[i].nameplate_mw for i in idx])
        kinds = [in_scope[i].kind for i in idx]
        n = len(idx)
        if n == 0:
            sys.exit(f"variant {variant} has no parks")
        var_info[variant] = {"n_parks": n, "total_gw": float(mw.sum() / 1000),
                             "slugs": [in_scope[i].slug for i in idx],
                             "n_offshore": kinds.count("offshore"),
                             "decided_by": list(REFUSER_VARIANTS.get(
                                 REFUSER_VARIANTS_EXCL.get(variant, variant), ())),
                             "grounds": {g: sum(in_scope[i].grounds == g for i in idx)
                                         for g in sorted({str(in_scope[i].grounds) for i in idx})}}
        # same build orders for every production case (common random numbers)
        orders = build_orders(n, np.random.default_rng([SEED, vi]))
        for case, mult in PRODUCTION_CASES.items():
            P = P_all[idx] * np.array([mult[k] for k in kinds])[:, None]
            thresholds = thresholds_central if case == "central" else (EXPENSIVE_SPREAD_EUR_MWH,)
            caps = (CAP_LEVELS if (case, variant) in CAP_SENS_FOR
                    else {CAP_LABEL: OBSERVED_SE4_WIND_MAX_MW})
            # binary cross-checks: central case of the main variants only (not on the page)
            binary = case == "central" and variant in MAIN_VARIANTS
            file_rules = PCT_FILE_RULES.get((case, variant), ())
            dm_rule = DAILY_MAX_SETUP[2] if (case, variant) == DAILY_MAX_SETUP[:2] else None
            dm_sens = DAILY_MAX_SENS_RULE if dm_rule else None
            dm_cache: dict[int, tuple] = {}
            dms_cache: dict[int, np.ndarray] = {}
            dm_prev = None
            se3m = (case, variant) in SE3_MOVES_FOR
            se3m_cache: dict[int, list[dict]] = {}
            se3m_dcache: dict[int, tuple] = {}
            se3m_prev: dict[str, tuple] = {}
            # Results depend on pct only through m; several pct share an m (all pct for small
            # refuser groups), so compute once per m.
            cache: dict[int, tuple[list[dict], list[pl.DataFrame]]] = {}
            for pct in PCTS:
                m = int(np.floor(pct / 100 * n + 0.5))            # round half up
                if m in cache:
                    m_rows, m_frames = cache[m]
                    rows.extend(r_ | {"pct": pct} for r_ in m_rows)
                    pct_frames[pct].extend(m_frames)
                    if dm_rule:
                        daily[pct] = dm_cache[m]
                        daily_sens[pct] = dms_cache[m]
                    if se3m:
                        se3m_rows.extend(r_ | {"pct": pct} for r_ in se3m_cache[m])
                        if dm_rule:
                            se3m_daily[pct] = se3m_dcache[m]
                    continue
                m_rows, m_frames = [], []
                S = subset_matrix(orders, m)
                A = S @ P                                          # draws x T, MW
                gw = S @ mw / 1000
                base = {"production_case": case, "variant": variant, "pct": pct,
                        "n_parks": m, "n_counted": n,
                        "mean_counted_gw": float(gw.mean()), "counted_gw_p5": q(gw, .05),
                        "counted_gw_p95": q(gw, .95), "mean_added_mw": float(A.mean()),
                        "share_qh_beyond_observed":
                            float((A > OBSERVED_SE4_WIND_MAX_MW).mean()),
                        "share_qh_total_beyond_observed":
                            float((A + base_wind > OBSERVED_SE4_WIND_MAX_MW).mean())}
                added_median = None

                def summarise(label: str, price_new: np.ndarray, thrs) -> None:
                    sp_new = price_new - se3
                    mp = price_new.mean(axis=1)
                    for thr in thrs:
                        removed = 1.0 - (sp_new > thr).sum(axis=1) / n_exp[thr]
                        m_rows.append(base | {
                            "beta": label, "expensive_threshold_eur_mwh": thr,
                            "n_expensive_before": n_exp[thr],
                            "share_expensive_qh_removed": float(removed.mean()),
                            "share_expensive_qh_removed_median": float(np.median(removed)),
                            "share_expensive_qh_removed_p5": q(removed, .05),
                            "share_expensive_qh_removed_p95": q(removed, .95),
                            "mean_price_se4": float(mp.mean()),
                            "mean_price_se4_median": float(np.median(mp)),
                            "mean_price_se4_p5": q(mp, .05), "mean_price_se4_p95": q(mp, .95),
                            "mean_spread": float(sp_new.mean())})

                betas = BETAS + ((PREV_BETA,) if binary else ())
                partial = [(beta_label(b), lambda b=b: se4 - reduction(spread, A, b))
                           for b in betas]
                partial += [(lbl, lambda lbl=lbl: se4 - reduction(
                    spread, np.minimum(A, rooms[lbl]), CAP_BETA)) for lbl in caps]
                for label, fn in partial:
                    price_new = fn()
                    summarise(label, price_new, thresholds)
                    if label == dm_rule:
                        # per draw: max over each local day; then quantiles across draws
                        dm = np.maximum.reduceat(price_new, day_starts, axis=1)   # K x days
                        if m == 0 and not np.array_equal(dm, np.broadcast_to(actual_dmax_se4, dm.shape)):
                            sys.exit("CHECK FAILED: daily max at pct=0 is not the actual daily max")
                        if dm_prev is not None and (dm > dm_prev).any():
                            sys.exit(f"CHECK FAILED: a draw's daily max rises from one subset "
                                     f"size to the next (m={m})")
                        dm_prev = dm
                        dm_cache[m] = tuple(np.quantile(dm, [0.05, 0.5, 0.95], axis=0))
                        daily[pct] = dm_cache[m]
                    if label == dm_sens:
                        dms_cache[m] = np.quantile(np.maximum.reduceat(price_new, day_starts, axis=1),
                                                   0.5, axis=0)
                        daily_sens[pct] = dms_cache[m]
                    if label not in file_rules:
                        continue
                    if added_median is None:
                        added_median = np.median(A, axis=0)
                    m_frames.append(pl.DataFrame({
                        "production_case": case, "variant": variant, "ts_utc": ts,
                        "beta": label,
                        "price_se4_min_eur_mwh": price_new.min(axis=0),
                        "price_se4_median_eur_mwh": np.median(price_new, axis=0),
                        "price_se4_mean_eur_mwh": price_new.mean(axis=0),
                        "price_se4_max_eur_mwh": price_new.max(axis=0),
                        "share_draws_expensive": ((price_new - se3) > EXPENSIVE_SPREAD_EUR_MWH)
                        .mean(axis=0),
                        "added_mw_median": added_median}))
                if binary:
                    # SE4 gets the SE3 price once added >= headroom. binary uses
                    # headroom_alt_to_10_mw, so only the 10 EUR threshold is meaningful.
                    summarise("binary", np.where(expensive0 & (A >= h10), se3, se4),
                              (EXPENSIVE_SPREAD_EUR_MWH,))
                    summarise("binary_step5", np.where((h5 > 0) & (A >= h5), se3, se4),
                              thresholds)
                if se3m:
                    # step 10: spread-only (beta central) vs the se3 rules, same draws
                    p_only = se4 - reduction(spread, A, BETA_CENTRAL)
                    se3_b = np.broadcast_to(se3, A.shape)
                    # MW that close the spread first (after_close rule); inf-safe: spread+ / beta
                    a_res = np.maximum(0.0, A - np.maximum(spread, 0.0) / BETA_CENTRAL)
                    pos = spread > 0
                    m_se3: list[dict] = []
                    dm_m: dict[str, tuple] = {}
                    for rule, b3, mode in SE3_RULES:
                        if b3 == 0.0:
                            p4, p3 = p_only, se3_b
                        else:
                            a3 = A if mode == "from_first" else a_res
                            d3 = np.minimum(b3 * a3, se3_room)            # SE3 drop, >= 0
                            p3 = se3 - d3
                            p4 = p_only - d3
                            if rule == SE3_MOVES_LABEL:
                                se3m_stats["n_se3_floor_binds"] += int((b3 * a3 > se3_room).sum())
                                se3m_stats["n_cells"] += A.size
                            se3m_stats["max_se4_above_spread_only"] = max(
                                se3m_stats["max_se4_above_spread_only"], float((p4 - p_only).max()))
                            se3m_stats["max_spread_diff"] = max(se3m_stats["max_spread_diff"], float(
                                np.abs((p4 - p3) - (p_only - se3)).max()))
                            if ((p4[:, pos] < p3[:, pos] - 1e-9).any()
                                    or (p3 < np.minimum(se2, se3) - 1e-9).any()):
                                sys.exit(f"CHECK FAILED: {rule} breaks SE4 >= SE3_new >= min(SE2, SE3)")
                            if m == 0 and not np.array_equal(p4, np.broadcast_to(se4, p4.shape)):
                                sys.exit(f"CHECK FAILED: {rule} at pct=0 is not the actual SE4 price")
                        mp4, mp3 = p4.mean(axis=1), p3.mean(axis=1)
                        dm4 = np.maximum.reduceat(p4, day_starts, axis=1)
                        dm3 = np.maximum.reduceat(p3, day_starts, axis=1)
                        if b3 != 0.0:
                            if (dm4 > dm_m[SPREAD_ONLY_LABEL][0] + 1e-9).any():
                                sys.exit(f"CHECK FAILED: {rule} daily max above spread-only")
                            prev = se3m_prev.get(rule)
                            if prev is not None and ((dm4 > prev[0] + 1e-9).any()
                                                     or (dm3 > prev[1] + 1e-9).any()):
                                sys.exit(f"CHECK FAILED: {rule} daily max rises with subset size (m={m})")
                            se3m_prev[rule] = (dm4, dm3)
                        dm_m[rule] = (dm4, dm3)
                        q4 = np.quantile(dm4, [0.05, 0.5, 0.95], axis=0)
                        q3 = np.quantile(dm3, [0.05, 0.5, 0.95], axis=0)
                        exp_ = ((p4 - p3) > EXPENSIVE_SPREAD_EUR_MWH).sum(axis=1)
                        m_se3.append({
                            "production_case": case, "variant": variant, "pct": pct,
                            "rule": rule, "n_parks": m, "beta_spread": BETA_CENTRAL,
                            "beta_se3": b3, "se3_mode": mode,
                            "mean_added_mw": float(A.mean()),
                            "mean_price_se4": float(mp4.mean()),
                            "mean_price_se4_median": float(np.median(mp4)),
                            "mean_price_se4_p5": q(mp4, .05), "mean_price_se4_p95": q(mp4, .95),
                            "mean_price_se3": float(mp3.mean()),
                            "mean_price_se3_median": float(np.median(mp3)),
                            # mean over days of the per-day p50 (across draws) of the daily max:
                            # the page's statistic (step 7e)
                            "mean_daily_max_se4_p50": float(q4[1].mean()),
                            "mean_daily_max_se3_p50": float(q3[1].mean()),
                            "share_expensive_qh_removed": float((1.0 - exp_ / n_exp0).mean())})
                        if b3 != 0.0 and dm_rule:
                            se3m_dcache.setdefault(m, {})[rule] = (*q4, *q3)
                    if dm_rule:
                        se3m_daily[pct] = se3m_dcache[m]
                    se3m_cache[m] = m_se3
                    se3m_rows.extend(m_se3)
                cache[m] = (m_rows, m_frames)
                rows.extend(m_rows)
                pct_frames[pct].extend(m_frames)
            log(f"{variant} / {case}: done, {len(cache)} distinct subset sizes "
                f"({time.time() - t0:.0f} s)")
    partition_note = check_partition(in_scope, var_info)
    daily_notes = check_daily(daily, actual_dmax_se4, actual_dmax_se3, days, daily_sens)
    dm_meta = {b"provisional": str(provisional).lower().encode(),
               b"made_by": b"tools/simulate-parks-built", b"readme": b"data/sim/README.md"}
    write_daily_max(daily, days, day_n_qh, actual_dmax_se4, actual_dmax_se3, dm_meta)
    se3_notes = write_se3_moves(se3m_rows, se3m_daily, se3m_stats, days, day_n_qh,
                                actual_dmax_se4, actual_dmax_se3, dm_meta, se2, se3, se3_note)

    meta = {b"provisional": str(provisional).lower().encode(),
            b"made_by": b"tools/simulate-parks-built", b"readme": b"data/sim/README.md"}
    for pct, frames in pct_frames.items():
        # round to Nord Pool precision (0.01 EUR) and 1 MW: exact-enough and compresses well
        t = (pl.concat(frames).with_columns(
            pl.col("^price_se4_.*$").round(2).cast(pl.Float32),
            pl.col("share_draws_expensive").cast(pl.Float32),
            pl.col("added_mw_median").round(0).cast(pl.Float32)).to_arrow())
        pq.write_table(t.replace_schema_metadata(meta), OUT / f"pct_{pct:03d}.pqt",
                       compression="zstd")
    summary = pl.DataFrame(rows).select(
        "production_case", "variant", "expensive_threshold_eur_mwh", "pct", "beta",
        "n_expensive_before", "n_parks", "n_counted", "mean_counted_gw", "counted_gw_p5",
        "counted_gw_p95", "share_expensive_qh_removed", "share_expensive_qh_removed_median",
        "share_expensive_qh_removed_p5",
        "share_expensive_qh_removed_p95", "mean_price_se4", "mean_price_se4_median",
        "mean_price_se4_p5",
        "mean_price_se4_p95", "mean_spread", "mean_added_mw", "share_qh_beyond_observed",
        "share_qh_total_beyond_observed")
    pq.write_table(summary.to_arrow().replace_schema_metadata(meta), OUT / "summary.pqt")
    summary.with_columns(pl.col(pl.Float64).round(5)).write_csv(OUT / "summary.csv")

    baseline = {"n_qh": T, "n_expensive": n_exp0, "share_expensive": n_exp0 / T,
                "mean_price_se4": float(se4.mean()), "mean_price_se3": float(se3.mean()),
                "mean_spread": float(spread.mean()),
                "n_expensive_by_threshold": {f"{t:g}": n for t, n in n_exp.items()},
                "share_qh_base_beyond_observed": float((base_wind > OBSERVED_SE4_WIND_MAX_MW).mean()),
                "mean_base_wind_mw": float(base_wind.mean()), "max_base_wind_mw": float(base_wind.max()),
                "p99_base_wind_mw": float(np.quantile(base_wind, 0.99)),
                "n_qh_base_wind_by_source": {s_: int((base_src == s_).sum())
                                             for s_ in ("esett", "nordpool", "proxy")},
                "days_base_wind_nordpool": sorted({str(day_local[i]) for i in
                                                   np.flatnonzero(base_src == "nordpool")}),
                "days_base_wind_proxy": sorted({str(day_local[i]) for i in
                                                np.flatnonzero(base_src == "proxy")}),
                "mean_proxy_mw": float(proxy.mean()), "max_proxy_mw": float(proxy.max()),
                "p99_proxy_mw": float(np.quantile(proxy, 0.99)),
                "period_start_utc": str(ts[0]), "period_end_utc": str(ts[-1] + dt.timedelta(minutes=15))}
    checks = ([beta_note, partition_note] + sanity_checks(summary, pct_frames[0], se4)
              + daily_notes + se3_notes)
    for c in checks:
        log(c)
    daily_site = daily_site_block(daily, days, day_n_qh, actual_dmax_se4, actual_dmax_se3, daily_sens)
    write_site_json(summary, baseline, var_info, provisional, thresholds_central, daily_site)
    runtime = time.time() - t0
    write_readme(summary, baseline, var_info, notes, checks, provisional, n_dropped, runtime,
                 thresholds_central, daily_site, se3m_rows)
    log(f"wrote {OUT} in {runtime:.0f} s")


# ---- checks -------------------------------------------------------------------------------
def check_partition(in_scope: list[Park], var_info: dict) -> str:
    """The refuser variants must split the counted set (variant all) exactly once."""
    allset = set(var_info["all"]["slugs"])
    seen: dict[str, str] = {}
    for v in REFUSER_VARIANTS:
        for s_ in var_info[v]["slugs"]:
            if s_ in seen:
                sys.exit(f"CHECK FAILED: {s_} is in refuser variants {seen[s_]} and {v}")
            seen[s_] = v
    if set(seen) != allset:
        missing = sorted(allset - set(seen))
        extra = sorted(set(seen) - allset)
        sys.exit(f"CHECK FAILED: refuser variants do not partition the counted set "
                 f"(missing {missing}, decided_by "
                 f"{[p.decided_by for p in in_scope if p.slug in missing]}; extra {extra})")
    gw = sum(var_info[v]["total_gw"] for v in REFUSER_VARIANTS)
    if abs(gw - var_info["all"]["total_gw"]) > 1e-9:
        sys.exit("CHECK FAILED: refuser variants' GW do not add up to variant all")
    # without the uncertain-zone parks: the *_excl variants replace their parent groups
    excl_groups = [v for v in REFUSER_VARIANTS if v not in REFUSER_VARIANTS_EXCL.values()] \
        + list(REFUSER_VARIANTS_EXCL)
    ex = [s_ for v in excl_groups for s_ in var_info[v]["slugs"]]
    if sorted(ex) != sorted(var_info["excl_uncertain_zone"]["slugs"]):
        sys.exit(f"CHECK FAILED: {excl_groups} do not partition excl_uncertain_zone")
    return ("check ok: refuser variants partition the counted set ("
            + ", ".join(f"{v} {var_info[v]['n_parks']}" for v in REFUSER_VARIANTS)
            + f" = {len(allset)} parks, {var_info['all']['total_gw']:.2f} GW); "
            + ", ".join(f"{v} {var_info[v]['n_parks']}" for v in excl_groups)
            + f" partition excl_uncertain_zone ({len(ex)} parks)")


def sanity_checks(summary: pl.DataFrame, pct0: list[pl.DataFrame], se4: np.ndarray) -> list[str]:
    out = []
    if not pct0:
        sys.exit("CHECK FAILED: no pct files configured")
    for f in pct0:                    # float64, before rounding for the files
        for c in ("min", "median", "max"):
            if not np.array_equal(f[f"price_se4_{c}_eur_mwh"].to_numpy(), se4):
                sys.exit(f"CHECK FAILED: pct=0 does not reproduce price_se4 ({c})")
        if np.abs(f["price_se4_mean_eur_mwh"].to_numpy() - se4).max() > 1e-9:
            sys.exit("CHECK FAILED: pct=0 does not reproduce price_se4 (mean)")
    z = summary.filter(pl.col("pct") == 0)
    if (z["share_expensive_qh_removed"].abs().max() != 0
            or (z["mean_price_se4"] - se4.mean()).abs().max() > 1e-9):
        sys.exit("CHECK FAILED: pct=0 summary is not the baseline")
    out.append("check ok: pct=0 reproduces actual SE4 prices exactly (min/median/max bit-exact, "
               "mean to 1e-9; all cases, variants, betas, binary rules, thresholds)")

    keys = ["production_case", "variant", "expensive_threshold_eur_mwh", "beta"]
    worst = 0.0
    for _, g in summary.group_by(keys, maintain_order=True):
        s = g.sort("pct")["share_expensive_qh_removed"].to_numpy()
        worst = max(worst, float(np.max(s[:-1] - s[1:], initial=0.0)))
    if worst > 1e-12:
        sys.exit(f"CHECK FAILED: share removed drops by {worst:.4f} between adjacent pct")
    out.append("check ok: share removed (mean) is non-decreasing in pct for every case/variant/"
               "threshold/rule; with nested subsets this holds per draw, not only in expectation")

    groups = sorted(summary.group_by(keys[:3], maintain_order=True),
                    key=lambda kg: (VARIANTS.index(kg[0][1]), list(PRODUCTION_CASES).index(kg[0][0]),
                                    kg[0][2]))
    caps_sorted = sorted(CAP_LEVELS, key=CAP_LEVELS.get)
    n_cap_bind = 0
    for (case, v, thr), g in groups:
        w = g.pivot(on="beta", index="pct", values="share_expensive_qh_removed").sort("pct")
        mp = g.pivot(on="beta", index="pct", values="mean_price_se4").sort("pct")
        mpm = g.pivot(on="beta", index="pct", values="mean_price_se4_median").sort("pct")
        labels = [beta_label(b) for b in sorted(BETAS + (PREV_BETA,))
                  if beta_label(b) in w.columns]
        if [x for x in labels if x != beta_label(PREV_BETA)] != [beta_label(b) for b in BETAS]:
            sys.exit(f"CHECK FAILED: missing beta rules ({case}, {v}, {thr}): {labels}")
        for lo, hi in zip(labels, labels[1:]):
            if ((w[lo] > w[hi] + 1e-12).any() or (mp[lo] < mp[hi] - 1e-9).any()
                    or (mpm[lo] < mpm[hi] - 1e-9).any()):
                sys.exit(f"CHECK FAILED: beta ordering {lo} vs {hi} ({case}, {v}, {thr})")
        if "binary" in w.columns:
            d = (w["binary"] - w[beta_label(PREV_BETA)]).abs().max()
            out.append(f"check ok ({case}, {v}): beta ordering holds at every pct; "
                       f"binary(headroom_alt_to_10) vs beta {beta_label(PREV_BETA)} (previous "
                       f"estimate) share removed max |diff| = {d:.4f}")
        present = [c for c in caps_sorted if c in w.columns]
        if CAP_LABEL not in present:
            sys.exit(f"CHECK FAILED: {CAP_LABEL} missing ({case}, {v}, {thr})")
        # caps ordered by level; the highest cap never beats the uncapped rule at the same beta
        for lo, hi in zip(present, present[1:] + [beta_label(CAP_BETA)]):
            if ((w[lo] > w[hi] + 1e-12).any() or (mp[lo] < mp[hi] - 1e-9).any()
                    or (mpm[lo] < mpm[hi] - 1e-9).any()):
                sys.exit(f"CHECK FAILED: cap ordering {lo} vs {hi} ({case}, {v}, {thr})")
        n_cap_bind += int((w[CAP_LABEL] < w[beta_label(CAP_BETA)] - 1e-12).sum())
    if n_cap_bind == 0:
        sys.exit("CHECK FAILED: the cap never binds (cap rule identical to uncapped everywhere)")
    out.append("check ok: beta ordering (share removed up, mean price and its median down) at "
               f"every threshold over {', '.join(beta_label(b) for b in BETAS)} (+{beta_label(PREV_BETA)} "
               "where run); capped rules ordered by cap level and never beat the uncapped beta "
               f"{beta_label(CAP_BETA)} (the cap binds in {n_cap_bind} (group, pct) cells)")
    t10 = summary.filter((pl.col("expensive_threshold_eur_mwh") == EXPENSIVE_SPREAD_EUR_MWH)
                         & pl.col("beta").is_in([beta_label(b) for b in BETAS] + [CAP_LABEL]))
    cw = t10.pivot(on="production_case", index=["variant", "beta", "pct"],
                   values="share_expensive_qh_removed")
    if ((cw["low"] > cw["central"] + 1e-12) | (cw["central"] > cw["high"] + 1e-12)).any():
        sys.exit("CHECK FAILED: production-case ordering low <= central <= high")
    out.append("check ok: production-case ordering low <= central <= high at every pct/rule")
    p100 = summary.filter(pl.col("pct") == 100)
    if ((p100["share_expensive_qh_removed_p95"] - p100["share_expensive_qh_removed_p5"]).abs().max()
            > 1e-12):
        sys.exit("CHECK FAILED: pct=100 draws differ")
    out.append("check ok: pct=100 has a single subset (p5 == p95)")
    if (summary["share_qh_total_beyond_observed"] < summary["share_qh_beyond_observed"] - 1e-12).any():
        sys.exit("CHECK FAILED: base + added beyond observed is rarer than added alone")
    out.append("check ok: share_qh_total_beyond_observed (actual base wind + added) >= "
               "share_qh_beyond_observed (added alone) everywhere")
    return out


def check_daily(daily: dict, actual_se4: np.ndarray, actual_se3: np.ndarray, days: list,
                daily_sens: dict) -> list[str]:
    """Daily-max output: complete, pct=0 is the actual daily max, p50 non-increasing in pct.
    The per-draw monotonicity (nested subsets) is checked inside the main loop."""
    if sorted(daily) != list(PCTS):
        sys.exit(f"CHECK FAILED: daily max missing for pct {sorted(set(PCTS) - set(daily))}")
    for i, nm in enumerate(("p5", "p50", "p95")):
        if not np.array_equal(daily[0][i], actual_se4):
            sys.exit(f"CHECK FAILED: daily max {nm} at pct=0 is not the actual daily max")
    p50 = np.vstack([daily[p][1] for p in PCTS])
    if (np.diff(p50, axis=0) > 0).any():
        sys.exit("CHECK FAILED: daily max p50 rises with pct")
    for p in PCTS:
        if not ((daily[p][0] <= daily[p][1]) & (daily[p][1] <= daily[p][2])).all():
            sys.exit(f"CHECK FAILED: daily max p5 <= p50 <= p95 fails at pct={p}")
    # step 14: the sensitivity beta is larger than the central one, so (reduction monotone in
    # beta, same draws) its per-draw daily max and hence its p50 can only be lower or equal
    if sorted(daily_sens) != list(PCTS):
        sys.exit("CHECK FAILED: sensitivity daily max missing for some pct")
    if DAILY_MAX_SENS_RULE != beta_label(BETA_SENSITIVITY) or BETA_SENSITIVITY <= BETA_CENTRAL:
        sys.exit("CHECK FAILED: DAILY_MAX_SENS_RULE must be BETA_SENSITIVITY, above BETA_CENTRAL")
    ps = np.vstack([daily_sens[p] for p in PCTS])
    if not np.array_equal(ps[0], actual_se4) or (ps > p50 + 1e-9).any() or (np.diff(ps, axis=0) > 0).any():
        sys.exit("CHECK FAILED: sensitivity daily max p50 is not <= the central one, or rises with "
                 "pct, or pct=0 is not the actual")
    below = p50 < actual_se3[None, :] - 1e-9
    days_below = np.flatnonzero(below.any(axis=0))
    already = np.flatnonzero(actual_se4 < actual_se3)
    c, v, b = DAILY_MAX_SETUP
    return [f"check ok ({c}, {v}, {b}): daily max at pct=0 equals the actual SE4 daily max "
            f"bit-exactly (every draw, p5/p50/p95); each draw's daily max is non-increasing "
            f"from one subset size to the next (nested subsets), so p50 is non-increasing in pct",
            f"note: the real SE4 daily max is below the real SE3 daily max on {len(already)} of "
            f"{len(days)} days ({', '.join(str(days[i]) for i in already)}); the bars (p50) are below "
            f"the SE3 daily max on exactly {len(days_below)} days "
            f"({', '.join(str(days[i]) for i in days_below)}), "
            f"{int(below.sum())} of {p50.size} (pct, day) cells. The model only closes a positive "
            f"spread per QH, so it never pushes a day below the SE3 line by itself",
            f"check ok: daily max p50 with the sensitivity beta {DAILY_MAX_SENS_RULE} (same draws) "
            f"is <= the central {beta_label(BETA_CENTRAL)} one in every (pct, day), equal to the actual "
            f"at pct=0 and non-increasing in pct; mean over days at 50 %: "
            f"{ps[50].mean():.1f} vs {p50[50].mean():.1f} €/MWh"]


def daily_site_block(daily, days, day_n_qh, actual_se4, actual_se3, daily_sens) -> dict:
    c, v, b = DAILY_MAX_SETUP

    def r2(xs):
        return [round(float(x), 2) for x in xs]
    return {"headline": DAILY_MAX_HEADLINE, "production_case": c, "variant": v, "rule": b,
            "tz": DAY_TZ,
            "statistic": "per draw: max of simulated SE4 price over the local day; then "
                         "p5/p50/p95 across draws (not the daily max of per-QH medians)",
            "days": [d.isoformat() for d in days], "n_qh": [int(n) for n in day_n_qh],
            "actual_se4": r2(actual_se4), "actual_se3": r2(actual_se3),
            "p5": [r2(daily[p][0]) for p in PCTS], "p50": [r2(daily[p][1]) for p in PCTS],
            "p95": [r2(daily[p][2]) for p in PCTS],
            # step 14: the same statistic (p50 only) with the named sensitivity beta
            "sensitivity": {"rule": DAILY_MAX_SENS_RULE, "p50": [r2(daily_sens[p]) for p in PCTS]}}


def write_daily_max(daily, days, day_n_qh, actual_se4, actual_se3, meta) -> None:
    c, v, b = DAILY_MAX_SETUP
    frames = [pl.DataFrame({
        "production_case": c, "variant": v, "beta": b, "pct": pct,
        "day_local": days, "n_qh": day_n_qh.astype(np.int32),
        "price_se4_actual_max_eur_mwh": actual_se4, "price_se3_actual_max_eur_mwh": actual_se3,
        "price_se4_max_p5_eur_mwh": daily[pct][0], "price_se4_max_p50_eur_mwh": daily[pct][1],
        "price_se4_max_p95_eur_mwh": daily[pct][2]}) for pct in PCTS]
    t = pl.concat(frames).with_columns(pl.col("pct").cast(pl.Int16)).to_arrow()
    pq.write_table(t.replace_schema_metadata(meta), OUT / "daily_max.pqt", compression="zstd")


# ---- step 10: se3_moves -------------------------------------------------------------------
def write_se3_moves(rows, daily3, stats, days, day_n_qh, actual_se4, actual_se3, meta, se2, se3,
                    beta_note) -> list[str]:
    """se3_moves.csv (SE3_RULES x SE3_MOVES_FOR, every pct) and daily_max_se3moves.pqt (the
    se3 rules, daily-max setup only). Checks that each rule only adds an SE3 drop on top of
    spread-only."""
    if sorted(daily3) != list(PCTS):
        sys.exit("CHECK FAILED: se3_moves daily max missing for some pct")
    t = pl.DataFrame(rows).sort("production_case", "variant", "rule", "pct")
    t.with_columns(pl.col(pl.Float64).round(5)).write_csv(OUT / "se3_moves.csv")
    c, v, _ = DAILY_MAX_SETUP
    frames = [pl.DataFrame({
        "production_case": c, "variant": v, "rule": rule, "pct": pct,
        "day_local": days, "n_qh": day_n_qh.astype(np.int32),
        "price_se4_actual_max_eur_mwh": actual_se4, "price_se3_actual_max_eur_mwh": actual_se3,
        "price_se4_max_p5_eur_mwh": d[0], "price_se4_max_p50_eur_mwh": d[1],
        "price_se4_max_p95_eur_mwh": d[2],
        "price_se3_max_p5_eur_mwh": d[3], "price_se3_max_p50_eur_mwh": d[4],
        "price_se3_max_p95_eur_mwh": d[5]})
        for rule, b3, _m in SE3_RULES if b3 != 0.0 for pct in PCTS if (d := daily3[pct][rule]) is not None]
    pq.write_table(pl.concat(frames).with_columns(pl.col("pct").cast(pl.Int16)).to_arrow()
                   .replace_schema_metadata(meta), OUT / "daily_max_se3moves.pqt",
                   compression="zstd")
    for rule, b3, _m in SE3_RULES:
        if b3 == 0.0:
            continue
        d0 = daily3[0][rule]
        if not np.array_equal(d0[1], actual_se4) or not np.array_equal(d0[4], actual_se3):
            sys.exit(f"CHECK FAILED: {rule} daily max at pct=0 is not the actual daily max")
    # the share removed must equal the spread-only rule's (the spread rule is the same)
    w = t.pivot(on="rule", index=["production_case", "variant", "pct"],
                values="share_expensive_qh_removed")
    for rule, b3, _m in SE3_RULES:
        if float((w[rule] - w[SPREAD_ONLY_LABEL]).abs().max()) > 1e-12:
            sys.exit(f"CHECK FAILED: {rule} changes the share of expensive QH removed")
    if stats["max_spread_diff"] > 1e-9:
        sys.exit("CHECK FAILED: an se3 rule changes the SE4-SE3 spread")
    if stats["max_se4_above_spread_only"] > 0:
        sys.exit("CHECK FAILED: an se3 rule puts SE4 above spread-only")
    return [beta_note,
            f"check ok (se3 rules {', '.join(r for r, b, _ in SE3_RULES if b)}; "
            f"{', '.join(f'{a} x {b}' for a, b in sorted(SE3_MOVES_FOR))}): "
            f"pct=0 reproduces the actual SE4 price and the SE4/SE3 daily max bit-exactly; "
            f"SE4_new >= SE3_new (where spread > 0) and SE3_new >= min(SE2, SE3) in every "
            f"(draw, QH); SE4_new <= spread-only SE4 everywhere (max diff "
            f"{stats['max_se4_above_spread_only']:.2e}); per draw the daily max is <= spread-only "
            f"and non-increasing in subset size; the SE4-SE3 spread equals the spread-only rule's "
            f"(share removed identical); for {SE3_MOVES_LABEL} the SE2 floor binds in "
            f"{stats['n_se3_floor_binds'] / stats['n_cells']:.1%} of (draw, QH) cells",
            f"note: SE3 is at or below SE2 in {int((se3 <= se2).sum())} of {len(se3)} QH "
            f"(below by > €0.001 in {int((se3 < se2 - 1e-3).sum())}); there SE3 cannot fall "
            f"(floor = min(SE2, SE3), so pct = 0 stays the actual price)"]


def se3_moves_table(rows: list[dict], pcts=(25, 50, 100)) -> str:
    t = pl.DataFrame(rows).filter(pl.col("pct").is_in(list(pcts)))
    base = {(r["variant"], r["pct"]): r for r in t.filter(pl.col("rule") == SPREAD_ONLY_LABEL)
            .iter_rows(named=True)}
    lines = ["| variant | pct | rule | mean SE4 (median over draws) € (vs spread_only) | "
             "mean daily max SE4 (p50) € (vs spread_only) | mean SE3 (median) € | "
             "mean daily max SE3 (p50) € |",
             "|---|---|---|---|---|---|---|"]
    order = {r: i for i, (r, _b, _m) in enumerate(SE3_RULES)}
    for r in sorted(t.iter_rows(named=True), key=lambda r: (r["variant"], r["pct"], order[r["rule"]])):
        b = base[(r["variant"], r["pct"])]
        d1 = r["mean_price_se4_median"] / b["mean_price_se4_median"] - 1
        d2 = r["mean_daily_max_se4_p50"] / b["mean_daily_max_se4_p50"] - 1
        lines.append(f"| {r['variant']} | {r['pct']} | {r['rule']} | {r['mean_price_se4_median']:.1f} "
                     f"({d1:+.1%}) | {r['mean_daily_max_se4_p50']:.1f} ({d2:+.1%}) | "
                     f"{r['mean_price_se3_median']:.1f} | {r['mean_daily_max_se3_p50']:.1f} |")
    return "\n".join(lines)


# ---- outputs ------------------------------------------------------------------------------
def write_site_json(summary: pl.DataFrame, baseline: dict, var_info: dict, provisional: bool,
                    thresholds_central: tuple, daily_site: dict):
    def r(xs, nd=4):
        return [round(float(x), nd) for x in xs]

    t10 = summary.filter(pl.col("expensive_threshold_eur_mwh") == EXPENSIVE_SPREAD_EUR_MWH)
    site = {"provisional": provisional, "generated_by": "tools/simulate-parks-built",
            "readme": "data/sim/README.md", "k_draws": K,
            "expensive_spread_eur_mwh": EXPENSIVE_SPREAD_EUR_MWH,
            "observed_se4_wind_max_mw": OBSERVED_SE4_WIND_MAX_MW,
            "betas": [beta_label(b) for b in BETAS], "beta_central": beta_label(BETA_CENTRAL),
            "beta_previous": beta_label(PREV_BETA),
            "beta_source": {"file": str(BETA_HISTORY.relative_to(ROOT)),
                            "sample": BETA_HISTORY_ROW[0], "filter": BETA_HISTORY_ROW[1],
                            "spec": BETA_HISTORY_ROW[2]},
            # step 14: the named sensitivity (the step-11 central, SE3 pooled with rest of SE)
            "beta_sensitivity": beta_label(BETA_SENSITIVITY),
            "beta_sensitivity_source": {"file": str(BETA_HISTORY.relative_to(ROOT)),
                                        "sample": BETA_SENSITIVITY_ROW[0],
                                        "filter": BETA_SENSITIVITY_ROW[1],
                                        "spec": BETA_SENSITIVITY_ROW[2]},
            "production_cases": PRODUCTION_CASES,
            "cap": {"rule": CAP_LABEL, "beta": CAP_BETA,
                    "formula": "min(spread+, beta*min(added_mw, max(0, cap_mw - se4_base_wind_mw)))",
                    "base_wind": "actual SE4 wind: eSett, else Nord Pool, else step-5 proxy",
                    "cap_mw": OBSERVED_SE4_WIND_MAX_MW},
            "cap_levels": CAP_LEVELS,
            "cap_sensitivity_for": [{"production_case": c, "variant": v}
                                    for c, v in sorted(CAP_SENS_FOR)],
            "headlines": {k: {"production_case": c, "variant": v, "rule": b}
                          for k, (c, v, b) in HEADLINES.items()},
            "baseline": {k: (round(v, 3) if isinstance(v, float) else v)
                         for k, v in baseline.items()},
            "pct": list(PCTS), "variants": {}, "threshold_sensitivity": {},
            "refuser_variants": {v: list(d) for v, d in REFUSER_VARIANTS.items()},
            "built_all": {}, "daily_max": daily_site}
    for v in VARIANTS:
        vs = t10.filter(pl.col("variant") == v)
        g0 = vs.filter((pl.col("beta") == beta_label(BETA_CENTRAL))
                       & (pl.col("production_case") == "central")).sort("pct")
        vd = site["variants"][v] = {
            "n_parks": var_info[v]["n_parks"], "total_gw": round(var_info[v]["total_gw"], 3),
            "n_offshore": var_info[v]["n_offshore"],
            "decided_by": var_info[v]["decided_by"], "grounds": var_info[v]["grounds"],
            "n_parks_at_pct": g0["n_parks"].to_list(),
            "mean_gw": r(g0["mean_counted_gw"], 3), "cases": {}}
        for case in PRODUCTION_CASES:
            cs = vs.filter(pl.col("production_case") == case)
            g = cs.filter(pl.col("beta") == beta_label(BETA_CENTRAL)).sort("pct")
            cd = vd["cases"][case] = {
                "mean_added_mw": r(g["mean_added_mw"], 0),
                "share_qh_beyond_observed": r(g["share_qh_beyond_observed"], 3),
                "share_qh_total_beyond_observed": r(g["share_qh_total_beyond_observed"], 3),
                "rules": {}}
            present = set(cs["beta"].unique())
            rules = [x for x in [beta_label(x) for x in BETAS + (PREV_BETA,)] + list(CAP_LEVELS)
                     + ["binary", "binary_step5"] if x in present]
            for b in rules:
                s_ = cs.filter(pl.col("beta") == b).sort("pct")
                cd["rules"][b] = {
                    "share_removed": r(s_["share_expensive_qh_removed"]),
                    "share_removed_median": r(s_["share_expensive_qh_removed_median"]),
                    "share_removed_p5": r(s_["share_expensive_qh_removed_p5"]),
                    "share_removed_p95": r(s_["share_expensive_qh_removed_p95"]),
                    "mean_price_se4": r(s_["mean_price_se4"], 2),
                    "mean_price_se4_median": r(s_["mean_price_se4_median"], 2),
                    "mean_price_se4_p5": r(s_["mean_price_se4_p5"], 2),
                    "mean_price_se4_p95": r(s_["mean_price_se4_p95"], 2)}
        # "built all of X": pct = 100 of this variant, under each setup
        ba = site["built_all"][v] = {"n_parks": vd["n_parks"], "total_gw": vd["total_gw"]}
        for setup, (case, rule) in BUILT_ALL_SETUPS.items():
            row = vs.filter((pl.col("production_case") == case) & (pl.col("beta") == rule)
                            & (pl.col("pct") == 100)).row(0, named=True)
            ba[setup] = {"production_case": case, "rule": rule,
                         "share_removed": round(row["share_expensive_qh_removed"], 4),
                         "mean_price_se4": round(row["mean_price_se4"], 2),
                         "share_qh_total_beyond_observed":
                             round(row["share_qh_total_beyond_observed"], 3)}
        if v not in MAIN_VARIANTS:
            continue
        # threshold sensitivity: central production case, share removed (mean) per beta
        ts_ = summary.filter((pl.col("variant") == v) & (pl.col("production_case") == "central"))
        site["threshold_sensitivity"][v] = {
            f"{thr:g}": {"n_expensive_before": int(ts_.filter(
                pl.col("expensive_threshold_eur_mwh") == thr)["n_expensive_before"][0]),
                **{beta_label(b): r(ts_.filter((pl.col("expensive_threshold_eur_mwh") == thr)
                                               & (pl.col("beta") == beta_label(b)))
                                    .sort("pct")["share_expensive_qh_removed"])
                   for b in BETAS}}
            for thr in thresholds_central}
    site["built_all_setups"] = {k: {"production_case": c, "rule": b}
                                for k, (c, b) in BUILT_ALL_SETUPS.items()}
    (OUT / "site.json").write_text(json.dumps(site, separators=(",", ":")))


def headline(summary: pl.DataFrame, pcts=(10, 25, 50, 100)) -> str:
    lines = ["| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: "
             "mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] (median) | mean added MW | "
             f"added > {OBSERVED_SE4_WIND_MAX_MW/1000:g} GW | actual + added > {OBSERVED_SE4_WIND_MAX_MW/1000:g} GW |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    s = summary.filter(pl.col("pct").is_in(list(pcts)))
    for r in s.iter_rows(named=True):
        lines.append(
            f"| {r['production_case']} | {r['variant']} | {r['beta']} | "
            f"{r['expensive_threshold_eur_mwh']:g} | {r['pct']} | {r['n_parks']} | "
            f"{r['mean_counted_gw']:.2f} | {r['share_expensive_qh_removed']:.1%} "
            f"[{r['share_expensive_qh_removed_p5']:.1%}–{r['share_expensive_qh_removed_p95']:.1%}] | "
            f"{r['share_expensive_qh_removed_median']:.1%} | "
            f"{r['mean_price_se4']:.1f} [{r['mean_price_se4_p5']:.1f}–{r['mean_price_se4_p95']:.1f}] "
            f"({r['mean_price_se4_median']:.1f}) | "
            f"{r['mean_added_mw']:.0f} | {r['share_qh_beyond_observed']:.1%} | "
            f"{r['share_qh_total_beyond_observed']:.1%} |")
    return "\n".join(lines)


def headline_tables(summary: pl.DataFrame) -> str:
    t10 = summary.filter(pl.col("expensive_threshold_eur_mwh") == EXPENSIVE_SPREAD_EUR_MWH)
    parts = []
    for name, (c, v, b) in HEADLINES.items():
        parts.append(f"### Site headline: {name} (production {c}, {v}, rule {b})\n\n"
                     + headline(t10.filter((pl.col("production_case") == c)
                                           & (pl.col("variant") == v)
                                           & (pl.col("beta") == b))))
    rows = ["| variant (refuser) | parks | GW | "
            + " | ".join(f"{k} ({c}, {b}): removed / mean SE4 €" for k, (c, b) in BUILT_ALL_SETUPS.items())
            + " |", "|---|---|---|" + "---|" * len(BUILT_ALL_SETUPS)]
    for v in VARIANTS:
        cells = []
        for c, b in BUILT_ALL_SETUPS.values():
            r_ = t10.filter((pl.col("variant") == v) & (pl.col("production_case") == c)
                            & (pl.col("beta") == b) & (pl.col("pct") == 100)).row(0, named=True)
            cells.append(f"{r_['share_expensive_qh_removed']:.1%} / {r_['mean_price_se4']:.1f}")
        r0 = t10.filter((pl.col("variant") == v) & (pl.col("pct") == 100)).row(0, named=True)
        rows.append(f"| {v} | {r0['n_counted']} | {r0['mean_counted_gw']:.2f} | "
                    + " | ".join(cells) + " |")
    parts.append("### Built all of each group (pct = 100; refuser variants include Aurora)\n\n"
                 + "\n".join(rows))
    caps = sorted(CAP_LEVELS, key=CAP_LEVELS.get)
    ub = beta_label(CAP_BETA)
    rows = ["| case | variant | pct | " + " | ".join(f"{c} ({CAP_LEVELS[c]:.0f} MW): removed mean "
                                                  "(median) / mean SE4 median €" for c in caps)
            + f" | uncapped {ub} |", "|---|---|---|" + "---|" * (len(caps) + 1)]
    for c, v in sorted(CAP_SENS_FOR):
        for pct in (10, 25, 50, 100):
            cells = []
            for lbl in caps + [ub]:
                r_ = t10.filter((pl.col("variant") == v) & (pl.col("production_case") == c)
                                & (pl.col("beta") == lbl) & (pl.col("pct") == pct)).row(0, named=True)
                cells.append(f"{r_['share_expensive_qh_removed']:.1%} "
                             f"({r_['share_expensive_qh_removed_median']:.1%}) / "
                             f"{r_['mean_price_se4_median']:.1f}")
            rows.append(f"| {c} | {v} | {pct} | " + " | ".join(cells) + " |")
    parts.append(f"### Cap-level sensitivity (beta {ub} capped at each level of total SE4 wind)\n\n"
                 + "\n".join(rows))
    parts.append("### Central production case, all rules, main variants\n\n" + headline(
        t10.filter((pl.col("production_case") == "central")
                   & pl.col("variant").is_in(list(MAIN_VARIANTS))).sort("variant", "beta", "pct")))
    parts.append(f"### Production-case sensitivity (variant all, beta {beta_label(BETA_CENTRAL)})\n\n" + headline(
        t10.filter((pl.col("variant") == "all") & (pl.col("beta") == beta_label(BETA_CENTRAL)))
        .sort("production_case", "pct")))
    parts.append("### Expensive-threshold sensitivity (central case, variant all)\n\n" + headline(
        summary.filter((pl.col("production_case") == "central") & (pl.col("variant") == "all")
                       & pl.col("beta").is_in([beta_label(b) for b in BETAS]))
        .sort("beta", "expensive_threshold_eur_mwh", "pct"), pcts=(25, 100)))
    return "\n\n".join(parts)


def daily_table(ds: dict, pcts=(0, 10, 25, 50, 75, 100)) -> str:
    """Mean over days of the daily-max statistics, per pct."""
    se3 = float(np.mean(ds["actual_se3"]))
    sr = ds["sensitivity"]["rule"]
    lines = ["| pct | mean of daily max SE4, p50 [p5–p95 per day, averaged] €/MWh | days with p50 below actual | "
             f"same p50 with beta {sr} (sensitivity) € | mean actual daily max SE3 € |",
             "|---|---|---|---|---|"]
    a = np.array(ds["actual_se4"])
    for p in pcts:
        p50 = np.array(ds["p50"][p])
        lines.append(f"| {p} | {p50.mean():.1f} [{np.mean(ds['p5'][p]):.1f}–{np.mean(ds['p95'][p]):.1f}] "
                     f"| {int((p50 < a).sum())} of {len(a)} | {np.mean(ds['sensitivity']['p50'][p]):.1f} "
                     f"| {se3:.1f} |")
    return "\n".join(lines)


def write_readme(summary, baseline, var_info, notes, checks, provisional, n_dropped, runtime,
                 thresholds_central, ds, se3m_rows):
    inputs = [PRICES, HEADROOM_ALT, HEADROOM_STEP5, ESETT_HISTORY, NP_PRODCONS, BETA_HISTORY,
              PRODUCTION, PARKS_CSV, PARKS_DIR / "INDEX.md",
              *sorted(PARKS_DIR.glob("*.toml"))]
    inp = "\n".join(
        f"| `{p.relative_to(ROOT)}` | {dt.datetime.fromtimestamp(p.stat().st_mtime):%Y-%m-%d %H:%M} "
        f"| `{sha256(p)}` |" for p in inputs)
    vi = "\n".join(f"- **{v}**: {d['n_parks']} parks ({d['n_offshore']} offshore), "
                   f"{d['total_gw']:.2f} GW nameplate." for v, d in var_info.items())
    status = ("**PROVISIONAL.** `data/vetoed-production.pqt` carries `provisional=true` (park "
              "TOMLs from step 2b are still being written; nameplates and `counted` mostly come "
              "from INDEX.md). Re-run when the inputs change." if provisional else
              "Inputs are not flagged provisional.")
    text = f"""# data/sim — Monte Carlo: SE4 prices if N% of the refused parks had been built

Step 6 in TASK.md. Made by `tools/simulate-parks-built/simulate_parks_built.py`:

    uv run --package simulate-parks-built simulate-parks-built

It is deterministic (seeded) and rewrites everything in this folder from the inputs below,
including this README. Runtime of the last run: {runtime:.0f} s. Status: {status}
Reviewed adversarially on 2026-12-14 (research/review-6-sim.md): the numbers reproduce
independently. The lead's decisions on that review (JOURNAL.md 2026-12-14) are applied:
K = 2000, refuser variants and the "built all of X" table, Aurora as the only uncertain-zone
park, the cap-level sensitivity and the median across draws. The daily-max output (method 7,
`daily_max.pqt`, step 7e) was added afterwards and has not been reviewed adversarially yet.
**Step 11 (user decision 2026-12-14):** beta was {{0.010, 0.016, 0.022}}
(central 0.016, from history with DK controls), and the cap and the
extrapolation flags use actual SE4 wind with the line at {OBSERVED_SE4_WIND_MAX_MW:.0f} MW
(method 4b). The step 11 changes were reviewed adversarially on 2026-12-14
(research/review-11-beta-adoption.md, ok_with_fixes; every number reproduced; the fixes were copy
and docs).
**Step 14 (user decision 2026-12-16, review-13a H1):** central beta {beta_label(BETA_CENTRAL)}
(SE3 wind controlled, physically constrained; method 4), sweep
{{{', '.join(beta_label(b) for b in BETAS)}}}, with {beta_label(BETA_SENSITIVITY)} (the step-11
central) kept as a named sensitivity. The cap rule now uses the new central beta. Reviewed
adversarially on 2026-12-16 (research/review-14-beta-0011.md; every number reproduced).

## Inputs (last run; git HEAD {git_head()})

| file | mtime | sha256[:16] |
|---|---|---|
{inp}

## Method

1. **Parks.** For each slug in `data/wind-parks/INDEX.md` or `data/wind-parks/*.toml`: if a
   TOML exists, `counted = overlap.counted` (true if there is no `[overlap]`) and not
   `in_scope = false` (lead decision 2026-12-14: taggen, liasjon), `kind` and
   `bidding_zone` come from it; otherwise the INDEX.md `counted` and `kind` columns are used.
   Nameplate comes from `data/vetoed-production-parks.csv`, i.e. the nameplate that the
   production run actually used, so GW and MW stay consistent (a warning is printed if a TOML
   nameplate disagrees — then re-run compute-production). Counted parks with no production
   rows are dropped (logged below). A TOML `bidding_zone` other than SE4 drops the park.
2. **Period.** QHs present in `prices.pqt`, `headroom_alt.pqt`, `headroom.pqt` and in the
   production of every counted park: {baseline['period_start_utc']} to
   {baseline['period_end_utc']} (UTC, end exclusive), **{baseline['n_qh']} QH**.
   {n_dropped} market QH had no production. (2026-10-01..11 have no market data; see
   data/market/README.md.)
3. **Draws.** For pct = 0..100 and each variant: m = round-half-up(pct/100 · n) parks
   (n = the variant's parks, so for a refuser variant pct is the share of *that group's*
   parks); K = {K} draws. Results depend on pct only through m, so each distinct m is computed
   once and reused for the pcts that share it. Each draw is a random permutation ("build order") of the n parks
   (`numpy.random.default_rng([{SEED}, variant_no])`), and the subset at pct is its first m
   parks. So at every pct the K subsets are uniform random m-subsets, and across pct they are
   nested (common random numbers): results are monotone in pct per draw and the slider has no
   sampling jitter. Draws at different pct are therefore not independent. The same subsets
   are used for every rule, so the rules are directly comparable. Subsets are by
   **count**, not GW: a 25% draw may or may not include Aurora (5.5 GW); the GW spread is in
   `counted_gw_p5/p95`. The same build orders are used for every production case.
3b. **Production cases (step 4 review, research/review-4-production.md).** `production_mw`
   from `data/vetoed-production.pqt` is multiplied per kind:
{chr(10).join(f"   - `{c}`: onshore × {m['onshore']:g}, offshore × {m['offshore']:g}" for c, m in PRODUCTION_CASES.items())}

   central offshore × 1.171 = NREL offshore loss only (validated against DK2 offshore
   actuals); low onshore × 0.92 = VBK-gap / one-week-calibration noise; high = per-QH-α onshore
   (approximated as a scalar) and DK2-fitted offshore. The whole case × variant × beta grid is
   in `summary.*`; **site headlines**: {'; '.join(f"{k} = production {c}, {v}, rule {b}" for k, (c, v, b) in HEADLINES.items())}.
4. **Rule (partial decoupling, JOURNAL.md 2026-12-13).** Per draw and QH,
   `added_mw = Σ production_mw` of the drawn parks, `spread = price_se4 − price_se3`,
   `spread_new = max(0, spread − beta·added_mw)` where spread > 0 (QHs with SE4 at or below SE3
   are left unchanged — the rule is about closing a positive spread), and
   `price_se4_new = price_se3 + spread_new`. It is computed as
   `price_se4 − min(spread⁺, beta·added_mw)` so that added = 0 gives back `price_se4` bit for
   bit. beta ∈ {{{', '.join(beta_label(b) for b in BETAS)}}} EUR/MWh per MW, central
   **{beta_label(BETA_CENTRAL)}** (user decision 2026-12-16, step 14, research/review-13a-se3-beta.md
   H1). Source: `{BETA_HISTORY.relative_to(ROOT)}` row `{'/'.join(BETA_HISTORY_ROW)}`
   (tools/calibrate-headroom/history_beta.py): least squares of the SE4−SE3 spread on actual
   SE4, SE3 and SE1+SE2 wind (eSett; SE4 from Nord Pool on 2026-12-12..13 where eSett is nulled;
   the SE1–SE3 null days drop out), DK1 and DK2 wind, DE wind, DE load, SE load, hour and year
   fixed effects, **subject to β_SE4 ≥ β_DK2 ≥ 0 and β_SE3 ≤ 0**, on the QHs of Q4 2021–2026
   whose spread 24 h earlier was > €30 (a state known before the auction;
   research/review-8-history.md Q3), with a day-block bootstrap (see the run log for the CI;
   approximate, because the estimate sits on a constraint boundary). Why constrained: with SE3
   wind as its own regressor the data identify only about β_SE4 + 1.44·β_SE3; the unconstrained
   fit (0.003) needs SE3 wind to narrow the spread, which is the wrong sign. The constraints are
   the physical minimum: an SE4 MW narrows the spread at least as much as a DK2 MW, and SE3 wind
   does not narrow it. Week FE gives 0.0113 and day FE 0.0120 (rows `c13_cons_weekfe:se4_wind`,
   `c13_cons_dayfe:se4_wind`). Sweep: 0.005 ≈ the constrained CI's low end; 0.022 ≈ its 3-day
   high end; **{beta_label(BETA_SENSITIVITY)} is a named sensitivity**: row
   `{'/'.join(BETA_SENSITIVITY_ROW)}` (the step-11 central, spec (c): SE3 wind pooled with the rest
   of Sweden, which amounts to imposing β_SE3 = β_SE1+SE2 ≈ −0.0065, just outside the data's CI;
   review-13a H1). The previous estimate
   {beta_label(PREV_BETA)} (step 5, proxy wind, no DK controls) is kept as a sensitivity rule
   only for the central case of `all` and `excl_uncertain_zone`, next to the binary cross-check.
4b. **Capped rule `{CAP_LABEL}`** (method section only): beta = {beta_label(CAP_BETA)} is
   applied only to the part of the added wind that keeps **total** SE4 wind inside the observed
   range: `reduction = min(spread⁺, {beta_label(CAP_BETA)}·min(added_mw, max(0, {OBSERVED_SE4_WIND_MAX_MW:.0f} − base_wind_mw)))`.
   `base_wind_mw` is **actual** SE4 wind (step 11, review-8 M4): eSett
   (`{ESETT_HISTORY.relative_to(ROOT)}`, day-guarded) for {baseline['n_qh_base_wind_by_source']['esett']} QH,
   Nord Pool SE4 actual wind (`{NP_PRODCONS.relative_to(ROOT)}`) for
   {baseline['n_qh_base_wind_by_source']['nordpool']} QH ({', '.join(baseline['days_base_wind_nordpool']) or 'none'}),
   and the step-5 Open-Meteo proxy only for the {baseline['n_qh_base_wind_by_source']['proxy']} QH that
   neither covers ({', '.join(baseline['days_base_wind_proxy']) or 'none'}). Base wind: mean
   {baseline['mean_base_wind_mw']:.0f} MW, p99 {baseline['p99_base_wind_mw']:.0f} MW, max
   {baseline['max_base_wind_mw']:.0f} MW; above {OBSERVED_SE4_WIND_MAX_MW:.0f} MW in
   {baseline['share_qh_base_beyond_observed']:.1%} of QH. (The proxy, used before step 11, has max
   {baseline['max_proxy_mw']:.0f} MW and p99 {baseline['p99_proxy_mw']:.0f} MW: its high tail is about
   1 GW too high.) Wind beyond the line is credited with **zero** effect, which is deliberately
   pessimistic. The line: actual SE4 wind has never exceeded 2154 MW in six Q4s (2025); the
   beta sample's maximum is in the run log. Cap-level sensitivity:
   {', '.join(f"{v:.0f} MW (`{k}`)" for k, v in sorted(CAP_LEVELS.items(), key=lambda kv: kv[1]))},
   for {', '.join(f"{c} × {v}" for c, v in sorted(CAP_SENS_FOR))} (table below).
5. **Expensive QH:** `spread > {EXPENSIVE_SPREAD_EUR_MWH:g}` EUR/MWh (strict). Baseline:
   **{baseline['n_expensive']} of {baseline['n_qh']} QH ({baseline['share_expensive']:.1%})**.
   Mean SE4 {baseline['mean_price_se4']:.2f}, mean SE3 {baseline['mean_price_se3']:.2f}, mean
   spread {baseline['mean_spread']:.2f} EUR/MWh. The rule can only shrink a spread, so no QH
   becomes expensive. Because {baseline['share_expensive']:.0%} of QHs exceed €10, the summary
   also has the threshold sensitivity {', '.join(f"€{t:g}" for t in thresholds_central)} (`--thresholds`) for the
   central production case (`expensive_threshold_eur_mwh`, `n_expensive_before`; expensive QH
   before: {', '.join(f"€{t}: {n}" for t, n in baseline['n_expensive_by_threshold'].items())}).
6. **Cross-checks (summary only, `beta` column; central production case of `all` and
   `excl_uncertain_zone` only; not shown on the page, lead 2026-12-14):**
   - `binary`: in an expensive QH, SE4 gets the SE3 price if `added_mw ≥ headroom_alt_to_10_mw`
     (`(spread − 10)/β_step5`, step 5 review), otherwise unchanged. **This is not an
     independent check**: with β_step5 = 0.028477 the "stops being expensive" condition is
     the same as for the previous-estimate beta = 0.0285 rule, so its share removed matches that rule up to
     the β rounding. It differs in price (all-or-nothing to SE3), so its mean price is lower.
     It is only reported at the €10 threshold.
   - `binary_step5`: SE4 gets the SE3 price if `headroom_mw > 0` and `added_mw ≥ headroom_mw`
     (step 5 flow-based export room + 300 MW local slack). That headroom was **rejected** as
     the central estimate (JOURNAL.md); shown only as the optimistic structural bound.
7. **Daily maximum SE4 price (step 7e, the page's centrepiece chart; user decision 2026-12-14).**
   One setup only: the site's single ("optimistic") model, headline `{ds['headline']}` =
   production {ds['production_case']}, {ds['variant']}, rule {ds['rule']} (uncapped). Days are
   local calendar days ({ds['tz']}), {len(ds['days'])} days {ds['days'][0]}..{ds['days'][-1]}
   ({', '.join(f"{ds['n_qh'].count(n)} day(s) with {n} QH" for n in sorted(set(ds['n_qh'])))};
   the run stops on a partial day). **Statistic:** for each
   pct and each of the K draws, take the maximum of that draw's simulated SE4 price over the
   day's QHs; then take p5 / **p50 (median)** / p95 of those K daily maxima. It is **not** the
   daily maximum of the per-QH medians (that would mix different draws' peaks). The actual
   daily max is the max of the real SE4 price; pct = 0 reproduces it bit for bit (checked). The same
   p50 is also computed with the named sensitivity beta {ds['sensitivity']['rule']} (same draws;
   `site.json` `daily_max.sensitivity`, not in `daily_max.pqt`); it is never above the central
   one (checked). With
   nested build orders each draw's daily max is non-increasing in pct, and so is p50 (both
   checked). The real SE3 daily max is exported for context: the model floor is per QH (SE4
   cannot go below SE3 where spread > 0, and a QH with SE4 already below SE3 is unchanged), so
   the SE3 daily max is not a strict floor for the counterfactual daily max (see the run log).
8. **Exploratory rule `{SE3_MOVES_LABEL}` (step 10, keep/revert test; not on the page).** SE3 falls
   too, floored at SE2 (Nord Pool day-ahead, `prices.pqt`):
   `SE3_new = max(min(SE2, SE3), SE3 − {BETA_SE3_CENTRAL}·added_mw)`,
   `SE4_new = SE4 − min(spread⁺, {beta_label(BETA_CENTRAL)}·added_mw) − (SE3 − SE3_new)`, i.e.
   `SE3_new + max(0, spread − {beta_label(BETA_CENTRAL)}·added_mw)` where spread > 0; where SE4 is at
   or below SE3 it moves down with SE3 (spread unchanged). The floor is `min(SE2, SE3)` so
   that pct = 0 reproduces the actual prices where SE3 is already below SE2. β_SE3 = {BETA_SE3_CENTRAL}
   is the SE3-level regression of spec (c) on the step-6 sample (beta_history.csv
   `{'/'.join(BETA_SE3_ROW)}`, `outcome = se3`); the spread rule inside it uses the central beta. The spread, and therefore the share of expensive QH removed, is the same as
   the spread-only rule's; SE4 is never higher than under it (checked). Run for
   {', '.join(f"{a} × {b}" for a, b in sorted(SE3_MOVES_FOR))}; results only in `se3_moves.csv`
   and `daily_max_se3moves.pqt` (nothing else changes). Two sensitivities use the same
   machinery: `se3_moves_b016` (β_SE3 = 0.016, about the CI low end and the day-FE estimate)
   and `se3_after_close` (β_SE3 = {BETA_SE3_CENTRAL}, but SE3 only falls with the MW left after
   the spread is closed, `max(0, added − spread⁺/{beta_label(BETA_CENTRAL)})`). `se3_after_close`
   is NTC logic and a lower bound: under flow-based coupling an SE4 injection also relieves
   SE2→SE3 constraints, so SE3 can fall before the spread closes, by an unknown amount
   (review-10 M1). `se3_moves` is the upper bound given β_SE3. Neither is the mechanism.
   **Not usable on the page:** β_SE3 fails a sanity check (SE3 falls 0.032 per MW of SE4 wind
   but only 0.005 per MW of rest-of-SE wind, so it picks up southern weather; review-10 H1).
   The size of the effect is set by the SE2 floor (SE2 held fixed; it binds in about half of
   the cells) and by applying β_SE3 with no cap far beyond the observed ~2 GW (review-10 M2).
   See research/10-se3-response.md.

Variants:
{vi}
- `excl_uncertain_zone` drops {', '.join(UNCERTAIN_ZONE)} (explicit list in the script,
  `UNCERTAIN_ZONE`). Aurora: the TOML settles on an SE4 point (Vackamo, between Emmaboda and
  Nybro) but notes that stages could have gone to Ekhyddan or Gotland (SE3).
  Stora Middelgrund was in this list until 2026-12-14; the lead removed it (review 6 M5)
  because its reviewed TOML cites the 2023 Svenska kraftnät connection at Kårarp (Laholm,
  SE4). `bidding_zone_basis` is free text, so it is not parsed.
- Refuser variants (lead 2026-12-14, review 6 H1), by the TOML's `rejection.decided_by`:
{chr(10).join(f"  `{v}` = {' or '.join(d)}" + ";" for v, d in REFUSER_VARIANTS.items())}
  they partition the `all` set (checked), so they include Aurora. Grounds per variant:
{chr(10).join(f"  `{v}`: " + ', '.join(f"{g} {n}" for g, n in var_info[v]['grounds'].items()) + ";" for v in REFUSER_VARIANTS)}
  `government_only_excl_uncertain_zone` (step 7e review M3) is `government_only` without
  {', '.join(UNCERTAIN_ZONE)}; with `municipality_only` and `courts_and_county` it partitions
  `excl_uncertain_zone` (checked), so the page's "Vems nej?" uses the slider's park set.
  The "built all of X" table below is pct = 100 of each, under the setups
  {'; '.join(f"{k} = production {c}, rule {b}" for k, (c, b) in BUILT_ALL_SETUPS.items())}.

## Files

| file | content |
|---|---|
| `pct_NNN.pqt` (101 files) | one row per (production_case, variant, QH, beta): `production_case`, `variant`, `ts_utc`, `beta` (rule label, string as in the summary), `price_se4_min/median/mean/max_eur_mwh` across the K draws (rounded to 0.01 €), `share_draws_expensive` (threshold €10), `added_mw_median` (rounded to 1 MW). Float32. Partial rule only, and only for the pairs {', '.join(f"{c} × {v} × {'/'.join(bs)}" for (c, v), bs in PCT_FILE_RULES.items())} (to keep the folder small). |
| `summary.pqt`, `summary.csv` | one row per (production_case, variant, expensive_threshold_eur_mwh, pct, beta); thresholds other than €10 only for the central case. beta is a string ({', '.join(f'`"{beta_label(b)}"`' for b in BETAS)}, `"{beta_label(PREV_BETA)}"` (previous estimate; central case of the main variants only), the cap rules {', '.join(f"`{c}`" for c in CAP_LEVELS)} (all but `{CAP_LABEL}` only for the cap-sensitivity pairs), `"binary"`, `"binary_step5"` (central case of the main variants)). Columns: `n_parks` (drawn), `n_counted`, `mean_counted_gw` and `counted_gw_p5/p95` (nameplate of the drawn subsets), `share_expensive_qh_removed` = mean over draws of 1 − expensive_after/expensive_before, with `_median` and `_p5/_p95` across draws; `mean_price_se4` (mean over QH, then over draws) with `_median` (median over draws of each draw's period mean; the page uses this, step 7e review M2) and `_p5/_p95`; `mean_spread`; `mean_added_mw`; `share_qh_beyond_observed` = share of (draw, QH) with added_mw > {OBSERVED_SE4_WIND_MAX_MW:.0f} MW; `share_qh_total_beyond_observed` = share of (draw, QH) with actual base wind (method 4b) + added_mw > {OBSERVED_SE4_WIND_MAX_MW:.0f} MW (the relevant one: beta was fitted on total SE4 wind). |
| `daily_max.pqt` | one row per (pct, local day) for the single daily-max setup (method 7): `production_case`, `variant`, `beta`, `pct`, `day_local` (date, {ds['tz']}), `n_qh`, `price_se4_actual_max_eur_mwh`, `price_se3_actual_max_eur_mwh`, `price_se4_max_p5/p50/p95_eur_mwh` (quantiles across draws of each draw's daily max). Float64, not rounded. |
| `site.json` | for the website (shape below). |
| `se3_moves.csv` | step 10 (method 8): one row per (production_case, variant, pct, rule ∈ {{`{SPREAD_ONLY_LABEL}` (beta {beta_label(BETA_CENTRAL)}, the page's rule), `{SE3_MOVES_LABEL}`}}) for {', '.join(f"{a} × {b}" for a, b in sorted(SE3_MOVES_FOR))}: `n_parks`, `beta_spread`, `beta_se3`, `mean_added_mw`, `mean_price_se4` (mean over draws) with `_median`/`_p5`/`_p95`, `mean_price_se3` and `_median`, `mean_daily_max_se4_p50` and `mean_daily_max_se3_p50` (mean over days of the per-day p50 across draws of each draw's daily max, as on the page), `share_expensive_qh_removed` (identical for both rules). |
| `daily_max_se3moves.pqt` | step 10: as `daily_max.pqt` ({ds['production_case']}, {ds['variant']}) for **all three** SE3 rules, column `rule` ∈ {{{', '.join(f'`{r}`' for r, b, _ in SE3_RULES if b)}}} (review-10 L2), plus `price_se3_max_p5/p50/p95_eur_mwh` (the moving SE3 line). |

Parquet files carry key-value metadata `provisional`, `made_by`, `readme`.

### `site.json` shape

All arrays are indexed like `pct` (101 entries, pct = 0..100). Shares are fractions (0..1),
prices EUR/MWh, power MW unless the key says GW. `<rule>` is one of {', '.join(f'`"{beta_label(b)}"`' for b in BETAS)},
`"{CAP_LABEL}"` (every case and variant), the other cap levels (cap-sensitivity
pairs only), and `"{beta_label(PREV_BETA)}"`, `"binary"`, `"binary_step5"` (central case of `all`/`excl_uncertain_zone` only).

```
{{
  provisional: bool,                 # inputs flagged provisional
  generated_by, readme: str,
  k_draws: int,                      # K
  expensive_spread_eur_mwh: 10,      # threshold used everywhere except threshold_sensitivity
  observed_se4_wind_max_mw: {OBSERVED_SE4_WIND_MAX_MW:.0f},   # extrapolation line, total actual SE4 wind
  betas: [{', '.join(f'"{beta_label(b)}"' for b in BETAS)}], beta_central: "{beta_label(BETA_CENTRAL)}", beta_previous: "{beta_label(PREV_BETA)}",
  beta_source: {{file, sample, filter, spec}},       # the beta_history.csv row of the central beta
  production_cases: {{low|central|high: {{onshore: mult, offshore: mult}}}},
  cap: {{rule: "{CAP_LABEL}", beta: {CAP_BETA}, formula: str, base_wind: str, cap_mw: {OBSERVED_SE4_WIND_MAX_MW:.0f}}},
  cap_levels: {{<cap rule>: cap_mw}},              # cap-level sensitivity
  cap_sensitivity_for: [{{production_case, variant}}],  # where all cap levels were run
  headlines: {{{'|'.join(HEADLINES)}: {{production_case, variant, rule}}}},
  baseline: {{n_qh, n_expensive, share_expensive, mean_price_se4, mean_price_se3, mean_spread,
             period_start_utc, period_end_utc (exclusive), n_expensive_by_threshold: {{"5": n, ...}},
             share_qh_base_beyond_observed, mean_base_wind_mw, max_base_wind_mw, p99_base_wind_mw,
             n_qh_base_wind_by_source: {{esett, nordpool, proxy}}, days_base_wind_nordpool,
             days_base_wind_proxy, mean_proxy_mw, max_proxy_mw, p99_proxy_mw}},
  pct: [0..100],
  variants: {{
    {'|'.join(VARIANTS)}: {{
      n_parks: int, total_gw: float,             # counted parks in this variant
      n_offshore: int, decided_by: [str],        # decided_by: [] for the main variants
      grounds: {{<rejection.grounds>: n}},
      n_parks_at_pct: [int],                     # parks drawn at each pct
      mean_gw: [float],                          # mean nameplate GW of the drawn subsets
      cases: {{
        low|central|high: {{
          mean_added_mw: [float],
          share_qh_beyond_observed: [float],       # added > {OBSERVED_SE4_WIND_MAX_MW:.0f} MW
          share_qh_total_beyond_observed: [float], # actual base wind + added > {OBSERVED_SE4_WIND_MAX_MW:.0f} MW
          rules: {{ <rule>: {{share_removed, share_removed_median, share_removed_p5, share_removed_p95,
                              mean_price_se4, mean_price_se4_median (median over draws of the
                              draw's period-mean price), mean_price_se4_p5, mean_price_se4_p95: [float]}} }}
        }}
      }}
    }}
  }},
  threshold_sensitivity: {{           # central production case, main variants only
    all|excl_uncertain_zone: {{ "<thr>": {{n_expensive_before: int,
                                         {'|'.join(f'"{beta_label(b)}"' for b in BETAS)}: [share_removed]}} }}
  }},
  refuser_variants: {{<variant>: [decided_by values]}},
  built_all_setups: {{{'|'.join(BUILT_ALL_SETUPS)}: {{production_case, rule}}}},
  built_all: {{                       # pct = 100 of each variant (scalars, not arrays)
    <variant>: {{n_parks, total_gw,
                {'|'.join(BUILT_ALL_SETUPS)}: {{production_case, rule, share_removed, mean_price_se4,
                                    share_qh_total_beyond_observed}}}}
  }},
  daily_max: {{                       # method 7; EUR/MWh rounded to 0.01
    headline, production_case, variant, rule, tz, statistic: str,
    days: [iso date], n_qh: [int],    # per local day
    actual_se4, actual_se3: [float],  # real daily max per day
    p5, p50, p95: [[float per day] per pct]   # 101 x days
  }}
}}
```

## Headline tables (expensive threshold €10 unless stated)

{headline_tables(summary)}

### Daily maximum SE4 price (method 7: production {ds['production_case']}, {ds['variant']}, rule {ds['rule']})

{daily_table(ds)}

The "p5–p95" column is the mean over days of each day's p5 and p95 across draws.

### Step 10: `{SPREAD_ONLY_LABEL}` (beta {beta_label(BETA_CENTRAL)}) vs `{SE3_MOVES_LABEL}` (central production; method 8)

{se3_moves_table(se3m_rows)}

## Run log

{chr(10).join('- ' + n for n in notes)}
{chr(10).join('- ' + c for c in checks)}

## Assumptions and caveats

- **Extrapolation.** beta was estimated on actual SE4 wind of about 0–{OBSERVED_SE4_WIND_MAX_MW/1000:g}
  GW (six Q4s never exceeded 2.15 GW). The column `share_qh_beyond_observed` shows how often the added MW alone goes beyond
  that range; `share_qh_total_beyond_observed` (actual SE4 wind + added) is the relevant
  one, because beta was fitted on total SE4 wind, and it is always the larger of the two. It
  grows quickly with pct, driven by the large offshore parks (see the headline tables). A linear spread response far outside the observed range
  is an assumption, not a finding; the true response may saturate (export limits, SE3→SE4
  flow reversal) or steepen. History (step 8 review M3) shows the per-MW effect flattening
  above ~1.5 GW of total SE4 wind, and the state-dependent beta is lower (~0.009–0.012) in
  low-spread states, so a constant beta tends to overstate the reduction as added wind pulls
  a QH towards the SE3 price.
- **Floor at the SE3 price.** More wind cannot take SE4 below SE3 in this model. In reality
  a large SE4 surplus could push SE4 below SE3 or make SE3 cheaper too; ignored.
- **No second-order effects.** DE/DK2/LT/PL and SE3 prices are held at their actual values;
  flows, flow-based domains, hydro scheduling and grid reinforcements do not respond.
- **Co-movement, not structure.** beta is a regression slope of the spread on SE4 wind with
  controls (DE and DK1/DK2 wind among them; research/9-dk-controls.md, research/review-8-history.md),
  not a market model.
- **"As if built".** All drawn parks run with Q4 2026 weather at modern turbines; refused
  parks would not all exist by 2026 even if approved (TASK.md caveats).
- **By count, not capacity.** The counted set is dominated in GW by a few offshore parks
  (variant all: {var_info['all']['n_offshore']} offshore parks hold most of the
  {var_info['all']['total_gw']:.1f} GW), so outcomes at a given pct vary widely between draws
  (see p5/p95), and at low pct the mean is well above the median draw (whether a large
  offshore park is in the subset). The p5–p95 band is park-choice variance only; it does not
  include beta, production or model uncertainty. Review 6 measured, at K = 500, a Monte Carlo
  error of about ±1.5–2 points on the mean and several points on p5/p95; with K = {K} that
  is roughly halved (±1 point on the mean). The median is reported next to the mean because
  at low pct they differ a lot.
- **Cap level.** The `{CAP_LABEL}` comparison depends on the chosen line
  ({OBSERVED_SE4_WIND_MAX_MW:.0f} MW of total actual SE4 wind); see the cap-level sensitivity table.
- **Who refused.** Most of the GW are offshore parks refused by the government (see the
  "built all of each group" table); the municipal vetoes alone are a much smaller effect.
- **Inputs.** {'Inputs are flagged provisional: re-run when they change.' if provisional else 'Park TOMLs (step 2b) and production (step 4) are final and reviewed.'}
  Market data has a gap on 2026-10-01..11 (not fetched; see data/market/README.md).
"""
    (OUT / "README.md").write_text(text)


if __name__ == "__main__":
    main()
