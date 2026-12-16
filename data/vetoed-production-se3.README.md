# data/vetoed-production-se3.pqt: counterfactual output of the refused SE3 parks (DRAFT)

Step 15A in TASK.md. This is the SE3 counterpart of `data/vetoed-production.pqt`. Made by
`tools/compute-production/compute_production.py`:
`uv run --package compute-production compute-production --zone SE3` (add `--no-fetch` to
use the raw caches only, or `--validate-only` to run only the fleet validation).
Status: **DRAFT. The tools are ready, but the park TOMLs (`data/wind-parks-se3/`) and their
weather do not exist yet.** Only the fleet validation has been run (2026-12-16).

## Method

The method is the SE4 method, unchanged and not recalibrated. See
[`vetoed-production.README.md`](vetoed-production.README.md) for the model, its sources and
its caveats. Same curves, smoothing 0.75, fixed shear (α 0.14 onshore / 0.08 offshore),
`LEVEL_CAL` 0.854 on the NREL loss prior, hub defaults (160 m onshore, 150 m offshore) and
sensitivities.

What differs for SE3:

- **Parks:** `data/wind-parks-se3/*.toml` only, with no INDEX.md fallback, so the output is
  never provisional. `counted` = `overlap.counted` (default true) **and** `in_scope` (default
  true). That is the rule `tools/simulate-parks-built` applies when it reads TOMLs. (The SE4
  CSV writes `counted` from `overlap.counted` alone.)
- **Weather:** `data/weather/<slug>.pqt` from `fetch-weather --zone SE3`, over the same QH as
  SE4 (see the SE3 section of `data/weather/README.md`). The tool stops if the parks' weather
  periods differ.
- **Outputs:** `vetoed-production-se3.pqt` (`ts_utc`, `slug`, `production_mw` float32;
  metadata `provisional`, `made_by`, `readme`, `zone=SE3`), `vetoed-production-se3-parks.csv`
  and `vetoed-production-se3-validation.csv`.
- **The parks CSV** has the SE4 columns plus `cf_case_low`, `cf_case_central` and
  `cf_case_high`. Each is `cf` × the multiplier for the park's kind from
  `tools/simulate-parks-built` `PRODUCTION_CASES`: low = onshore 0.92, offshore 1.0; central =
  onshore 1.0, offshore 1.171; high = onshore 1.15, offshore 1.25. So the SE3 data carries the
  same offshore scaling cases as the SE4 data.
- **"SE3-fit" sensitivity** (lead decision, 2026-12-17): `cf_se3_fitted_level` is the central
  chain (fixed α, smoothing 0.75), but the level factor is fitted on the built SE3 fleet, not
  taken from `LEVEL_CAL`. The code computes the factor from the SE3 validation on every run
  and prints it; it is not hard-coded. It is currently **1.073 × the NREL prior**, so
  `cf_se3_fitted_level` = central CF × 1.073 / 0.854 ≈ × 1.26.

## Validation: the SE4-calibrated model on the built SE3 fleet (out of sample)

**Reference.** eSett actual SE3 wind (`se3_wind_mw` in
`data/market-history/se_zones_q4_2026.pqt`, CC0, native 15 min), 6 916 QH from
2026-09-30T22:00Z to 2026-12-11T22:45Z. Days removed by the eSett day guard are excluded.
Mean 1 700 MW, max 3 870 MW.

**Installed SE3 wind: 4 721 MW in operation** (lead decision, 2026-12-17). Source: Green Power Sweden, *Kvartalsstatistik,
Första kvartalet 2026*, dated 2026-06-02, https://mb.cision.com/Main/155/4355787/4125315.pdf,
accessed 2026-12-17. The chart "Fördelning av vindkraft per elområde, Installerad effekt samt
vindkraftsprojekt under byggnation, i MW" reads: SE3 **4 721** "I drift" and 356 "Under
byggnation". The same chart gives SE1 3 144, SE2 8 033, SE4 2 693 and a total of 18 591. This
is the latest per-zone figure found; no Q2 or Q3 2026 report turned up. The Q4 2025 report
(`data/raw/greenpowersweden/kvartalsstatistik-q4-2025.pdf`, used for SE4 and in
research/13c) gives 4 555 MW. **research/13c-se3-effect.md used 4 555 MW (end of 2025);
this dataset uses 4 721 MW (Q1 2026).** Copy of the Q1 2026 report:
`data/raw/greenpowersweden/kvartalsstatistik-q1-2026.pdf`. All CFs below are MW / 4 721. With
4 555 MW the actual CF would be 3.6 % higher.

**Fleet model.**
- 938 Vindbrukskollen turbines with status "Uppförd" in ELID SE3, 3 460 MW in total.
- Vindpark Vänern (Gässlingegrund, 10 × 3 MW, in the lake) is in VBK and is modelled on a land
  cell like the rest.
- Lebo (Västervik, 5 × SG-6,6-155) has no hub height or rotor in VBK. The rotor is taken from
  the model name (155 m), and the hub is tip height (200 m) minus half the rotor, so 122 m.
- No built SE3 offshore park is missing from VBK apart from Bockstigen off Gotland (5 small
  turbines, 2.75 MW per thewindpower.net). It is left out because its hub height is unknown
  and the sources disagree on its turbines after repowering. It is under 0.1 % of the fleet.
- The turbines fall into 127 IFS points (0.1° × 0.15° boxes, as for SE4), fetched into
  `data/raw/open-meteo/se3-fleet/`.
- Hubs: 467 MW are below 100 m and 2 993 MW are at 100 m or more (33 MW of that above 200 m).
  The MW-weighted mean is 117 m (SE4 fleet: 105 m).
- **Coverage gap:** VBK has 3 460 of the 4 721 MW, which is 73 % (SE4: 1 955 of 2 687, also
  73 %). The comparison assumes the missing 1 261 MW perform like the modelled fleet.

| case | shear | smoothing | level | r | model CF | actual CF | bias (MW at 4 721) | RMSE (MW) | p95 CF model / actual |
|---|---|---|---|---|---|---|---|---|---|
| **central (SE4 calibration)** | fixed | ×0.75 | prior × 0.854 | **0.964** | **0.281** | **0.360** | **−375** | **476** | 0.570 / 0.700 |
| NREL prior only | fixed | ×0.75 | prior | 0.964 | 0.329 | 0.360 | −148 | 296 | 0.667 / 0.700 |
| `uncalibrated` | per-QH | ×1.0 | prior | 0.965 | 0.349 | 0.360 | −52 | 259 | 0.659 / 0.700 |
| SE3-fit sensitivity (`cf_se3_fitted_level`) | fixed | ×0.75 | prior × 1.073 | 0.964 | 0.353 | 0.360 | −35 | 265 | 0.716 / 0.700 |

The full grid, including the `se4_cal` rows (level = `LEVEL_CAL`), is in
`vetoed-production-se3-validation.csv`.

- **Shape transfers.** r ≈ 0.96 over 72 days, against 0.978 for SE4 over one week.
- **Level does not transfer. The central model, calibrated on SE4, underpredicts the real SE3
  fleet by 22 %** (CF 0.281 against 0.360, −375 MW on average). A level fitted on SE3 would be 1.073 × the NREL prior, against 0.854 from SE4. The
  `uncalibrated` sensitivity (per-QH α, NREL losses) is within 3 % of the SE3 actuals.
- **Cross-check on SE4 with the same data source and period.** The SE4 fleet against eSett SE4
  (`se4_wind_mw`, same 6 916 QH) gives model CF 0.272 against actual 0.279. A fitted level
  there would be 0.886, close to 0.854 (an ad-hoc run on 2026-12-16; not saved to a file). So
  the gap is specific to SE3. It is not caused by the period or by eSett against Nord Pool.
- **The actual SE3 CF is plausible.** Over the same QH, with the Q1 2026 capacities, the eSett
  CFs are SE1 0.395, SE2 0.397, SE3 0.360 and SE4 0.278. Q4 2026 was windier in the north. The
  SE3 maximum is 0.82 of 4 721 MW.
- **Possible causes (not resolved):**
  - IFS wind is too low over inland SE3 sites, or the fixed α = 0.14 is too low there. Per-QH α
    raises the SE3 model by ~6 % at the same level.
  - The SE3 fleet is newer and taller than its nearest-specific-power library curves.
  - The 27 % of capacity outside VBK has a higher CF than the modelled fleet.
- **Consequence and decision:** the lead kept the SE4 calibration (`LEVEL_CAL` 0.854) as the
  SE3 central case (2026-12-17), because it is the same method as SE4 and the cautious choice.
  If the gap applies to new parks too, the SE3 central counterfactual is **about 20 % too
  low**. The "SE3-fit" sensitivity (`cf_se3_fitted_level`) shows the size of that effect.

## Results

TBD after run (needs `data/wind-parks-se3/*.toml` and `fetch-weather --zone SE3`).

| group | parks | nameplate | CF | Oct | Nov | Dec | cf_case low / central / high | CF SE3-fit |
|---|---|---|---|---|---|---|---|---|
| onshore, counted | TBD | TBD | TBD | | | | | |
| offshore, counted | TBD | TBD | TBD | | | | | |

## Caveats

These are the SE4 caveats, plus:
- The SE3 level is not calibrated on SE3 (see Validation).
- The SE3 fleet weather (`se3-fleet`) was fetched on 2026-12-16, so its hours after about
  2026-12-13 are not final. That does not affect the validation, because the eSett data ends
  on 2026-12-11.
