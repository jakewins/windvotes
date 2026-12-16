# Review 15A: tools for SE3 (validate-parks, fetch-weather, compute-production)

Reviewer: adversarial code review, 2026-12-16. Scope: the uncommitted changes in
`tools/validate-parks/validate_parks.py`, `tools/fetch-weather/fetch_weather.py`,
`tools/compute-production/compute_production.py`, `data/weather/README.md` (SE3 section), the new
`data/vetoed-production-se3.README.md` and `data/vetoed-production-se3-validation.csv`.

**Verdict: pass, with three small fixes applied (below).** SE4 behaviour is byte-identical. The
SE3 mode works end to end, and the SE3 fleet validation reproduces byte for byte.

## What I verified

- **SE4 validator, unchanged.** I ran the old (`git show HEAD:`) and new validator on SE4, with no
  arguments and with `data/wind-parks/*.toml --require-review`. Output is identical
  (`61 files checked, 0 problems`).
- **SE4 compute-production, unchanged.** I ran the old and new code with `--no-fetch`, with
  outputs redirected to `$TMPDIR` by monkeypatch. `vetoed-production.pqt`, `-parks.csv` and
  `-validation.csv` are byte-identical between old and new, and also identical to the committed
  files in `data/`. Stdout differs only in the output path. I re-ran this after my fixes.
- **SE4 fetch-weather, unchanged.** I ran old and new with `--no-fetch` on a *copy* of
  `data/raw/open-meteo/weather/`, with `period_end` pinned to 2026-12-15T23:00Z and outputs
  in `$TMPDIR`. All 61 `.pqt` files and `locations.csv` are identical between old and new and to
  `data/weather/`, and the cache copy is unchanged. The SE4 caches in `data/raw/open-meteo/weather/`
  and `se4-fleet/` still have their 2026-12-14 mtimes, so the SE3 work has not rewritten them.
  No SE4 file in `data/` changed.
- **SE3 period.** `se4_end()` = max `ts_utc` of the first `locations.csv` park (arkona) + 15 min
  = 2026-12-15T23:00Z. That gives 7300 QH, last QH 22:45Z, the same as `triton.pqt`.
- **SE3 end to end, with 2 dummy TOMLs** in `$TMPDIR/rev15a/se3/wind-parks-se3/`. One is onshore
  near Karlstad and counted. The other is offshore near Gotland with `in_scope = false`. The test
  used a copy of the engineer's raw test cache.
  - `fetch-weather --zone SE3 --no-fetch --parks-dir/--out-dir/--raw-dir` wrote 2 × 7300-row
    files. Their schema and `ts_utc` equal `triton.pqt`. It also wrote `locations-se3.csv`.
  - A slug collision (`triton.toml` in an SE3 folder) makes fetch-weather exit before it writes
    anything. The validator reports "slug 'triton' is also an SE4 park". After fix 3, compute-production
    exits on it too.
  - The validator catches a zone mismatch (`bidding_zone = "SE4"` in the SE3 folder) and a point
    outside the bounds (lat 62.0). `--zone` with no value, and an unknown zone, both exit 1 in all
    three tools (compute-production only after fix 1).
  - compute-production `--zone SE3 --no-fetch`, with paths monkeypatched to `$TMPDIR`:
    - `counted` is false for the `in_scope = false` park and true for the other.
    - `cf_case_*` equal cf × the `tools/simulate-parks-built` `PRODUCTION_CASES` multipliers
      (0.92/1.0, 1.0/1.171, 1.15/1.25), which I checked against the sim source and by hand on
      the output.
    - `cf_se3_fitted_level / cf` = 1.2565 = 1.073 / 0.854 for both kinds. The level comes from the
      validation table (fixed shear, smoothing 0.75, `fitted_loss`), not from a constant.
    - The physics constants are untouched, and `sens_args` keeps the SE4 sensitivities in order.
- **SE3 fleet selection.**
  - VBK has 938 SE3 turbines with status "Uppförd" (3 459.8 MW). The `TIV_ID → TIO_ID` join has
    no duplicates, every built turbine joins to an area, and every one has an ELID.
  - Only 5 SE3 turbines lack hub/rotor data: Lebo, `SG-6,6-155`, tip 200 m. The fallback gives
    rotor 155 and hub `round(122.5)` = 122. SE4 has none, so its fleet is unchanged.
  - Vindpark Vänern (10 × 3 MW) is in VBK as SE3.
- **Installed MW.** Running `pdftotext -layout` on `data/raw/greenpowersweden/kvartalsstatistik-q1-2026.pdf`
  confirms the chart "Fördelning av vindkraft per elområde": SE3 **4 721** "I drift", 356 under
  construction (SE1 3 144, SE2 8 033, SE4 2 693, total 18 591).
- **Validation numbers.** I reproduced them through the full SE3 run with `--no-fetch`. The
  written validation CSV is **byte-identical** to `data/vetoed-production-se3-validation.csv`.
  The central (`se4_cal`) row gives r 0.964, model CF 0.281 vs actual 0.360, bias −375 MW,
  RMSE 476 MW, p95 0.570/0.700. The SE3-fitted level is 1.073 and coverage is 3 460 / 4 721
  = 73.3 %.
- **Time alignment.** `se3_wind_mw` has native resolution 15 min over 2026-09-30T22:00Z to
  2026-12-11T22:45Z, and is null afterwards. Rows are matched to the QH grid by an exact
  timestamp assert. `data/market/se3_prodcons.pqt` `prod_wind_mw` equals `se3_wind_mw` within
  1.9 MW on the 6 916 shared QH (means 1 699.90 vs 1 699.90).

## Findings

### High
None.

### Medium
- **M1 (fixed). compute-production SE4 took its period from an arbitrary `data/weather/*.pqt`.**
  The code read `next(WEATHER.glob("*.pqt"))`. SE3 files now live in the same folder, so an SE4
  run could take its start and end from an SE3 file. If the zones are ever re-fetched to
  different ends, the SE4 validation window and the park series would silently disagree. Fix: both
  zones read `parks[0]`'s own file. Today all files share one period, so SE4 output is still
  byte-identical (re-verified).
- **M2 (fixed). `compute-production --zone` with no value fell back to SE4.** The parse used
  `"--zone" in sys.argv[:-1]`, so a trailing `--zone` silently ran SE4 and rewrote the SE4
  outputs. Without `--no-fetch` it also refetched the SE4 fleet cache. It now exits with
  "--zone needs a value".

### Low
- **L1 (fixed). compute-production SE3 did not guard slug collisions.** An SE3 TOML whose slug is
  also an SE4 slug would silently read the SE4 park's weather file. The validator and fetch-weather
  already refuse such a slug, so this is defence in depth: `load_parks` now exits on a clash.
- **L2 (not changed; lead's choice). The validation ends on 2026-12-11.** `se_zones_q4_2026.pqt`
  ends there, while `data/market/se3_prodcons.pqt` covers the full 7 300 QH weather period. I ran
  the same code against `se3_prodcons` over 7 300 QH: r 0.961, model CF 0.277 vs 0.354, bias
  −365 MW, fitted level 1.071 (against 1.073). That is immaterial. Keeping the earlier end also
  keeps the fleet weather's forecast hours (after about 12-13) out of the validation, as the
  README caveat says. The SE4 tool uses `data/market/se4_prodcons.pqt`. For symmetry the lead
  may switch SE3 to `se3_prodcons.pqt` (`prod_wind_mw`) when the fleet weather is final.
- **L3. Installed capacity is as of Q1 2026, but the validation window is Q4 2026.** Up to 356 MW
  was under construction. If any of it came online before October, the actual CF is overstated
  by up to about 7 %, which would push the SE3-fitted level down by the same amount. A web search
  (2026-12-16) found no Q2/Q3 2026 Green Power Sweden report, so 4 721 MW is still the best
  sourced figure. I verified the local PDF; I did not re-fetch the cision URL.
- **L4. `fetch-weather --end-utc` with a naive time** (no `Z` or offset) is read as local time by
  `astimezone`. This is test-only and documented with `Z`. Not changed.
- **L5. The validator's site_group check is per invocation.** If SE3 and SE4 files are validated
  in one call, groups with the same name in both zones are pooled. The default per-zone runs
  are fine.
- **L6. `zone_of` uses the folder name.** Any folder named `wind-parks-se3` counts as SE3, which
  is also what makes temp-dir tests work. Fine as is.
- Ruff: the 4 remaining warnings (UP017, SIM102) were already in HEAD. The diff adds none.

## Changes made (all in `tools/compute-production/compute_production.py`)
1. `main()`: a trailing `--zone` exits with "--zone needs a value" (M2).
2. `main()`: the period comes from `WEATHER / f"{parks[0].slug}.pqt"` in both zones, with the old
   glob only when there are no parks (M1).
3. `load_parks()`: in SE3 mode, exit if a slug equals an SE4 TOML stem (L1).

After the changes I re-ran: SE4 compute outputs byte-identical to old and to `data/`, and the SE3
validation CSV byte-identical to `data/vetoed-production-se3-validation.csv`. No other files were
changed, and nothing in `data/` was written.
