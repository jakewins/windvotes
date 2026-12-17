# data/vetoed-production.pqt: counterfactual output of the refused SE4 parks

Step 4 in TASK.md. Made by `tools/compute-production/compute_production.py`:
`uv run --package compute-production compute-production` (add `--no-fetch` to use the raw
caches only). Status: **reviewed (agent 4-review, 2026-12-13, research/review-4-production.md: method ok with
caveats; offshore level is disputed, see below) and PROVISIONAL**. Step 2b is in progress: parks
with a TOML use it, all others still come from `data/wind-parks/INDEX.md` (see Capacity).
The parquet carries the key-value metadata `provisional=true`. Re-run once the TOMLs exist.

**Update 2026-12-17 (rule A, review-final-2).** Regenerated with `--no-fetch`; all 61 parks now come from TOMLs, the pqt and validation CSV are byte-identical, and the parks CSV's `counted` now also requires `in_scope` (as for SE3), so liasjon, taggen, bivatrygg, grindtorpet and sjollen are `counted = false`. Counted now: **48 parks, 16 583 MW** (incl. Aurora 5.5 GW), mean 7 123 MW (CF 0.430). The tables below are older (49 parks, 17.8 GW) and predate these decisions.

## Files

| file | content |
|---|---|
| `vetoed-production.pqt` | One row per (park, QH): `ts_utc` (datetime[us, UTC], QH start), `slug` (string), `production_mw` (float32, MW at the grid connection, after losses). It includes all parks, counted or not; step 6 filters on `overlap.counted`. |
| `vetoed-production-parks.csv` | Per park: kind, counted, nameplate and its basis, hub height, curve, loss, mean MW, capacity factor (CF) over the period and per CET month, and the CF under each sensitivity (`cf_per_qh_alpha`, `cf_wind_scaled`, `cf_uncalibrated`,
`cf_offshore_nrel_loss`). |
| `vetoed-production-validation.csv` | The model applied to the built SE4 fleet, compared with Nord Pool SE4 actual wind, over a grid of shear mode × smoothing × wind scale, with the prior and fitted loss levels. |

The period is whatever `data/weather/` covers. Currently that is 2026-09-30T22:00Z to
2026-12-14T22:45Z (7204 QH; the last ~1.5 days are forecasts until step 3 is re-run). 57
parks: the 61 INDEX rows minus `mortorp`, `simmarp` and `skogle` (no coordinates, so no
weather file) and `trollestorp` (no coordinates, turbines or MW).

## Model (per park, per QH)

```
v_hub = hub_speed(v100, v200, hub_m, kind)        # shear, see below
P     = nameplate_mw × (1 − loss_kind) × farm_curve_kind(v_hub)
loss_kind = 1 − (1 − LOSS_PRIOR_kind) × LEVEL_CAL
```

| item | central choice | source |
|---|---|---|
| Wind | Open-Meteo historical forecast, ECMWF IFS 100 m and 200 m, QH (`data/weather/<slug>.pqt`, step 3) | data/weather/README.md |
| Shear | **fixed α = 0.14 onshore, 0.08 offshore**: `v100·(hub/100)^α` | the step-3 review (research/review-3-weather.md) asked for this as the sensitivity case, and for it to be central if per-QH α overshoots. It does (see Validation). |
| Shear (sensitivity) | per-QH `α = ln(v200/v100)/ln 2`, unclamped for 100 ≤ hub ≤ 200 m (interpolation). Outside that range, α is clipped to [0, 0.3] and extrapolated from v100 (below 100 m) or v200 (above 200 m). | research/review-3-weather.md, "Recommended hub-height method" |
| Onshore curve | **NREL 2023 "Bespoke" 6 MW, 170 m rotor** (`2023NREL_Bespoke_6MW_170`; 264 W/m², cut-in 3.25, rated ~12, cut-out 25 m/s) | NREL turbine-models (BSD-3), https://github.com/NREL/turbine-models, copy in `data/raw/nrel-turbine-models/`. A modern low-specific-power onshore machine, close to the turbines being built in SE4 now (SG 170-6.2 at 273 W/m², V162-6.2 at 301 W/m²; Vindbrukskollen). The oedb/windpowerlib library has no 6 MW-class onshore curve. |
| Offshore curve | **IEA Wind 15 MW reference turbine, 240 m rotor** (`IEA_Reference_15MW_240`; 332 W/m², rated 10.6 m/s) | Gaertner et al. 2020, NREL/TP-5000-75698; curve from NREL turbine-models |
| Farm smoothing | Gaussian convolution of the turbine curve, σ(v) = 0.75 × (0.6 + 0.2·v) m/s | Staffell & Pfenninger 2016, *Energy* 114:1224 (Renewables.ninja), after Nørgaard & Holttinen 2004. The 0.6 + 0.2·v form is as implemented in windpowerlib `smooth_power_curve` ("Staffell_Pfenninger"). The 0.75 factor is calibrated (below). |
| Loss prior | onshore 18.8 %, offshore 15.5 % (total: wake, availability, electrical, environmental) | NREL, *Cost of Wind Energy Review: 2024 Edition* (Stehly, Duffy, Mulas Hernando, Nov 2024): land-based reference plant "Total losses 18.8%", fixed-bottom offshore "Total losses 15.5". Copy in `data/raw/nrel/`. |
| Calibration | `LEVEL_CAL = 0.854` on (1 − loss), so effective loss is **30.7 % onshore, 27.8 % offshore** | fitted to Nord Pool SE4 actuals (below) |
| Hub height | TOML `capacity.hub_height_m`, else **160 m onshore, 150 m offshore** | Onshore: current Swedish applications are for ~250–290 m tip height with 160–170 m rotors. Offshore: the IEA 15 MW hub. |

**"As if built now".** Every park is modelled as a modern turbine at the default hub height,
including projects refused in 2014–2017 that applied for 2–3 MW turbines at 100–150 m tip
height. This matches the site's counterfactual ("as if built", Q4 2026 conditions). The
nameplate is whatever step 2b decides. The fallback uses the MW as applied, so old projects
with a known MW (for example Byholma, 45 MW from 15 × 3 MW) keep that MW, but they get
modern-turbine CFs.

## Validation and calibration against real SE4 wind

**Reference.** Nord Pool actual SE4 wind production, 768 QH, 2026-12-05T23:00Z to
2026-12-13T22:45Z (`data/market/se4_prodcons.pqt`). Mean 703 MW, max 1490 MW. As a CF this is
divided by the **SE4 installed wind of 2 687 MW** (Green Power Sweden, *Kvartalsstatistik
Q4 2025*, 2026-02-19, chart "Fördelning av vindkraft per elområde": SE4 2 687 MW in operation,
0 under construction; copy in `data/raw/greenpowersweden/`).

**Fleet model.** The same code is applied to the built fleet:
- 628 Vindbrukskollen turbines with status "Uppförd" in ELID SE4 (1 796 MW), each with its
  own hub height and a curve chosen by nearest specific power from 8 NREL turbine-models
  curves (V47, V82, GE 1.5, 2.3 MW/113, IEA 3.4 MW, 6 MW/170, 5 MW/135, NREL 5 MW). VBK
  coordinates are converted from SWEREF 99 TM.
- Lillgrund (48 × SWT-2.3-93, 110.4 MW, hub 65 m, 55.51 N 12.78 E) and Kårehamn (16 × V112-3.0,
  48 MW, hub 80 m, 56.98 N 17.02 E; Borgholm kommun, which VBK puts in SE4), which are missing
  from VBK. Specs and positions checked in the review against Wikipedia, thewindpower.net and
  RWE/Aneo.
- 1 955 MW in total. The turbines are grouped into 72 IFS points (0.1° × 0.15° boxes), fetched
  from the same API and model as step 3 (`data/raw/open-meteo/se4-fleet/`).
- Hubs: 766 MW are below 100 m and 1 188 MW are at 100–200 m. The MW-weighted mean is 105 m.

The modelled fleet CF (MW / 1 955) is compared with the actual CF (MW / 2 687).

| case | shear | smoothing | loss | r | model CF | actual CF | bias (MW at 2 687) | RMSE (MW) | p95 CF model / actual |
|---|---|---|---|---|---|---|---|---|---|
| before: literature only | per-QH | ×1.0 (ninja) | NREL prior (fleet 18.5 %) | 0.977 | 0.320 | 0.262 | **+157** | 186 | 0.595 / 0.521 |
| before, fixed α | fixed | ×1.0 | NREL prior | 0.978 | 0.308 | 0.262 | +125 | 158 | 0.588 / 0.521 |
| **after: central** | fixed | **×0.75** | **prior × 0.854** (30.4 %) | **0.978** | 0.262 | 0.262 | **+2** | **89** | 0.522 / 0.521 |
| sensitivity `per_qh_alpha` | per-QH | ×0.5 | prior × 0.813 | 0.978 | 0.261 | 0.262 | −1 | 88 | 0.522 / 0.521 |
| sensitivity `wind_scaled` | per-QH | ×1.0 | NREL prior, wind × 0.90 | 0.977 | 0.262 | 0.262 | +1 | 92 | 0.519 / 0.521 |

The full grid is in `vetoed-production-validation.csv`.

- **Shape is good.** r ≈ 0.98 in every variant (the 8-point proxy in step 5 had r = 0.90). The
  RMSE after calibration is 89 MW, 13 % of the mean.
- **Level: uncalibrated overshoots by ~22 %** (+157 MW). Per-QH α overshoots more than fixed α
  (CF 0.320 against 0.308), so per the step-3 review **fixed α is the central case**. The
  overshoot is shared by both shear modes. It can come from IFS wind being too high over
  forest, from losses above the literature values (December icing, curtailment, derating),
  or from the capacity denominator.
- **Two global parameters were tuned:** the smoothing factor (best 0.75 for fixed α, from a
  grid 0–1.5) and one level factor (least squares through the origin).
  - An equivalent Renewables.ninja-style correction, which keeps the NREL losses and scales
    the wind by 0.90 (per-QH α) or 0.92 (fixed α), fits as well (RMSE 92 MW). It gives the
    same mean counterfactual output but higher peaks (`wind_scaled`).
  - The level factor caps a park at about 0.72 × nameplate; wind scaling allows about 0.81.
    The central case is therefore the conservative one for peak hours.
- **The calibration is conservative on level.** VBK covers only 1 955 of the 2 687 MW. The
  missing ~730 MW are mostly older, smaller turbines outside VBK. The fit assumes they
  perform like the modelled fleet.
  - If they ran at a CF of 0.20 in that week (instead of 0.26), the VBK fleet would have to
    reach 0.285, and the level factor would be ~0.93, not 0.854. That is ~9 % more
    counterfactual output.
  - Either way, a lower level means less counterfactual wind, which is the cautious direction
    for the site's claim.
- **The validation hardly constrains the shear at 160 m.** The built fleet's hubs average 105 m.
  So the fit says little about the IFS 100→200 m shear, which is what matters for the 160 m
  counterfactual hub. After calibration, per-QH α gives onshore CF 0.354 against 0.308 for
  fixed α (+15 %); offshore it is the same or slightly lower. Fixed α is central because it
  is the lower, more cautious choice and the step-3 reviewer could not confirm the inland
  200 m shear without mast data. This is the largest remaining modelling uncertainty
  onshore.
- **One December week only.** Nord Pool's free production data covers ~8 rolling days. Re-run
  as days accumulate (and back up `data/raw/nordpool/production_SE4_*`), and re-check
  `LEVEL_CAL`. The script prints a warning if the fitted level moves by more than 0.02.

**Offshore plausibility.** Central CF, Oct 1 – Dec 14 2026:
- Open Baltic EEZ sites: 0.41–0.47 (Cirrus/Beta/Neptunus 0.45, Södra Victoria 0.46, Aurora
  0.47, Triton/Arkona/Skåne HVP 0.42).
- Hanöbukten and Kattegat: 0.41.
- By month: October 0.46–0.51, November 0.36–0.42, December 0.34–0.52.
- Uncalibrated: 0.47–0.53.

For comparison, German offshore wind (North + Baltic) over the same period averaged 3 984 MW.
Against 11.6–11.8 GW installed (energy-charts `public_power` and `installed_power`; raw in
`data/raw/energy-charts/`), that is a CF of 0.34. It is net of curtailment and includes parks
still commissioning, so it is a floor. Mature Baltic farms (Kriegers Flak, Arkona, Baltic 2)
are usually quoted at ~40–50 % annual, more in winter. These figures were not independently
verified here. Q4 2026 was not especially windy (onshore November CF 0.27 in the model). The
central offshore CF of ~0.44 is plausible and, if anything, cautious. Offshore gets the same
level factor as onshore, although it was calibrated on a 92 %-onshore fleet. That is a
transfer assumption.

**Coastal sea cells.** Taggen, Sjollen and Valgrundet sit on mixed coastal IFS cells. Their
100 m mean is low (7.4–7.8 m/s against 8.5–9.9 for the open sites) and their shear is
onshore-like (median α 0.14–0.20; research/review-3-weather.md). This is probably real coastal
physics, plus a 9 km cell that cannot resolve a site a few km offshore. Their CF (0.31–0.34)
is likely low. Under the fixed offshore α the shear does not matter much, but the low speed
does.

## Capacity (PROVISIONAL until step 2b)

- **Per park, a TOML wins where one exists; every other INDEX row uses the fallback** (review fix:
  before, any TOML switched the INDEX fallback off and silently dropped the other parks).
- **With TOMLs** (`data/wind-parks/*.toml`): `slug`, `kind`, `capacity.nameplate_mw`
  (required), `capacity.hub_height_m` (optional, default by kind), `overlap.counted` (default
  true).
- **Fallback (current build): `INDEX.md` main table.** Nameplate = the "MW (as applied)"
  column when it starts with a number. Otherwise it is turbines × 6 MW onshore or × 15 MW
  offshore (Valgrundet 225, Sjollen 345 MW). `counted` comes from the INDEX `counted` column.
  The basis of each value is in `nameplate_basis` in the parks CSV.
- Most onshore rows have unknown MW, so they get turbines × 6 MW.

## Summary (central, current provisional build)

| group | parks | nameplate | CF Oct 1–Dec 14 | Oct | Nov | Dec 1–14 | CF per-QH α | CF wind-scaled | CF uncalibrated |
|---|---|---|---|---|---|---|---|---|---|
| onshore, counted | 39 | 2 083 MW | 0.307 | 0.341 | 0.266 | 0.320 | 0.353 | 0.357 | 0.419 |
| offshore, counted | 10 | 15 670 MW | 0.437 | 0.481 | 0.393 | 0.433 | 0.425 | 0.444 | 0.500 |
| onshore, not counted | 3 | 105 MW | 0.323 | | | | | | |
| offshore, not counted | 5 | 10 840 MW | 0.436 | | | | | | |

`cf_offshore_nrel_loss` (offshore at the NREL 15.5 % loss, no level factor): counted offshore
0.512, onshore unchanged. It is exactly the central offshore production × 1/0.854 = × 1.171.

Per-park values are in `vetoed-production-parks.csv`. (Rebuilt in the review with 11 step-2b
TOMLs present; the counted totals moved by < 0.5 %.)

**Total output of the refused fleet, per QH (central):**

| set | nameplate | mean | p0 | p10 | p25 | p50 | p75 | p90 | max |
|---|---|---|---|---|---|---|---|---|---|
| counted (49 parks) | 17.8 GW | 7.49 GW (CF 0.42) | 0.21 | 2.00 | 4.64 | 7.55 | 11.11 | 11.86 | 12.50 GW |
| counted, excluding Aurora (5.5 GW, low-confidence SE4) | 12.3 GW | 4.94 GW | | | | 5.16 | | 8.06 | 8.61 GW |
| all rows (incl. overlapping sites) | 28.8 GW | 12.27 GW | 0.37 | 2.94 | 7.39 | 12.71 | 18.27 | 19.42 | 20.37 GW |

The counted onshore parks alone average 0.66 GW (max 1.47 GW).

**For step 6.** The counted fleet exceeds 2.5 GW in 88 % of QH and 5 GW in 72 %. The β in
the step 5 review was estimated on SE4 wind in the range ~0–2.5 GW. Almost every QH is
therefore an extrapolation, and the offshore sites dominate. Flag this on the site.

## Caveats

- Model wind, not measurements. CF over 75 days, not a year.
- The offshore loss and level come from an onshore-dominated calibration (above). No offshore
  actuals exist in SE4 beyond Lillgrund and Kårehamn.
- No icing model, curtailment or grid limits beyond what the level factor absorbs. Wake
  losses do not scale with park size. A 5.5 GW cluster (Aurora) would have larger internal and
  cluster wakes than the 15.5 % prior assumes.
- A single 9 km grid cell per park. Big offshore parks span 20–40 km, so their smoothing is
  understated (only partly covered by the farm curve).
- Old projects are modelled as modern turbines ("as if built now").

## Review changes (agent 4-review, 2026-12-13)

Full review: `research/review-4-production.md`.

- **Bug fixed, `load_parks`:** the presence of any TOML disabled the INDEX fallback, so a partial
  step 2b (11 TOMLs appeared during the review) dropped 46 parks and wrote `provisional=false`.
  It now takes the TOML per slug and the INDEX fallback for the rest, and stays provisional while
  any fallback is used.
- **Latent bug fixed, fleet-weather cache:** fleet points were never refetched once cached, so
  forecast hours fetched near the period end would stay for good (the same issue the step-3
  review fixed in fetch-weather). Each entry now carries `_fetched_utc` and is refetched unless
  it was fetched more than 3 days after the period end. Old entries were refetched once; the
  validation came out identical (max diff 0).
- **Added sensitivity `offshore_nrel_loss`:** offshore keeps the NREL 15.5 % loss without the
  onshore-derived level factor. An out-of-sample test on DK2 offshore (Energinet realtime data,
  Oct 1–Dec 13 2026, ~1.05 GW, CF 0.416) shows the central chain underpredicts Baltic offshore
  by ~18 % and the NREL-loss chain still by ~5 %. **The review recommends this as the offshore
  central case for step 6** (lead to decide); the current central stays the low case.
- Verified Lillgrund and Kårehamn specs/zone; NREL loss figures checked in the cached PDF;
  smoothing checked against windpowerlib 0.2.2 (≤ 0.001 pu below 20 m/s).
- **Corrections to the text above:** (1) VBK's turbine layer is the *miljötillstånd* register; the
  ~730 MW it misses are mainly C-class/single turbines in coastal Skåne, Blekinge (VBK has only
  11 MW there) and Öland. They are older (lower CF) but at windier sites (higher CF), so the claim
  that `LEVEL_CAL` is *conservative* is not established; treat it as ±8 %. (2) A one-week
  calibration has ~7 % (1 sd) sampling error (DK2 week-by-week fits: 0.76–0.96, CV 7 %), so the
  0.02 warning threshold is well inside the noise. (3) Nord Pool's SE4 production is hourly data
  reshaped to QH (the four QH values in each hour are collinear), so QH r/RMSE are partly an
  artifact; best lag is −2…−3 QH (r 0.982 vs 0.978), with no effect on the level.
