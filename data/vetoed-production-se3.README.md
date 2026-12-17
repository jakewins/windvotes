# data/vetoed-production-se3.pqt: counterfactual output of the refused SE3 parks

Step 15A in TASK.md. This is the SE3 counterpart of `data/vetoed-production.pqt`. Made by
`tools/compute-production/compute_production.py`:
`uv run --package compute-production compute-production --zone SE3` (add `--no-fetch` to
use the raw caches only, or `--validate-only` to run only the fleet validation).
Status: **built 2026-12-17 from the 122 reviewed TOMLs in `data/wind-parks-se3/`, rebuilt after rule A (82 counted parks, 19 700 MW) and again after review-final-2 (user decision 2026-12-17: Simpevarp 800, Vänerhavet 500 and Kranshällarna 190 MW out): 79 counted parks, 18 210 MW, mean 7 926 MW (CF 0.435), p0/10/25/50/75/90/100 = 286 / 3 007 / 5 369 / 8 305 / 10 915 / 12 110 / 12 802 MW** (the pqt and validation are byte-identical; only `counted` flags changed). The by-kind and fleet tables below are as of the 82-park build and still need refreshing for the three parks (weather
from `fetch-weather --zone SE3`; `compute-production --zone SE3 --no-fetch`). Not
provisional: there is no INDEX fallback. The fleet validation below was first run on
2026-12-16 and is unchanged in this build.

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
  The code applies the same factor to offshore rows. The SE3 fleet it is fitted on is all
  onshore (plus Vindpark Vänern), so for offshore it is not evidence, just the same scaling:
  it implies (1 − 0.155) × 1.073 ≈ 0.91, about the DK2-fitted "high" level, and the offshore
  `cf_se3_fitted_level` (0.573 counted) is close to `cf_case_high` (0.570).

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

## Results (central, 2026-12-17 build)

**Files.** `vetoed-production-se3.pqt`: 890 600 rows = 122 parks × 7 300 QH,
2026-09-30T22:00Z to 2026-12-15T22:45Z (the same QH as the SE4 files).

**In-scope and overlap handling.**
- The pqt holds **every** TOML, including the 31 with `in_scope = false` and the 12 overlap
  members that are not counted.
- To use only the counted parks, filter on the parks CSV column `counted`. It equals
  `overlap.counted` (default true) **and** `in_scope` (default true), so
  `in_scope = false` parks always have `counted = false`.
- The 31 `in_scope = false` parks: sylen, gavle-ost, galleraberget, vastra-tjust, mortsjo,
  vindasen, algfallet, skottfjallet, uvberget, stormyran, styggtjarnsberget, ingarp, hogsjon,
  ekesbo, and the 14 moved out under rule A on 2026-12-17 (user sign-off; see
  `data/wind-parks-se3/INDEX.md`, "Lead decisions"): stomne, borgvik, tretjarnsberget,
  stora-uvberget, hogaberget, vasterlisa, bjornetjarnsberget, gravlingkullarna, kungbergen,
  gunnilstorp-tranhult, bjallhogen, lugnasberget, rosberget, vrenninge; and 3 more after review-final-2 (user decision 2026-12-17): simpevarp-havsvindpark, vanerhavet, kranshallarna.

**By kind and counted.** All CFs are MW-weighted over the period. The cf_case columns are the
sim's production cases (onshore × 0.92 / 1.0 / 1.15; offshore × 1.0 / 1.171 / 1.25).
"CF" (and "central CF" below) is the parquet as written, i.e. the model's central chain with
`LEVEL_CAL`. For offshore this is the sim's *low* case; the sim's central offshore case is
`cf_case_central` (× 1.171, 0.534 for the counted offshore parks), as for SE4.

| group | parks | nameplate | CF | Oct | Nov | Dec 1–15 | per-QH α | wind-scaled | uncalibrated | offshore NREL loss | **SE3-fit** | case low / central / high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| onshore, counted | 70 | 3 724 MW | **0.330** | 0.348 | 0.287 | 0.377 | 0.379 | 0.386 | 0.447 | 0.330 | **0.414** | 0.303 / 0.330 / 0.379 |
| offshore, counted | 12 | 15 977 MW | **0.456** | 0.463 | 0.412 | 0.530 | 0.444 | 0.469 | 0.520 | 0.534 | **0.573** | 0.456 / 0.534 / 0.570 |
| onshore, not counted | 36 | 2 963 MW | 0.333 | 0.351 | 0.288 | 0.383 | 0.379 | 0.387 | 0.447 | 0.333 | 0.418 | 0.306 / 0.333 / 0.382 |
| offshore, not counted | 4 | 17 435 MW | 0.513 | 0.512 | 0.477 | 0.584 | 0.500 | 0.537 | 0.579 | 0.600 | 0.644 | 0.513 / 0.600 / 0.641 |

- The offshore parks that are not counted are Sylen (8 675 MW) and Gävle Öst (4 860 MW), both
  `in_scope = false`, plus Skidbladner (2 200 MW) and Najaderna (1 700 MW), which are overlap
  members.
- Counted onshore parks range from CF 0.27 to 0.43. Counted offshore parks range from 0.36 to
  0.50.
- Hub heights come from the TOML where given, else 160 m onshore and 150 m offshore. Of the 82
  counted parks, 50 are at 160 m and 13 at 150 m (the 12 counted offshore parks, all at the
  default, and the onshore Palsbo / Sandsebo, 150 m from its TOML).

**Largest counted parks.** All are offshore. Each line gives nameplate and central CF.
- Långgrund 2 505 MW, 0.459.
- Dyning 2 500 MW, 0.465.
- Mareld 2 500 MW, 0.438.
- Baltic Offshore Delta North 2 100 MW, 0.471.
- Erik Segersäll 1 500 MW, 0.472.
- Olof Skötkonung 1 400 MW, 0.498.
- Pleione 1 050 MW, 0.475.
- Västvind 1 000 MW, 0.421.
- Simpevarp 800 MW, 0.412.
- Vänerhavet (lake Vänern, modelled as offshore) 500 MW, 0.383.

The largest onshore parks are Trollugnsberget 220 MW (0.322), Kranshällarna 190 MW (0.346),
Hälsingeskogen 170 MW (0.389) and Stormossen 168 MW (0.370).

**Total output of the refused fleet, per QH (central).** The percentiles p0 to max are in MW.

| set | nameplate | mean | p0 | p10 | p25 | p50 | p75 | p90 | max |
|---|---|---|---|---|---|---|---|---|---|
| counted (82 parks) | 19.7 GW | 8.51 GW (CF 0.432) | 336 | 3 203 | 5 734 | 8 876 | 11 734 | 13 100 | 13 827 |
| counted, onshore only (70) | 3.72 GW | 1.23 GW (CF 0.330) | 29 | 382 | 721 | 1 181 | 1 726 | 2 142 | 2 514 |
| all rows (122, incl. not counted) | 40.1 GW | 18.4 GW (CF 0.460) | 1 157 | 7 412 | 13 474 | 19 429 | 24 926 | 26 819 | 28 274 |

The counted fleet exceeds 5 GW in 80 % of QH and 10 GW in 40 %. Offshore is 81 % of the
counted nameplate.

**CF sanity check against actual SE3 wind (same 7 300 QH).**
- Actual: eSett SE3 `prod_wind_mw` from `data/market/se3_prodcons.pqt`. All 7 300 QH have
  `prod_guard = ok`. The mean is 1 674 MW, which gives **CF 0.354** at 4 721 MW installed.
- Model: the counted refused onshore parks have **CF 0.330** central.
- The correlation between the two QH series is **r = 0.962**. Recomputed here on 2026-12-17 (rule A build).
- So the modelled modern onshore parks come out ~7 % *below* the existing SE3 fleet's actual
  CF. That fits the validation finding that the SE4 calibration underpredicts SE3 (−22 % on
  the built fleet). The SE3-fit sensitivity gives 0.414.
- (The fleet validation above uses the older `se_zones_q4_2026.pqt` download, 6 916 QH, CF
  0.360. The newer `se3_prodcons.pqt` has the re-published days 2026-12-12 to 12-15.)

**Comparison with SE4.** Parquet CFs over the same 7 300 QH:
- Onshore: SE4 counted 0.308, SE3 counted 0.330.
- Offshore: SE4 counted 0.441, SE3 counted 0.456.
- The SE4 values are from `data/vetoed-production-parks.csv`, the current SE4 build.
- Actual eSett wind CF over the same 7 300 QH: SE3 0.354 (`se3_prodcons.pqt`, 4 721 MW), SE4
  0.275 (`se4_prodcons_esett.pqt`, 2 687 MW). SE3 was the windier zone.
- **The model/actual ratio differs between the zones.** The counted refused onshore parks
  come out 12 % *above* the existing fleet's actual CF in SE4 (0.308 / 0.275 = 1.12, r 0.959)
  but 7 % *below* it in SE3 (0.330 / 0.354 = 0.93, r 0.962). Modern 160 m-hub, low specific
  power parks should beat the older fleet in both zones. If SE3 had SE4's ratio, the SE3
  counted onshore CF would be about 0.354 × 1.12 ≈ 0.40, close to the SE3-fit 0.414. This is
  the same gap as in the fleet validation, seen on the counterfactual parks themselves
  (reviewer's recomputation, 2026-12-17).

## Caveats

These are the SE4 caveats, plus:
- The SE3 level is not calibrated on SE3 (see Validation).
- The SE3 fleet weather (`se3-fleet`) was fetched on 2026-12-16, so its hours after about
  2026-12-13 are not final. That does not affect the validation, because the eSett data ends
  on 2026-12-11.
