# data/weather: wind at the refused parks, per QH

Step 3 in TASK.md. Made by `tools/fetch-weather/fetch_weather.py`. Run it with
`uv run --package fetch-weather fetch-weather`, or add `--no-fetch` to rebuild from the
raw cache only. Status: **reviewed** by agent 3-review on 2026-12-13 (`research/review-3-weather.md`). See "Review changes" at the end.

## Files

- `<slug>.pqt`: one file per park, one row per QH.
- `locations.csv`: one row per park. It gives the requested lat/lon, the
  `cell_selection` used, the model grid cell Open-Meteo returned (`grid_lat`,
  `grid_lon`), `point_elevation_m` (Open-Meteo's 90 m DEM height at the *requested*
  point, not the grid cell's height), and the period mean wind at 100 m and 200 m.
  Use it to check that each park landed on a sensible cell.

## Schema (`<slug>.pqt`)

| column | type | meaning |
|---|---|---|
| `ts_utc` | datetime[us, UTC] | start of the delivery QH |
| `wind_speed_100m_m_s` | float32 | wind speed 100 m above ground, m/s, mean over the QH (see below) |
| `wind_speed_200m_m_s` | float32 | wind speed 200 m above ground, m/s, same treatment |
| `source` | string | `open-meteo:historical-forecast:ecmwf_ifs` |

There is no wind direction. Step 4 does not need it (YAGNI).

## Period

From `2026-10-01T00:00` CET (`2026-09-30T22:00Z`) to the end of the latest CET day
with a published day-ahead auction (tomorrow, CET), capped at `2027-01-01T00:00` CET.
The current build runs up to `2026-12-14T22:45Z`, which is 7204 QH. That includes the
100-QH day on 2026-10-25. Re-running extends the period.

## Source and why

The source is the **Open-Meteo historical-forecast API**
(`historical-forecast-api.open-meteo.com/v1/forecast`), with the model **pinned to
`ecmwf_ifs`** (ECMWF IFS HRES, about 9 km grid, hourly). It is free and needs no auth.
This API stitches together the first hours of each successive model run. So the
values are short-lead forecasts, not a reanalysis.

What decided it (tests 2026-12-13, scripts were throwaway):

1. **Skill against real SE4 wind output.** We took 8 points spread over the SE4 onshore
   fleet, applied a generic power curve and averaged them. We then correlated that
   with Nord Pool SE4 actual wind production, 676 QH from 2026-12-06 to 12-12. All
   models came out close: ECMWF IFS 0.893, IFS 0.25° 0.904, ICON-EU 0.891, ICON-D2
   0.888, Météo-France 0.887, GFS 0.876, DMI HARMONIE 0.840 and KNMI HARMONIE 0.839.
   The 2 km models are no better at this scale. One week is too short to rank models
   finely, but it rules out a clearly better alternative.
2. **`best_match` is ECMWF IFS here.** Its 100 m values equal `ecmwf_ifs` exactly. We
   pin the model because `best_match` mixes models per variable. For example, its
   10 m wind comes from MetNo Nordic and its 100 m wind from IFS. `best_match` can also
   change without notice.
3. **Heights that carry real information.** We wanted several heights so that hub
   height could be interpolated rather than assumed. But Open-Meteo's
   `wind_speed_80m` and `wind_speed_120m` are a **fixed profile scaled from 100 m** in
   IFS, DMI and best_match. The 80→100 and 100→120 shear exponents were 0.115 ± 0.002
   and 0.112 ± 0.003 at every point and in every hour. So they add nothing over a fixed
   shear. ICON's 120 m is synthetic in the same way. IFS **200 m** varies on its own: at
   an inland Skåne point the hourly 100→200 m exponent has a median of 0.37 and a std of
   0.13 (stable boundary layers over forest), and offshore it is about 0.03 ± 0.08. That is
   plausible physics, so we store 100 m and 200 m. We do not store IFS `180m`: it is 200 m scaled by a fixed profile (the 180→200 m exponent is 0.106 ± 0.008 in every hour).
4. **Coverage.** The IFS global grid covers every site, including the far offshore
   ones (Aurora at 17.6°E, Södra Victoria). ICON-D2's domain edge is about 58°N/20°E.
   Every park has a complete period, with no nulls.
5. **QH resolution.** Open-Meteo's `minutely_15` for these models is interpolated from
   hourly data (mean deviation from linear interpolation is 0.01–0.03 m/s). It also
   scored no better against actuals, so we interpolate the hourly data ourselves.

Also tested: hub height helps. In the same SE4 fleet check, interpolating IFS 100/200 m
to hub height with the per-hour exponent raised r from 0.894 at 100 m to 0.903 at
120 m, 0.911 at 140 m and 0.919 at 160 m. Part of that may come from the uncalibrated
power curve, but it supports storing the second height.

## Processing

- **Grid cell.** Open-Meteo picks the grid cell. Offshore parks use
  `cell_selection=sea` and onshore parks use `cell_selection=land` (the default). With
  `land`, an offshore park near the coast gets a land cell. For example, Sjollen in
  Öresund gives 5.6 m/s on a land cell against 6.9 m/s on a sea cell at
  2026-12-12T12Z. All offshore parks ended up on sea cells.
- **Hourly to QH.** Open-Meteo's hourly wind is an instantaneous value at the top of
  the hour. Each QH value is the linear interpolation at the **QH midpoint**
  (`ts_utc + 7.5 min`). That approximates the QH mean of a linearly varying speed. No
  other smoothing is applied, and values are rounded to 1 mm/s.
- **Parks.** The parks come from `data/wind-parks/*.toml` (`slug`, `kind`,
  `location.lat/lon`) when those files exist. Until then they come from the
  `data/wind-parks/INDEX.md` rows with coordinates: 64 of 68. `mortorp`, `simmarp`,
  `trollestorp` and `skogle` have no coordinates yet, so they have no file. Parks
  with the same coordinates get identical files, for example the two Stora Moshult
  rows and the two Blekinge Offshore rows. Re-run the tool after step 2b, because
  TOML coordinates replace the INDEX ones.

## Hub height (for step 4)

Method (revised in review): compute a per-QH exponent `α = ln(v200 / v100) / ln 2`.

- For 100 ≤ hub ≤ 200 m: `v_hub = v100 · (hub_m / 100)^α` with α **unclamped**. This is
  interpolation, so v_hub always lies between v100 and v200. Clamping α here would only
  push v_hub away from both model levels.
- Outside 100–200 m (extrapolation only): clip α to [0, 0.3]. Use
  `v100 · (hub/100)^α` below 100 m and `v200 · (hub/200)^α` above 200 m.

200 m is slower than 100 m in 2.5% of onshore QH and 9.6% of offshore QH (low-level jets
or mixing). The interpolation handles that without special cases.

**Sensitivity.** The inland shear is large (median α ≈ 0.37), so a 150 m hub is about 17%
faster than 100 m on average, against about 3% offshore. Step 4 should compare this with
a fixed α (for example 0.14 onshore / 0.08 offshore). It should calibrate both against
SE4 actual wind production (existing fleet at its own hub heights) before picking the
central case.

## Raw cache and re-runs

Raw JSON responses are cached in `data/raw/open-meteo/weather/` (gitignored, about
3.6 MB). There is one file per (UTC-month chunk, cell selection), and each file is a
dict keyed by the location `"lat,lon"`. A new park only fetches its own location.

A cached location counts as final only if it was **fetched** more than 3 days after its
chunk ended. The check uses `_request.fetched_utc` in the cache. Until then it is fetched
again on every run, because its last hours may be longer-lead forecasts. The values after
the run time (currently 2026-12-13 about 23Z to 2026-12-14) come from the latest
forecast run at fetch time. They are placeholders, not the information the day-ahead
auction had. The next run replaces them with short-lead values.

Requests batch 25 locations and sleep 2 s between calls. A full fetch for 64 parks is
9 requests.

## Validation (2026-12-13 build)

- 64 files, each with 7204 rows. `ts_utc` is unique, sorted and strictly 15 min apart.
  Every CET day has 96 QH, except 2026-10-25 with 100.
- There are no nulls or NaNs. 100 m ranges from 0.07 to 24.3 m/s and 200 m from 0.10
  to 25.9 m/s. The largest QH-to-QH step is 2.1 m/s. Period mean at 100 m: onshore
  6.2–7.4 m/s, offshore 7.4–9.9 m/s (Öresund lowest, east of Öland highest).
- **Spot check against the earlier forecast-API values** (100 m, 2026-12-12, UTC
  08/13/17):
  - 55.70N 15.10E: hourly 10.06/10.94/11.70, expected 10.1/10.9/11.7.
  - 56.16N 13.77E: hourly 6.48/5.79/7.30, expected 6.5/5.8/7.3.

  The mean of the two QH around each hour is 10.06/10.95/11.70 and 6.51/5.81/7.27.
- **Cross-check against ERA5** (archive API, 0.25°, hourly, 100 m, 2026-12-01..07,
  168 h):

  | park | r | bias (IFS − ERA5) | RMSD |
  |---|---|---|---|
  | `triton` | 0.979 | +0.05 m/s | 0.66 m/s |
  | `skackarp` | 0.957 | +0.18 m/s | 0.65 m/s |
  | `nycklemossen` | 0.938 | −0.02 m/s | 0.64 m/s |

  ERA5 shows no systematic disagreement.

## Second source?

**Not as a production input.** ERA5 agrees closely (above). It also lags about 5 days,
is coarser (0.25°) and has no independent upper level. The 2 km regional models did
not beat IFS against SE4 actuals. A cross-check that matters more is in step 4:
compare the simulated capacity factor at existing SE4 parks with Nord Pool SE4 actual
wind output over the full period. That tests the weather, the shear and the power curve
together. If a reviewer wants a weather sensitivity, re-run with `MODEL = "icon_eu"`
(which gives 80/180 m, not 200 m, so `HEIGHTS` would change). That is one constant to
change.

## Caveats

- This is model data at a 9 km grid cell, not turbine measurements (see TASK.md
  caveats). Sub-grid terrain and forest effects are not resolved.
- A historical forecast stitches successive runs together, so small jumps can occur
  at run seams.
- The three near-coast offshore sites (Taggen, Sjollen, Valgrundet) sit on mixed coastal
  sea cells. They have lower 100 m wind (7.4–7.8 m/s) and onshore-like shear (median
  α 0.14–0.20) compared with the open-sea sites (α ≈ 0.04). That is probably partly real
  (coastal boundary layer) and partly the 9 km cell.
- Onshore `land` cells can be up to 8.4 km from the requested point (Karnebo), because
  Open-Meteo picks a nearby cell with similar elevation.
- Coordinates in INDEX.md are about ±0.01° onshore and about ±0.2° offshore.

## Review changes (agent 3-review, 2026-12-13)

Full findings are in `research/review-3-weather.md`. An independent refetch of 4 parks
(far offshore, near-coast offshore, inland, near-coast onshore) over the DST day, the
month seams and the forecast tail matched to 0.0005 m/s.

- **Fixed a cache bug.** Finality used to be judged by today's date against the chunk end.
  So a month chunk fetched *before* the month ended (with forecast hours at its end)
  became "final" if no run happened in the 3 days after the month ended, and its forecast
  hours stayed in the data. Finality is now judged per location from `fetched_utc`.
  Re-run result: the values are unchanged.
- Added a check that the grid cell is the same in every month chunk.
- Hub-height advice: no clamp inside 100–200 m, and clip α to [0, 0.3] only when
  extrapolating. Added a sensitivity requirement for step 4.
- Wording: 180 m is 200 m scaled by a fixed profile. The negative-α share is now split
  by kind. The forecast tail is no longer described as day-ahead market information.
  Added caveats on coastal cells and cell distance.

## SE3 parks (step 15A)

Same source, model, heights, processing and schema as above. Only the park list, the raw
cache and the period end differ.

- **Run:** `uv run --package fetch-weather fetch-weather --zone SE3` (add `--no-fetch` to
  rebuild from the cache).
- **Parks:** `data/wind-parks-se3/*.toml` only (`slug`, `kind`, `location.lat/lon`). There is
  no INDEX.md fallback. Every TOML gets a file, `in_scope = false` included, as for SE4.
- **Files:** `data/weather/<slug>.pqt` next to the SE4 files, plus `locations-se3.csv` (same
  columns as `locations.csv`). The tool exits before fetching if an SE3 slug is also an SE4
  slug (SE4 TOML stem, INDEX.md row or `locations.csv` row), so it cannot overwrite an SE4
  file.
- **Raw cache:** `data/raw/open-meteo/weather-se3/` (gitignored). The SE4 cache in
  `data/raw/open-meteo/weather/` is never read or written in SE3 mode.
- **Period:** the same QH as the SE4 files. The exclusive end defaults to the last `ts_utc`
  of the first park in `locations.csv`, + 15 min. That is currently `2026-12-15T23:00Z`, 7300
  QH from `2026-09-30T22:00Z`. `--end-utc <ISO time>` overrides it, in either zone.
- **Seam caveat:** the SE3 files are fetched later than the SE4 files. Hours that were still
  forecasts when SE4 was fetched (the last ~1–2 days) can differ slightly between the zones
  until both are re-run with final values.
- **Test options:** `--parks-dir`, `--out-dir` and `--raw-dir` redirect the inputs and
  outputs, for example to `$TMPDIR`. A test on 2026-12-16 with two dummy points (Karlstad
  onshore, off Gotland on a sea cell) wrote 7300-row files whose schema and `ts_utc` equal
  `triton.pqt`.

### SE3 build (2026-12-17)

- 122 files (one per `data/wind-parks-se3/*.toml`) plus `locations-se3.csv`, run by the
  lieutenant. Every file has 7 300 rows from 2026-09-30T22:00Z to 2026-12-15T22:45Z, with no
  nulls. The `ts_utc` values equal the SE4 files'.
- **Mean wind over the period**, median across parks (range in brackets):

  | kind | parks | cell | 100 m | 200 m | median per-park α (100→200 m) | requested point → grid cell |
  |---|---|---|---|---|---|---|
  | onshore | 106 | `land` | 6.9 m/s (6.2–8.6) | 8.9 m/s | 0.38 (0.21–0.43) | median 3.7 km, max 9.2 km (Kungbergen) |
  | offshore | 16 | `sea` | 10.0 m/s (8.1–10.9) | 10.6 m/s | 0.07 (0.04–0.20) | median 5.1 km, max 9.0 km (Olof Skötkonung) |

- **The lowest offshore 100 m means are at sheltered or near-coast sites.** Håkefjord 8.1,
  Marviken 8.5, Vänerhavet (lake Vänern, `sea` cell) 8.5 and Simpevarp 8.8 m/s. These are
  like the SE4 coastal cells (Taggen, Sjollen, Valgrundet). The highest are the Bothnian Sea
  sites Sylen and Gävle Öst (10.9 m/s). Both are `in_scope = false`. The four sheltered
  cells also have the highest offshore shear (median per-QH α 0.12–0.20, against 0.04–0.07
  in open sea), like the SE4 coastal cells. (Reviewer check, 2026-12-17: all 16 offshore
  parks are on `sea` cells, all 106 onshore on `land` cells; Vänerhavet's cell is 2.3 km
  from its point, model elevation 59 m, i.e. the lake surface.)
- Onshore inland shear is as strong as in SE4 (median α ≈ 0.38). The fixed-α central case in
  step 4 is therefore again the lower choice.
- **`stora-vadern.pqt` was overwritten.** Before this run, `data/weather/stora-vadern.pqt` was
  a stale SE4-era file. Stora Vädern was moved from the SE4 main table to the uncertain list
  (VBK ELID SE3), so the file was not in the SE4 TOMLs, the INDEX main table, `locations.csv`
  or `vetoed-production.pqt`. Nothing in SE4 used it.
  - The SE3 run overwrote it with the SE3 park of the same slug. The slug-collision guard did
    not stop it: the guard checks SE4 TOML stems, INDEX.md main-table rows and `locations.csv`,
    and the old file was in none of them.
  - The file now belongs to SE3 and appears in `locations-se3.csv`.
