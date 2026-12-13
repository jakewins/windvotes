# Review of step 3 (per-park weather)

Reviewer: agent 3-review, 2026-12-13. Scope: `tools/fetch-weather/`, `data/weather/*.pqt`,
`data/weather/locations.csv` and `data/weather/README.md`. I tried to find errors, not to
approve. My throwaway scripts were in `$TMPDIR/rev3/scripts/` and are not committed.

## Verdict

**The data is correct and can be trusted for step 4. One latent cache bug is fixed. The
README's hub-height advice needs one correction. The shear is the largest modelling
uncertainty that step 4 inherits.**

- I refetched the parquet values independently, with a different request shape, and they
  match to float32 rounding (max |Δ| = 0.0005 m/s). The DST day, both month seams, the
  start of the period and the forecast tail all match.
- Every park sits on a grid cell of the right type. Offshore parks get sea cells and
  onshore parks get land cells. No cell is implausibly far away.
- The claim about 80/120 m being fixed and 200 m being independent holds. 180 m turns out
  to be 200 m scaled by a fixed profile.
- **Bug (fixed):** forecast values could persist in the cache for good. The tool decided
  whether a month chunk was final from *today's* date, not from *when the chunk was
  fetched* (finding 1).
- Inland IFS shear from 100 to 200 m is large (median α ≈ 0.37). At a 150 m hub that gives
  a period-mean wind about 17% above 100 m, which is roughly +35–50% energy in the
  mid-curve. The model output is genuine, but step 4 must calibrate it and show its
  sensitivity (finding 3).

## Findings

| # | severity | finding | status |
|---|---|---|---|
| 1 | **high (latent)** | **Forecast values could stay in the cache.** `final = (today - b).days > 3` judged a chunk final from today's date. Example: a run on Nov 29 writes `…_2026-11-01_2026-11-30.json`. Because `last_day` is tomorrow, its last ~30 h are forecasts. If the next run is on Dec 4 or later, that file counts as final, is never refetched, and the Nov 29–30 forecasts stay in the data with no warning. This happens whenever no run falls in the 3-day window after a month ends, or whenever the study end (Dec 31) chunk was last fetched before Jan 1. The current build is not affected: Oct and Nov were fetched on Dec 13, well after they ended. | **Fixed.** Finality is now judged per cached entry: an entry is kept only if its `_request.fetched_utc` is more than `FINAL_AFTER_DAYS` after the chunk end. I re-ran the tool. It refetched only December, and all 64 files and `locations.csv` came out with identical values (max diff 0). |
| 2 | medium | **The README's clamp advice is wrong inside 100–200 m.** For 100 ≤ hub ≤ 200, `v100·(hub/100)^α` with the unclamped α = log2(v200/v100) is an *interpolation*. It always lies between v100 and v200, so it cannot blow up and needs no clamp. Clamping α to [−0.2, 0.6] would cut 3.0% of onshore QH (α > 0.6) and 1.6% (α < −0.2) and push hub wind away from both model levels. Clamping matters only when extrapolating (hub < 100 m or > 200 m). | README "Hub height" section rewritten (method below). |
| 3 | medium (for step 4) | **The inland shear is large, and the hub factor depends on it.** Nov 1 – Dec 12 hourly at inland cells: α(100→200) median 0.37–0.39, std 0.17–0.20, p95 0.51–0.62. α(10→100) is only 0.27, and the two are uncorrelated (r = 0.00–0.17). So 200 m is genuinely independent, but IFS puts *more* shear above 100 m than below it. That is plausible for persistently stable winter boundary layers over forest, but I can't confirm it without mast data. The day/night split is small (hub-150 factor 1.156 day, 1.173 night), so the shear is not just a night-time effect in Nov–Dec. Mean v_hub/v100 at inland Horshaga is 1.07 (120 m), 1.17 (150 m) and 1.23 (170 m). Offshore it is 1.01, 1.03 and 1.03. In the inland mid-curve this is a +35–50% energy effect, the biggest single knob in step 4 after the power curve. | Recommendation to step 4 (below). |
| 4 | low | **Cell selection is correct, with two caveats.** All 15 offshore grid cells have DEM elevation 0 (open water). For every offshore park, `sea` and `nearest` return the same cell. For every onshore park `land` = `nearest`. Requested-to-cell distance is 0.3–8.4 km. The farthest are Karnebo 8.4, Horshaga 7.4, Bostorp 7.2 and Herråkra 6.8 km. These exceed the ~4–5 km nearest-cell radius because Open-Meteo's `land` mode picks a nearby cell with similar elevation. That is acceptable at this resolution. Caveat (a): the three near-coast offshore sites, Taggen, Sjollen and Valgrundet, are on mixed coastal sea cells. Their 100 m mean is low (7.4–7.8 vs 8.5–9.9 m/s for the others), and they have onshore-like shear (median α 0.14–0.20 vs 0.04–0.05). This is probably real coastal physics, plus a 9 km cell that can't resolve a site a few km offshore. It is a caveat for those three parks, not an error. Caveat (b): the `land` choice for coastal onshore parks gives 0.4–1.2 m/s less than `sea` would. That is correct for onshore turbines. | README caveat added. |
| 5 | low | **Wording: "origin unclear" for 180 m.** The 180→200 m exponent is 0.106 ± 0.008 in every hour at every point I tested, so Open-Meteo's 180 m is 200 m scaled by a fixed profile, just as 80/120 m come from 100 m. That is a good reason to leave it out. Confirmed: 80→100 m α = 0.115 ± 0.004 and 100→120 m α = 0.112 ± 0.005 (v120/v100 = 1.0207 ± 0.001; the small spread is rounding). ECMWF's HRES catalogue has 100 m and 200 m u/v as their own parameters (100u/100v 228246/7, 200u/200v 228239/40), both diagnosed from model levels. So 200 m is model-derived, not a profile assumption. | README updated. |
| 6 | low | **"4.2% of QH have α < 0" mixes onshore and offshore.** Onshore it is 2.5% and offshore 9.6% (Arkona 15%). | README updated. |
| 7 | low | **The forecast-tail wording overclaims.** The README said the tail (run time → end of tomorrow) "matches the information the day-ahead market had". The tail comes from whichever run was latest at fetch time (here lead 1–25 h, from a run after the 12:00 CET auction), so it isn't the DA-auction information set. The counterfactual should use realised weather anyway. The tail is a placeholder that the next run replaces. | README reworded. |
| 8 | info | **Nothing checks that the grid cell is the same in every chunk.** `grid_lat/lon` in `locations.csv` came from the first chunk only. I checked by hand that it is constant. | Added an assertion in `build_one`. |
| 9 | info | **Timezone pitfall (no effect on this build).** With `timezone=Europe/Stockholm`, Open-Meteo applies one UTC offset to the whole request. A local Oct 24–26 request returned 72 hours, not 73. The tool requests `GMT`, which is correct, and should keep doing so. | None needed. |

## Independent value check (passed)

Script: one location per request, `timezone=Europe/Stockholm` plus `timeformat=unixtime`
(so the time path differs from the tool's GMT strings), my own interpolation to QH
midpoints, compared row-by-row with the parquet.

| park | type | cell selection | grid cell | QH values compared | max abs diff |
|---|---|---|---|---|---|
| `aurora` | far offshore (17.6°E) | sea | 56.766, 17.547 | 2456 (100 + 200 m) | 0.0005 m/s |
| `sjollen` | near-coast offshore (Öresund) | sea | 55.641, 12.961 | 2456 | 0.0005 m/s |
| `horshaga-boestad-2019` | inland (306 m) | land | 57.118, 15.254 | 2456 | 0.0005 m/s |
| `nycklemossen` | near-coast onshore | land | 56.907, 16.295 | 2456 | 0.0005 m/s |

Windows: Sep 30–Oct 2 (period start), Oct 24–26 (DST), Oct 31–Nov 1 and Nov 30–Dec 1
(cache-chunk seams), Nov 17, Dec 8, and Dec 13–15 (forecast tail). Every file has
7204 rows from `2026-09-30T22:00Z` to `2026-12-14T22:45Z`. Every CET day has 96 QH, except
2026-10-25 with 100. Schema: `ts_utc Datetime(us, UTC)`, two Float32 columns and `source`
String.

The midpoint interpolation is the exact QH mean of the linear hourly interpolant. A QH
never crosses an hour boundary, so the mean of a linear segment equals its value at the
midpoint.

## Recommended hub-height method for step 4

```
r      = v200 / v100                       # both > 0 (min in data 0.07 m/s)
alpha  = ln(r) / ln 2                      # per QH, unclamped
if 100 <= hub <= 200:
    v_hub = v100 * r ** log2(hub / 100)    # = v100 * (hub/100)**alpha; lies between v100 and v200
else:                                      # extrapolation only
    a = clip(alpha, 0.0, 0.3)
    v_hub = v100 * (hub / 100) ** a if hub < 100 else v200 * (hub / 200) ** a
```

- Do not clamp inside 100–200 m. It is interpolation and is bounded by the two model
  levels.
- Hub heights come from the TOMLs, with a documented default by kind. Count how many fall
  outside 100–200 m, because only those use the clipped extrapolation.
- **Sensitivity to report:** run step 4 with (a) the per-QH α above and (b) a fixed
  α = 0.14 onshore / 0.08 offshore. Calibrate against SE4 actual production: simulate the
  existing SE4 fleet at *its* hub heights (~80–120 m), and compare the capacity factor
  and its correlation with Nord Pool SE4 actual wind. If the per-QH α overshoots the
  actual capacity factor, the inland 200 m shear is too strong and (b), or a calibrated
  factor, should be the central case.

## What I changed

- `tools/fetch-weather/fetch_weather.py`:
  - The cache-finality check is now per entry and uses `fetched_utc` (finding 1). The
    unused `today` variable is removed and the docstring updated.
  - A grid-cell-consistency check across chunks is added (finding 8).
- Re-ran `uv run --package fetch-weather fetch-weather`. Only the December chunk was
  refetched. All values are unchanged (max diff 0, same cells).
- `data/weather/README.md`:
  - Rewrote "Hub height", "Raw cache and re-runs" and the 180 m wording.
  - Added the coastal-cell caveat.
  - Added a "Review changes" section.

Sources: [ECMWF HRES Set I parameter list](https://www.ecmwf.int/en/forecasts/datasets/set-i),
[ECMWF open data](https://www.ecmwf.int/en/forecasts/datasets/open-data).
