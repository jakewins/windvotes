# Review 15A: SE3 weather and counterfactual production

Reviewer: adversarial review, 2026-12-17. Scope (uncommitted): `data/weather/<slug>.pqt` for the
122 SE3 slugs, `data/weather/locations-se3.csv`, the SE3 section of `data/weather/README.md`,
`data/vetoed-production-se3.pqt`, `-se3-parks.csv`, `-se3-validation.csv` and
`data/vetoed-production-se3.README.md`. Throwaway scripts were in `$TMPDIR` and are not kept.

**Verdict: pass.** The weather and production files are correct, deterministic and consistent
with the TOMLs. No SE4 output changed. I found no high findings. Two medium findings are about
how the README presents the numbers, and I fixed both in the README. The SE3 level question
(central underpredicts the SE3 fleet by ~22 %) is described correctly and flagged as a lead
decision. My extra check supports it independently (M1).

## What I verified

**Weather (122 files).**
- The files in `data/weather/` that are new (untracked) are exactly the 121 SE3 slugs plus
  `locations-se3.csv`. The only modified weather file is `stora-vadern.pqt`, the 122nd SE3
  slug. No other SE4 weather file changed (git status/diff against HEAD).
- `stora-vadern` is not used by SE4. It is not a `data/wind-parks/*.toml`, not in
  `locations.csv`, not in `vetoed-production-parks.csv` or the 61 slugs of
  `vetoed-production.pqt`, and not referenced in `tools/` or `site/`. INDEX.md mentions it only
  in the uncertain list. The HEAD version was stale: 7 204 QH, ending 2026-12-14T22:45Z.
- Every SE3 file has the `triton.pqt` schema (`ts_utc` µs UTC, two float32 speeds, `source`),
  the same 7 300 `ts_utc` values (2026-09-30T22:00Z..2026-12-15T22:45Z), no nulls, and source
  `open-meteo:historical-forecast:ecmwf_ifs`.
- `locations-se3.csv` covers all 122 slugs. Its kind matches the TOML. All 16 offshore parks
  are on `sea` cells and all 106 onshore parks on `land` cells. `mean_100m_m_s` matches the
  file.
- Point → grid-cell distance: onshore median 3.7 km, max 9.2 km (Kungbergen); offshore median
  5.1 km, max 9.0 km (Olof Skötkonung). SE4: max 8.2 km onshore, 8.0 km offshore. These are
  not outliers at a ~9 km grid.
- README table recomputed: 100 m medians 6.9 / 10.0 m/s, ranges 6.2–8.6 / 8.1–10.9; 200 m
  8.9 / 10.6; median per-QH α 0.375 (0.21–0.43) onshore and 0.07 (0.04–0.20) offshore. All
  match.
- Lake and coastal parks: Håkefjord 8.1 m/s (α 0.18), Marviken 8.5 (0.20), Vänerhavet 8.5
  (0.14, cell 2.3 km away at 59 m, i.e. the lake surface), Simpevarp 8.8 (0.12). These are
  plausible and like the SE4 coastal cells (Sjollen 7.4, Valgrundet 8.0, Taggen 8.5).

**Production.**
- I hashed all six `vetoed-production*` files, both location CSVs and every weather pqt, ran
  `compute-production --zone SE3 --no-fetch` and hashed again. **Everything is byte-identical,
  including all SE4 outputs.** The run is deterministic and did not touch SE4.
- pqt: 890 600 rows = 122 × 7 300, float32, no nulls, metadata `zone=SE3`, `provisional=false`.
  Each park's pqt mean equals `mean_mw` in the CSV.
- Parks CSV against the TOMLs, all 122: kind, `nameplate_mw` and hub (TOML, else 160/150) all
  match. `counted` = `overlap.counted` and `in_scope`: 14 out of scope plus 12 overlap
  members = 26 not counted, exactly as the README lists. Each of the 13 site groups has
  exactly one counted member. All TOMLs have `bidding_zone = "SE3"`.
- Losses are 0.3066 onshore and 0.2784 offshore, which is 1 − (1 − prior) × 0.854.
  `cf_case_*` = cf × (0.92/1.0/1.15 onshore, 1.0/1.171/1.25 offshore).
  `cf_se3_fitted_level / cf` = 1.073 / 0.854 on every row. Offshore `cf_offshore_nrel_loss`
  = cf / 0.854.
- **Hand spot-check** with my own curve interpolation and Gaussian smoothing, not the tool's
  code: Bustorp (onshore, 6 MW, hub 110 from TOML) CF 0.3090 against the file's 0.309;
  Långgrund (offshore 2 505 MW, hub 150 default) 0.4589 against 0.4589; Näsudden Öst (24 MW)
  0.429 against 0.429; Sylen (8 675 MW, hub 200 from TOML) 0.5221 against 0.5222. The largest
  per-QH differences (≤ 0.2 % of nameplate) come from my finer speed grid.
- Näsudden Öst uses the net 24 MW (lead decision in its TOML); gross 33.6 MW is in the basis.
- README results recomputed: the group table (all 16 columns), counted ranges (0.27–0.43,
  0.36–0.50), the largest-parks list, the fleet percentiles, > 5 GW in 81.6 % and > 10 GW in
  42.6 % of QH, offshore 76 % of counted MW. All match.
- CF sanity check recomputed: `se3_prodcons.pqt` over 7 300 QH, all with `prod_guard = ok`,
  mean 1 673.5 MW, so CF 0.354 at 4 721 MW. Counted onshore model CF 0.328, r 0.963. These
  match. The validation table matches the CSV, which the 15A tools review reproduced byte for
  byte.

## Findings

### High
None.

### Medium
- **M1 (README fixed). The SE4 comparison hid the strongest independent support for the SE3
  level gap.** Over the same 7 300 QH, the counted refused onshore parks are modelled at
  **1.12 ×** the actual fleet CF in SE4 (0.308 against 0.275 from `se4_prodcons_esett.pqt`,
  r 0.959). In SE3 they are at **0.93 ×** (0.328 against 0.354). Modern 160 m parks should
  beat the older fleet in both zones. With SE4's ratio, SE3 onshore would be ≈ 0.40, which is
  close to the SE3-fit 0.412. The README said only "SE4 0.28" and "windier in the north". I
  replaced that with the ratio comparison and corrected SE4's actual CF to 0.275 over the same
  QH (0.278/0.279 was over 6 916 QH). The central choice (SE4 `LEVEL_CAL`) stays a lead
  decision. The README already flags it in bold as "about 20 % too low" if the gap holds
  (1 − 0.854/1.073 = 20.4 %, correct), and the 22 % underprediction (0.281/0.360) is correct.
- **M2 (README fixed). "Central CF" for offshore is ambiguous.** The README calls the parquet
  CF (0.456 counted offshore) "central", but the sim's central offshore case is × 1.171
  (`cf_case_central` 0.534). The parquet value is the sim's *low* offshore case. This is the
  same convention as SE4, but a reader of the SE3 README alone would take 0.456 as the
  headline. I added a note under "By kind and counted".

### Low
- **L1 (README fixed). `cf_se3_fitted_level` is applied to offshore rows too**, with a factor
  fitted on an all-onshore fleet. It implies an offshore (1 − loss) of 0.91, about the
  DK2-fitted high level, so offshore SE3-fit (0.573) ≈ `cf_case_high` (0.570). It is
  harmless but not evidence for offshore. I noted this in the README Method section.
- **L2 (README clarified).** "13 at 150 m" means the 12 counted offshore parks (all at the
  default) plus Palsbo / Sandsebo (onshore, 150 m from its TOML). I made this explicit.
- **L3 (not changed; TOML/tool).** Vänerhavet (lake, 500 MW) and Håkefjord (63 MW, about
  15 turbines of ~4 MW) are modelled with the IEA 15 MW offshore curve, the offshore loss and
  the × 1.171 offshore cases. Real projects in these places would use smaller or
  higher-specific-power machines, so the offshore central case (× 1.171) may overstate them.
  Vänerhavet is 2.4 % of counted MW, Håkefjord 0.3 %. The built Vindpark Vänern in the fleet
  validation is on a *land* cell, while Vänerhavet is on a lake (`sea`) cell. That
  inconsistency is immaterial (30 MW of 3 460).
- **L4 (not changed).** The fleet validation uses `se_zones_q4_2026.pqt` (6 916 QH) and the
  sanity check uses `se3_prodcons.pqt` (7 300 QH). The README says this explicitly, and the
  15A tools review (L2) showed the effect is immaterial (fitted level 1.071 against 1.073).
- **L5 (info).** Counted offshore output against actual SE3 wind gives r 0.78. That is
  expected, because the actual SE3 fleet is onshore. It is not a defect.

## Changes made
- `data/vetoed-production-se3.README.md`:
  - added the offshore note on `cf_se3_fitted_level` (L1);
  - added a note that "CF"/"central CF" is the parquet chain and that the sim's central
    offshore is `cf_case_central` (M2);
  - clarified the 150 m count (L2);
  - rewrote "Comparison with SE4": same 7 300 QH, SE4 actual 0.275 from
    `se4_prodcons_esett.pqt`, and the model/actual ratio comparison (M1).
- `data/weather/README.md` (SE3 section): one sentence on coastal/lake shear (α 0.12–0.20)
  and the reviewer's cell-type and Vänern-cell check.
- `research/review-15a-production.md`: this file.

No TOMLs, tool code or data files were changed. The SE3 rerun rewrote the three SE3 outputs
byte-identically; the SE4 outputs were byte-identical before and after. Nothing was committed.
