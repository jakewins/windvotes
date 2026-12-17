# Review 15D: point sets (`tools/sim-mm/sim_mm.py` points, `data/sim-mm/work/points_*.pqt`)

Adversarial review, 2026-12-17. Scope: `load_inputs`, `orders_for`, `added`, `cmd_points`, and the
point files they wrote. I recomputed everything with my own code (scripts in the session scratchpad,
not committed). My code reads the raw TOMLs, the parks CSVs, the production parquets and
`prices.pqt` directly. It reuses only `simulate_parks_built.read_parks()`, and only for data/sim's
park *order*, which the RNG permutations index into. I ran no clearing.

**Verdict: the point files are correct.** Every `added_mw_se3` / `added_mw_se4` value in
`points_central_combined`, `points_central_se4_only`, `points_resp_x4_combined`,
`points_ksfixed_se4_only` and `points_se3_only` matches my recomputation exactly (max abs
difference 0.0 MW over all pct, draws and QH). I found no High findings. The Medium findings are
about how the points are compared with data/sim, not about errors in the points.

## Checks passed (evidence)

1. **Park sets.**
   - **SE4.** I rebuilt the set from `data/vetoed-production-parks.csv`, then applied TOML
     `overlap.counted`, `in_scope` and `bidding_zone`, and removed Aurora. Result: **50 parks,
     11 512.1 MW, 8 offshore**. That equals data/sim `site.json` `variants.excl_uncertain_zone`
     (n_parks 50, total_gw 11.512, n_offshore 8). The two CSV/TOML disagreements are the known
     `in_scope = false` parks (taggen, liasjon), and both are correctly out.
   - **SE3.** I rebuilt the set from the 122 TOMLs in `data/wind-parks-se3/`
     (`in_scope` and `overlap.counted`). Result: **96 parks, 20 922.7 MW, 12 offshore**. It
     matches the CSV `counted` column row for row.
     - Sylen, Gävle Öst, Skidbladner and Najaderna are out. All 14 `in_scope = false` parks are
       out.
     - Every SE3 TOML has `bidding_zone = SE3`.
   - **Both zones:**
     - no slug is in both zones;
     - no overlap `site_group` crosses zones (no SE3 overlap block names an SE4 slug);
     - no park name is in both directories.
   - **Production:** every counted park has production on all 6 148 grid QH, with no NaN.
2. **MW accounting.**
   - **Multipliers:** onshore ×1, offshore ×1.171, applied per park kind in both zones. Only the
     kinds `onshore` and `offshore` occur.
   - **Units are MW:**
     - max P / nameplate is 0.69 (onshore) and 0.84 (offshore × 1.171);
     - per-park CF is 0.26–0.58;
     - mean total output on the grid is SE4 5 299 MW and SE3 10 052 MW.
   - **pct 100:** `added_mw_se4` equals the SE4 fleet total and `added_mw_se3` equals the SE3
     fleet total, in every QH.
   - **Zones:** SE3 MW appears only in `added_mw_se3`. The `se4_only` files have
     `added_mw_se3` ≡ 0, and `se3_only` has `added_mw_se4` ≡ 0.
   - **Built count:** m = floor(pct/100·n + 0.5) gives the same result as exact decimal
     round-half-up for every grid pct with n = 50, 96 and 146.
3. **Time alignment.**
   - **Keys:** both production files have identical keys: 7 300 contiguous UTC QH starts,
     2026-09-30T22:00Z to 2026-12-15T22:45Z.
   - **Grid:** the points use exactly the `prices.pqt` grid: 6 148 QH, 2026-10-11T22:00Z to
     2026-12-14T22:45Z, contiguous 15 min steps. That is the data/sim period: "end exclusive
     23:00", which is 00:00 local on 12-15. `ts_utc` is `Datetime(us, UTC)` in every file.
   - **DST:** local day 2026-10-25 has 100 QH. Production runs smoothly through
     00:00–02:00Z (no repeated or jumped hour). No 4-QH block anywhere repeats the previous hour.
   - **Lag test against eSett actual wind** (counted onshore model total against
     `se3_prodcons` / `se4_prodcons_esett` `prod_wind_mw`, 1 h differences):
     - the correlation peaks at lag 0 over the whole period (SE3 0.692, SE4 0.606);
     - before DST the peak is at −1 QH and after DST at +1 QH. The peak is flat to ±1 QH (for
       example SE3 post-DST: 0.675 / 0.690 / 0.689 at lags 0 / +1 / +2).
     - No 1 h (4 QH) shift appears at DST or anywhere else, and SE3 and SE4 behave the same.
4. **Nesting and draws.**
   - **Combined:** the orders are `argsort(default_rng([20261217, 0]).random((2000, 146)))[:k]`
     over [SE4 parks in data/sim's order, then SE3 parks sorted by slug]. My reconstruction
     reproduces every point exactly.
   - **Monotone:** per draw, both zones' added MW never decrease from one pct to the next (0
     violations over 50 draws × 20 steps × 6 148 QH, in both central files).
   - **se4_only:** the orders equal `sim.build_orders(50, default_rng([20261213, 1]))`
     (VARIANTS index 1 = `excl_uncertain_zone`), first k rows. Using all 2 000 of these orders I
     reproduce `data/sim/pct_050.pqt` `added_mw_median` for central / excl_uncertain_zone in all
     6 148 QH. The max abs difference is 0.50 MW, which is the 1 MW rounding of the stored
     float32. So the tool's first-K orders are data/sim's own permutations. The first k rows of
     `rng.random((K, n))` do not depend on K, so `[:k]` is safe.
   - **Inputs:** data/sim's recorded input hashes (prices, headroom, production, parks CSV,
     INDEX, aurora.toml) still match the files on disk, so `hb.sim_inputs()` today rebuilds the
     data/sim grid and set.
   - **se3_only:** `points_se3_only` (`default_rng([20261217, 1])` over the 96 SE3 parks) also
     reproduces exactly.

## Findings

### High
None.

### Medium

**M1. "pct" in the combined runs is not the same quantity as data/sim's pct. A comparison at
equal pct compares different SE4 builds.**
- Combined pct is a share of 146 parks. At a given pct the number of SE4 parks built is
  hypergeometric:
  - at 25 % (m = 37), 8–18 SE4 parks per draw (median 13);
  - at 50 % (m = 73), 18–32 (median 26).
- So the SE4 MW at a given pct differs from data/sim:
  - per-draw mean SE4 added at 50 % has p5/p95 1 221 / 4 536 MW in `central_combined`, against
    `se4_only` mean 2 517 MW;
  - pct 25: 126 to 2 780 MW.
- The combined distribution is much wider. Its extra width comes from the SE4/SE3 split, not
  from SE4 park choice.
- **Fix:** the comparison with the β model must run β on each combined draw's own
  `added_mw_se4` (the docstring's "beta model on the same draws" should mean this, not
  data/sim's pct). `central_se4_only` against data/sim is the clean model-vs-model comparison.
  `central_combined` is a scenario comparison, and the report should label it that way.

**M2. K = 50 (and 20) draws against data/sim's 2 000: the published data/sim numbers are not
the reference.**
- The first 50 of data/sim's orders are not a neutral sub-sample at every pct (SE4 parks,
  central). The mean added MW over draws and QH:

  | pct | all 2 000 draws | first 50 | first 20 |
  |---|---|---|---|
  | 25 | 1 334 MW | 1 359 MW | 1 434 MW |
  | 50 | 2 610 MW | **2 517 MW (−3.6 %)** | 2 567 MW |
  | 75 | 4 017 MW | 3 895 MW | 3 772 MW |

- At 50 %:
  - the per-QH median over the first 50 is on average **145 MW below** the 2 000-draw median
    (|diff| p50/p90/p99 = 159/267/343 MW);
  - for the first 20 it is 242 MW below.
  - The p5–p95 of the per-draw period mean is 1 661–3 706 MW over the first 50, against
    1 017–4 278 MW over 2 000. The tails are under-sampled.
- **Consequence:** micro-Euphemia `se4_only` p50 against data/sim's published p50 mixes a
  model difference with a 50-draw sampling difference of the same order (≈ 0.011 × 145 MW
  ≈ €1.6/MWh at β central).
- **Fix:**
  - compare against β re-run on the same first K draws (planned in `aggregate`);
  - report p5/p95 across draws as K-limited;
  - for the sensitivity runs (K = 20), say that the band is about ±10 % in added MW from
    sampling alone.

**M3. Most combined points lie outside the validated range of micro-Euphemia.**
- The tool's own constants are `VALID_SE3_MW = 5500` and `VALID_SE4_MW = 3800`. Share of
  `central_combined` points above them:

  | pct | SE3 > 5.5 GW | SE4 > 3.8 GW | max SE3 / max SE4 |
  |---|---|---|---|
  | 25 | 7.1 % | 4.8 % | |
  | 50 | 41.5 % | 25.2 % | |
  | 75 | 67.9 % | 51.5 % | |
  | 100 | 81.6 % | 65.5 % | 16.5 GW / 9.2 GW |

- This is not a bug in the points, but the page will mostly show extrapolation from the middle
  of the slider onwards.
- `aggregate` should flag it per pct (share of points beyond the validated range), as data/sim
  does with `share_qh_beyond_observed`.

**M4. SE3 central production is about 20 % low by the project's own validation, and no point
set covers it.**
- `data/vetoed-production-se3.README.md` says the SE4 calibration underpredicts the built SE3
  fleet by 22 %. The lead kept it as central, and `cf_se3_fitted_level` is about × 1.26.
- All runs use the central case in both zones. The SE3 half of every combined point is
  therefore probably low by about 20 %. That bias works against the SE3+SE4 effect the step is
  about.
- This is a lead decision, not an error. Consider a small `se3fit_combined` band run
  (K = 20, `PCTS_BAND`) with the SE3 parks scaled by `cf_se3_fitted_level / cf`, or state the
  direction of the bias in the comparison report.

### Low

- **L1. The 32 `no_fb_data` QH (2026-11-06).** The points include them, and the 15C rule
  excludes them after clearing. data/sim's published means include them. The β-on-same-draws
  comparison must drop the same 32 QH on both sides, or the means differ by about 0.5 % of the
  period before any model effect.
- **L2. pct 0 has one draw (draw 0) per QH, but other pcts have K.** That is fine for clearing.
  `aggregate` must not compute "p50 over draws at pct 0" with a group-by that expects K rows,
  or join pct 0 to other pcts by draw (draws 1..K−1 have no pct 0 row).
- **L3. Hidden dependencies of the build orders.**
  - The combined permutations index [SE4 in `read_parks()` order, then SE3 sorted by slug].
  - If a park is added to or dropped from either set, or `read_parks()` changes order, every
    combined draw changes silently.
  - The run should record the ordered slug list (or a hash of it) with the outputs.
  - The se4_only equality with data/sim also depends on `VARIANTS.index("excl_uncertain_zone")`
    staying 1.
- **L4. Vänerhavet (lake Vänern) is `kind = offshore`, so it gets the × 1.171 NREL offshore
  loss factor.** That factor was validated on DK2 sea parks. It adds about 0.1 GW of nameplate
  × 0.17 to SE3 and is negligible, but worth a footnote.
- **L5. Files in the work directory changed during the review.** `points_se3_only.pqt` and
  `points_smoke_combined.pqt` appeared, and `sim_mm.py` gained a `se3_only` build. I checked
  `se3_only` as well, and it is exact. The 8 files reviewed above were written at 05:41 by the
  version of the code I read first, and the combined/se4_only code paths are unchanged.
- **L6. The lag test shows a ±1 QH asymmetry between before and after DST** (best lag −1 before,
  +1 after, in both zones). It is within the flatness of the correlation peak and is the same in
  SE3 and SE4, which is what matters here. It is not a 15D issue. If anyone revisits the weather
  timestamps upstream, a 15-min (not 1 h) offset is the only shift consistent with the data.

## Lieutenant response (2026-12-17)

- M1 (combined pct ≠ data/sim pct): β is re-applied to each combined draw's own SE4 MW; only
  se4_only is compared with data/sim directly; the SE3 add-on uses matched SE4 MW (analysis.md).
- M2 (K = 50 subset): every comparison uses β on the same draws; published values shown for
  reference only (they agree within ~1 EUR/MWh and ~30 kr).
- M3 (validated range): flagged per pct (`share_points_outside_validated`) and decomposed in
  analysis.md; the report states it.
- M4 (SE3 production low): sensitivity run `se3fit_combined` (SE3 × cf_se3_fitted_level/cf ≈ 1.257)
  added; see the report for whether it completed.
- L1, L2: handled in aggregate. L3: park-list hash in checks.txt. L4, L6: noted.
