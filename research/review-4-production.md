# Review of step 4 (counterfactual per-park production)

Reviewer: agent 4-review, 2026-12-13. Scope: `tools/compute-production/`,
`data/vetoed-production.pqt`, `-parks.csv`, `-validation.csv` and the README. I was looking for
errors, not approving. Capacities are provisional (step 2b is running), so this review covers the
**method**. My throwaway scripts were in `$TMPDIR/rev4/scripts/` and are not committed.

## Verdict

**The method is ok with caveats. Two bugs are fixed. The offshore level is disputed.**

- The curves, smoothing, shear code and output integrity are correct (checks below).
- **Bug (fixed):** any TOML in `data/wind-parks/` switched off the INDEX fallback. The 11 step-2b
  TOMLs that appeared during the review caused a re-run to write 9 parks, marked
  `provisional=false`.
- **The offshore level factor is wrong.** It comes from a 92 %-onshore fleet. I tested it
  out-of-sample on Danish DK2 offshore wind (Kriegers Flak, Rødsand, Nysted), which lies next to
  the Swedish EEZ sites. There the central chain **underpredicts actual output by ~18 %**. Even
  the NREL-only loss underpredicts by ~5 %. **Recommendation: for step 6, use offshore at the NREL
  15.5 % loss with no level factor as the central case.** That is the central offshore production
  × 1.171, written as `cf_offshore_nrel_loss`.
- The README calls the onshore level "conservative". VBK's coverage gap doesn't support that.
  The direction is unknown, ±8 %.

## Checks that passed

**Power curves** (NREL turbine-models CSV/YAML; `load_curve` → `smooth`). Units are kW ÷
`rated_power` kW. The grid is 0–40 m/s in 0.05 m/s steps. Power is 0 below the first point and
held to 25 m/s, then 0 above. Both files end at 25 m/s (IEA at 24.99999882), so the cut-out is at
25.0 m/s. Values are raw / smoothed ×1.0 / smoothed ×0.75 / windpowerlib 0.2.2
(`smooth_power_curve`, Staffell_Pfenninger, on the raw CSV):

| v (m/s) | Bespoke 6 MW/170 (264 W/m²) | IEA 15 MW/240 (332 W/m²) |
|---|---|---|
| 4 | 0.063 / 0.089 / 0.077 / 0.088 | 0.040 / 0.063 / 0.053 / 0.063 |
| 8 | 0.559 / 0.563 / 0.567 / 0.563 | 0.432 / 0.485 / 0.473 / 0.484 |
| 11 | 0.981 / 0.848 / 0.890 / 0.848 | 1.000 / 0.810 / 0.855 / 0.810 |
| 15 | 1.000 / 0.965 / 0.989 / 0.965 | 1.000 / 0.956 / 0.986 / 0.957 |
| 26 | 0.000 / 0.435 / 0.412 / 0.444 | 0.000 / 0.435 / 0.411 / 0.444 |

- The smoothing matches windpowerlib to ≤ 0.001 pu below 20 m/s. Near cut-out it differs by
  ≤ 0.015, because windpowerlib truncates the kernel at ±15 m/s.
- σ = 0.6 + 0.2·v is evaluated at the *output* speed, as in windpowerlib. Rows are renormalised,
  which preserves pu ≤ 1.
- Smoothing keeps energy to within 2–5 % (Rayleigh mean 9 m/s: raw 0.580 against smoothed 0.550).
  The ramp-down near cut-out (0.86 pu at 20 m/s) is the published ninja behaviour.

**Shear.** `hub_speed` implements the step-3 method exactly. Per-QH α is unclamped inside
100–200 m. Outside that range it is clipped to [0, 0.3] and extrapolated from v100 below 100 m or
from v200 above 200 m. The fixed mode is 0.14 onshore / 0.08 offshore.

**NREL losses.** The cached CoWE 2024 PDF says "Total losses 18.8%" (land) and "15.5"
(fixed-bottom). Both are correct.

**Capacity denominator.** The Green Power Sweden Q4 2025 PDF chart shows SE4 at 2 687 MW in
operation and 0 MW under construction. Correct.

**Lillgrund / Kårehamn.**
- Lillgrund: 48 × SWT-2.3-93 = 110.4 MW, hub 65 m, ~55.51 N 12.78 E ([Wikipedia][lg],
  [thewindpower][lgw]).
- Kårehamn: 16 × V112-3.0 = 48 MW, hub ~80 m, 56.98 N 17.02 E ([RWE][kh], [Aneo][kh2],
  [Wikipedia list][khw]).
- **Kårehamn is SE4.** It is off Borgholm, and VBK assigns every Borgholm and Mörbylånga project
  to SE4. Öland is fed from Kalmar.
- The code's values are all correct.

**Output integrity.**
- 57 parks × 7 204 QH = 410 628 rows. No nulls, NaNs, negatives or duplicate (slug, ts) pairs.
- Step is exactly 15 min, from 2026-09-30T22:00Z to 2026-12-14T22:45Z.
- Max production / nameplate is 0.683–0.689 onshore and 0.716 offshore, so it stays ≤ nameplate.
- Every `data/market/*.pqt` timestamp (from 2026-10-11T22:00Z) is present in the production
  file.
- The parks CSV `mean_mw` matches the parquet (Δ < 0.005 MW).
- Parquet metadata says `provisional=true`.

## Findings

| # | severity | finding | status |
|---|---|---|---|
| 1 | **high (fixed)** | **A partial step 2b dropped parks.** `load_parks` used TOMLs *or* INDEX, never both. With 11 TOMLs present, a re-run wrote 9 parks (2 of the 11 have no weather file) and `provisional=false`. | Fixed: TOML per slug, INDEX fallback for the rest, provisional while any fallback is used. Re-run: 57 parks, provisional. |
| 2 | **high (method)** | **The offshore level is calibrated on onshore and fails out-of-sample.** See "Offshore" below. Central counted-offshore CF is 0.437. DK2 evidence supports ≈ 0.51 (NREL loss) as the best estimate. The onshore factor 0.854 absorbs onshore-specific effects: IFS wind over forest, icing, VBK coverage and the denominator. None of these transfer to sea. | Added sensitivity `offshore_nrel_loss`. **Recommend it as the central case** (lead decides). |
| 3 | medium | **The claim that "LEVEL_CAL is conservative" isn't established.** VBK's turbine layer is the *miljötillstånd* register, which covers 1 796 MW in SE4 (Kronoberg 690, Halland 363, Skåne 322, Kalmar 283, Jönköping 128, **Blekinge 11**). The ~730 MW missing (2 687 − 1 796 − 158 offshore) are C-class (anmälan) and single turbines, mostly in coastal Skåne, Blekinge and Öland. They are older (lower CF) but on windier, open sites (higher CF). If they ran at CF 0.20 the level would be ~0.93; at 0.30 it would be ~0.80. | README corrected: treat it as ±8 %, direction unknown. |
| 4 | medium | **One calibration week has ~7 % (1 sd) sampling error.** The same chain fitted week-by-week on DK2 gives (1−loss) 0.76–0.96 (mean 0.88, CV 7 %), and calm weeks fit lower. The SE4 daily ratios over the calibration week are 0.89–1.10. The smoothing factor is barely identified: RMSE is 89–93 MW for k = 0.5–1.0. The script warns when the level moves by more than 0.02, which is inside the noise. | Documented. Keep re-calibrating as Nord Pool days accumulate (back up the raw files). |
| 5 | medium | **The 160 m onshore shear is still unconstrained, but IFS shear carries signal.** With fixed α, the ratio actual/model rises with the fleet IFS α (100→200 m) over the calibration week: 0.97 / 1.01 / 1.02 by α tercile, corr(residual, α) = 0.15. With per-QH α it is flat (0.99 / 1.01 / 1.00, corr 0.05). So the *time variation* of IFS shear is real. A two-component fit (hubs < 100 m against ≥ 100 m, collinearity 0.85) gives a slightly *lower* level for the tall hubs in both modes (0.71/0.69 fixed, 0.68/0.65 per-QH). That does not support a larger *mean* shear. | Keep fixed α central for onshore (cautious). Per-QH α (counted-onshore CF 0.353 against 0.307) is the high case. Onshore is only ~12 % of counted MW. |
| 6 | medium (step 2b) | **The fallback "turbines × 6 MW" with a 160 m hub inflates old applications.** A 2014–17 application for 2–3 MW turbines at ~150 m tip becomes 2–3× the MW at a hub the permit never allowed. For example, Bräkne-Hoby was 132 MW from the fallback and is 66 MW in its TOML. | TOMLs override this. 2b should record the MW and hub as applied. "As if built now" should keep the applied MW, not the applied turbine count × a modern rating. |
| 7 | low (latent, fixed) | **The fleet-weather cache never refetched.** `final` was judged from today's date and only printed a note. Once cached, a point was never refetched, so forecast hours near the period end would stay for good (the step-3 finding 1 pattern). | Fixed: per-entry `_fetched_utc`, stale entries are refetched (not with `--no-fetch`). Refetched once: validation identical (max diff 0). |
| 8 | low | **Nord Pool SE4 production is hourly data reshaped to QH.** The 4 QH values in each hour are collinear: the median \|2nd diff\| is 1.8 MW inside the hour against 19 MW at the hour boundary. The best lag is −2…−3 QH (r 0.982 against 0.978 at lag 0). DK2 with the same IFS has lag 0, so the offset is in the SE4 data. QH-level r/RMSE overstate skill a little. The level is unaffected. | Documented. |
| 9 | low | **Nearest-specific-power curve mapping is crude.** 70 MW of ~1.8–2 MW turbines with SP ~380 W/m² (for example the E-82 2.0) get the V47 660 kW curve (rated ~15 m/s), and 3–3.6 MW machines with SP > 400 get the NREL 5 MW curve. These are 3–10 % of the fleet, so the effect on the level is small. | Not changed. |
| 10 | low | **No air-density correction.** Winter air at hub height is ~1.26–1.28 kg/m³, about +3–4 % below rated. Onshore, the level factor absorbs it. Offshore (with NREL loss only) leaving it out is cautious. | Not changed. |
| 11 | low | **Peak cap.** The level caps output at 0.69 pu onshore and 0.72 pu offshore. Real Baltic offshore reaches 0.94 (DK2 max 987 of ~1 049 MW, p95 0.91). With the NREL offshore loss the cap is 0.84. This only matters for peak QH. | Covered by #2. |
| 12 | info (step 6) | **91 % of market QH are "expensive"** (5 582 of 6 148 with SE4 − SE3 > 10 €/MWh). So expensive QH are *not* mostly low-wind QH: counted offshore CF is 0.431 in expensive QH and 0.460 in the rest, onshore 0.299 and 0.342. The overall level is the relevant one. The CFs in this README run from Oct 1, but the market starts Oct 12. | For step 6 / the lead. The threshold sensitivity matters a lot. |

## Offshore: is the onshore level factor appropriate? (No.)

**Benchmark.** Energinet `ElectricityProdex5MinRealtime`, DK2 `OffshoreWindPower`, Oct 1–Dec 13
2026, 5-min data averaged to QH (7 088 of 7 096 QH).
- Assumed installed capacity is ~1 049 MW: Kriegers Flak 604.8 (SWT-8.4-167, hub ~105 m),
  Rødsand II 207 (SWT-2.3-93), Nysted 165.6 (2.3 MW/82 m), Middelgrunden 40, Sprogø 21 and
  Avedøre 10.8. The max observed was 987.5 MW (0.94).
- **Actual CF 0.416.** That is net of curtailment and availability, on mostly 2003–2010 machines
  with low hubs and high specific power. By month: Oct 0.476, Nov 0.386, Dec 1–13 0.340.

**Model.** I ran the step-4 chain on the same sites: IFS sea cells, fixed α 0.08, smoothing 0.75,
and BAR 5 MW / NREL 5 MW curves that match each farm's specific power.
- r = 0.96 at lag 0. Monthly shape: fitted 0.500 / 0.387 / 0.347 against actual 0.476 / 0.386 /
  0.340.
- The fitted (1 − loss) is **0.90–0.94** across shear and smoothing variants, which is 1.07–1.12 ×
  the NREL offshore prior (0.845).
- At the step-4 central (1 − loss) = 0.722, the model gives DK2 **0.341 against 0.416 actual
  (−18 %)**, and it is low in every month.
- On the QH where SE4 was expensive: actual 0.403. Central gives 0.326, the NREL loss 0.382 and
  the ratio-of-means fit 0.890.
- The same DK2 sites with the step-4 offshore turbine (IEA 15 MW at 150 m) give a gross CF of
  0.545. That is 0.39 at the central level and 0.46 at the NREL loss.

**Other evidence.** German offshore (North + Baltic) averaged a CF of 0.34 over the period, as the
README says. It is dominated by North Sea curtailment and grid constraints, so it is a floor, not
a Baltic benchmark. Q4 2026 was calm-ish: Sweden's whole fleet averaged a CF of 0.366, and DK2
offshore's 0.416 is about its *annual* norm, not a windy Q4.

**Caveats on the transfer.**
- DK2 farms are ≤ 605 MW. The refused Swedish sites are 0.3–5.5 GW, and cluster wakes in multi-GW
  parks are larger. The NREL 15.5 % loss sits ~7–10 % below the DK2 fit, which leaves room for
  that.
- With a single level, DK2 is over-predicted at low wind: actual/model is 0.67–0.84 for model CF
  < 0.3 and ~1.0 above 0.5. Part of this is curve mismatch (the old DK2 turbines cut in at 4 m/s,
  the reference curves at 3 m/s), so it may be weaker for modern turbines. Step 6 sees this
  through the 91 % expensive share. The ratio on expensive QH is already in the 0.89 above.
- The DK2 capacity (~1 049 MW) is my own sum and was not checked against Energinet's register.
  ±5 % on it moves the fit by ±5 %.

**Recommendation.** Offshore central = NREL 15.5 % loss with no level factor (counted offshore CF
**0.512**). The current 0.854 level (0.437) is the low case. The DK2-fitted (1 − loss) ≈ 0.90
(CF ≈ 0.55) is the high case. Each is an exact scalar on the offshore rows of the parquet: × 1.171
for NREL and × 1.25 for the DK2 fit. Step 6 can apply them without re-running.

## Recommended central case and sensitivity set for step 6

| case | onshore | offshore | counted CF (on / off), Oct 1–Dec 14 | how to get it |
|---|---|---|---|---|
| **central** | fixed α, ×0.75, level 0.854 (30.7 % loss) | fixed α, ×0.75, **NREL 15.5 % loss** | 0.307 / 0.512 | parquet × 1.171 on offshore rows |
| low ("cautious") | as central, level × 0.92 (VBK gap / one-week noise) | current central (level 0.854) | ~0.28 / 0.437 | parquet × 0.92 onshore, as is offshore |
| high | per-QH α (`per_qh_alpha`) | DK2-fitted (1−loss) 0.90 | 0.353 / ~0.55 | needs a per-QH run for onshore; offshore × 1.25 |
| capacity | central, without Aurora (5.5 GW) and Stora Middelgrund (0.9 GW), the medium-confidence SE4 zones | | | filter |

- Pair the low production case with the low β (0.020) for the site's cautious headline. That
  keeps the "cautious" figure cautious on both axes.
- Per-QH onshore series exist only for the central case. If step 6 wants the per-QH α case, add a
  `case` column to the parquet. Onshore is ~12 % of counted MW, so the CF column may be enough.
- Re-run after step 2b finishes. Re-check `LEVEL_CAL` as Nord Pool days accumulate, and expect
  week-to-week moves of ±0.06.

## What I changed

- `tools/compute-production/compute_production.py`:
  - `load_parks` now merges TOMLs with the INDEX fallback (finding 1).
  - The fleet-weather cache records `_fetched_utc` per entry and refetches entries that are not
    final (finding 7).
  - `run_parks` accepts a level per kind.
  - New sensitivity `offshore_nrel_loss`.
- Re-ran `uv run --package compute-production compute-production` (fleet points refetched once,
  then `--no-fetch`).
  - The validation CSV is identical.
  - Parks and parquet: 57 parks, provisional. The 11 TOMLs present changed counted onshore from
    2 143 to 2 083 MW. Counted totals: mean 7.49 GW against 7.51 GW before.
- `data/vetoed-production.README.md`: status, Lillgrund/Kårehamn now verified, the Capacity rule,
  updated summary numbers, and a "Review changes" section with corrections to the
  conservative-level and validation claims.

Sources: [Energinet ElectricityProdex5MinRealtime](https://www.energidataservice.dk/tso-electricity/ElectricityProdex5MinRealtime),
[windpowerlib smooth_power_curve](https://windpowerlib.readthedocs.io/), Green Power Sweden Q4 2025
(`data/raw/greenpowersweden/`), NREL CoWE 2024 (`data/raw/nrel/`), Vindbrukskollen
(`data/raw/vindbrukskollen/`).

[lg]: https://en.wikipedia.org/wiki/Lillgrund_Wind_Farm
[lgw]: https://www.thewindpower.net/windfarm_en_10299_lillgrund.php
[kh]: https://se.rwe.com/en/locations/wind-farm-karehamn
[kh2]: https://www.aneo.com/en/projects/karehamn-wind-park
[khw]: https://en.wikipedia.org/wiki/List_of_offshore_wind_farms_in_Sweden
