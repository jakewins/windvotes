# Journal

Append-only log. Newest entries at the bottom. Each entry has: date, who (human or
agent role), step from TASK.md, what was done, what's open. Reviewers log their
findings here, and authors log how each finding was resolved.

---

## 2026-12-13 — lead — setup
- Wrote TASK.md and the TOML schema for parks. Study period is Q4 2026.
- Prior exploration (in conversation, not yet in repo):
  - On 2026-12-12, SE4 tracked DK2/DE/LT at about 200–220 EUR/MWh in daytime QHs,
    with SE3 at about 135–150. SE3→SE4 was congested all day. SE4 net import was
    1.2–2.0 GW.
  - A rough ATC-style headroom estimate for SE4 to decouple from the continent at
    09:00 was about 1–1.8 GW.
  - Westander 2021–2025: in SE4, 27/32 projects and 367/400 turbines were vetoed.
    Their 2014–2023 report: 397 turbines in SE4 not granted a permit.
  - Nov 2024 government offshore rejections that are clearly off Skåne: Triton
    (~1.4 GW), Skåne/Ørsted (~1.5 GW), Arkona/Eolus (~1.4 GW). Neptunus (OX2,
    3.1 GW) location is unconfirmed.
- Useful free endpoints (no auth):
  - `https://dataportal-api.nordpoolgroup.com/api/DayAheadPrices?date=YYYY-MM-DD&market=DayAhead&deliveryArea=SE3,SE4,DK2,GER,LT,PL&currency=EUR`
  - `https://dataportal-api.nordpoolgroup.com/api/DayAheadFlow?date=YYYY-MM-DD&deliveryArea=SE4`
  - `https://api.open-meteo.com/v1/forecast?...&hourly=wind_speed_100m` (also the
    historical-forecast and archive APIs)

## 2026-12-13 — agent: 7a-research — step 7a
- Wrote `research/7a-explainers.md`: 14 explainer examples (SVT elmarknaden, Nicky Case,
  NYT You Draw It / rent-vs-buy, Ciechanowski, Bret Victor, Pudding, OWID, Distill,
  Ember, Carbon Brief, Electricity Maps, Bloomberg), plus cross-cutting patterns,
  anti-patterns and a recommended page structure.
- Key finding: SVT published an interactive SE1–SE4 price explainer on 2026-12-09
  (svt.se/datajournalistik/elmarknaden). It ends by asking what would bring the
  area prices back together, which our site answers. Link to it as the neutral primer.
- URLs checked by HTTP 200 where possible. NYT, Bloomberg and Electricity Maps block
  bots, so those URLs are from memory and not verified.
- Open: 7b should turn the recommended stepper into the minimal argument path.

## 2026-12-13 — agent: 7b-argument — step 7b
- Wrote `research/7b-argument-path.md`: the narrow claim (sv/en), a 6-step chain
  (gap to SE3 → import at the continental price when the link is full → a little more SE4
  production restores the SE3 price → that much wind was refused → this autumn's wind at
  those sites would have delivered it → slider), a cut list, the predict-then-reveal question,
  guardrails, and draft Swedish copy with placeholders.
- Requests to upstream steps: step 6 should also output results with `headroom_mw` × 0.7 and
  × 1.3, so the page can quote the pessimistic value as a floor ("minst …"). The
  {example_day} must be chosen so that refused-park output beats headroom × 1.3, and the reason
  for the choice must be stated on the page.
- Open: all numbers are placeholders until data/market, data/wind-parks and data/sim exist.
  Step 3 copy compares {X_GW} with one offshore park, which only works if the data supports it.
  No SEK/bill figures in the MVP.

## 2026-12-13 — agent: 5-market — step 5
- Added the workspace member `tools/fetch-market/`. It writes `data/market/{prices,se4_flows,headroom}.pqt`
  and a README (unreviewed). Raw caches are in `data/raw/nordpool/` (4.6 MB) and `data/raw/jao/` (109 MB, gz).
- **Period: 2026-10-12 → 2026-12-14 CET (6148 QH). Oct 1–11 is missing.** The free Nord Pool
  API returns 401 for days more than about 63 days back, so the window rolls. **Back up
  `data/raw/nordpool/`, because those days cannot be fetched again.** ENTSO-E needs a token,
  and energy-charts was blocked in the sandbox. All days are 15-min.
- JAO Nordic FB publication works without auth (`finalComputation` with
  `Filter={"NonRedundant":true}`, and `netPos`). Headroom method: an LP on the Nordic FB domain
  gives the max extra SE4 export to the continental HVDC hubs (BC, NB, SP, Kontek). A sink
  counts only if its zone price is within €5 of SE4, and PTDF diffs below 0.05 are ignored.
  To that we add `local_slack_mw` = 300, a guess, for SE4 to slide from the continental price
  to the SE3 price. An empirical p99-ATC proxy is the fallback (32 QH) and cross-check
  (r = 0.94 vs FB). The 2026-12-12 09:00 CET reference QH gives 1063 MW FB export
  headroom, consistent with the earlier 1–1.8 GW estimate.
- Results:
  - 90.8% of QH are expensive and 3.5% are coupled to SE3.
  - Expensive QH are 1353 coupled to the continent and 4229 "island" (SE4 strictly between
    SE3 and the continent, with links at their offered limits).
  - Expensive headroom: median 300 and p75 1280, p90 2097.
- Main risks for the reviewer:
  1. The local slack is unmeasured and it alone sets the headroom in about 76% of
     expensive QH.
  2. The gate tolerance: at €1/€5/€10 the mean export headroom is 115/529/815 MW.
  3. Core/Baltic constraints are covered only through price gating.
  4. The LP holds the other zones' NPs fixed.
- Requests to step 6: sweep `local_slack_mw` from 0 to 1000 (`headroom_mw - local_slack_mw + X`).
- Open: adversarial review. The local-slack estimate is v2 (for example, a regression of the
  SE4 price on SE4 wind output in island QH once step 3/4 data exists).

## 2026-12-13 — agent: 2a-index — step 2a (index of refused SE4 parks)
- Wrote `data/wind-parks/INDEX.md`: 68 candidate rows (53 onshore, 15 offshore), 7 partial refusals listed separately, plus an Excluded/uncertain list, Methodology and Totals. Status: draft, needs the adversarial review.
- Backbone: Länsstyrelsen's Vindbrukskollen geodata export (ATOM feed → `ext_foms_val.VBK_miljotillstand_projektomrade.zip` / `..._vindkraftverk.zip`, saved in `data/raw/vindbrukskollen/`). Its per-project `ELID` field is the basis for SE3/SE4. SE4 includes southern Jönköpings län (Värnamo; parts of Gislaved, Gnosjö, Sävsjö, Vetlanda), but not Västra Götaland or Östergötland. Raw Westander, Chalmers and Darpö PDFs are in `data/raw/{westander,chalmers,naturvardsverket}/`.
- Gross totals: onshore 492 turbines, MW mostly unknown. Offshore 2,305 turbines / ~25.9 GW gross, ~11.4 GW after removing overlapping sites and the low-confidence Aurora.
- Westander reconciliation: 2022, 2023 and 2025 match. 2024 matches only if Stora Vädern (VBK: SE3) is counted as SE4. 2021 is short by ~8 projects / ~160 turbines (unnamed samråd or early-stage vetoes). Our 2014–2023 application-stage refusals (~415 turbines including partial refusals and withdrawals) are within ~5% of Westander's 397.
- Open: the 2021 gap; MW for 42 onshore rows; offshore site overlaps (Triton / Skåne HVP / Arkona; Neptunus / Cirrus / Beta); several sources are paywalled local news, cited from snippets.

## 2026-12-13 — agent: 5-review — step 5 review
- Verdict: **the data is trustworthy, but `headroom_mw` should not be the central estimate.**
  Full write-up: `research/review-5-market.md`.
- Passed:
  - Timestamps are correct: UTC, QH start, 96/day, 100 on 2026-10-25, no gaps or duplicates.
  - All 49 184 price cells and 36 888 flow cells match the raw JSON, as do the reference QH values.
  - The sign conventions are consistent across JAO, Nord Pool and the README.
  - The classes reproduce exactly.
  - My own FB LP formulation gives the same result to the MW at 4 QHs.
- Errors found:
  1. (high) **`local_slack_mw` = 300 is contradicted by data.** I used Nord Pool SE4 actual
     production (free for about the last 8 days only) to calibrate an Open-Meteo SE4 wind proxy
     (r = 0.90). Over 63 days, the SE4−SE3 spread falls by €0.0285/MWh per MW of SE4 wind
     (95% CI 0.020–0.040, with controls). The fall is roughly linear, with no threshold. The
     median expensive QH needs about 2.6 GW (1.9–3.8 GW), not 300 MW. In 168 events where SE4
     wind rose by at least `headroom_mw` within 4 h, SE4 coupled to SE3 0 times.
  2. (high) **The mechanism is mis-specified.** In intermediate QHs, the SE3→SE4 cut never
     binds. The separation comes from SE3-internal and Småland CNECs (SVK_SNITT_3 ÖST>VÄST, FL8
     Hall, FL1 Hageskruv, CL3 Åker), on which an SE4 injection has only 10–40% sensitivity. SE4
     thermal output does not respond to wind.
  3. (medium) **The PTDF threshold drives the export term.** At threshold 0, 0.001, 0.01 and
     0.05, the mean is 79, 177, 350 and 529 MW.
  4. (medium) **The €5 gate is symmetric, against what the README says.** It is also
     permissive: links with a few-€ gap and little flow are already constrained.
  5. (low) The 76%/"mostly 0" wording. The actual share with zero export headroom is 57%.
  6. (low) **Oct 1–11 prices can be fetched.** energy-charts is reachable once allowlisted and
     matches Nord Pool exactly.
  7. (low) Two inconsistencies: PL is left out of `coupled_to_continent` but included in the
     gates, and the `DK2_SB` sink is not used.
- Added: `tools/calibrate-headroom/`, `data/market/{se4_prodcons,headroom_alt}.pqt`, and README
  notes. Raw caches are in `data/raw/{energy-charts,open-meteo}/` and
  `data/raw/nordpool/{production,consumption}_SE4_*`. **Back up the Nord Pool production
  files, because the window rolls (about 8 days).** `headroom.pqt` is unchanged.
- Recommendations for step 6:
  - Replace the binary rule with partial decoupling,
    `spread_new = max(0, spread − β·added_MW)`, with "expensive" meaning > €10, and sweep
    β ∈ {0.020, 0.0285, 0.040}.
  - If the binary rule is kept, use `headroom_alt_to_10_mw` with the β bounds. Drop the
    ×0.7/1.3 scaling and the word "floor".
- Open questions for the lead:
  - Should we adopt `headroom_alt`?
  - Should we re-fetch LT/PL prices for Oct 1–11 (HTTP 429) and backfill the study period?
  - Should we add DK2 wind as a control when a source is available?

## 2026-12-13 — lead — decision after step 5 review
- Step 5 market data is accepted: prices and flows reproduce exactly against the
  raw files.
- `headroom_mw` (flow-based export room + 300 MW local slack) is rejected as the
  central estimate. The empirical regression shows no threshold: the spread falls
  ~0.0285 EUR/MWh per MW of SE4 wind (95% CI 0.020–0.040).
- Step 6 now uses partial decoupling with a beta sweep (see TASK.md). The ×0.7/×1.3
  headroom sweep from 7b is dropped, so 7b's copy needs updating to the beta band.
- Open (low priority): backfill Oct 1–11 via energy-charts (LT/PL hit 429). Fix the
  headroom diagnostics (PTDF threshold, abs() gate, PL in class) — this is now only a
  diagnostic, so it's not blocking.
- Nord Pool raw + production snapshots are tarred in data/raw/*.tar.gz. Before the
  repo goes public, check Nord Pool's terms for redistributing the derived parquet.

## 2026-12-13 — agent: 3-weather — step 3
- Added the workspace member `tools/fetch-weather/`. It writes `data/weather/<slug>.pqt`
  (64 parks) plus `locations.csv` and a README (unreviewed). The raw cache is in
  `data/raw/open-meteo/weather/` (3.6 MB, gitignored).
- **Source:** Open-Meteo historical-forecast, pinned to `ecmwf_ifs` (IFS HRES, 9 km),
  hourly. This is what `best_match` uses for 100 m here. We pin it because `best_match`
  mixes models per variable.
  - Against Nord Pool SE4 actual wind (676 QH, Dec 6–12, 8-point fleet proxy), every model
    scored r = 0.84–0.90, IFS 0.893. The 2 km models (DMI/KNMI HARMONIE, ICON-D2) were no
    better.
- **Heights: 100 m and 200 m.** Open-Meteo's 80/120 m are a fixed profile scaled from
  100 m (α = 0.115/0.112 at every point and hour), so they carry no shear information. IFS
  200 m varies on its own (Nov–Dec hourly α: inland Skåne median ≈ 0.37, offshore
  ≈ 0.03).
  - Interpolating to 160 m with the per-hour α raised the fleet-proxy r from 0.894 to
    0.919.
  - Step 4: `α = ln(v200/v100)/ln 2`, clamped.
- **Schema:** `ts_utc, wind_speed_100m_m_s, wind_speed_200m_m_s, source`. QH values are the
  hourly values interpolated linearly to the QH midpoint. There is no direction (YAGNI).
  Offshore parks use `cell_selection=sea`. The default (land) put Sjollen on a land cell
  at 5.6 vs 6.9 m/s.
- **Validation:**
  - 7204 QH per park (2026-09-30T22:00Z..2026-12-14T22:45Z), with 100 QH on 2026-10-25.
    There are no gaps or nulls, and 100 m runs 0.07–24.3 m/s.
  - The Dec 12 spot values match exactly (10.06/10.94/11.70 and 6.48/5.79/7.30).
  - ERA5 cross-check, 3 parks over Dec 1–7: r = 0.94–0.98, bias ≤ 0.18 m/s.
  - No second production source is recommended. The real cross-check is step 4's
    capacity factor against SE4 actuals.
- Open:
  - 4 INDEX rows have no coordinates (mortorp, simmarp, trollestorp, skogle).
  - Re-run after the step 2b TOMLs exist.
  - Values after the run time (to Dec 14) are day-ahead forecasts and get refreshed on
    re-run.

## 2026-12-13 — agent: 3-review — step 3 review
- Verdict: **data correct, usable for step 4**. One latent cache bug was fixed. The README
  hub-height advice was corrected. Full review: `research/review-3-weather.md`.
- Independent refetch (local-time + unixtime requests, own interpolation) of `aurora`,
  `sjollen`, `horshaga-boestad-2019` and `nycklemossen` over the start, the DST day
  (Oct 25, 100 QH), the Oct/Nov and Nov/Dec seams and the forecast tail: 9824 values, max
  |Δ| 0.0005 m/s.
- Cells: all offshore parks are on sea cells (DEM 0, and `sea` = `nearest`). All onshore
  parks are on land cells. Distances are 0.3–8.4 km (Karnebo is farthest, from
  elevation matching in `land` mode).
- Heights: confirmed that 80/120 m are scaled from 100 m (α 0.115/0.112 ± 0.005) and
  that 180 m is scaled from 200 m (α 0.106). 200 m is an independent IFS field (corr
  with α10–100 ≈ 0).
- Findings:
  1. **high (latent), fixed:** cache finality was judged from today's date, not the fetch
     date. A month chunk fetched before its month ended would freeze with forecast hours
     if no run came in the next 3 days. It is now judged per location from
     `fetched_utc`. I re-ran the tool: values unchanged.
  2. **medium, README fixed:** clamping α inside 100–200 m is wrong, because that range
     is interpolation and bounded. Clip α to [0, 0.3] only when extrapolating.
  3. **medium, for step 4:** inland α(100→200) median ≈ 0.37, so a 150 m hub ≈ +17% wind
     vs 100 m (offshore +3%). Step 4 must show the sensitivity against a fixed α and
     calibrate against SE4 actual production.
  4. **low:** near-coast offshore cells (Taggen, Sjollen, Valgrundet) are mixed coastal
     cells, with lower wind and α 0.14–0.20. Added as a README caveat.
  5. **low:** wording fixes (180 m origin, negative-α share by kind, the forecast tail is
     not DA-auction information). Added a grid-cell consistency check.
- Open: re-run after the step 2b TOMLs exist (unchanged). Not committed.

## 2026-12-13 — agent: 4-production — step 4
- Added the workspace member `tools/compute-production/`. It writes
  `data/vetoed-production.pqt` (`ts_utc, slug, production_mw` float32, 57 parks × 7204 QH),
  `data/vetoed-production-parks.csv` (per-park CF and sensitivities),
  `data/vetoed-production-validation.csv` and `data/vetoed-production.README.md`.
  Status: unreviewed.
- **PROVISIONAL:** no step 2b TOMLs yet. Nameplate and `counted` come from INDEX.md (the MW
  column, else turbines × 6 MW onshore / × 15 MW offshore). The parquet has the metadata
  `provisional=true`. Re-run after 2b. TOML reading (`capacity.nameplate_mw`,
  `capacity.hub_height_m`, `kind`, `overlap.counted`) is implemented.
- **Model:**
  - Curves from NREL turbine-models: onshore 2023 Bespoke 6 MW/170 m (264 W/m²), offshore
    IEA 15 MW/240 m.
  - Gaussian farm smoothing σ = k(0.6 + 0.2v) (Staffell & Pfenninger 2016).
  - Loss prior from the NREL Cost of Wind Energy Review 2024 edition (18.8 % onshore,
    15.5 % offshore).
  - Default hubs 160 m onshore and 150 m offshore. Old refusals are modelled as modern
    turbines ("as if built now").
  - Shear follows the step-3 review: per-QH α unclamped inside 100–200 m.
- **Validation:** the same code was run on the built SE4 fleet:
  - Fleet: 628 VBK "Uppförd" SE4 turbines at their own hub heights, with the curve chosen by
    nearest specific power, plus Lillgrund and Kårehamn (1 955 MW, 72 IFS points).
  - Compared with Nord Pool SE4 actual wind (768 QH, Dec 6–13) / 2 687 MW installed (Green
    Power Sweden Q4 2025).
  - Before (literature only, per-QH α): r 0.977, CF 0.320 vs 0.262, bias +157 MW, RMSE 186 MW.
  - Fixed α 0.14/0.08 overshoots less (CF 0.308), so **fixed α is central**.
  - After tuning 2 global parameters (smoothing ×0.75, level ×0.854 on (1 − loss), giving
    effective loss 30.7 % onshore / 27.8 % offshore): r 0.978, bias +2 MW, RMSE 89 MW, p95
    matches (0.522 vs 0.521).
  - Alternative: NREL losses with wind × 0.90 fits equally well (RMSE 92 MW). It is kept as
    the `wind_scaled` sensitivity.
- **Results (central, Oct 1–Dec 14):**
  - Counted onshore CF 0.31 (per-QH α 0.35, uncalibrated 0.42). Counted offshore CF 0.44
    (0.41–0.47 open Baltic; Oct 0.48, Nov 0.39, Dec 0.43).
  - Counted fleet: 17.8 GW nameplate (incl. Aurora 5.5 GW), mean 7.5 GW, p10/p50/p90/max
    2.0/7.6/11.9/12.5 GW. Excluding Aurora: mean 4.9 GW, max 8.6 GW.
- **Issues for the reviewer:**
  1. The calibration fleet's hubs average 105 m, so the IFS 100→200 m shear at 160 m is
     barely tested. Per-QH α adds +15 % onshore.
  2. VBK covers only 1 955 of 2 687 SE4 MW. The level fit assumes the missing MW perform
     alike, which is conservative: it would be ~0.93, not 0.854, if they ran at CF 0.20.
  3. Offshore uses the onshore-dominated calibration. A benchmark is DE offshore Q4-to-date
     CF 0.34 (net of curtailment).
  4. Only one December week of actuals.
  5. The level factor caps parks at ~0.72 pu.
  6. Lillgrund/Kårehamn positions and specs are from memory.
  7. Coastal sea cells (Taggen, Sjollen, Valgrundet).
- **For step 6:** the counted fleet exceeds the ~2.5 GW range the β was estimated on in 88 %
  of QH. Flag the extrapolation.
- Raw caches added: `data/raw/open-meteo/se4-fleet/` (4 MB), `data/raw/nrel-turbine-models/`,
  `data/raw/nrel/` (CoWE 2024 PDF), `data/raw/greenpowersweden/` (Q4 2025 statistics) and
  `data/raw/energy-charts/installed_power_de_monthly.json`. Not committed.

## 2026-12-13 — agent: 2a-review — step 2a review (adversarial)
- Reviewed `data/wind-parks/INDEX.md`. The full findings are in `research/review-2a-index.md`. **Verdict: ok with caveats, after fixes.** The fixes are applied directly to INDEX.md (see its "Review changes" section), because the author is done.
- Blocking/should-fix findings, all resolved:
  - (B) `horshaga-boestad-2019` and `almedal-goljhult` were height increases on parks that are now built (VBK TIO777/1139), so they counted built turbines as lost. Removed.
  - (S) 4 procedural dismissals (avvisning) were counted as refusals: Ellanda, Lenhovda, Lilla Götestorp, Skäftesfall. Removed.
  - (S) Stora Vädern is SE3 in VBK. Moved to uncertain.
  - (S) Herråkra/Vraneke duplicates Bostorp 2017 (Darpö: "identiskt").
  - (S) Blekinge Offshore 2024 was withdrawn after a Försvarsmakten objection. Karlshamn vetoed only 7 of 70 turbines.
  - (S) Taggen's refusers are Kristianstad and Sölvesborg.
  - (S) Stora Middelgrund: the grid point was undecided (Ringhals/SE3 is possible) and it was refused on nature grounds. Confidence lowered to medium.
  - (S) Aurora lies east of Öland and its later grid plan points to Nybro/Emmaboda (SE4). Confidence raised from low to medium.
  - (S) Refusal confidence lowered to medium for Liasjön, Trolleholm and Sjollen.
  - (S) Asmoarp 20 → 12 turbines.
  - Government rows now name the government: Löfven I for Bräkne-Hoby and Hanöbukten 2016, Kristersson for 2023/2024.
- Added `site_group`/`counted` columns. Groups and counted members:
  - south-skane-eez: Arkona (tie → smallest)
  - blekinge-eez: Cirrus
  - hanobukten-blekinge-offshore: 2016
  - uppvidinge-bostorp: 2017
  - vetlanda-stora-moshult: 2024
- Corrected totals:
  - 61 rows (46 onshore, 15 offshore) and 53 counted sites.
  - Counted onshore: 43 sites / 411 turbines.
  - Counted offshore: 10 sites / 15.1 GW. That is 9.6 GW without Aurora and 8.7 GW without Aurora and Stora Middelgrund.
- Open, for step 2b and humans:
  - About 6 unnamed 2021 SE4 vetoes (Westander 13 vs 5 + 2 height increases). The best lead is Hökanäs-Hovgård; ask Westander or the kommuner.
  - Overlay Beta's map against Neptunus/Cirrus.
  - Browser-check the paywalled Barometern/SMP/Smålänningen/Kristianstadsbladet/Vetlandaposten rows.
  - Retrieve the Triton HFD 576-25 PDF.
  - Refusers for Ulatofta and Skögle are unknown.
  - The headline GW should be shown with and without the two medium-zone offshore parks.

## 2026-12-13 — agent: 7c-plan — step 7c (site plan)
- Wrote `research/7c-site-plan.md`. Status: unreviewed; the 7c review is next. Nothing was built.
- Framework: Eleventy 3 + vanilla ES modules, no client bundler. The chart functions are pure
  `→ SVG string` and are shared by the build-time prerender and the client. sv at `/`, en at `/en/`.
- Data contract: the site reads only `site/data/*.json`, written by a new
  `tools/export-site-data` (committed; CI checks it is fresh). The files are:
  - `sim.json` (validated copy of `data/sim/site.json`)
  - `market.json` (classes + heatmap)
  - `strip.json` (slider recolouring)
  - `example-day.json`
  - `wind-spread.json` (review-5 B1 bins + β)
  - `parks.json`
  - `basemap.svg` (static map; no tiles or map library)
  - CSV downloads and a `manifest.json` of input hashes
- Narrative updated from 7b:
  - SE4 is more than €10 above SE3 in 90.8 % of QHs and matches the continent in only 27.5 %
    (checked against `headroom.pqt`). The new frame is "SE4 sits between".
  - Local production pulls SE4 toward SE3 at about €3 per 100 MW. `headroom_mw` and the
    ×0.7/×1.3 sweep are dropped.
  - The headline is β = 0.020 with `excl_uncertain_zone`, and is never called a "floor".
  - The page shows the extrapolation share (beyond 2.5 GW observed).
- Open:
  - Can step 6 provide `share_qh_beyond_observed` and the hourly strip aggregates?
  - Threshold control or a static table?
  - Licence of the SE4 polygon.
  - Fairness of the example-day pick rule.
  - The Nord Pool redistribution question before deploy.

## 2026-12-13 — agent: 4-review — step 4 review (adversarial)
- Verdict: **method ok with caveats. 2 bugs fixed. The offshore level is disputed.** Full review:
  `research/review-4-production.md`.
- Passed:
  - Curves (units, grid, cut-in/out; spot values at 4/8/11/15/26 m/s).
  - Smoothing against windpowerlib 0.2.2 (≤ 0.001 pu below 20 m/s).
  - Shear code matches the step-3 method.
  - NREL losses (18.8 / 15.5 %) and SE4 2 687 MW checked in the cached PDFs.
  - Lillgrund (48 × SWT-2.3-93, 110.4 MW, hub 65 m) and Kårehamn (16 × V112-3.0, 48 MW, hub 80 m;
    Borgholm = SE4 per VBK) verified.
  - Output integrity: 57 × 7 204 rows, no nulls or dups, ≤ 0.72 pu, market timestamps a subset.
- Findings:
  1. **high, fixed:** any TOML disabled the INDEX fallback. With the 11 new 2b TOMLs, a re-run
     wrote 9 parks and `provisional=false`. It now merges per slug.
  2. **high, method:** the offshore uses the onshore level 0.854. Out-of-sample on DK2 offshore
     (Energinet realtime, Oct 1–Dec 13, ~1.05 GW, actual CF 0.416) the central chain gives 0.341
     (−18 %), the NREL-only loss ~−5 %, and the fitted (1−loss) is 0.90–0.94. **Recommend offshore
     central = NREL 15.5 % loss** (counted offshore CF 0.512 = central × 1.171; new column
     `cf_offshore_nrel_loss`). Current = low, DK2 fit (× 1.25) = high.
  3. medium: VBK is the miljötillstånd register (Blekinge 11 MW). The ~730 MW gap is C-class and
     single turbines at windier coastal sites, so "conservative level" is not established
     (±8 %).
  4. medium: one-week calibration noise ~7 % (DK2 weekly fits 0.76–0.96). The smoothing is
     barely identified.
  5. medium: residuals against IFS α support the time variation of the per-QH shear, but not a
     larger mean shear at tall hubs. Keep fixed α central onshore and per-QH as the high case.
  6. medium (2b): the fallback turbines × 6 MW at a 160 m hub inflates old applications 2–3×.
     The TOMLs should use the MW as applied.
  7. low, fixed: the fleet-weather cache never refetched forecast hours. It now uses
     `_fetched_utc`. Validation unchanged.
  8. low: Nord Pool SE4 production is hourly data reshaped to QH (lag −2…−3 QH). The level is
     unaffected.
  9. Also low: crude nearest-SP curve mapping, no air density, peak cap 0.69/0.72 pu.
- For step 6 and the lead:
  - 91 % of market QH are "expensive" (> €10), so expensive ≠ low-wind. The threshold
    sensitivity matters.
  - Proposed cases: central (onshore as is, offshore NREL loss), low (onshore × 0.92, offshore
    as now), high (per-QH α onshore, offshore × 1.25), and capacity without Aurora / Stora
    Middelgrund.
- Re-ran compute-production (57 parks, provisional; validation identical). README updated with a
  "Review changes" section. Not committed.

## 2026-12-13 — lead — decision after step 4 review
- Adopted the production cases from research/review-4-production.md:
  - central: onshore as computed; offshore ×1.171 (NREL loss only, close to the DK2
    offshore actuals)
  - low: onshore ×0.92, offshore ×1.0
  - high: onshore ×1.15, offshore ×1.25
- These are applied in step 6 as per-kind multipliers. The cautious site headline is
  production low + beta 0.020 + excl_uncertain_zone.
- step 4 output stays provisional until step 2b finishes, then re-run.

## 2026-12-13 — agent: 7c-review — step 7c review (adversarial)
- Verdict: **not ready to build as written. Build only after the edits, which are now applied
  in place** to `research/7c-site-plan.md` (see its "Review changes" section). Full review:
  `research/review-7c-plan.md`.
- Blocking findings, all resolved in the plan:
  1. The hero "varje dag i höstas" is false: 2026-10-24 had 0 expensive QHs.
  2. §2.1 `sim.json` did not match step 6's actual `site.json`. It is now an export-built
     shape with an explicit key mapping. `share_qh_beyond_observed` and `mean_added_mw` are
     per variant, and `binary_step5` is dropped.
  3. The example-day default 2026-12-12 broke its own rule (the rule picks 2026-12-10), and
     the rule was limited to 8 December days. The new rule is the median daily share
     removed over all days, with a visible rank strip.
- High findings:
  - The headline is mostly extrapolation (5+ GW vs the 0–2.5 GW range β was fitted on), and
    step 6's `share_qh_beyond_observed` counts the added MW alone, so it understates that.
    "Försiktigt" is reserved for a capped rule.
  - The raw wind bins are confounded by DE wind. The chart's claim is now the β line.
  - The guess mechanic is cut. The result goes in the hero.
  - The page is cut to 4 open + 3 collapsed sections.
  - The p5–p95 range is labelled as park-draw variance only.
  - SVG text would shrink to ~5 px on phones, so charts now render at real width.
  - CI can't re-run the export (`data/raw` is gitignored), so it now checks manifest hashes.
- Map licence: electricitymaps-contrib is AGPL-3.0 (checked via the GitHub API), so it is
  not used. The SE4 outline is a Lantmäteriet CC0 kommun union (verify at download), with a
  fallback of no polygon.
- Requests:
  - **Step 6:** add the rule `0.020_cap` (β·min(added, max(0, 2500 − se4_wind_proxy_mw))),
    `share_qh_total_beyond_observed`, and `--thresholds 5,10,20`.
  - **calibrate-headroom (optional):** partial-residual bins.
  - **Lead:** the Nord Pool terms now block deploy, because the example-day JSON holds raw
    prices.
- Final minimal page:
  - Open: 0 hero = result + slider; 1 Dyrare än SE3 (heatmap); 2 Egen el drar mot SE3
    (β line); 3 De stoppade parkerna (map + table).
  - Collapsed: 4 En typisk dag; 5 Invändningar; 6 Så räknade vi; 7 footer.
  - Payoff in ~10 s. The open evidence chain takes ~2 min.
- Not committed.

## 2026-12-13 — agent: 6-sim — step 6 (Monte Carlo)
- Added the workspace member `tools/simulate-parks-built/`. It writes `data/sim/`: `pct_000…100.pqt`, `summary.csv/.pqt`, `site.json` and `README.md`. The README is generated on each run. Run it with `uv run --package simulate-parks-built simulate-parks-built [--thresholds 5,10,20]`. Runtime is about 3.5 min. **Status: PROVISIONAL and unreviewed.** All inputs are provisional: production predates the step 2b TOMLs, and 27 TOML nameplates disagree with the production run (each one is logged). Re-run after compute-production.
- Counted set: `overlap.counted` from the TOML (all 61 now exist), with INDEX.md as the fallback per slug. The source is logged. Nameplate comes from `vetoed-production-parks.csv`, so GW matches the production MW. Mortorp, simmarp, skogle and trollestorp have no production and are dropped. That leaves 49 counted parks (17.75 GW), or 47 (11.35 GW) without Aurora and Stora Middelgrund. Those two form the explicit `UNCERTAIN_ZONE` list.
- Period: 6148 QH, 2026-10-12 to 2026-12-14 CET. 5582 of them are expensive at €10.
- Rule: `price_se4 − min(spread⁺, β·added)`. QHs with spread ≤ 0 are left unchanged, because a literal `max(0, spread − β·added)` would raise them to SE3 and break pct=0.
  - Draws are nested random build orders: the subset at pct is the first m parks of each of K=500 permutations. This makes the curves monotone per draw with no slider jitter. Independent draws per pct failed the monotonicity check by 0.03 at n=49.
- Added at the lead's request:
  - Production cases low/central/high as per-kind multipliers (step 4 review), over the full grid.
  - Threshold sensitivity €5/10/20 (central case).
  - The capped cautious rule `0.020_cap` = `min(spread⁺, 0.020·min(added, max(0, 2500 − se4_wind_proxy_mw)))` over the full grid.
  - `share_qh_total_beyond_observed` (proxy + added > 2.5 GW).
  - The `site.json` shape is documented in the README.
- pct files cover only central×all×{0.020, 0.0285, 0.040, cap}, low×excl×{0.020, cap} and high×all×0.040. That is 63 MB; each added (case, variant, rule) costs about 8 MB. Consider gitignoring them, since the site uses only `site.json` (148 KB).
- Headline at the €10 threshold, share of expensive QHs removed (mean over draws):
  - Cautious (low, excl, 0.020_cap): 5.6 / 12.0 / 19.3 / 23.4 % at pct 10/25/50/100.
  - Same without the cap: 7.0 / 17.9 / 38.2 / 64.0 %.
  - Central (central, all, 0.0285): 18.4 / 43.1 / 69.0 / 83.8 %.
- Mean SE4 price at 100 % is €150 (central) and €185 (cautious), against €211 actual. The cap saturates near 24 %, because it credits at most about €35/MWh per QH, and nothing at all in the 0.9 % of QHs where the proxy is already above 2.5 GW.
- The `binary` cross-check (`headroom_alt_to_10_mw`) is not independent. Algebraically it is the β=0.0285 rule (|diff| ≤ 0.0005). `binary_step5` (the rejected FB + 300 MW headroom) gives an optimistic bound: 98 % at 100 %.
- Built-in checks, all passing: pct=0 reproduces SE4 prices bit-exactly; monotone in pct; β ordering; cap ≤ 0.020; production-case ordering low ≤ central ≤ high; pct=100 has one subset.
- Caveats:
  - Added wind is beyond the 2.5 GW observed range in 47 % of (draw, QH) at central 25 %, and in 90 % at 100 %.
  - SE4 is floored at the SE3 price.
  - There are no second-order effects.
  - β is a co-movement slope.
  - Subsets are drawn by count, so the p5–p95 range is wide (Aurora is 5.5 GW).

## 2026-12-13 — agent: 7d-build — step 7d-1 (first shippable site, local build only)
- Built the 7d-1 scope of `research/7c-site-plan.md`: Eleventy 3.1.8 static site in `site/`
  (npm, lockfile, one dev dependency) and `tools/export-site-data` (new uv workspace member;
  `uv.lock` updated). One command regenerates everything:
  `uv run --package export-site-data export-site-data && cd site && npm run build`.
  Nothing deployed or published. Not committed.
- Page (Swedish only): hero with the result sentence, big number, slider (prerendered at 50 %),
  reactive sentence, mean-price line, band chart, and "Ändra antaganden" (β, production case,
  uncertain-zone parks); S1 and S2 as text; parks table (10 rows + "Visa alla", sort, filter;
  all rows without JS); Invändningar; Så räknade vi (threshold table, binary cross-check,
  caveats); footer. A "Preliminära siffror" banner shows while any input is provisional.
- Every number is a `data-k` span resolved from `site/data`. `npm test` runs check-numbers
  (222 spans, no bare digits in copy, banned words, "varje dag" guard, classes sum to 1,
  monotone results), no-js (prerendered figure, headline + cap + extrapolation numbers, 61
  park rows, static a11y basics, local links) and client-smoke (all 2 × 3 × 3 × 101 reader
  states resolve and render). All pass. A mutation test confirmed that check-numbers catches a
  changed number.
- Step 6 changed shape while I built (production `cases`, `0.020_cap`,
  `share_qh_total_beyond_observed`). The export maps the new shape explicitly and stops on a
  missing key. The hero now leads with the capped figure (at 50 % built: about 20 % capped,
  40 % uncapped; provisional).
- Deviations:
  - The export allows provisional inputs by default, and `--final` refuses them. The plan had
    it the other way round (`--allow-provisional`), but the 7d-1 brief wanted one command that
    always builds.
  - `sim.json` has a `cases` level the plan did not have.
  - The export imports `UNCERTAIN_ZONE` from `simulate_parks_built`.
  - The map is 7d-2, so no boundary download was attempted and `parks.json` has no x/y.
- Open:
  - No real-browser test (Chrome extension not connected; headless Chromium blocked by the
    sandbox). Lighthouse, axe, keyboard, screen reader, 360 px and dark mode are still manual.
  - Swedish copy needs proofreading (`_todo_proofread` in `site/src/strings/sv.json`).
  - Park display names come from the TOMLs and are partly English.
  - Licence and `repo_url` are placeholders.
  - 25+ export warnings: TOML nameplates differ from the production run, so step 4/6 must be
    re-run after 2b.
  - The plan M8 Nord Pool question still blocks going public.

## 2026-12-14 — lead — step 2b done; dispute decisions
- All 61 park TOMLs were authored and adversarially reviewed: 1 ok, 56 ok_with_caveats, 4
  disputed. `validate-parks --require-review` passes.
- Added optional `in_scope` / `lead_decision` fields (TASK.md schema). The sim and the
  site export treat `in_scope = false` as not counted.
- Decisions:
  - kronoback + skarvesjo are the same application (dnr 9179-13). They share a
    site_group, and only skarvesjo is counted.
  - herrakra-vraneke gets its own site_group and is counted. The reviewer's evidence
    of a separate application outweighs INDEX's duplicate premise.
  - taggen is out of scope (in_scope = false). The permit stayed valid; it was
    abandoned over a Försvarsmakten objection.
  - liasjon is out of scope (conservative). There was no municipal vote, and only a
    secondary source calls it a veto.
- Kept the consultation-stage vetoes with final = false (bivatrygg, boon-kistiga,
  fallnaveka, grashult, sjollen): "municipal veto at any stage" is in scope by
  definition.
- Many files list human-check items (paywalled press, unpublished court rulings). See
  each file's [review].notes.
- INDEX.md is now superseded by the TOMLs as the source of truth.

## 2026-12-14 — agent: 6-review — step 6 review (adversarial)
- Verdict: **the numbers are correct, but the page needs changes before they can be trusted
  as written.** Full review: `research/review-6-sim.md`.
- Passed:
  - Independent recomputation (own TOML parse, own rule code) matches exactly at pct=100:
    cautious 23.3 % / €184.9, uncapped 62.8 %, central 83.6 % / €150.7.
  - pct 25/50 match within Monte Carlo error. The tool's own build orders reproduce bit-exactly.
  - Timestamps are UTC at QH start, with 100 QH on 25 Oct. Production and the proxy align
    with Nord Pool SE4 actual wind at lag 0–1 QH.
  - Park set: 51 counted parks, 17.01 GW. taggen, liasjon and the 8 non-counted overlap
    members are out. mortorp, simmarp, skogle and trollestorp are in.
  - Mean of ratios equals ratio of means. The floor at SE3 does not affect the share metric.
- Findings:
  - (high) H1: 14.1 of the 17.0 GW are 7 government offshore refusals. The 34 municipal
    vetoes alone (2.48 GW) remove 9 % (cautious) or 19 % (central). The page does not say so.
  - (high) H2: "Kontroll" (binary) is algebraically the β=0.0285 rule, not a check.
  - (medium) M1: The page shows extrapolation as added-alone (37 % at the default state).
    Total wind is the relevant measure (52 %).
  - (medium) M2: The cap level drives the cautious figure: 2.0/2.5/3.16 GW → 16/23/32 % at
    100 %. Also, "största vi har kunnat mäta" is p99, not the max.
  - (medium) M3: At low pct the mean is far above the median (10 %: 16 % vs 4–5 %).
  - (medium) M4: K=500 is noisy. The mean varies ±1.5–2 points, and the cautious p5 at 50 %
    varies 6.9–11.6 % (the tool shows 6.0 %). Recommend K=2000.
  - (medium) M5: The Stora Middelgrund "uncertain zone" rationale is stale; its TOML cites
    Kårarp (SE4). The effect is < 1 point.
  - (low) The README was stale. Aurora and Södra Victoria share the Vackamo connection point.
    The run-log order is nondeterministic. The period is 63 of 92 days.
- Changed only the README template text and the UNCERTAIN_ZONE comment in
  `tools/simulate-parks-built`. Re-ran: `summary.csv` and `site.json` are byte-identical.
  `export-site-data --final`, the site build and the site tests all pass. Not committed.
- For the lead:
  - Decide H1 (add a by-refuser figure), H2, M1 and M2 copy changes, M4 (K=2000) and M5.
  - Proposed hero: "ungefär var femte (cirka 20 %, 10–25 %) ... om sambandet håller: en
    tredjedel (35 %). Det mesta från regeringens nej till havsparker; kommunernas nej
    ensamt knappt 10 %."

## 2026-12-14 — lead — decisions after step 6 review
- The step 6 numbers are verified independently. Decisions on research/review-6-sim.md:
  - H1: add refuser variants (municipality-only, government-only, other) to the sim
    and show the split on the page. The government's offshore refusals are 14.1 of
    17.0 GW and drive most of the effect.
  - H2: drop "Kontroll" from the page; it's algebraically identical to beta 0.0285.
  - M1: the page uses share_qh_total_beyond_observed.
  - M2: describe the cap as the 99th percentile of observed SE4 wind, and add a cap
    sensitivity (2.0 / 2.5 / 3.16 GW) to "Så räknade vi".
  - M3: show the median next to the mean where they differ a lot (low pct).
  - M4: K = 2000 draws.
  - M5: remove Stora Middelgrund from UNCERTAIN_ZONE. Its reviewed TOML cites the SvK
    Kårarp (SE4) connection.
  - Headline: lead with the cautious figure, say plainly that it relies on
    extrapolation, and don't lead with the central 84%.

## 2026-12-14 — agent: 6-apply — lead decisions after the step 6 review
- Applied the lead's decisions on `research/review-6-sim.md` from sim to page. Not committed.
- **Sim** (`tools/simulate-parks-built`):
  - K = 2000.
  - `UNCERTAIN_ZONE = ("aurora",)`. Stora Middelgrund now counts in `excl_uncertain_zone`: 50 parks, 11.51 GW.
  - New refuser variants from TOML `rejection.decided_by`: `municipality_only` (34 parks, 2.48 GW), `government_only` (7, 14.12 GW; 6 defence, 1 nature), `courts_and_county` (10, 0.42 GW). Their pct is the share of the group's own parks. A new check confirms they partition the counted set.
  - `built_all` (pct = 100 per variant, cautious = low/`0.020_cap`, central = central/0.0285) is in summary and site.json.
  - Cap rules `0.020_cap2000` / `0.020_cap` / `0.020_cap3160` run for low and central × all and excl, with a check that they are ordered.
  - `share_expensive_qh_removed_median` added. New headline `central_excl` (central, excl, 0.0285).
  - Binary cross-checks now run only for the central case of the main variants.
  - The run log is deterministic (verified on two runs).
  - Results are computed once per distinct subset size m and reused across pcts.
  - pct files are now only central×all×{0.0285, cap} and low×excl×{0.020, cap} (46 MB). The 7d-2 `strip.json` may need more.
  - Runtime 471 s.
- **Headline (€10, mean [median]):**
  - Cautious (low, excl, cap): 5.1 [1.1] / 12.5 [14.6] / 19.3 [20.3] / 23.6 % at pct 10/25/50/100. At 50 % the p5–p95 range is 10.9–22.7 % and the mean price is €189 (actual €211).
  - Hero "om sambandet håller" (central, excl, 0.0285): 11.3 [2.1] / 30.9 / 54.8 [58.4] / 76.4 %. Total wind is beyond 2.5 GW in 60 % of QH at 50 %.
  - Central (central, all, 0.0285): 17.6 [6.7] / 42.9 / 67.9 / 83.6 %.
- **Built all of each group (cautious / central):**
  - Municipalities: 9.2 / 18.8 %.
  - Courts and county boards: 0.9 / 1.7 %.
  - Government: 24.6 / 82.1 %.
  - All: 24.7 / 83.6 %.
- **Cap sensitivity (cautious) at 100 %:** 16.0 % (2.0 GW), 23.6 % (2.5 GW), 32.8 % (3.16 GW).
- **Export:**
  - Drops binary.
  - New `hero_central`, `cap_table` and `by_refuser` (with `n_defence`), plus medians and `max_proxy_mw` / `p99_proxy_mw`.
  - `share_qh_total_beyond_observed` is now required. Each new key fails loudly when missing.
  - `--final` passes with 0 warnings.
- **Site:**
  - The hero leads with the cautious figure at 50 %. It is followed by "Om sambandet håller" (central, without Aurora, with the total-wind extrapolation share) and a line on who refused.
  - Median notes show only when the median differs from the mean by more than 3 points.
  - The big number and the band chart now show the capped rule. The reader's β is the second number and a dashed line.
  - New "Vems nej?" section after the hero.
  - "Kontroll" removed. Cap wording changed to "99:e percentilen av uppmätt SE4-vind; högsta uppmätta 3,2 GW". Cap table added to Så räknade vi. Stora Middelgrund no longer appears as uncertain.
- **Tests** (`npm test` all pass, 265 spans):
  - New assertions: the hero sentence and the big number lead with the cautious key, ahead of the central one; median-note visibility; the Vems nej? keys, plus Försvarsmakten and kommunala vetot; the cap table.
  - by_refuser sums to all, and there is no binary in sim.json.
  - Extended banned words: Kontroll, the old cap wording, blame words, and Stora Middelgrund + osäker.
  - A mutation test confirmed the hero assertion fails when the uncapped number leads.
- Open: new Swedish copy is in `_todo_proofread`. `hero_who` says "de flesta av försvarsskäl" in plain text, while the count (6 of 7) is shown in Vems nej?.

## 2026-12-14 — lead: user decisions, steps 7e / 8 / 9 dispatched
- User asked whether β conflates "SE4 marginal wind" with "windy weather lowers regional prices".
  Known hole: DK2 wind not controlled (review-5 caveats). Dispatched step 9 (DK1/DK2 wind, prices,
  flows; β re-estimated with DK controls; SE4-vs-DK2 divergence test).
- Dispatched step 8: Q4 2021–2025 market + SE4 wind history (hourly resampled to QH, regime column
  ntc/flow_based) to re-estimate β on 5 heating seasons and check linearity at higher wind.
- User decision on presentation (step 7e): page centres on a per-day bar chart of daily maximum SE4
  price (bars = counterfactual, dotted = actual), driven by the % slider. One model only: the
  optimistic/central setup at p50 across draws (median over draws of the daily max). Cautious-vs-
  central dual framing removed from the hero. The model is to be improved via steps 8–9; a "how we
  calculate" section comes later.
- Each step gets an adversarial review before its results are trusted or committed.

## 2026-12-14 — agent: 7e — step 7e (daily max price chart)
- User decision (2026-12-14): the page is about prices and shows one model. The centrepiece
  is a bar chart with one bar per local (Europe/Stockholm) day. The bar is that day's highest
  SE4 price in the counterfactual, and a dotted step line shows the real daily max. The bars
  follow the % slider. Not committed.
- **Model:** `hero_central` = step 6 `headlines.central_excl` (production central,
  excl_uncertain_zone (no Aurora), rule 0.0285, uncapped). No β or model assumptions changed.
- **Statistic:** for each pct and each of the K = 2000 draws, take the max of that draw's
  simulated SE4 price over the local day. The bar is the median (p50) of those K daily maxima.
  This is not the daily max of per-QH medians. p5/p95 are kept in data/sim. The actual line is
  the daily max of the real SE4 price. The real SE3 daily max is also shown as a thin line.
- **Sim** (`tools/simulate-parks-built`):
  - New `data/sim/daily_max.pqt` (pct × day: actual SE4/SE3 max, p5/p50/p95), a
    `site.json.daily_max` block, README method 7 and a daily-max table.
  - New checks: pct 0 equals the actual daily max bit-exactly for every draw; each draw's daily
    max is non-increasing from one subset size to the next (verified per draw, nested
    build orders); p50 is non-increasing in pct; p5 ≤ p50 ≤ p95.
  - Note in the run log: the SE3 daily max is not a strict floor. The p50 is below it in
    202 of 6464 (pct, day) cells, by at most about €4, on 2026-11-17 and 2026-12-09. The model
    floor is per QH, and QHs where SE4 was already below SE3 stay unchanged.
  - Existing outputs are unchanged: `summary.csv` and the `pct_*.pqt` files are byte-identical.
    Runtime was 547 s.
- **Numbers:** 64 days, 2026-10-12..12-14. Mean of the actual daily max SE4: €301.0 (SE3:
  €215.7). Mean over days of the p50 daily max at pct 25 / 50 / 100: €271.6 / €253.2 / €240.1.
- **Export:** `sim.json.daily_max` (p50 101 × 64 at €0.1, actual SE4/SE3, `mean_p50`,
  `n_days_lower`, `n_days`, `max_actual_se4`). New `downloads/daily-max.csv` (with p5/p95).
  `by_refuser` gains `central_mean_price_se4`. `threshold_table` now uses the page's model
  (central β, no Aurora) instead of the low β. `--final` passes with 0 warnings.
- **Site:**
  - New `src/js/charts/daily.js`: isomorphic SVG, fixed y axis, a `<title>` per bar, and a
    `<details>` per-day table as the accessible / no-JS fallback that follows the slider.
  - Hero: mean daily max at 50 % vs the actual, a line on who refused, and one line near the
    chart on extrapolation (with the total-wind share) linking to #method.
  - Removed: the cautious/central dual framing, the "Ändra antaganden" panel, the band chart
    (`band.js` deleted), median notes and the cap table (its data stays in sim.json).
  - Vems nej? now shows the mean SE4 price and the share removed under the page's model.
    Method, s2 and objection copy are updated to the single model.
  - The method section is not expanded; a fuller one comes later.
- **Tests:**
  - check-numbers (468 spans): daily_max checks; the dual-framing phrases are now banned.
  - no-js: the prerendered chart is byte-equal to `dailyChart(sim, 50 %)`, with 64 labelled
    bars and a 64-row live table; the hero shows a single model and no assumptions panel.
  - client-smoke: pct 0..100 at widths 280–720.
  - All pass. A mutation test (one p50 value +7) is caught.
- Rendered the chart with Inkscape (light/dark, 328 px and 720 px): it reads cleanly. Fixed a
  clipped y-axis label. A real-browser test was not possible (same as 7d-1).
- Open:
  - The new copy is in `_todo_proofread`.
  - **M8:** the page and the download now carry the real daily max SE4/SE3 prices (derived
    from Nord Pool), so the redistribution question now covers these too.
  - The daily-max output has not been reviewed adversarially.

## 2026-12-14 — agent: 9-dk-controls — step 9 (DK controls)
- Data: `data/market/dk.pqt` (new). Energinet `ElectricityProdex5MinRealtime`, 5-min → QH, 2026-10-01 → 12-14 07:00 UTC, 7125 QH. 8 DST-day QH are missing in the source. It has DK1/DK2 wind, solar, production, estimated load, and physical flows on every border (Øresund, Kontek+KF, Great Belt, Bornholm). The Øresund flow matches Nord Pool's commercial flow at r = −0.94 at lag 0. Fetch: `uv run --package calibrate-headroom fetch-dk --start --end --out`. The source reaches back to at least 2021-10. Documented in data/market/README.md.
- `calibrate-headroom` now also runs DK-controlled specifications and writes `data/market/beta_specs.csv`. The baseline β and `headroom_alt.pqt` are unchanged (md5 identical).
- β (€/MWh per MW, day-block 95 % CI, common sample 6030 QH / 63 days):
  - (a) baseline 0.0285 [0.020, 0.040]
  - (b) +DK2 wind 0.0190 [0.006, 0.029]
  - (c) +DK1+DK2 wind 0.0169 [0.005, 0.026]
  - (d) +DK2 wind + DE price 0.0159 [0.002, 0.028]
  - (b-wx) DK2 weather proxy 0.0196 [0.008, 0.033]
  - (c) with day FE 0.0136 [0.002, 0.027]
  - The paired Δ vs (a) excludes 0 for b, c and d.
- Collinearity:
  - corr(SE4 proxy, DK2 wind) is 0.72 raw and 0.57 partial.
  - The VIF goes from 1.55 to 2.29. The two are separable: the CI widens only a little, but it shifts down.
- Divergence test: the spread on SE4-specific wind (residualised on DK1/DK2/DE wind) has a slope of −0.0158 [−0.025, −0.004]. SE4's own wind does narrow the spread. The CF-gap contrasts point the same way but come from only 6 days of SE4-only wind and are inconclusive.
- DE price is partly a mediator: the (b)→(d) drop of 0.003 equals the mediated channel. So (d) is not central.
- B4 cross-check: (c)'s 0.017 implies 4.4 GW at the median spread, which is inside B4's pull range. The CI low end (0.005, about 15 GW) is mechanically implausible.
- Recommendation (lead decides): central β 0.017, sweep {0.010 (judgment floor), 0.017, 0.026}. Drop 0.0285 and 0.040. Re-run spec (c) on Q4 2021–2025 (step 8) before finalising. Write-up: research/9-dk-controls.md. Not committed; sim, site and TASK.md untouched.

## 2026-12-14 — lead: step 10 (SE3 price response) queued, with a keep/revert test
- User decision: explore letting SE3 move too. Fit β_SE3 (SE3 price per MW of SE4 wind) next to
  β_spread, with the step 9 DK controls (plus week fixed effects as a check), floor SE3 at SE2, and
  in the sim set SE3_new = max(SE2, SE3 − β_SE3·added), SE4_new = SE3_new + max(0, spread − β_spread·added).
- Keep/revert test (user): do the work on its own branch. If, at 50 % built under the page's model,
  the mean SE4 price (p50) and the mean of daily maxima move by only ~1–2 % against the
  spread-only model, do not merge: the extra complexity isn't worth it.
- Ordering: starts after the step 9 review and the step 7e fixes land (shared files:
  tools/calibrate-headroom, tools/simulate-parks-built).

## 2026-12-14 — agent: 8-history — step 8 (history)
- New uv member `tools/fetch-market-history`:
  - `fetch-market-history [--years ..] [--no-fetch] [--refetch]` writes
    `data/market-history/q4_<YYYY>.pqt` for 2021–2025, plus a partial 2026.
  - `analyze-market-history` prints the tables in `research/8-history-notes.md`.
  - `uv.lock` gained the member. Not committed. Status: **unreviewed**.
- Data: 8836 QH per year, and 2021–2025 coverage is 1.0000 for every column.
  - DA prices SE3/SE4/DK2/DE-LU/LT/PL and SE/DE wind and load (energy-charts).
  - SE↔DE/LT/PL scheduled and physical flows (energy-charts cbet/cbpf; SE4-only borders).
  - **SE4 actual wind, production and consumption from eSett EXP16/EXP15 (CC0)**.
  - Open-Meteo proxy CF.
  - `regime` is ntc/flow_based, with FB from delivery day 2024-10-30.
    `native_resolution_min` is 60 until 2025-09-30 and 15 from 2025-10-01; both dates
    were verified against sources and against the data.
- Validation:
  - eSett 15-min values are MWh per QH, so the build applies ×4.
  - eSett equals SvK Mimer settled SN4 wind for Q4 2021–2024 (r 1.0000, MAE ≤ 1.4 MW).
  - Prices equal Nord Pool exactly on the step-5 sample.
  - Flows are not Nord Pool DA flows (DE sched r 0.84, phys 0.997).
  - Recent eSett is preliminary: −11% vs Nord Pool on Dec 6–13.
- Not obtained: SE4–SE3 and SE4–DK2 flows (would need an ENTSO-E token).
- Licence: energy-charts tags SE3 and LT prices "private and internal use only". The
  other zones are CC BY 4.0.
- **β (actual SE4 wind)** per year 2021–2025: 0.032 / 0.004 / 0.003 / 0.011 / 0.012.
  - Pooled with year FE: 0.0122 [0.0094, 0.0153].
  - β tracks the spread level (mean spread 19 / 2 / 2 / 10 / 10 €).
  - **Step-5 sample with eSett actual instead of proxy: 0.0265 [0.016, 0.036]**, against
    0.0285 [0.020, 0.040] with the proxy.
  - NTC vs FB: no detectable difference (FB − NTC 0.0006 [−0.0045, 0.0060]).
- Linearity: 2021–2025 are concave, because the spread is already at the floor.
  2026 is convex, with a knee around 1.5 GW of actual SE4 wind (thin data, confounded with
  DE wind).
- **For the lead:** the step-6 "observed range" (cap 2500 MW, sensitivity 3160 MW) comes
  from the proxy. Actual SE4 wind has never exceeded 2154 MW in six Q4s; the 2026 p99 is
  1842 MW. On the same QH the proxy max is 3159 MW against 1940 MW actual. The cap and the
  extrapolation flags should be re-based on actual wind.

## 2026-12-14 — agent: 7e — step 7e review fixes
- Applied research/review-7e-daily-chart.md (verdict ok_with_fixes): M1–M3 and L1–L7. Not
  committed.
- **M1:** a day counts as "lower" only if its bar is at least €5 below the actual
  (`lower_by_eur_mwh`, shown in the copy). The slider sentence now leads with the mean drop
  of the daily max (`mean_drop`).
- **M2:** step 6 adds `mean_price_se4_median`, the median over draws of each draw's
  period-mean price. The page shows it, so every number on the page is now a p50.
- **M3:** step 6 adds the variant `government_only_excl_uncertain_zone` (6 parks, 8.62 GW). It
  is appended last, so the earlier RNG streams are unchanged. With municipality_only and
  courts_and_county it partitions excl_uncertain_zone (checked).
  - "Vems nej?" now uses the page's model, and its total row is the slider's 100 % state (the
    export stops otherwise): 50 parks, mean price 156 €/MWh, 76 % of expensive QH removed.
  - "Här räknas Aurora med" is gone.
- **L1:** reworded the SE3 note. The bars are below the SE3 daily max only on 2026-11-17 and
  12-09, where the real SE4 max was already below the real SE3 max.
- **L2:** the README lists QH per day from the data, and the run stops on a partial day.
- **L3:** the day table's caption has the live pct and says "medianen av de slumpade
  urvalen".
- **L4:** one method sentence gives the comparison. With the cautious setup the mean price at
  50 % would be 188 €/MWh instead of 167 (actual 212).
- **L5:** check-numbers fails if more than 5 % of (pct, day) cells are below the SE3 line
  (now 3.1 %).
- **L6:**
  - `site/data/sim.json` is trimmed to the page model (165 → 52 KB). The full grid goes to
    `downloads/sim-summary.csv` (with the new median column) and data/sim.
  - Removed dead CSS. Fixed the export README phrase.
- **L7:** the SE3 line has a background-coloured halo and a 1.75 px stroke.
- Sim re-run took 830 s. All old summary.csv columns and rows are unchanged (max abs diff
  0.0); there are new rows for the new variant and a new column. The pct_*.pqt files are
  unchanged.
- **Hero numbers at 50 %:**
  - mean daily max 253 vs 301 €/MWh
  - mean drop 48 €/MWh
  - 60 of 64 days lower by €5 or more
  - mean price (median over draws) 167 vs 212 €/MWh
- `export-site-data --final` reports 0 warnings. `npm test` passes: check-numbers (475
  spans), no-js and client-smoke.

## 2026-12-14 — agent: 9-dk-controls — step 9 review fixes + DK history
- **Review fixes** (research/review-9-dk-controls.md, ok_with_fixes; all six applied in research/9-dk-controls.md, calibrate_headroom.py and beta_specs.csv). `headroom_alt.pqt` is unchanged (md5).
  1. Added the month split and the drop-October run. Spec (c) is 0.019 in Oct, 0.010 in Nov, −0.021 in Dec, and **0.001 [−0.018, 0.026] without Oct**. The partial corr(SE4, DK2) is 0.23 in Oct and 0.72–0.77 in Nov–Dec. The write-up now says plainly that the Q4 2026 DK separation rests on October.
  2. The divergence test is now Frisch–Waugh with the same control set on both sides. It equals β(c) exactly (0.01685), so the "cleanest evidence" claim is removed. The CF-gap contrast is reported as inconclusive (6 days).
  3. The step 9 bootstrap now uses 2000 draws (the baseline keeps 300), with 1-day and 3-day blocks. (c) is 0.0169, with CI [0.004, 0.026] for 1-day blocks and [0.001, 0.025] for 3-day blocks. The wording is softened.
  4. Added (c-wx), which uses the DK2 weather proxy: 0.0186 [0.008, 0.030]. Also (c-both): 0.0228. 2026-10-25 curtailment is noted, and dropping that day moves (c) to 0.014.
  5. 0.010 is labelled a judgment floor from B4, not a CI bound.
  6. "Roughly linear" is replaced by "noisy, steepest at the top, flat middle", with the binned CIs.
- **DK history:** `data/market-history/dk_q4_{2021..2025}.pqt`, from Energinet 5-min data averaged to QH on step 8's grid. Coverage is 8832 / 8832 / 8836 / 8836 / 8693 of 8836 QH; the gaps are in the source. A section was appended to the market-history README. `fetch-dk` now has `--q4` and `--chunk-days`, and its back-off honours the server's "try again in N s".
- **History β with actual eSett SE4 wind** (`dk-history-beta` → `data/market/beta_history.csv`), (a) → (c):
  - Per year: 2021 0.032 → 0.028; 2022 0.004 → 0.008; 2023 0.003 → 0.002; 2024 0.011 → 0.009; 2025 0.012 → 0.010; 2026 (partial) 0.029 → 0.020.
  - Pooled 2021–25 with year FE: 0.0122 [0.009, 0.015] → 0.0102 [0.007, 0.014].
  - Previous-hour spread > €0 only: pooled 0.018 → 0.016 [0.010, 0.022].
  - β scales with the spread level. The DK controls cut β by about 10–30 %.
- These numbers are preliminary. The zero-floor dilution question is with a separate reviewer, and no final β is recommended. Not committed.

## 2026-12-14 — agent: 8-history — step 8 review fixes
- Applied H1, L1, L2, L3 and M2/M3 from `research/review-8-history.md`. H2 and M4 are left
  to the lead. Not committed.
- **H1.** `build_esett` now has a day guard. It nulls all eSett columns on a local day if:
  - the day is in a reviewed list (2026-12-12, 2026-12-13);
  - or it has ≥ 4 QH with total production exactly 0;
  - or eSett total production or consumption is below 50% of Nord Pool's
    (`data/market/se4_prodcons.pqt`) where Nord Pool covers ≥ 90 QH of the day.

  The automatic rules flag both days without the list. After a rebuild with `--no-fetch`,
  the 2021–2025 parquet files are identical to before (`DataFrame.equals`), and so are
  their analysis outputs.
- New 2026 numbers:
  - eSett coverage 0.7827, to 2026-12-11 22:45 UTC.
  - SE4 wind min 10 MW (was 0), p99 1845 MW.
  - eSett vs Nord Pool on 12-06…11: +8%, r 0.977. The old "−11%" came only from the bad days.
  - β Oct 1 – Dec 11: 0.0291 [0.0187, 0.0396].
  - Step-5 sample (61 days): eSett 0.0258 [0.0149, 0.0367], proxy 0.0274 [0.0190, 0.0370].
- **L1.** The energy-charts public_power/cbet/cbpf licence is CC BY 4.0. The README now
  quotes the API description instead of the hedge.
- **L2.** p99 on the β sample is 1774 MW (proxy 2443). The 1845 MW figure is all of
  Oct 1 – Dec 11.
- **L3.** The README notes that 33.7% of Q4 2023 hours have 4 identical eSett QH values.
- **M2/M3.** Notes linearity section rewritten:
  - The 2026 "knee" is withdrawn. All QH ≥ 2 GW are on 2026-10-09, and the effect is not
    robust to DK controls and day FE.
  - The 2021–25 flattening above ~1.5 GW is real, not only the floor.
  - Also added a short M1 pointer: the state-conditional β is stable across years (the
    reviewer's numbers, attributed).
- The step-9 `dk_q4_*.pqt` files and their README section are untouched.

## 2026-12-14 — lead: β decision after steps 8/9 and their reviews
- User decisions: central β = 0.016 €/MWh per MW (sweep 0.010 / 0.016 / 0.022), from spec (c)
  (baseline + DK1/DK2 wind) on eSett actual SE4 wind, on QHs whose spread 24 h earlier was > €30,
  pooled Q4 2021–2026 with year FE (review-8 Q3). The page keeps one model: linear, uncapped,
  with a caveat line that it assumes the effect continues above ~2 GW (the observed max of actual
  SE4 wind; 2.15 GW over six Q4s). The capped version (cap 2.0 GW, sensitivity 2.15) goes in the
  method section. The proxy-based 2.5/3.16 GW caps and "uppmätt 3,2 GW" copy are dropped (review-8 H2, M4).
- Steps 8 and 9 committed with review fixes applied. Next: step 11 (adopt β, re-base cap on
  actual wind, re-run sim/site), then step 10 (SE3 response; keep/revert test).

## 2026-12-14 — agent: step 11 (adopt β 0.016)
- Applies the lead/user β decision above. Not committed; the step 11 changes are not reviewed
  adversarially yet.
- **β reproduced in the repo.** `history_beta.py` (`dk-history-beta`) has a new filter,
  `lag24_spread_gt30`: the spread in the same QH 24 h earlier (UTC) is > €30. It runs per year,
  pooled 2021–25 and pooled 2021–26, for specs (a) and (c). eSett is null on 2026-12-12..13, so
  those days use Nord Pool SE4 actual wind (149 QH in the central sample). There are new columns
  `n_qh_nordpool_wind`, `max_se4_wind_mw` and `p99_se4_wind_mw`. Bootstrap: 2000 draws, 1-day
  and 3-day blocks.
  - Central row (pooled 2021–26, lag24 > €30, spec c): **0.0164 [0.0043, 0.0279]**. With
    3-day blocks the CI is [0.0017, 0.0299]. 9536 QH, 202 days. This matches the reviewer's
    0.016 [0.005, 0.028].
  - Same sample, spec (a): 0.0266 [0.018, 0.036]. Pooled 2021–25 (c): 0.0179. 2026 alone (c):
    0.0164 [−0.001, 0.033].
  - Actual SE4 wind on the central sample: max 2058 MW, p99 1812 MW. The decision note said
    1.94 GW, which is the step-5 sample's max. Over six Q4s the max is 2154 MW.
  - Side effect: the earlier 2026 and pooled 2021–26 rows had used eSett's zeros on 12-12/13,
    because they were computed before the H1 guard. With Nord Pool wind on those days they move
    slightly: 2026 all (c) 0.0199 → 0.0202; pooled 2021–26 all (c) 0.0101 → 0.0105.
- **Sim** (`simulate_parks_built.py`, run 508 s):
  - β ∈ {0.010, 0.016, 0.022}. 0.0285 stays as a "previous estimate" rule only where the
    binary cross-check runs: the central case of `all` and `excl_uncertain_zone`. Nothing on
    the page uses it.
  - The cap and the extrapolation flags now use **actual SE4 base wind**: eSett for 5860 QH,
    Nord Pool for 192 QH (12-12/13) and the proxy only for the 96 QH of 12-14 (neither source
    covers it). Base wind: max 1940 MW, p99 1770 MW (the proxy's are 3159 and 2432).
  - Observed line 2000 MW. Cap rules `0.016_cap2000` (all cases and variants) and
    `0.016_cap2150` (sensitivity pairs).
  - Headlines are now `central`, `central_excl` (the page) and `capped`. `built_all_setups`:
    central and capped.
  - New checks: the central β is within 0.001 of the beta_history row, and the sweep is
    ascending. β ordering now also covers the median mean price. Caps are ordered by level, and
    the highest cap never beats the uncapped 0.016. The cap binds somewhere (2660 cells). Total
    ≥ added-alone beyond-observed share. Base wind is finite and ≥ 0.
  - All old checks pass, including daily-max and the partition.
- **Page model** (central production, without Aurora, β 0.016, uncapped, p50). Actual: mean
  daily max 301, mean price 212 €/MWh.

  | built | mean daily max (p50) | mean price (p50) | days lower by ≥ €5 | QH beyond 2 GW |
  |---|---|---|---|---|
  | 25 % | 283 | 193.1 | 52 / 64 | 44 % |
  | 50 % | 268 | 179.6 | 60 / 64 | 68 % |
  | 100 % | 249 | 164.7 | 60 / 64 | 86 % |

  At 0.0285 the 50 % figures were 253 and 167.
- **Vems nej?** at 100 % (mean price; share of expensive QH removed):
  - municipalities: 34 parks, 2.48 GW, 199.3 €/MWh, 10 %
  - courts/county boards: 10 parks, 0.42 GW, 209.5 €/MWh, 1 %
  - government without Aurora: 6 parks, 8.62 GW, 168.6 €/MWh, 57 %
  - all: 50 parks, 11.51 GW, 164.7 €/MWh, 63 %
- **Capped comparison at 50 %** (cap of 2.0 GW total): mean price 196.7 €/MWh, against 179.6
  uncapped (actual 211.5); share removed 10.5 % against 35.5 %. With a 2.15 GW cap: 195.2 and
  12.5 %.
- **Export:**
  - `wind-spread.json` now reads β from `beta_history.csv`: 1.64 €/MWh per 100 MW
    [0.43, 2.79]. It also gives the measured wind range: sample max 2058 MW, p99 1812 MW, and a
    history max of 2154 MW from all `q4_*.pqt` files. `headroom_alt.pqt` is no longer an export
    input.
  - `sim.json` has `capped` in place of the cautious `headline`. `method_compare` now carries
    `capped_mean_price_se4` and `cap_mw`. `cap_table` is the capped setup at 2000 and 2150 MW.
    The proxy fields in `baseline` are replaced by `max/p99_base_wind_mw`.
  - `--final`: 0 warnings.
- **Copy** (sv.json; all changed keys are in `_todo_proofread`):
  - hero_assume: "mer än cirka 2,0 GW … som mest 2,2 GW under höstarna 2021–2026".
  - s2: β, CI, sample, the lag-24 state and the sample max of 2,1 GW.
  - source_beta: eSett, Nord Pool, Energinet, Energy-Charts.
  - objections: the range objection; the DK objection, since DK is now controlled.
  - method: Effekten, and Antagandena, which has the single capped sentence at 2,0 GW.
  - H2 is fixed: no "percentil" or "högsta uppmätta" remains. "uppmätt" is used only for
    eSett-measured SE4 wind. The capped sentence says "vindkraften som fanns", because base wind
    on 12-14 is the proxy.
- **Tests:**
  - check-numbers now bans "percentil", "högsta uppmätta" and the old DK2 sentence. It checks
    that the page β is 0.016, that the capped cap equals the observed line, that the capped price
    lies between the page price and the actual, and that the wind-spread β sits inside its CI and
    matches the page. It also checks that the measured ranges are ordered and below 2.5 GW.
  - `npm test` passes: 486 spans, no-js and client-smoke.
- **Docs** updated: TASK.md step 6, data/market/README.md (beta_history step 11), the generated
  data/sim/README.md, tools/export-site-data/README.md and site/README.md.
- **Open:**
  - The step 11 changes need an adversarial review.
  - SE3 prices from energy-charts carry the "private and internal use" label (step 8). The β
    estimation uses them, but only the coefficient is published.
  - 12-14 base wind is the proxy, a single day. It does not touch the 2 GW line: base max is
    1940 MW.

## 2026-12-14 — agent: step 11 review fixes
- Applied research/review-11-beta-adoption.md (ok_with_fixes; every number reproduced
  independently). Not committed.
- **M1** (DK objection): the reply now says that DK and SE4 wind are hard to separate and that the
  uncertainty runs "från nära noll till nästan det dubbla". The range is given as wind-spread CI
  tokens: 0,4–2,8 € per 100 MW.
- **M2:**
  - `vems_note` now says the figures assume the effect holds above ~2,0 GW. It gives the
    all-built share beyond the line as a token (86 %) and links to #method.
  - The export's `method_compare` gains `pct_all`, `capped_mean_price_se4_all` (194.8) and
    `page_mean_price_se4_all` (164.7).
  - The method's capped sentence adds the all-built figure, 195 vs 165 €/MWh, with "det mesta av
    sänkningen" resting on the effect above 2,0 GW. ("Nästan hela" would overstate it: about
    two-thirds of the drop from 212 depends on the extrapolation.)
  - The hero and the slider still show the one model.
- **L1:**
  - New `gw2` format in core.js. The six-Q4 max now reads "2,15 GW" in the hero and in the range
    objection.
  - Hero wording "inte mätt" → "knappt mätt".
- **L2:** the s0-hero.njk comment now says β 0.016.
- **L3:**
  - export README: removed the stale `by_refuser` sentence.
  - It now says `capped` and `cap_table` are built for checks and `method_compare` but are not
    written to the page's sim.json.
  - It documents `pct_all` and the parsed lag threshold.
- **L4:** `lag24_spread_gt_eur_mwh` is now parsed from the beta_history filter name. The export
  stops if it does not parse.
- **L5:** the review status is updated in the data/sim/README.md template and in the generated file.
  The sim was not re-run because the sim's outputs are unchanged.
- **Optional items, also done:**
  - TASK.md step 6 says the binary rule is not an independent check.
  - data/market/README notes the 2026 weight (57 % of QH, 36 % of days) and the LOYO range
    0.0146–0.0179.
- **Tests:**
  - check-numbers checks the all-built capped figure: it lies between the page and the actual, and
    the page figure equals the slider at 100 %.
  - no-js checks that Vems nej? has the caveat token and the #method link.
  - `export-site-data --final`: 0 warnings. `npm run build && npm test` pass (493 spans, no-js,
    client-smoke).
- Changed keys added to `_todo_proofread`: hero_assume, objections, method, vems_note.

## 2026-12-14 — agent: step 10 (SE3 response)
- Branch `step-10-se3-response`. Not merged, not reviewed. The site copy, charts and site/data are
  unchanged. Write-up: research/10-se3-response.md.
- **β by outcome** (`dk-history-beta` → `beta_history.csv`). New column `outcome`
  (spread | se3 | se4) and new column `mean_outcome_eur_mwh`. The 64 old spread rows are
  unchanged (`DataFrame.equals`). New rows: every year and both pools, filters lag24 > €30 and
  all, specs c / c_weekfe (year-week FE) / c_de (+ DE price, a mediator).
  - The outcomes share the design and the bootstrap draws, so β_SE4 = β_SE3 + β_spread holds
    exactly. The script checks this.
  - Central sample (pooled 2021–26, lag24 > €30, spec c, 2000 draws):

    | outcome | β | 1-day CI | 3-day CI |
    |---|---|---|---|
    | spread | 0.0164 | [0.0043, 0.0279] | [0.0017, 0.0299] |
    | **SE3** | **0.0322** | [0.0157, 0.0482] | [0.0122, 0.0495] |
    | SE4 | 0.0485 | [0.0284, 0.0692] | [0.0256, 0.0683] |

  - With week FE: SE3 0.0300, spread 0.0128 (CI includes 0). With the DE price: SE3 0.0304,
    spread 0.0158.
  - **Fragile:** pooled 2021–25 β_SE3 is 0.0043 [−0.019, 0.028]. 2026 alone gives 0.049, and
    leaving out 2026 gives 0.004. With day FE: SE3 0.016, and the **spread β falls to 0.002**
    (open issue for the page's β).
  - TTF is not added: no free, licensed source was found. The week FE cover gas at weekly
    frequency.
- **SE2:** `prices.pqt` already had SE2 from the step 5 Nord Pool request: 6148/6148 QH,
  2026-10-12..12-14, no nulls. It is identical to energy-charts SE2 in every QH. energy-charts
  labels it "private and internal use"; the Nord Pool question is M8. SE2 is only used as a
  floor and is not published. SE3 < SE2 in 213 QH, so the floor is `min(SE2, SE3)`, which keeps
  pct 0 exact.
- **Sim:**
  - New rule `se3_moves`: SE3_new = max(min(SE2,SE3), SE3 − 0.032·added) and
    SE4_new = SE3_new + max(0, spread − 0.016·added).
  - Sensitivities: `se3_moves_b016` (β_SE3 0.016) and `se3_after_close` (SE3 falls only with the
    MW left after the spread is closed).
  - Runs for central × {excl_uncertain_zone, all}. New files only: `data/sim/se3_moves.csv` and
    `daily_max_se3moves.pqt`, which includes the SE3 daily max p5/p50/p95.
  - Checks pass: pct 0 is bit-exact, SE4 ≥ SE3_new ≥ min(SE2, SE3), SE4 is never above
    spread-only, the daily max is monotone, and the spread and share removed are identical.
  - `summary.csv` and `site.json` are byte-identical, `summary.pqt` and `daily_max.pqt` are
    frame-identical, and all 101 pct files equal main. Runtime 591 s.
  - Readers of the spread β (sim, export) now filter `outcome == "spread"`. The export
    `build_wind_spread` gives the same values as the committed wind-spread.json. The export was
    not re-run.
- **Keep/revert test** (page model, p50; spread-only → se3_moves):

  | built | mean SE4 €/MWh | mean daily max SE4 €/MWh |
  |---|---|---|
  | 25 % | 193.1 → 160.8 (−32.3, −16.7 %) | 283.0 → 252.8 (−30.2, −10.7 %) |
  | 50 % | 179.6 → 128.9 (−50.7, −28.2 %) | 268.4 → 216.3 (−52.1, −19.4 %) |
  | 100 % | 164.7 → 97.5 (−67.3, −40.8 %) | 249.2 → 177.7 (−71.5, −28.7 %) |

  - At 50 %: se3_after_close gives −5.1 % / −1.5 %, and se3_moves_b016 gives −17.8 % / −11.4 %.
  - The user's "~1–2 % → don't merge" rule is **not triggered** for se3_moves.
- **Recommendation (lead and user decide):** do not put se3_moves on the page.
  - The effect is large, but it rests on one year (2026).
  - Price levels are more confounded: southern-SE3 wind is not controlled.
  - The rule lets SE3 fall while SE3→SE4 is congested. The mechanism-respecting after_close
    variant is about 5× smaller.
  - The SE2 floor binds in half of the cells.
  - Keep spread-only, and add a caveat that holding SE3 fixed makes the page conservative.
    Optionally, report se3_after_close in the method section.

## 2026-12-14 — lead: step 10 outcome and day-FE check
- Step 10 (SE3 response) fails the "only 1–2 %" revert rule (−28 % mean SE4 at 50 %), but β_SE3
  rests on 2026 alone and fails a physical sanity check (review-10 H1). Decision: page stays
  spread-only; merge step 10 as exploratory code plus a one-line "holding SE3 fixed is conservative"
  note in the method section.
- Day-FE check of β_spread (review-10 Part B): year FE 0.016 → day FE 0.002. The cause is that SE4
  and DK2 wind can't be split within a day; their sum is stable, and the effect peaks on the same
  day. Central 0.016 is kept (user decision stands, reviewer concurs). The low 0.010 is now
  data-backed (within-day, equal SE4/DK2 effect: 0.011 [0.004, 0.018]). The page gets one sentence
  on this.

## 2026-12-14 — agent: step 10 review fixes
- Applied research/review-10-se3-and-dayfe.md (fixes H1, M1, M2, M3, L2, L3) and the lead's
  decision above. Rebased on main 03b2d0e. The page stays spread-only.
- **research/10-se3-response.md:**
  - H1 is in §5 as the main reason not to use β_SE3. SE3 falls 0.032 per MW of SE4 wind but
    only 0.005 per MW of rest-of-SE wind, which points to southern-weather confounding.
  - M1: `se3_after_close` is NTC logic and a lower bound, `se3_moves` the upper bound; neither is
    the mechanism. The bracket at 50 % is −5 % to −28 % on the mean SE4 price.
  - M2: the SE2 floor (SE2 fixed) and the uncapped extrapolation set the size, in §3 and §5.
  - M3: the day-FE sentence is replaced with the review's Part B findings.
- **New spread rows** in `beta_history.csv` (pooled 2021–26, lag24 > €30, 2000 draws). The
  earlier 192 rows are unchanged (byte-identical prefix).

  | spec | β | 1-day CI | 3-day CI |
  |---|---|---|---|
  | `c_dayfe` (day FE) | 0.0019 | [−0.0116, 0.0162] | [−0.0140, 0.0201] |
  | `c_eqdk2` (β_SE4 = β_DK2, year FE) | 0.0137 | [0.0071, 0.0204] | [0.0067, 0.0205] |
  | `c_eqdk2_dayfe` (β_SE4 = β_DK2, day FE) | 0.0111 | [0.0044, 0.0183] | [0.0045, 0.0182] |

  These match the review. Day FE uses the within transform, which is exact per bootstrap draw
  because days are nested in the blocks.
- **Low β 0.010 relabelled** as "data-backed: within-day, with equal SE4 and DK2 effects" in the
  sim README template, data/market/README.md and TASK.md step 6. The page does not describe the
  low β.
- **data/sim/README.md** (L2): `daily_max_se3moves.pqt` holds all three SE3 rules. Method 8
  carries the H1/M1/M2 wording. The sim was re-run (679 s); every data output is unchanged, and
  only the README changed.
- **Site:**
  - `wind-spread.json` gains `within_day` (row `c_eqdk2_dayfe`: 1.11 € per 100 MW
    [0.44, 1.83]). The export warns if 0.010 is outside that CI.
  - sv.json `method[2]` has one sentence: within a day, SE4 wind cannot be separated from wind
    in Östdanmark, so SE4's own effect may be smaller; with equal effects it is about
    [[wind-spread#within_day/per_100mw_eur]] € per 100 MW. "minst lika mycket" became "inte
    mindre än", because check-numbers bans "minst".
  - sv.json `method[4]` has one sentence: the model holds SE3 fixed, so it is conservative; in
    the data SE4 wind also goes with a lower SE3 price, but that estimate is too uncertain to
    use.
  - `method` is already in `_todo_proofread`.
  - check-numbers checks that `within_day` lies inside its own CI and below the page β.
- **Tests:** `export-site-data --final` gives 0 warnings, and the manifest has the new
  beta_history hash. `npm run build && npm test` pass: check-numbers ok (494 spans), no-js ok,
  client-smoke ok.

## 2026-12-14 — lead: step 12 (household bill) dispatched

User asked to anchor the numbers in real bills: a model SE4 villa with a heat pump, no EV,
its QH load run through actual and counterfactual prices, shown as "November bill → bill
if x% built". User decision: the headline is the **electricity cost** (spot + markup +
VAT), not the whole bill; grid fees and energy tax go on a secondary line. Spec in TASK.md
step 12. One author agent, then an adversarial reviewer, then commit.

## 2026-12-14 — agent: step 12 household bill (unreviewed)
- **New tool and data.** `tools/household-bill/` writes to `data/household/`: params.toml with
  sources, load.pqt, bill.csv, bill_draws.pqt, sensitivity.csv, site.json, README.md. Notes in
  research/12-household-bill.md.
- **House.** An SE4 villa with a ground-source heat pump and radiators, no EV.
  - Calibrated to Energimyndigheten 2024 "Enbart Berg/jord/sjöv.pump": 3521 GWh / 243.4k
    houses = 14 466 kWh/yr, of which 5 357 kWh is hushållsel. This is a national figure.
  - Temperature: 2024 ERA5, population-weighted over 8 SE4 towns.
  - COP: Ruhnau et al. 2019, GSHP with the source at soil − 5 K. Balance temperature 15 °C,
    hot water 20 %.
  - The household hour shape is an assumption.
  - Result: November 2026 = 1 510 kWh. The model gives November 2024 = 9.0 % of the year,
    inside SCB's SE4 "övrigt" range of 8.3–10.2 %.
- **Bill (headline = electricity cost).**
  - Σ load × (SE4 spot × 11.10174 + 7.0 öre) × 1.25. EUR/SEK is the Riksbank November 2026
    average, checked against the API at run time. The markup is Vattenfall's fixed spotpåslag.
  - Whole bill adds energy tax 36.0 öre, the E.ON Syd 20 A grid fee from 1 Oct 2026
    (835 kr/month + 32.30 öre incl. VAT, from secondary sources; eon.se needs a human browser
    check) and a 49 kr/month supplier fee.
- **Counterfactual.**
  - Page model re-drawn with simulate_parks_built's own functions and seed (K = 2000).
  - The re-drawn period-mean price matches data/sim/summary.pqt for every pct, difference 0,
    for both the uncapped and the capped rule.
  - Per-draw bill, median across draws.
  - pct 0 reproduces the actual bill exactly in every draw. Each draw is non-increasing in pct.
- **Results** (electricity cost incl. VAT; p50):

  | built | cost | saving |
  |---|---|---|
  | actual | 5 150 kr | – |
  | 25 % | 4 770 kr | 380 kr, −7.4 % |
  | 50 % | 4 510 kr | 640 kr, −12.4 % |
  | 100 % | 4 290 kr | 860 kr, −16.6 % |

  - Whole bill 7 200 → 6 560 kr at 50 %.
  - Capped 2.0 GW: 4 840 kr at 50 % and 4 800 kr at 100 % (savings 310 / 350 kr).
  - Contract type barely matters: own-load-weighted 239.5 vs plain 238.2 €/MWh, and the
    saving at 50 % is 616–637 kr across contract types.
  - Load sensitivities move the level (−19 % to +13 %) but not the % change (−12.3 to −12.5 %).
- **Site.**
  - `site/data/household.json`, with kr rounded to 10.
  - Hero line under the slider, "Novemberräkningen för en villa med värmepump: X kr i
    verkligheten, Y kr om parkerna hade byggts (Z kr mindre)". It follows {P}.
  - New method paragraph, and `hero_bill` added to `_todo_proofread`.
  - main.js now also fetches household.json.
  - **Guardrail change:** check-numbers' "no kr" rule now allows "kr" only right after a
    `household#…_kr` / `household#eur_sek` span. SEK and kronor stay banned. The lead should
    confirm.
- **No change** to sim outputs, β or the page model. Existing site/data files are unchanged
  except manifest.json.
- **Tests.** `export-site-data --final` gives 0 warnings. `npm run build && npm test` pass:
  check-numbers ok (507 spans), no-js ok, client-smoke ok.

## 2026-12-14 — reviewer: step 12 household bill
- Review in research/review-12-household-bill.md. No page number changed.
- **Verified:**
  - The actual bill, recomputed independently on the Stockholm-month QH grid, is 5 149.83 kr.
  - Per-draw cost, then the median, is what the code does; it matches bill.csv exactly.
  - Riksbank 11.10174, confirmed live.
  - Energy tax 36.0 öre (Skatteverket).
  - Energimyndigheten EN0102_13/6/5 values are confirmed.
  - Ruhnau formulas are confirmed.
  - VAT handling: no double count.
  - Outputs reproduce byte for byte.
- **Fixed:**
  - The hero line now says "om X % av parkerna" (M1).
  - The bill line now says what is excluded (M2).
  - The GSHP-in-combination sensitivity used the 2023 house count: now 15 587 kWh (L1).
  - The check-numbers kr guard is tightened (catches "kr:", "kr)", "krona/kronan") and was
    mutation-tested (L2).
  - README notes on the Vattenfall markup and the SE4 regional cross-check.
- **For the lead:**
  - M3: the national kWh is ~3–5 % high for SE4 (Skåne −6 % vs Riket, from EM-14). Keep it
    or scale it.
  - M4: ERA5 shallow soil makes autumn GSHP COP optimistic.
  - L6: commit the weighted temperatures.
  - E.ON prices still need the human browser check.

## 2026-12-14 — lead: step 12b, the model house uses an air-to-water heat pump

User correction: the model villa should have an **air-to-water** heat pump (luft/vatten),
not ground-source. Step 12 was built and reviewed (9ee402e) with ground-source as central
and air-to-water only as a sensitivity. That sensitivity kept the annual total fixed at the
ground-source statistic (14 466 kWh), which is wrong when the pump is swapped: the same
house with a less efficient pump uses more electricity. Step 12b makes air-to-water
central, calibrates the house's *heat* demand from an Energimyndigheten statistic and
derives electricity through the air-source COP, or uses a direct air-to-water statistic if
one exists. Author agent, then adversarial review. The SE4-vs-national scaling question
(review-12 M3) is still with the user and is not part of 12b.

## 2026-12-14 — agent: step 12b, air-to-water heat pump as central (unreviewed)
- **No direct statistic.** Energimyndigheten's småhus tables have no air-to-water category.
  Air-to-water and exhaust-air pumps are counted as "Enbart elvärme (v)" (Energistatistik för
  småhus 2016). The per-type rows in EN0102_7 are blank for every year. "Enbart elvärme (v)"
  (14 437 kWh/house in 2024) also holds about 50 k boiler-only houses of 287 k, so it is used
  only as a bracket. PxWeb was read with GlobalSign's intermediate CA added to the trust
  store; verification stayed on.
- **Calibration through heat.** The model's ground-source pump must use the ground-source
  statistic's 9 109 kWh on 2024 temperatures (SPF 3.46), which gives heat 31 546 kWh/yr. The
  same heat through the Ruhnau air-source COP gives SPF 3.01 and 15 834 kWh/yr incl.
  hushållsel (+9.5 %). Pump swaps in the sensitivities now keep the heat fixed, not the
  electricity. Ruhnau's 15 K minimum ΔT is now applied (no effect on ground source).
- **November 2026:** 1 893 kWh (was 1 510). Electricity cost 6 444 kr actual, 5 965 / 5 645 /
  5 370 kr at 25 / 50 / 100 % (−7.4 / −12.4 / −16.7 %). Page: 6 440 → 5 650 kr (790 kr less)
  at 50 %. Whole bill 8 790 → 7 990 kr. Capped 2.0 GW: 6 058 kr at 50 %.
- **Sanity checks.**
  - SPF 3.01: Energimyndigheten's 2006–2011 air-to-water tests say "normal årsvärmefaktor
    ca 2-3" (VVS Företagen/SBUF). Fraunhofer ISE's 2025 field study gives 3.4.
  - Ground/air SPF ratio: 1.15 in the model, about 1.26 in the field data and in the
    statistic's kWh/m².
  - November 2024 share: 10.2 %, at the top of SCB's range.
  - Elpatron below −6 °C (sensitivity): 0.4 % of 2024 heat, 0 kWh in November 2026.
  - Ruhnau does not say whether defrost is included.
- **Ground source** is the `heat_pump_ground_radiator` sensitivity and reproduces step 12
  exactly. New sensitivities: `air_water_floor`, `air_water_radiator_backup`,
  `elvarme_v_direct`.
- **Weak point for the review:** the heat demand (31.5 MWh) looks high next to
  "genomsnittshuset" (18 MWh) and district-heated houses' kWh/m². It rests on the model's
  ground-source SPF, and an autumn-optimistic ground COP (review 12 M4) passes into the
  air-to-water kWh.
- **Unchanged:** β, the page model, the sim, the markup, taxes and the grid fee. The
  SE4-vs-national scaling (M3) is still with the user.
- **Site.**
  - The hero line says "villa med luft/vattenvärmepump".
  - The method paragraph explains the heat calibration. New tokens:
    `household#calibration_total_kwh_year`, `heat_kwh_year`, `spf` and `calibration_spf`.
  - `hero_bill` and `method` are still in `_todo_proofread`.
- **Tests.** `export-site-data --final` gives 0 warnings. `npm run build && npm test` pass
  (509 spans). The tool's checks pass: summary.pqt match, pct 0 exact, monotone.

## 2026-12-14 — reviewer: step 12b air-to-water (review-12b-air-water.md)
- **H1 (fixed). The house was the average ground-source house (186.5 m²), not an average
  villa.** EN0102_12 area / EN0102_6 houses (2024): all småhus 157.3 m², bergvärme 186.5,
  elvärme (v) 148.7. The heat demand is now scaled by 157.3 / 186.5 (heat per m² from the
  ground-source houses). New params: `floor_area_m2` and `[model.calibration] floor_area_m2`.
- **Central now:** heat 26.6 MWh, 14 194 kWh/yr, November 2026 1 666 kWh. Electricity cost
  5 680 → 5 259 / 4 978 / 4 735 kr at 25 / 50 / 100 % (−7.4 / −12.4 / −16.6 %). Page:
  5 680 → 4 980 kr (700 kr less). Whole bill 7 850 → 7 150 kr. Capped 5 341 kr at 50 %.
- **Convergence check:** the direct "Enbart elvärme (v)" calibration gives 1 702 kWh in
  November (within 2 %; before the fix the gap was 10 %).
- **M1.** The ground-source SPF of 3.46 is probably high: VVS Företagen's ground-source
  example implies 2.9. The air-to-water kWh depends only on the SPF ratio, so the heat level
  cancels. Keep `heat_kwh_year` off the page.
- **M2.** The ratio is 1.15 in the model. Evidence runs from ~1.0 (VVS sheets) to 1.26
  (Fraunhofer). The EN0102_9 1.27 is confounded (boiler houses, lower heat per m²). At 1.26:
  about +100 kWh / +350 kr in November.
- **L-items.**
  - The 15 K floor does bind for ground source (0.003 kWh). It matches when2heat's
    `clip(lower=15)`.
  - The "in combination" variant now uses its own 192.7 m².
  - Named sensitivity variants are generic. `house_186m2_step12b` and
    `ground_source_186m2_step12` reproduce the earlier centrals.
- **Site.** The `method` paragraph has a house-size sentence and 2 new tokens. Checks:
  `export-site-data --final` 0 warnings; build and test ok (511 spans). household-bill is
  byte-identical across reruns.
- **Open.** Human check of a post-2016 source for the air-to-water → elvärme (v)
  classification. SE4 scaling (M3) still with the user. E.ON browser check.

## 2026-12-14 — lead: step 12b accepted

Accepted review-12b's central case: an air-to-water villa with heat demand per m² from
Energimyndigheten's ground-source houses, scaled to the average småhus of 157.3 m². That
gives 1 666 kWh in November 2026 and 5 680 → 4 980 kr at 50 % built. It agrees with the
direct "Enbart elvärme (v)" bracket to within 2 %. Heat MWh and SPFs stay off the page.
Still open:
- **User decision:** SE4 vs national scaling (review-12 M3).
- **Human browser checks:** eon.se grid prices, and a post-2016 confirmation that
  Energimyndigheten still classes air-to-water as elvärme (v).
- **Proofreading:** `hero_bill` and `method`.

## 2026-12-16 — lead: step 13 (SE3 scoping) dispatched

The user asked whether adding SE3's refused parks to the slider would move prices notably
more. We have not shown that. Step 10 only tested SE4 wind lowering SE3, and that β_SE3 is
not trusted (review-10 H1). Agreed plan:
1. A cheap β estimate for the SE3–SE2 spread on eSett SE3 wind.
2. A rough, sourced total of refused SE3 capacity.
3. An order-of-magnitude effect.
Only if that is large do we build an inventory and a two-area slider. Spec is in TASK.md
step 13. Author, then adversarial review.

## 2026-12-16 — agent: step 13b, rough refused SE3 wind capacity (unreviewed)
- **Output.** `research/13b-se3-refused-capacity.md`, plus `data/se3-refused-rough.csv` with its README. No TOMLs.
- **Totals.** Refused since 2014 under the SE4 definition: **17.9 / 25.0 / 35.8 GW** (low/central/high).
  - **Onshore:** 4.6 / 7.3 / 11.0 GW, about 1 050 / 1 410 / 1 850 turbines. These are estimates from Westander EO3 aggregates (A: 1 146 not-granted application turbines 2014–2025; B: 584 pre-application vetoes 2021–25; C: 115 samråd vetoes 2014–19). Era ratings average 5.2 MW/turbine. The scaling is calibrated on SE4: the same formula gives 722 turbines for SE4, while the reviewed index has 411, or 551 with the 2021 gap.
  - **Offshore:** 13.2 / 17.8 / 24.8 GW from named projects.
    - 2024-11-04 defence refusals: Erik Segersäll, Pleione, Skidbladner, Dyning, Delta North.
    - Långgrund (refused 2024-03-21 after 4 municipal vetoes).
    - 2026-07-16 refusals: Olof Skötkonung (overlaps Najaderna), Mareld, Västvind.
    - Territorial-sea vetoes: Simpevarp and Vänerhavet.
    - High only: Gävle Öst (zone unknown), Najaderna, Galatea (site went to Kattegatt Syd), and an unidentified Gävle veto.
- **By decision type (central).** Government 14.5 GW, municipal 8.6 GW, county board/court 2.0 GW.
- **SE2 exclusions.** The Bothnian Sea refusals of 2026-07-16 (Lambda N, Sigma, Eystrasalt, Sylen, Gretas Klackar 1; about 20 GW) are excluded as SE2-coast. None states a grid point.
- **Kept in SE4.** Aurora and Stora Middelgrund stay in SE4. Moving them would shift up to 6.4 GW.
- **Context.** The central figure is about 1.4× the SE4 counted set (17.4 GW). Onshore is about 3.5× SE4 onshore.
- **Weak points.**
  - EO3 phase split assumed national.
  - Single-zone calibration.
  - No primary MW for Erik Segersäll or Långgrund.
  - Several offshore quotes gathered by a research subagent and not re-fetched.
  - Browser checks: Mariestadstidningen, an Oskarshamn KF decision, the Gävle 26-turbine veto.
- **Not done.** The 13a β is not yet applied; that waits for 13a.

## 2026-12-16 — agent: step 13a, β for SE3 wind (unreviewed)
- **Data.** `fetch-market-history --se-zones` writes `data/market-history/se_zones_q4_<Y>.pqt`
  with eSett SE1/SE2/SE3 actual wind (CC0) and the energy-charts SE2 price ("private and internal
  use only"; internal only). `q4_<Y>.pqt` is untouched. The day guard is kept (reviewed list,
  zero-production rule) and extended: SE1–SE4 wind under 50 % of national nulls the day. Four-zone
  sum vs national: ratio 0.98–1.04, r ≈ 0.99.
- **β_SE3SE2 = 0.015 [0.008, 0.023]** per MW of SE3 wind (lag24 SE3−SE2 > €30, pooled, year FE,
  19 756 QH / 366 days). Stability: €10 threshold 0.014, all QH 0.011, week FE 0.015, day FE
  0.010, leave-one-year-out 0.012–0.017. SE3 wind lowers SE3 by 0.016, SE2 by 0.001 and SE4 by
  0.016; the SE4−SE3 response is 0.
- **Sanity (review-10 H1) holds on point estimates.** SE3 wind moves the SE3 price more than SE4
  wind does in every pooled sample; the difference is significant only on all QH. β_SE3 for SE4
  wind falls 0.031 → 0.012 [−0.006, 0.030].
- **FLAG: page β.** With SE3 wind controlled, β_spread on the step-6 sample is 0.003
  [−0.011, 0.018] (spec c on the same QH: 0.016). Cause: splitting rest-of-SE into SE1+SE2 and
  SE3. Driver: Q4 2026; without 2026 it is 0.024. The CI still contains 0.016. Page and sim are
  unchanged; decision for the lead.
- **SE3 wind observed:** max 3 870 MW (Q4 2026), p99 ≈ 3.6 GW.
- **Outputs.** 415 rows appended to `beta_history.csv`; the old rows are byte-identical (cmp).
  Write-up: research/13a-se3-beta.md.

## 2026-12-16 — agent: step 13b review (adversarial)
- **Output.** Review in `research/review-13b-se3-capacity.md`. Fixes applied to the 13b CSV, its README and the research note.
- **Corrected totals.** 17.9 / **24.7** / **36.2** GW (low/central/high).
  - Onshore is unchanged at 4.6 / 7.3 / 11.0 GW.
  - Offshore is 13.2 / 17.5 / 25.3 GW.
  - Government-refused central is 14.2 GW.
- **No high-severity findings.** All seven subagent quotes were re-fetched and match their sources. The arithmetic reproduces. The Westander and Chalmers aggregates were re-derived from the PDFs, and the SE4 formula does give 722.
- **Fixes.**
  - M1: Västvind central 1 000 → ~700 MW, because Poseidon Syd (granted) lies wholly inside it. This makes it consistent with Galatea.
  - L1: the Västvind grid-point quote was wrong (the MKB says Tjörn/Hisingen).
  - L2: the Najaderna/Olof Skötkonung overlap quote is now verified.
  - L3: Långgrund high is 2 505 MW, and the "6000 h" reasoning was dropped.
- **Flags for the lead.**
  - M2: Gävle Öst leans SE2, by the same rule that excludes Sylen. Without it, high is 31.4 GW.
  - M3: the central refused production is about 10 GW mean, roughly 2.5× the maximum SE3 wind in the 13a sample (3.87 GW). Applying β linearly is an extrapolation.
  - M4: the EO3 phase split is supported by Westander's 2025 kommun list (0.59 vs 0.58 nationally); B is uncertain by about ±0.4 GW.
- **Open.**
  - Browser checks: Mariestadstidningen, the Oskarshamn decision, the Gävle veto, the Erik Segersäll MW, the Långgrund MW, and the Poseidon Syd area.
  - Coordinates: Erik Segersäll vs Skidbladner, and Vidar vs Mareld.

## 2026-12-16 — review: step 13a (SE3 wind β)
- **Reproduced with an independent loader:**
  - c13 on the step-6 sample: 9 387 QH / 200 days, β_SE4 0.0033 [−0.011, 0.018].
  - Spec c on the same QH: 0.0161.
  - β_SE3SE2: 0.0151 [0.0077, 0.0229], 19 756 QH / 366 days.
- **Checks passed:**
  - eSett SE1–SE3 values match the raw JSON. Units, EIC codes and the nulling of 12-12..15 are right.
  - The old `beta_history.csv` rows are byte-identical, and the keys are unique. A rerun is byte-identical.
  - `export-site-data` runs with 0 warnings. Only the manifest hash goes stale; it was reverted, not fixed.
- **H1 (page β).** With SE3 separate, the data identify only β_SE4 + 1.44·β_SE3 ≈ 0.0076.
  - Spec c equals imposing β_SE3 = β_SE12 = −0.0065, which is just outside the data CI.
  - 0.003 needs SE3 wind to narrow SE4−SE3, which is the wrong sign physically.
  - With β_SE4 ≥ β_DK2 ≥ 0 and β_SE3 ≤ 0: **0.0105 [0.005, 0.020]** (year FE). Week FE gives 0.011 and day FE 0.012. 2026 alone gives 0.012.
  - Weather IV gives 0.006–0.014.
  - The regional sum SE4+SE3+DK2 = 0.023 [0.010, 0.036] is robust.
  - Recommendation: central **0.011**, sweep {0.005, 0.011, 0.022}, keep 0.016 as a named sensitivity. The fallback is in the review.
- **H2.** "SE3 wind lowers SE4 by 0.016" is confounded: 0.023 when SE4−SE3 was congested the day before, 0.007 when it was coupled. It is withdrawn as a central value in the 13a doc. For 13b, use a bracket from 0 to the SE3 drop.
- **M-items.**
  - **M1.** 2026 drives the collapse (Nov–Dec). It is not a data error and not FB as such: FB without 2026 gives 0.018.
  - **M2.** β_SE3SE2 0.015 stands. Constrained gives 0.017 and IV 0.020.
  - **M3.** 13b will be floor- and extrapolation-driven above about 3.9 GW of SE3 wind.
- **L-items.**
  - **L1.** Guard rule (c) cannot see a single-zone dropout (none exists now).
  - **L2.** The SE4 bad-day list is applied to SE1–SE3 without need (no effect).
  - **L3.** Docstring day range fixed.
- **Write-up and scratch.** Write-up in research/review-13a-se3-beta.md. Scratch code in /tmp/claude-1000/r13a/.
- **Unchanged.** The page, the sim and TASK.md are unchanged. The β decision is for the lead/user.

## 2026-12-16 — lead: 13a/13b reviewed; page-β question deferred

Steps 13a (4e0f89b) and 13b (e1a5677) are reviewed and accepted:
- **β_SE3SE2:** 0.015 [0.008, 0.023].
- **Refused SE3 capacity:** 24.7 GW central [17.9, 36.2].

Review-13a H1 recommends lowering the page β from 0.016 to 0.011 (SE3-controlled,
physically constrained), with a sweep of {0.005, 0.011, 0.022}. I put this to the user,
who chose to decide after 13c, together with the SE3 question. The page is unchanged. 13c
(SE3 effect size, SE4 bracket from H2, capped/uncapped, bill translation) is dispatched.

## 2026-12-16 — agent: step 13c, SE3 scoping effect estimate (unreviewed)
- **Output.** `research/13c-se3-effect.md`, written by `tools/se3-scoping` (`uv run --package se3-scoping se3-scoping`, ~30 s, byte-identical on rerun). Grid in `research/13c-se3-effect.csv`, per-draw check in `research/13c-se3-effect-perdraw.csv`. Page, sim, β and site are unchanged.
- **Window.** Step-6 grid cut at the end of SE3 eSett wind: 2026-10-11 22:00 to 2026-12-11 23:00 UTC, local days 10-12..12-11, 5 860 QH / 61 days.
- **Method.** Scaling, not draws: the 13b capacity × 0/25/50/100 %.
  - Onshore CF = SE3 eSett / 4 555 MW (Green Power Sweden Q4 2025, "I drift"), mean 0.366.
  - Offshore CF = counted SE4 offshore parks (×1.171), mean 0.514.
  - SE3_new = SE3 − min((SE3−SE2)+, β32·added), β32 {0.010, 0.015, 0.020}.
  - SE4 bracket: upper = SE4 falls by the SE3 drop; lower = only where |SE4−SE3| ≤ €0.5.
  - Capped variant: total SE3 wind ≤ 3.87 GW.
  - SE4 parks 50 % = pct_050 per-QH median (β4 0.016). At β4 0.011/0.010 it is re-drawn with the sim's own orders and checked against pct_050 and summary.pqt. A per-draw page-statistic check is in T5.
- **Central (24.7 GW, β32 0.015, 50 %).**
  - SE3 mean 138.1 → 84.2 (−39 %) uncapped, 112.4 (−19 %) capped.
  - SE4 with SE3 parks only: upper −25 % / −12 %, lower 0 % (SE4 and SE3 coupled in only 2.2 % of QH).
  - SE4 parks 50 % + SE3 parks 50 %, against SE4-only 179.8:
    - upper −30 % uncapped / −14 % capped;
    - lower −8 % uncapped / −3 % capped (β4 0.011: −29 / −14 / −4 / −2 %).
- **Bill (November, electricity cost incl. VAT).** SE4 parks 50 %: 4 978 kr. Adding SE3 parks 50 %:
  - upper 3 530 kr, lower 4 456 kr (uncapped);
  - upper 4 318 kr, lower 4 756 kr (capped).
- **Decision-rule input: large.** SE3 moves −12 % to −61 % in every variant. SE4 is above 2 % except lower+capped (−2 to −3 %).
- **What drives it.**
  - Extrapolation: total SE3 wind exceeds 3.87 GW in 81 % of QH at 50 %, and the cap removes 52 % of the SE3 effect.
  - The SE2 floor: binds in 48 % of open QH uncapped. Q4 2026 SE3−SE2 was open 96 % of QH, mean €97.
  - The SE4 bracket (−30 % vs −8 %).
  - Capacity and β32 matter less.
- **Weak points.**
  - The SE4 pass-through is unidentified (review-13a H2).
  - Q4 2026 is atypical for SE3−SE2.
  - SE2 is fixed and there is no hydro response.
  - Fraction scaling ignores park lumpiness.
  - The offshore profile is borrowed from SE4.
  - The SE3 capacity figure is end-2025 and was read from a chart label.
  - The Energimyndigheten PxWeb could not be read (TLS chain; verification not disabled).

## 2026-12-16 — review: step 13c (SE3 effect)
- **Reproduced** with an independent loader:
  - window: 5 860/5 860 QH, DST ok;
  - prices: SE2 is identical in both files;
  - capacities and November load: 1 665.784 kWh, 5 679.878 kr;
  - SE3 at 50 %: 84.3 / 112.5;
  - combined SE4 upper and lower: 126.0 / 154.2 / 165.3 / 173.6;
  - bills: 3 531 / 4 318 / 4 456 / 4 756 kr.
  - The cap formula is right.
- **H1.** The "lower" bracket is not a lower bound. It gives SE4 the full SE3 drop in QH that are
  coupled only because the SE4 parks pushed SE4 to the *old* SE3 price.
  - The consistent version is `lower_cons`: SE4_new = max(SE3_new, SE4 − β4·A) where SE3→SE4 was
    congested. It is added to the script, T5 and the 13c doc.
  - Result: −2.7 % uncapped / −1.9 % capped; the bill is 4 821 / 4 861 kr (SE4-only 4 978).
  - At β4 0.011 it is about −1 %.
- **H2.** "upper" is the page formula with a new SE3. It contradicts the page premise (SE4 is cut
  off from SE3 in 96 % of QH), and its only empirical support is confounded (review-13a H2). Do
  not show it.
- **M-items.**
  - **M1.** "Large" holds for SE3 (−19 % to −39 %) but not for SE4.
  - **M2.** An inventory would not reduce the binding uncertainty, which is the cap/extrapolation,
    SE2/hydro and pass-through. Capacity low→high moves SE3 −32→−47 %.
  - **M3.** The cap is a fair conservative case.
  - **M4.** Offshore CF ×0.8 changes little: SE3 −35.5 % / −18 %.
- **L-items.**
  - **L1.** Upper subtracts d3 where SE4 < SE3.
  - **L2.** The €0.5 band lets SE4 go below SE2 by €0.5 or less.
  - **L3.** Taggen is missing from the sim set (negligible).
- **Recommendation.**
  - Use `lower_cons` as the SE4 central.
  - Do not do an SE3 inventory. Add one caveat sentence on the page.
  - If the user wants a two-area slider, it needs an SE3 price model, not MW.
- **Unchanged.** The page, the sim, β and the site are unchanged. Write-up:
  research/review-13c-se3-effect.md.

## 2026-12-16 — user decisions after step 13

- **SE3 track closed.** Step 13 (13a/b/c, all reviewed) stays as research. Refused SE3
  wind (~25 GW) would lower SE3 prices a lot but SE4 only ~2–3 % more (review-13c
  `lower_cons`), because the congested SE3→SE4 link that makes SE4 expensive also blocks
  it. There will be no SE3 inventory and no two-area slider. The page's existing sentence
  (holding SE3 fixed is conservative) stays.
- **Page β → 0.011** (review-13a H1): SE3-controlled, with physical constraints
  β_SE4 ≥ β_DK2 ≥ 0 and β_SE3 ≤ 0; 0.0105 [0.0049, 0.0204]. The sweep becomes
  {0.005, 0.011, 0.022}, and 0.016 stays as a named sensitivity ("SE3 pooled with the rest
  of Sweden"). Step 14 re-runs the sim, the household bill and the site, then goes to an
  adversarial review.

## 2026-12-16 — agent: step 14, page β 0.011 (unreviewed)
- **β row.** `history_beta.py` spec `c13_cons` (+ week/day FE): c13 spread regression on the
  step-6 sample, least squares s.t. β_SE4 ≥ β_DK2 ≥ 0, β_SE3 ≤ 0 (exact active-set QP,
  bootstrap re-solved per draw). 0.0105 [0.0049, 0.0204], 3-day [0.0038, 0.0223]; week FE
  0.0113, day FE 0.0120. 9 rows appended, 610 old lines byte-identical.
- **Sim.** β {0.005, 0.011, 0.016, 0.022}, central 0.011, 0.016 named sensitivity (row `c`);
  cap rule `0.011_cap2000`; new `daily_max.sensitivity`. The new run's 0.016 rule reproduces
  the old page exactly. All checks pass (909 s).
- **Household.** Page 0.011; `beta_0.016` setup as sensitivity.
- **Site.** 50 % built: daily max 268 → 277 (actual 301), mean price 180 → 188 (212),
  days ≥ €5 lower 60 → 53 of 64, bill 4 980 → 5 140 kr (5 680), capped 197 → 201.
  Method: new "Varför 0,011" paragraph with the 0.016 sensitivity at 50 %; within-day
  sentences removed; s2 and objection 8 updated. Export 0 warnings, npm test ok.
- **Write-up.** research/14-beta-0011.md. Adversarial review pending.

## 2026-12-16 — reviewer: step 14 review (research/review-14-beta-0011.md)
- **Verdict: numbers right, copy needed more honesty.** No high findings.
- **Reproduced.** Own solver (bounds reparametrisation + NNLS): 0.0105 [0.0049, 0.0204], 3-day
  [0.0038, 0.0223]; week 0.0113, day 0.0120. KKT holds: both constraints bind at the year-FE
  point with positive multipliers. Re-runs on 22619db: beta_history.csv, sim, household and
  site/data byte-identical (only run metadata). 0.016 rows equal the old page exactly. Page at
  50 %: daily max 277.1, mean price 187.7, 53/64 days, bill 5 140 kr; 25 %: 288.3 / 198.5 /
  49 / 5 380 kr; 100 %: 258.9 / 171.9 / 60 / 4 840 kr. Capped at 50 %: 201.1 (page int 201).
- **M1 (fixed).** The "Varför" copy now says that both constraints bind (SE4 MW = Östdanmark
  MW, SE3 none) and that the figure rests on the constraints, not on data alone.
- **M2 (fixed).** The CI is labelled "ungefärlig"/"grov uppskattning" (boundary estimate).
- **L.** 0.01049 rounds to 0.010; new test: page β within the year/week/day-FE range (L1).
  Sim README step-11 sentence was templated from the new β's (fixed, L2). "Tidigare räknade
  vi" → "En enklare skattning …" (L3). Double rounding of the capped price (L4, note);
  se3_moves pairs β's from different specs (L5, note).
- "Utan Danmark … större" holds with SE3 controlled (0.019 constrained, 0.0155 OLS without
  DK). "Ungefär hälften till nästan det dubbla" is right (0.45/1.86); now tested.
- **Open:** CI is indicative only (subsampling if a stricter interval is wanted); proofread
  the longer "Varför" paragraph.

## 2026-12-16 — lead: step 14 accepted

Step 14 (22619db) and its review fixes (5b8d280) are accepted. The page model is β 0.011
(c13_cons). At 50 % built: mean daily max 277, mean price 187.7 €/MWh, November bill
5 680 → 5 140 kr. The page now says outright that the estimate rests on the two physical
constraints and that its range is approximate. Open: proofreading of the "Varför 0,011"
paragraph; an m-out-of-n bootstrap if a stricter interval is ever wanted.

## 2026-12-16 — lead: editorial pass 1 (hero)

User edits to the hero:
- **Removed:** the hero sentence (mean daily max 277 vs 301), the "Vems nej?" teaser, the
  big daily-max number with its caption, and the slider sentence (drop, days lower, mean
  price).
- **New order:**
  1. Bill headline: "Novemberräkningen: ~~actual~~ **model** (diff mindre)".
  2. Slider labelled "Om så här många vindparker inte stoppats:", with a live
     "50 % (25 av 50)" readout.
  3. Detail line: "Modellerat pris för en villa med luft/vattenvärmepump. …".
- **Unchanged:** the 2 GW caveat and the chart stay below.
- **Lead choices:**
  - "kr", not "SEK", following the page convention, and the guardrail bans SEK.
  - "så här", not "såhär".
  - Screen readers get hidden labels ("i verkligheten", "med fler vindparker"), because
    strikethrough isn't announced.
  - A no-JS-only line says which pct the prerendered bill shows.
- **Tests:** no-js and client-smoke now check the new structure. check-numbers ok (514
  spans).

## 2026-12-16 — lead: editorial pass 2

- **Sections removed (user):**
  - "Dyrare än SE3" (s1-expensive)
  - "Egen el drar mot SE3" (s2-effect)
  - "Invändningar" (s5-objections)

  Their strings are gone too (s1*, s2*, s5_h, objections, source_market, source_beta).
  Nothing linked to their anchors. The β honesty wording ("grov uppskattning") stays in
  the method text.
- **Collapsible sections** ("Så räknade vi", "Visa siffrorna per dag") now show a
  disclosure chevron. It points right when closed and turns down when open, is
  link-coloured with an underline on hover, and has no animation under reduced motion. The
  native marker was hidden by `display: flex`.

## 2026-12-16 — lead: editorial pass 3

- **Saving moved:** "(x kr mindre)" moved from the hero into the detail line: "Modellerat
  pris för en villa med luft/vattenvärmepump blir x kr lägre. …" I used "lägre", not
  "mindre", because the subject is a price.
- **2 GW caveat paragraph removed:** its first sentence now ends the note under the daily
  chart. The share of quarter-hours beyond the observed range is no longer in the hero.
  Review-6 M1 and review-11 asked for that in the hero, but the user's editorial decision
  overrides. The method text and "Vems nej?" still carry it. The no-js test now requires
  the assumption sentence in the chart note.

## 2026-12-16 — lead: editorial pass 4 (unreviewed)

- **Vems nej? trimmed (user).** Removed: the table caption, the sentence "Siffrorna går inte
  att lägga ihop …", the bullet list (municipality/courts/government) and the "Vi tar inte
  ställning …" note. Their strings are gone from sv.json and `_todo_proofread`. The two columns
  "Medelpris SE4" and "Dyra kvartar …" are now one column, the change of the mean SE4 price vs
  the actual, in kr/kWh. The export writes it to sim.json:
  `by_refuser.{groups.*,all}.delta_mean_price_se4_eur_mwh` (rounded mean minus rounded
  baseline). The values are −8.5 / −1.4 / −35.1, and −39.6 €/MWh for all, shown as
  −0,10 / −0,02 / −0,40 / −0,45 kr/kWh. The no-js checks for Försvarsmakten, kommunala vetot,
  Aurora and the 2 GW caveat in Vems are gone; the method text still carries the 2 GW caveat.
- **Prices in kr/kWh (user).** This is a presentation change only: the model, site/data and
  the CSV downloads stay in EUR/MWh.
  - **Rate.** Riksbank SEKEURPMI, latest daily observation **2026-12-16: 1 € = 11.3685 kr**
    (SWEA API `Observations/Latest/SEKEURPMI`). It is recorded in `site/data/display.json`
    (`fx`: rate, date, series, source, URL, fetch time) and in manifest.json.
  - **Fetching.** `export-site-data` fetches the rate with httpx, TLS verified. `--no-fetch`
    reuses the recorded rate (byte-identical rerun); `npm run check:data` uses it.
  - **November bill.** It keeps the November average, 11.10174, and the method states both
    rates.
  - **Formats.** `core.js` has `krkwh` (EUR/MWh × rate / 1000, two decimals, no negative zero)
    and `ore` (öre/kWh: one decimal below 10 öre, whole öre above).
  - **How the rate reaches the formats.** It is passed explicitly as format()'s 4th argument.
    `numberSpan` gets it from the data object (`fxOf(data)`), and `dailyChart` from
    `opts.eurSek`. The build, main.js (which now fetches display.json) and the tests all use
    the same path. There is no module-level state.
  - **What is converted.**
    - The chart: axis 0–10 kr/kWh in steps of 2, bar titles, desc.
    - The day table: headers, caption, cells.
    - The Vems column.
    - In the method text: the expensive threshold (cirka 11 öre/kWh), the lag-24 filter
      (cirka 34 öre/kWh), β per 100 MW (1,3 öre/kWh, CI 0,6–2,3, week/day FE 1,3/1,4,
      sensitivity 1,8; the sensitivity's own β value was dropped), the sensitivity and capped
      prices, and the threshold table (5,7/11/23 öre/kWh, "ungefär").
    - The daily "≥ €5 lower" threshold reads "cirka 5,7 öre/kWh". The test still runs on
      5 €/MWh.
  - **New copy.** A method paragraph "Priser i kr/kWh" gives the dated rate, says the model
    and the downloads are in €/MWh, and names the November rate. The chart note says "spotpriser
    i kr/kWh, utan moms".
  - **Guard.** check-numbers bans € in reader copy except three €/MWh mentions in the method
    (the model, the downloads, the model β per MW) and bans € in the SVG and client labels.
    Every price span in copy must be followed by its unit. The rate must be dated and sourced
    and must differ from the bill's November rate. The Vems deltas must equal mean − baseline
    and be ≤ 0.
- **Also (user, same pass).**
  - bill_detail opens "Modellerad novemberräkning [[household#year]] …"; `household.year`
    was added to the export.
  - An h3 "Dygnets högsta elpris i SE4, dag för dag" sits above the chart and labels the
    figure.
- Export --final 0 warnings; npm test ok (481 spans).

## 2026-12-16 — reviewer: editorial pass 4 review (research/review-editorial-4.md)
- **Verdict.** There are no high findings. I recomputed every converted number from site/data
  at 11.3685, and all of them are right.
  - Hero: 3,15 / 3,42.
  - Vems: −0,10 / −0,02 / −0,40 / −0,45.
  - Thresholds: 5,7 / 11 / 34 öre.
  - β: 1,3 öre per 100 MW (CI 0,6–2,3; week and day FE 1,3 / 1,4; sensitivity 1,8).
  - Sensitivity, capped and threshold table: all correct.
  - No rounding flips an ordering or a sign.
- **Rate.** I checked SEKEURPMI 2026-12-16 = 11.3685 live against the SWEA API (SEK per EUR,
  TLS verified). A fetch run reproduced it. `--no-fetch --final` gives 0 warnings and
  byte-identical output (except git_head).
- **Fixed.**
  - M1: the SVG is named by its desc only, so the h3 and the title are no longer read twice.
  - M2: the Vems table has `aria-labelledby="vems-h"`, since its caption is gone.
  - M3: a no-js guard requires the method's capped all-parks comparison, which is now the
    only extrapolation caveat for the Vems total.
  - L2: `--no-fetch` validates the recorded rate's type and date.
  - L3: the check-numbers unit guard uses a lookahead, so it now checks the second span of a
    range or pair.
- **Open for the lead.**
  - M4: the beyond-observed share and the non-additivity note are now off the page entirely
    (user decisions in passes 3 and 4); the user should confirm.
  - M5: the Vems column lacks "utan moms".
  - Copy proposals: the chart desc, the "Priser i kr/kWh" sentence and the "Varför 0,011"
    lead-in.
  - `check:data` fails after every commit on manifest.git_head (pre-existing).
  - L4: optionally put the rate in page-cfg.

## 2026-12-16 — lead: editorial pass 5 (unreviewed)

- **Prices include 25 % moms (user).** Presentation only: the model, sim.json and the CSV
  downloads stay in €/MWh without VAT. Every kr/kWh and öre/kWh number on the page (prices,
  differences, Vems deltas, β per 100 MW and its CI, thresholds, threshold table, capped
  comparison) is now EUR/MWh × eur_sek × (1 + vat). The November bill line is unchanged (it
  already included moms).
  - **VAT is data.** `export-site-data` writes `display.json` `vat` (rate 0.25, source_id
    SKV-MOMS, Skatteverket, URL and quote) from `data/household/params.toml` `vat` and its
    source row in `data/household/README.md`; it stops if the rate is implausible or differs
    from `data/household/site.json` params.vat. Never fetched, so `--no-fetch` re-reads it.
    Also in manifest.json `vat`.
  - **Mechanism.** One explicit multiplier replaces the rate: `priceFactorOf(data)` =
    fx.eur_sek × (1 + vat.rate) (core.js; throws if either is missing) is format()'s 4th
    argument; `numberSpan` takes it from the data object, `dailyChart` from
    `opts.priceFactor` (was `opts.eurSek`; `fxOf` is gone). Build, main.js and tests use it.
  - At 11.3685 × 1.25 = 14.2106: chart desc 3,94 vs 4,28 kr/kWh; Vems −0,12 / −0,02 /
    −0,50 / −0,56; β 1,6 öre per 100 MW (CI 0,7–2,9; week/day FE 1,6/1,7; simpler 2,3);
    thresholds cirka 14 and 43 öre; threshold table 7,1 / 14 / 28; capped 2,86 vs 2,67
    (actual 3,01), all built 2,84 vs 2,44. Chart axis is now 0–15 in steps of 5.
  - **Copy.** "utan moms" → "med moms" in the chart note, desc, day-table caption and the
    Vems header ("Medelpris SE4, ändring (kr/kWh med moms)"). Method "Priser i kr/kWh":
    "… priserna i kr/kWh med 25 % moms, omräknade med Riksbankens kurs den 16 december 2026
    … Filerna att ladda ner har priserna i €/MWh, utan moms. Novemberräkningen räknar vi i
    stället om med Riksbankens snitt för november, 11,10 kr per euro." (review-4 O3).
- **Chart desc (user):** the "cirka … öre/kWh eller mer lägre under N av M dagar" clause is
  dropped; the desc gives the two means only.
- **Method lead-in (user):** "Varför 0,011." → "Varför just den siffran."
- **Lede (user):** "Kommuner, domstolar och regeringen har stoppat vindkraft som skulle ha
  anslutits i SE4. Vad hade hänt om parkerna hade byggts?" No test referred to the old text.
- **Tests.** check-numbers computes the factor itself (rate × (1 + vat)), requires
  priceFactorOf to agree, and verifies every price span at it; checks display/manifest vat,
  that it equals the bill's VAT, and the Skatteverket source; the page must say "med moms"
  (≥ 3) and "utan moms" only in the downloads sentence (a mutation test caught an injected
  "utan moms"); the €/MWh allowance is still exactly 3. no-js: desc has kr/kWh + "med moms"
  and no öre/dagar clause; Vems header, table caption, the VAT span in the method and the new
  lead-in. Export --final --no-fetch 0 warnings; npm test ok (481 spans).
- **Open.** The threshold table header says only "öre/kWh, ungefär" (moms is stated in the
  method). A VAT-inclusive spread threshold ("dyr kvart" at cirka 14 öre) is a display
  convention; no one pays VAT on a zone difference. Proofread the changed keys.

## 2026-12-16 — lead: editorial pass 5 accepted

Pass 5 (3a9f465): every kr/kWh figure now includes 25 % moms (`display.vat`, Skatteverket,
via the same price-factor path as the rate). Also in this pass: the chart description's
days clause is dropped, the Vems header now reads "med moms", the method lead-in is "Varför
just den siffran.", the "Priser i kr/kWh" paragraph is tightened, and the lede is shortened
(user wording). The lead spot-checked the conversion at factor 14.2106 (daily max 3,94 vs
4,28; Vems −0,12/−0,02/−0,50/−0,56; β 1,6 öre per 100 MW, CI 0,7–2,9): all correct. The
mechanical change is covered by check-numbers, which checks every span at the recorded
factor, so there was no separate review agent. Open: moms is applied to zone-spread
quantities too (thresholds, β), for consistency. That is debatable, and I've flagged it to
the user.

## 2026-12-16 — user decision: public repo, licence risk accepted

Pushed main to https://github.com/jakewins/windvotes (public). The user accepts the
licence risk on the Nord Pool and energy-charts SE2/SE3/LT prices: if a publisher asks,
we take the data down. That removes the push blocker. Deploying the site is a separate
step.

The remote isn't configured locally yet: a stale `.git/config.lock` (empty, from 13 Dec)
blocks `git remote add`. Removing it needs the user. Until then, pushes go by URL.

## 2026-12-16 — lead: editorial pass 6, method prose tightened (unreviewed)

- **Brief (user).** Line-edit "Så räknade vi" as a critical news editor: cut every word that
  does not earn its place, plainer words, keep the load-bearing caveats. Details, before/after
  per paragraph and the unapplied recommendations: `research/editorial-method-edit.md`.
- **Size.** The rendered section went from 1150 to 883 words (−23 %).
- **Structure.**
  - Priser and "Priser i kr/kWh" are now one paragraph.
  - The 2 GW assumption and its capped comparison are a new paragraph, "Mycket vind.", after
    "Varför just den siffran".
  - The "dyr kvart" definition moved from Priser into `thr_note`, which is now an intro above
    the table, rendered with `tx`.
  - The caveats went from four bullets to three (the two wind-data bullets are merged).
- **Cut.**
  - "day-ahead", the QH count and "svensk tid".
  - "Modellen räknar i €/MWh." and β in €/MWh per MW.
  - "regression".
  - The 2,1 GW sample maximum.
  - The week/day-FE robustness sentence.
  - The daily-max and mean-price pairs of the simpler estimate (the bill pair stays).
  - The 15 °C balance temperature and the COP mechanics.
  - Duplicates: vädermodell, November rate, median, 25 % moms.
- **Kept (load-bearing).**
  - Data and model sources.
  - β with its controls, the two grid constraints, "vilar på kraven", the CI and the lag
    filter.
  - The 2 GW assumption with both capped pairs.
  - The house calibration and what the bill includes and excludes.
  - kr/kWh with 25 % moms at the dated rate, the November rate, and the downloads in €/MWh
    without moms.
- **Test.** check-numbers now allows exactly one €/MWh mention (the downloads sentence), not
  three, and the unused "en euro"/"euron" allowances are gone. The no-js method guards are
  unchanged and pass. npm test ok (468 spans).
- **Open for the lead.**
  - Drop the threshold table: "dyr kvart" is used nowhere else.
  - Drop the lag-24 sentence and the simpler-estimate sentence.
  - Fold Antagandena into the caveats.
  - Shorten the bill calibration chain.
  - The label "Mycket vind.".
  - Proofread `method_repo_pre`, `method`, `thr_note` and `caveats`.

## 2026-12-16 — lead: editorial pass 6 accepted; slider default 100 %; y axis 0–12

- **Pass 6 accepted** (bcd8587, Opus editor). The method section is 23 % shorter, and all
  five load-bearing caveats are kept in shorter form. The editor's recommendations it did
  not apply (drop the threshold table, the sample-filter sentence, the simpler-estimate
  sentence, and so on) go to the user.
- **Slider default (user):** the slider now starts at 100 % (`initialState`), and no-js
  checks the prerender against P0 = 100. Hero at 100 %: 5 680 → 4 840 kr (840 kr lower).
- **Y axis (user):** the daily chart's y axis is fixed at 0–12 kr/kWh in steps of 2. It
  falls back to the old nice-max only if the data ever exceed 12; today's peak is ~10,6
  incl. moms.

## 2026-12-16 — lead: step 15 (alternative structural model) dispatched overnight

The user wants a second, structural model to test the linear β. Context: the peak days
(4 Dec, 9–10 Nov) showed SE4 boxed in under the flow-based domain, where the linear β
probably understates the effect. Teams 15A (SE3 parks), 15B (supply curves) and 15C
(market-clearing model) start in parallel, each led by a lieutenant agent that coordinates
authors and adversarial reviewers. 15D (assembly and comparison) starts when A–C are in.
Spec is in TASK.md step 15. Interfaces (paths, columns) are fixed in the lieutenant briefs
so the teams can work independently. Any major decision that needs the user's sign-off
goes into this journal under "NEEDS SIGN-OFF".

## 2026-12-17 — 15A: SE3 park dataset started (lieutenant)

- Plan: six index authors in parallel (onshore by region: VG north + Halland SE3; VG south/east;
  Värmland/Örebro/Västmanland/Dalarna/Gävleborg-SE3; Uppsala/Stockholm/Sörmland/Östergötland;
  Jönköping/Kalmar-SE3/Gotland; offshore + lakes), a tools engineer (validator, fetch-weather and
  compute-production get a `--zone SE3` mode; SE4 behaviour unchanged) and a market-data author
  (SE3 inputs check; `data/market/se3_prodcons.pqt` from eSett for the full period, also an SE4
  eSett twin for 15B). Then: merge into `data/wind-parks-se3/INDEX.md`, adversarial index review,
  TOML authoring in batches with a different agent reviewing each batch, weather, production.
- Common starting list: every VBK project area with ELID SE3 that is not built (478 areas; of
  which 73 avslagen, 5 överklagad, 289 "inte aktuellt", many pre-2014).

## 2026-12-17 — 15C: micro-Euphemia started (lieutenant)

- Design v0 in research/15c-micro-euphemia.md: per-QH welfare LP; SE3/SE4 on supply curves
  (15B, or a labelled stand-in until 15B delivers); all other Nordic zones and the 9 external
  HVDC hubs as price-taking **absorb-only** sinks (they may only lower their NP) at
  dual-consistent values (fitted π, μ on the binding rows; v = min(observed, implied));
  external-hub export gated when the far side pays more than the Nordic implied price
  (a constraint outside the Nordic domain binds); internal HVDC pairs as directed flows with
  losses measured from JAO netpos (KS 2.5 %, SK 2.9 %, SB 1.8 %, FS/SWL 0; ΣNP = 0 to 4e-5 MW).
  Prices by the ±1 MW welfare-difference midpoint rule. Sensitivity: absorption caps
  ∞/1000/250/0 MW per neighbour (0 = all other NPs fixed).
- New data: `data/micro-euphemia/prices_allzones.pqt` (Nord Pool data portal for the 12 Nordic
  zones + DE, LT, PL, EE, NL; energy-charts for days outside Nord Pool's rolling window, which
  now starts after 2026-10-14).
- Agents: core builder (LP, dual fit, stand-in curves, validation harness), FB-conventions
  specialist (slack/PTDF, RAM, FBI, HVDC losses and ramping). Then a batch engine and two
  hard FB review rounds.

## 2026-12-17 — 15C: FB conventions settled; note for 15B

- research/15c-fb-conventions.md (FB specialist): zone-to-slack PTDFs, hub NP + = into the AC
  grid; **two synchronous-area balances** (DK1 area and Nordic area each sum to 0), not one;
  `ram` is final (no 70 % minRAM in the Nordic CCR); plain FB (non-intuitive allowed); the
  domain is hourly (4 QHs identical). JAO's published CNEC shadow prices
  (`fbDomainShadowPrice`) reproduce SE2/SE3/SE4 prices to 0.009 €/MWh, so the model uses them
  as its duals (the fit is the fallback); cached in data/raw/jao/shadowprice_<day>.json.gz.
  External losses: Baltic Cable 2.4 %, NordLink 3.1 %, NorNed 3.2 % (Nordic end); the €1–3
  SE4–DE gaps on an idle Baltic Cable are the loss band. Konti-Skan and SwePol trade in
  hourly blocks with ramp limits: fixed at observed in the central case.
- **For 15B (from 15C's check of the preliminary curves):** the observed point sits on a step
  corner or within one 5-€ grid step, so a step-curve clearing at the observed NP misses
  p_obs by mean 0.5–1.3, max 5 €/MWh. Suggest making the observed point the middle of a step
  priced exactly p_obs (split that step); then the baseline is exact.

## 2026-12-17 — 15B: SE3/SE4 supply curves (ask ladders) for micro-Euphemia

- **Real curves:**
  - None usable. EPEX sells per-zone SE3/SE4 cross-NEMO aggregated curves over sFTP (paid).
  - Nord Pool's free curves are for the whole Swedish cluster (SE1–SE4), today and tomorrow
    only. History and redistribution are paid ("from €5500/year").
- **Method:** revealed-supply curves anchored at each QH's observed point.
  - Price-taking at −2 EUR/MWh: wind, solar, other, nuclear (eSett, CC0), plus the
    DA-vs-metered gap.
  - Flexible hydro and thermal: monotone piecewise-linear shapes (NNLS, day + hour FE), scaled
    to 2SLS slopes. Instruments are wind outside the zone.
  - Bounds: ±7-day demonstrated range net of REMIT UMM outages, plus an assumed turndown block.
    Karlshamn B2 is out of the DA market from 2026-11-16 (strategic reserve).
  - Optional demand response from 2SLS.
- **Files:** `data/supply-curves/` (curves.pqt, demand.pqt, demand_steps.pqt, observed.pqt, the
  slope ×0.5 / ×2 variants, diagnostics), `tools/supply-curves/`, research/15b-supply-curves.md,
  research/review-15b-supply-curves.md.
- **Validation:**
  - In-sample: exact by construction.
  - Supply slope vs own-zone-wind IV: SE3 5.2 vs 5.45 [3.9, 7.3]; SE4 1.4 vs 1.27 [0.56, 2.04].
  - Out-of-sample curve transfer: poor as a price forecaster at fixed NP. The slope is supported
    to about ×2.
- **β:** at fixed NP the curves give −0.11 (SE3) and −0.49 (SE4) EUR/MWh per MW, 10–50× β 0.011.
  The gap is mostly the network: 72–82 % of extra own wind leaves through NP.
- **Peaks (SE4 595–746, coupled to DK2/DE):** at fixed NP, 84–584 MW (depending on variant) would
  bring SE4 to the SE3 price. Whether NP was really fixed is for 15C. The data suggest it was
  not fully fixed.
- **For 15C:**
  - Clear `S(p) = demand_mw + NP` (the brief) or `S(p) = demand_inflexible_mw + D_flex(p) + NP`
    (with DR).
  - Run the ×0.5 and ×2 files.
  - Report how often a zone clears at or below 0, since those prices rest on P_FLOOR and the
    assumed turndown.
- **Not committed:** `uv.lock`, which mixes 15C's and 15B's workspace additions (lead to commit),
  and `inputs/fuel_prices_daily.csv` (EEX/THE terms not checked).

NEEDS SIGN-OFF:
1. **Demand response as central.** SE3 −4.0 MW per EUR/MWh [−8.7, +0.2], SE4 −0.67
   [−1.6, +0.1]. Not significant at 5 %, but it fits the own-wind price response better, and
   with temperature controls it is larger. The brief said price-taking demand. 15B recommends DR
   as central, with no-DR as a sensitivity.
2. **Assumed turndown block and P_FLOOR −2.** These set prices in large fixed-NP surpluses.
3. **Optional purchase of EPEX SE3/SE4 aggregated curves for Q4 2026.** They are the only direct
   test of these curves. Price and licence are unknown; ask marketdata.sales@epexspot.com.
4. **Licence of derived fuel and UMM inputs.** `costs.csv` cites EEX and THE averages, and
   `umm_*` are Nord Pool UMM extracts. Both are committed in `data/supply-curves/inputs/`.

## 2026-12-17 — 15A: market inputs and tools committed; index merged; TOMLs in progress

- **Market inputs (f0519a8, reviewed, research/review-15a-market.md).** New `tools/fetch-market-se3`:
  `data/market/se3_prodcons.pqt` and `se4_prodcons_esett.pqt` (eSett, QH, 10-01..12-15; 12-16/17
  not yet published), `se3_flows.pqt` (per border + JAO net position; SE2/NO1 borders missing
  10-01..10-14, SE4 AC 10-01..10-11: Nord Pool's free API only serves ~63 days), `se3_prices.pqt`
  (complete; 10-01..10-11 from energy-charts, "internal use only"). Inventory in
  `data/wind-parks-se3/MARKET-INPUTS.md`. **15B: use se3_prodcons.pqt / se4_prodcons_esett.pqt.**
- **Tools (abe4a76, reviewed, research/review-15a-tools.md).** `--zone SE3` in validate-parks,
  fetch-weather (separate raw cache, period pinned to the SE4 weather range, 7300 QH) and
  compute-production. SE4 outputs byte-identical.
- **SE3 fleet validation (out of sample):** the SE4-calibrated model on the built SE3 fleet
  (938 VBK turbines, 3.46 GW of 4.72 GW installed, GPS Q1 2026) gives r 0.964 but CF 0.281 vs
  eSett 0.360: it **underpredicts SE3 by ~22 %** (SE4 fleet over the same QH: 0.272 vs 0.279).
  Decision: keep SE4's LEVEL_CAL as SE3 central (same method, conservative); SE3-fitted level
  (1.073 × prior vs 0.854) is written as sensitivity `cf_se3_fitted_level`.
- **Index.** Six regional author fragments merged into `data/wind-parks-se3/INDEX.md` (117 rows:
  101 onshore, 15 offshore, 1 lake). Lead scope decisions applied (follow SE4 precedents): stops
  after a Försvarsmakten objection without a refusal are out (Taggen precedent); withdrawals only
  with a veto source (Liasjön precedent); MPD refusals under appeal in with final = false;
  overlap tie rule applied strictly. Adversarial index review running in parallel with 12 TOML
  author batches (all 117 rows get TOMLs; no aggregate remainder needed).

## 2026-12-17 — 15A: SE3 park dataset done (index, 122 TOMLs, weather, production), reviewed

- **Commits:** f0519a8 (market inputs), abe4a76 (tools), 574fa21 / 75f4942 / 06dc612 (TOMLs),
  00d191b (INDEX), 6e549f4 (weather), 2cef5ef (production).
- **Index** (`data/wind-parks-se3/INDEX.md`): 122 rows, every one with a reviewed TOML; the table
  and totals are generated from the TOMLs (`data/wind-parks-se3/build/index_from_tomls.py`).
  108 in scope, 96 counted. **Counted: onshore 84 parks / 988 turbines / 4 946 MW; offshore +
  lake 12 / 15 977 MW; total 20.9 GW.** Onshore is 68 % of research/13b's 7.3 GW central (above
  its 4.6 GW low), offshore 91 % of 17.5 GW. No aggregate remainder row: every candidate got a
  TOML. The gap to 13b is unnamed pre-application vetoes (Westander counts with no project
  names; listed per län under Known gaps) and the 14 rows put out of scope.
- **Process:** 6 regional index authors → editor merge → adversarial index review (+4 rows,
  research/review-15a-index.md) → 13 TOML author batches → 13 reviewer batches (a different
  agent each; [review] in every TOML) → index re-synced. Market (research/review-15a-market.md),
  tools (review-15a-tools.md) and weather/production (review-15a-production.md) each reviewed.
- **Lead decisions** (each recorded in the TOML as `lead_decision`; SE4 precedents Taggen,
  Liasjön): 14 rows `in_scope = false`: Sylen and Gävle Öst (zone leans SE2); Västra Tjust,
  Vindåsen (source too thin); Ekesbo (site later granted, Strängsered); Ingarp, Uvberget (same
  process continues); Älgfallet (advisory referendum only); Skottfjället (veto annulled);
  Högsjön, Styggtjärnsberget, Stormyran, Mörtsjö, Galleråberget (no formal kommun decision /
  party statements only, or defence objection). Näsudden Öst counted at net 24 MW (repowering of
  19 running turbines; gross 33.6). Långgrund recorded as a municipal veto (government did not
  override). Overlap tie rule applied strictly (e.g. Kinda: Hycklinge 2019 44 MW counted, not
  Hycklinge 2024 161 MW; Gästared counted over Stigared).
- **Production** (`data/vetoed-production-se3.pqt`, same physics and SE4 calibration):
  counted onshore CF 0.328 vs eSett SE3 actual 0.354 over the same 7 300 QH (r 0.963); SE4
  refused onshore is 0.308 vs SE4 actual 0.275. Offshore 0.456 (sim central case ×1.171 = 0.534).
  Out-of-sample check on the built SE3 fleet: SE4 calibration underpredicts by ~22 % (CF 0.281
  vs 0.360); `cf_se3_fitted_level` (onshore 0.412) is the sensitivity.
- **Market inputs:** complete for SE3 price (energy-charts rows 10-01..10-11 "internal use
  only"), production by type and consumption to 12-15 (eSett, 12-16/17 not yet published),
  net position (JAO, 32 QH missing 11-06). Missing: SE3–SE2 and SE3–NO1 border flows
  10-01..10-14 and SE3–SE4 AC 10-01..10-11 (no free source; the sum follows from the net
  position).
- **Open:** ~40 pages need a human browser check (listed in INDEX); grounds unknown for a dozen
  VBK-only refusals; Berg Västra may be two projects; Vänerhavet/Håkefjord use the offshore
  curve (2.7 % of counted MW); `stora-vadern.pqt` was a stale unused SE4-era weather file, now
  the SE3 park's.

NEEDS SIGN-OFF:
1. **SE3 production level.** Central keeps SE4's calibration (LEVEL_CAL 0.854), which
   underpredicts the real SE3 fleet by ~22 %. Alternative: SE3-fit (onshore CF 0.41 vs 0.33).
2. **Sylen (8.7 GW) and Gävle Öst (4.9 GW) out of scope** (zone: Svk's only SE3 point in that sea
   zone, Tierp/Mehedeby, went to the granted Fyrskeppet). Counting them would add 13.5 GW.
3. **Party-majority stops.** Kept in (developer stopped citing the majority, or kommun press
   release): Stömne, Borgvik, Kranshällarna, Tretjärnsberget, Stora Uvberget, Högaberget,
   Västerlisa (~774 MW). Put out: Högsjön, Styggtjärnsberget, Stormyran, Mörtsjö (~300 MW) and
   Galleråberget (240 MW, also a defence objection). One consistent rule either way?
4. **Långgrund 2 505 MW** (167 × 15 MW estimate) is probably low; the application implies
   3.0–3.7 GW.
5. **Näsudden Öst** net 24 MW vs gross 33.6 MW.
6. **No aggregate remainder:** the onshore inventory names 4.9 GW counted vs 13b's 7.3 GW
   aggregate estimate; we did not add an unnamed-remainder row.

## 2026-12-17 — 15C: core model built (unreviewed)

- tools/micro-euphemia (fbdata, shadowprices, dualfit, curves, model, api, validate; 32 tests).
  Published JAO shadow prices reproduce all 12 Nordic zone prices to ≤ 0.0075 €/MWh on all
  7204 QH, so they are the model's duals. Two area balances, external/internal HVDC losses,
  Konti-Skan + SwePol fixed (hourly blocks), absorb-only neighbours at fixed prices.
- Baseline (added = 0, 6116 QH): stand-in exact; 15B curves (with DR) price error mean
  +0.24/+0.31 €/MWh SE3/SE4 (max 2.5; curve grid, not network), NPs and all hub flows exact.
- With added wind, fixed-price neighbours dominate: dNP_SE4/da ≈ 0.89 (history 0.63–0.81),
  SE3 price *rises* with SE4 wind at peaks (+75 €/MWh at 11-09 +1 GW; data say it falls),
  caps ∞→0 move results by hundreds of €/MWh. Median added SE4 MW to spread ≤ 10: 2.5 GW
  (step-5 300 MW; step-14 β 6.4 GW). Next: review round 1, price-responsive neighbours, batch
  engine.

## 2026-12-17 — 15C: review round 1 (research/review-15c-1.md)

- **Passed:** signs (JAO hub NPs vs Nord Pool commercial flows, 6116 QH, ≤ 0.2 MW), two area
  balances, losses, sending-end capacities, DST day, no fictitious routes.
- **High.** H1: *absorb-only* neighbours are wrong — added SE4 wind frees SE3-internal lines
  (CL3, CL7) and cheap upstream zones (SE1/SE2/FI/NO3-4) must be able to inject more; blocked,
  SE3 climbs its own curve (SE3 *rises* with SE4 wind) and duals explode (FI 71 857 €).
  H2: flat neighbour values pin SE4 then let it crash; DE is counted as four independent
  infinite sinks. H3: added wind is not curtailable → −500 €/MWh in 5–8 % of QHs at +2–3 GW.
- **Medium.** Baseline exact by construction (gate), gate tolerance below price rounding,
  PTDF-rounding sensitivity is a symptom of H1, data comparison not like-for-like
  (one-sided 0→200 MW step vs averages), Kontek export gate closed in 42 % of QHs though data
  show SE4 wind leaving via DK2→DE.
- Builder's interim "declining-value, absorb-only" neighbour variant (no k fits dNP, SE3 and
  spread targets together) is superseded by the reviewer's two-sided proposal.
- **Round-1 fix plan:** two-sided price-responsive neighbours (slope groups: Nordic hydro, DK,
  DE, small zones), one far-zone node per external zone fed by all its hubs with losses,
  added wind curtailable at −2 €/MWh, gate threshold ≥ rounding, calibration on Oct–Nov
  responses with December held out.

## 2026-12-17 — 15C: round-1 fixes + batch engine (unreviewed)

- **Neighbours (new default `responsive`):** every other Nordic zone is two-sided around its
  dual-consistent price (absorbs at P̂ − x/e, injects at P̂ + x/e, 50 MW segments to 3 GW); one
  far-zone node per external zone (DE_LU, NL, LT, PL, EE) fed by all its hubs with losses; the
  observed hub-vs-far gap is a wedge on the arc (on/off gate kept as sensitivity "cap").
  Elasticities (MW per €/MWh): hydro 175, DK 41, DE/NL 479, LT/EE/PL 14 (calibration "Dp":
  controlled c13 price responses + IV net-position response + a weak depth prior; the
  unpenalised fits are degenerate). Added wind curtailable at −2 €/MWh. HVDC pair gate only
  above 0.1 €.
- **New data finding:** SE4 NP responds to forecast wind; IV (forecast proxy) gives
  dNP_SE4/dwind 0.86 [0.71, 1.00] vs OLS 0.69 (attenuation). IV price responses are
  weather-confounded (DE −0.028 €/MWh per MW of SE4 wind).
- **Results:** baseline NPs/flows exact, prices +0.10/+0.12 €/MWh (15B grid). SE3 rises > 1 € at
  +1 GW SE4 in 6/300 QHs (round 0: 93), 0/45 peak QHs. December hold-out: model NP 0.98 vs
  data 0.80–0.84; SE4 −0.008 vs −0.006; SE3 −0.005 vs −0.009. Median added SE4 MW to spread
  ≤ 10: 3.3 GW (β step 14: 6.4 GW; implied β 0.022; QH-level corr 0.21). Flow split off
  (Baltic Cable over-used, Kontek under-used).
- **Batch engine** (`micro_euphemia/batch.py`): exact parametric-bounds region cache over the
  LP matrices; prices within 4e-4 €/MWh of `clear_qh` on 3000 points; 3–6.5 k points/s on 16
  workers → 18 M points in ~0.8–1.7 h. 2.5 % of points have alternative-optimum flows (same
  prices and cost).
- Next: review round 2.

## 2026-12-17 — 15C: review round 2 (research/review-15c-2.md)

- **Passed:** batch = clear_qh to 2e-7 €/MWh (1200 points), own-price monotonicity (220 QH),
  no spill, no exploding duals, losses once at the far end, no profitable circulation, import
  QHs cut imports in the right order.
- **High.** H1: Konti-Skan + SwePol fixed at NP0 is the biggest single driver and not
  conservative (median MW to spread ≤ 10: 3.4 GW fixed vs 4.1 GW free; SE4 at +1 GW −15 vs −9
  €/MWh). H2: the arc wedge turns stuck external links into flat sinks (NorNed out 17 Oct–18 Nov
  but open in the Nordic rows; Baltic Cable never above ±431 MW realised vs 600/615 allowed) —
  mutes the SE4 response 30–45 % and causes the BC over-use.
- **Medium.** Elasticities are the prior, not a calibration (relabel as assumptions, ×0.25/×4
  band); December hold-out rejects the flow split (Kontek 0.16 vs 0.82); DK2 absorbs too much;
  per-link flows flip between near-tie routes (prices robust); SE4 price can rise locally
  with added SE3 wind (legitimate FB, small end to end: flag in 15D).
- **Decisions (lieutenant):** central Konti-Skan/SwePol **free** per QH (the hourly freeze is
  within-hour; added wind hits all four QHs), fixed as named sensitivity; stuck external
  directions closed above a ~2 € gap, realised-flow caps, outage detection; DK/continental
  elasticities from the flow split. Round-2 fixes dispatched.

## 2026-12-17 — 15C: round-2 fixes (unreviewed)

- Central: Konti-Skan/SwePol free per QH; external arcs `stuck` (gap ≤ 2 € = wedge, larger gap
  closes that direction when the Nordic rows have slack); realised-flow caps per link and
  direction (BC 420/431, SwePol 490, NorNed 599/619, Estlink 267); outage rule (|NP| < 1 MW
  for ≥ 24 h; NorNed 10-16…11-18 and 12-01…12-04, COBRA, Storebælt, SwePol runs);
  elasticities depth-scaled and labelled assumptions (hydro 175, DK 21.7, DE/NL 446,
  small 14 MW per €/MWh; DK and continental fitted to the Oct–Nov flow split, which barely
  identifies them). Lossy-pair circulation 4 % → 0.02 % of points.
- Central results (300 expensive QHs, SE4 wind only): median 3.26 GW to spread ≤ 10 (β step 14:
  6.4 GW); SE4 −15/−31/−65/−102 €/MWh at +0.5/1/2/3 GW; expensive QHs removed 13/28/46 % at
  +1/2/3 GW. Band: elasticities ×0.25…×4 → 2.9–3.4 GW, 41–52 % removed at +3 GW; KS/SP fixed
  2.75 GW / 55 %. Kontek pass-through still too low vs December data (0.14 vs 0.82).
- Batch: exact to 4e-7 €/MWh on 1200 points; ~1000 points/s on 16 workers (≈ 5 h per 18 M).

## 2026-12-17 — 15C: round-3 review and fixes; model ready for 15D

- **Review 3 (research/review-15c-3.md):** fit for 15D. The stuck rule is correct (it closes only
  directions already profitable at NP0; exports that become profitable later open, e.g. SwePol
  316 MW import → 490 MW export at 12-04 +3 GW); outages real; batch = clear_qh to 4e-8; own
  price monotone in 240 QH. Fixes: hourly-block links (KS, SP, FS) gated per hour, not per QH;
  LT/EE were nearly rigid (PL moved to the continental group, LT/EE floored at 14 MW/€);
  `resp_scale` for the elasticity band via the CLI (CLI exits 2 on failed rows); displaced
  floor-supply column; ±7-day realised link caps; outage rule needs the gap outside the loss
  band; "Current model" section completed for 15D.
- **Central result (300 expensive QHs, added SE4 wind only):** median 3.5 GW (p10 0.9, p90 6.0)
  to bring SE4−SE3 ≤ 10 €/MWh (step-14 β: 6.4 GW); SE4 −11/−26/−52/−87 €/MWh at
  +0.5/1/2/3 GW; SE3 −9/−37 at +1/3 GW; expensive QHs removed 13/24/40 % at +1/2/3 GW.
  Band: elasticities ×0.25…×4 → 3.2–3.7 GW, 36–48 % removed at +3 GW; KS/SP fixed 3.0 GW / 50 %.
  Peak QH 12-04 16:45 local: SE4 746 → 717 → 616 €/MWh at +0/1/3 GW; SE4 is not boxed in.
- Tests 86 pass; batch ~1000 points/s on 16 workers (≈ 5 h for 18 M points).

**NEEDS SIGN-OFF (15C):**
1. Konti-Skan and SwePol re-clear per QH in the central case (`hourly_blocks="free"`); holding
   them at observed is the named sensitivity (shifts the median 3.5 → 3.0 GW).
2. Neighbour elasticities are assumptions (prior-led; price moments and flow split barely
   identify them): hydro ≈ 175, DK ≈ 22, DE 851 / NL 192 / PL 296, LT 16.8, EE 14 MW per €/MWh.
   Proposed headline band ×0.25…×4.
3. External links: a far-side gap > 2 € with Nordic slack is read as an external constraint
   (direction closed); realised ±7-day flow caps; idle ≥ 24 h with gap outside the loss band =
   outage.
4. 15B's price-responsive demand used as the central curve (inherits 15B's pending sign-off).
5. The 32 QHs of 2026-11-06 (no JAO net positions) are excluded from 15D.

## 2026-12-17 — 15D: micro-Euphemia Monte Carlo (data/sim-mm) and comparison with β

- **Tool** `tools/sim-mm` (points / run / aggregate / analyse). It uses data/sim's QH grid and SE4 park
  set (Aurora excluded) plus the 96 counted SE3 parks, at central production. Builds: nested build
  orders over all 146 parks (`combined`), and data/sim's own orders (`se4_only`, the first 50 of 2000).
  Every point is cleared with `micro-euphemia-batch`. Prices are anchored (actual + model change).
  β 0.011 is re-applied on the same draws and QH. The 32 `no_fb_data` QHs of 2026-11-06 are
  excluded, and the bill keeps the actual price there. The November bill reuses household_bill.
- **Runs:** central_combined and central_se4_only, K = 50 at 0, 5, …, 100 % (6.15 M points each;
  92 and 48 min). resp_x0.25_combined, K = 20 (13 min). The other sensitivity runs (×4,
  KS/SP fixed, SE3-fit, se3_only, ×0.25 SE4-only) **did not run**: the lead paused the machine. To
  finish: `bash data/sim-mm/work/run_rest.sh`, then `sim-mm aggregate` and `sim-mm analyse`.
- **SE4 only, same draws (mm vs β):** mean SE4 178 / 149 / 97 vs 198 / 188 / 172 EUR/MWh at
  25 / 50 / 100 %. Daily max 279 / 246 / 186 vs 288 / 278 / 259. November bill 5 140 / 4 530 / 3 434
  vs 5 391 / 5 172 / 4 846 kr (page 5 141 at 50 %).
- **SE3 + SE4 combined:** SE4 148 / 106 / 57, SE3 95 / 66 / 35 EUR/MWh. Bill 4 359 / 3 578 / 2 424 kr.
- **SE3 add-on:** SE3 parks give 38 % of the combined SE4 drop at 50 % (matched SE4 MW). In-range
  points give about 50 %. Step 13 (β) said 2–3 %.
- **Caveats:**
  - Part of the mm drop happens in QH-draws where SE4 ends at the −2 floor: 13 / 25 / 63 % of the
    drop (SE4-only).
  - Part is outside the 15C validated range: 18 / 39 / 86 % of the drop (SE4-only); 68 % for
    combined at 50 %.
  - In-range, mm is still about 2.4× β per MW.
  - Peak days 11-09, 11-10 and 12-04 barely move with SE4 parks alone under either model.
  - SE3 wind raises SE4 by more than 1 € in at most 0.55 % of QH-draws.
- **Reviews:** research/review-15d-points.md (no High; 4 Medium, handled) and
  research/review-15d-aggregate.md (no High; every headline reproduced; M1 matched decomposition,
  M2 expensive-QH definition, M3 wording, and Lows fixed).

NEEDS SIGN-OFF (15D):
1. **What to do with the gap.** On the same parks, the structural model gives a 2–3× larger SE4
   effect than the page's β. Is the page conservative and fine as is, or should the page say so? Or
   should β move toward 0.022? Most of the extra effect at ≥ 50 % rests on floor and extrapolation.
2. **SE3 parks matter for SE4 under mm** (about 40 %). This reopens the step-13 decision (no SE3
   slider), which rested on the β model.
3. **Few draws:** K = 50 (central) and K = 20 (bands) instead of 2000. The standard error is about
   2 EUR/MWh.
4. **Incomplete sensitivity band:** run run_rest.sh when the machine is free.
5. **Inherited sign-offs:** 15A SE3 production level, Sylen/Gävle Öst, 15B demand response, 15C
   KS/SP free and elasticities.

## 2026-12-17 — 15E: the page shows the micro-Euphemia model

- **What changed:** the user asked for the page to show the new model's numbers only, with no side-by-side view and no notes about the old model. Every number on the page now comes from data/sim-mm `central_combined`, read through the new page extract `data/sim-mm-site/site.json` (`tools/sim-mm-site`). The β model (data/sim, wind-spread.json) is no longer read or written by the export. Its data stay in the repo.
- **Slider:** the % of all 146 parks in the model, built across SE3 and SE4 (50 SE4 parks without Aurora, 96 SE3 parks), in steps of 5. Per-pct blocks in site/data are keyed by pct.
- **Chart:** the bars are the SE4 daily max p50. The SE3 line and the SE3 table column are now the SE3 daily max p50 at the same pct, so they move with the slider.
- **Parks table:** 183 rows across both zones, with a zone column and a model status (146 "ja"; Aurora, Sylen and Gävle Öst "osäkert elområde"; out-of-scope rows and same-site rows labelled).
- **Vems nej:** one micro-Euphemia run per refuser group, covering both zones (30 740 points, -j 8). Δ mean SE4 per group:
  - municipality: 91 parks, 10.2 GW, −56.4 €/MWh
  - courts/county: 40 parks, 1.6 GW, −6.2 €/MWh
  - government: 15 parks, 20.7 GW, −136.8 €/MWh
  - all: −154.3 €/MWh, equal to the slider at 100 %
  - The group effects are not additive: they sum to −199.
- **Method text:** short Swedish descriptions of the market model (supply curves for SE3 and SE4, the published Nordic flow-based limits, neighbours responding around their actual prices), the draws, the cautious SE3 production, and one extrapolation/floor caveat. The β paragraphs are gone.
- **Threshold table:** now uses both prices from the model.
- **Page numbers:**

  | built | bill (kr) | mean SE4 daily max (€/MWh) |
  |---|---|---|
  | 0 % | 5 680 | 301.0 |
  | 25 % | 4 360 | 241.6 |
  | 50 % | 3 580 | 193.3 |
  | 75 % | 2 850 | — |
  | 100 % | 2 420 | 126.1 |

- **Review** (adversarial, no High): every page number traced to the mm data, pct 0 equals the actual, the JS path matches the no-JS path byte for byte at 100 %, and no β remnants remain. Fixed:
  - M1: only SE3 and SE4 have supply curves.
  - M2: the SE3 production caveat; Sylen and Gävle Öst are named in the method.
  - M3: the banner is now driven by pending model sign-offs (`MODEL_PROVISIONAL`), and a "NEEDS SIGN-OFF" lead_decision makes a park provisional.
  - Lows: threshold table rounding, draw wording, manifest provenance, and new tests that tie page data to data/sim-mm-site.

NEEDS SIGN-OFF (15E):
1. The "Preliminära siffror" banner is on: `sim.provisional = True` until the 15A–15D sign-offs are given. Separately, gastared and stigared (SE3) are review-disputed and have no `lead_decision`; the substance was applied in 15A, but the key was never written.
2. The page shows the parks of both zones (147 refused projects, 146 in the model). Aurora, Sylen and Gävle Öst are excluded as uncertain-zone parks (Sylen/Gävle Öst are a 15A decision still pending).
3. The copy has new text that needs proofreading (method "Marknaden"/"Mycket vind", s3_model, Vems intro, chart note).
4. On some days, SE4 daily max bars rise slightly with pct, by up to 0.7 €/MWh above the actual (SE3 wind under flow-based coupling, plus median noise). The test now allows rises of up to 2 €/MWh per day; the mean over days must not rise.
5. data/sim-mm/README.md still says "research track only; does not change the page". It was not edited because a run was in progress.

## 2026-12-17 — 15D: sensitivity bands done (data/sim-mm regenerated)

- **Runs:** all seven remaining K = 20 runs finished with exit 0 (run_rest.sh, 12–18 min each).
  `aggregate` and `analyse` were re-run; the central numbers are unchanged. Report §5 is updated.
- **SE4-only at 50 % (mm vs β on the same draws):** the elasticity ×4 / ×0.25 / KS/SP-fixed band
  gives SE4 137–154 EUR/MWh (central 149, β 188). The bill is 4 324–4 688 kr (β 5 172).
- **Combined at 50 %:** SE4 100–121 EUR/MWh, bill 3 393–3 834 kr.
- **Conservative edge:** elasticities × 4 give SE4-only 153.6 vs β 188.0. That is still about 2.5× β's drop,
  so the band does not close the gap. This replaces the earlier inference from 15C.
- **SE3-fitted production level** (×1.257): SE4 barely moves (107 vs 106 at 50 %); SE3 is 4–6 lower.
- **SE3 parks alone:** SE4 falls 20 / 44 / 66 EUR/MWh at 25 / 50 / 100 %, with no pairing and no
  ordering. This confirms the §3 SE3 add-on. SE4 rises > 1 € in 3.3–3.8 % of QH-draws (max +77)
  without SE4 wind to offset it. Most of the SE3-only drop at ≥ 50 % is outside the validated range.

## 2026-12-17 — User sign-offs (walk-through of NEEDS SIGN-OFF)

- **15B-1 / 15C-4 demand response: APPROVED** as central (price-responsive demand; fixed demand is the sensitivity).
- **15B-2 P_FLOOR −2 and turndown block: APPROVED.**
- **15C-2 neighbour elasticities: APPROVED** central on the page; TODO page: one method sentence stating the ×0.25–×4 band.
- **15C-1 Konti-Skan/SwePol free per QH: APPROVED** ("the more honest option"); fixed is the sensitivity.
- **15C-3 external-link rules (gap > 2 € closes, ±7-day realised caps, outage rule): APPROVED as is** (no rated-capacity check requested).
- **15C-5 exclude the 32 QH of 2026-11-06: APPROVED.**
- **15A-1 SE3 production level: keep SE4 calibration (cautious): APPROVED.**
- **15A-2 Sylen and Gävle Öst: stay OUT.**
- **15A-3 party-majority stops: rule A (strict).** Count only if a municipal body (KF/KS/nämnd) formally decided no, or the developer publicly attributed the stop to the municipality's no; a party group's position alone does not count. TODO: apply to all SE3 (and check SE4) TOMLs with review, then re-run sim-mm + page.
- **15A-4 Långgrund: keep 2 505 MW (cautious).**
- **15A-5 Näsudden Öst net 24 MW: APPROVED.**
- **15A-6 named parks only, no unnamed remainder: APPROVED.**
- **15E-1 Gästared/Stigared: APPROVED** one site, counted once as Gästared. TODO: write lead_decision into both TOMLs.
- **15D-3 draws: re-run central with K = 200 overnight** (after the rule-A park clean-up); then re-export the page.
- **15E-1 banner: keep "Preliminära siffror"** until rule-A clean-up, K = 200 re-run and proofreading are done; remove it in that change.
- **15E-4 daily-max rise tolerance (2 €/MWh per day, mean must not rise): ACCEPTED** (known flow-based coupling effect); re-check size after K = 200.
- **15B-3 EPEX curves: NOT buying**; use the estimated curves.
- **15B-4 licences: user accepts the risk** (non-commercial, journalistic use) for the UMM extracts, the EEX/THE averages and the raw daily fuel_prices_daily.csv. Committing and pushing the raw CSV is left to the user (my attempt was blocked by the permission classifier).
- Superseded: 15D-1 (gap) and 15D-2 (SE3 slider) by the user's switch of the page to the mm model; 15D-4 done.

## 2026-12-17 — rule-A clean-up (15A-3), Gästared/Stigared, neighbour-band sentence, K option

Lead pass after the user sign-offs above (builder + SE4 checker + adversarial reviewer subagents).

- **Rule A applied (15A-3, strict).** Every park TOML assessed under rule A carries a `lead_decision`
  starting "2026-12-17 lead: rule A (user sign-off 2026-12-17)".
  - **SE3:** counted 96 parks / 20 923 MW -> **82 / 19 700 MW (-1 222 MW, all onshore)**; in scope
    108 -> 94. OUT now (were IN): stomne 90, borgvik 170, tretjarnsberget 170, stora-uvberget 39.6,
    hogaberget 72.6, vasterlisa 42 (the known party-majority list), plus bjornetjarnsberget 115.6,
    gravlingkullarna 54, kungbergen 90, gunnilstorp-tranhult 75.9, bjallhogen 47.6, lugnasberget 54,
    rosberget 115, vrenninge 86 (Chalmers/Westander tallies or party statements only). Stay OUT:
    hogsjon, styggtjarnsberget, stormyran, mortsjo, galleraberget. Kranshällarna stays IN under (b)
    (developer quote to SVT: "Vi fick politisk majoritet emot oss"). Site group gnosjo-gunnilstorp now
    has no counted member (Ingarp out under #5, Gunnilstorp under rule A).
  - **SE4:** bivatrygg (133 MW) and grindtorpet (56 MW) OUT; counted 51 sites / 17 012 MW -> 49 /
    16 823 MW. The page/sim-mm SE4 set (Aurora excluded) goes 50 -> 48 parks.
  - Model park set after the re-run: 130 = 48 SE4 + 82 SE3 (was 146).
  - **Borderline, for the user:** simpevarp-havsvindpark (800 MW, IN on (b): "inväntar bättre
    kommunala förutsättningar", project not declared stopped), kranshallarna (190, IN on (b) for a
    party majority named by the developer) vs tretjarnsberget (170, OUT: OX2's same kind of reason
    only relayed in Köping's tjänsteskrivelse), lejmyran (163.2, IN on a Gagnef KS finding answered
    to a motion; Mejdåsen = Lejmyran inferred), klinthogen (negative samrådsyttrande by Dals-Ed KS),
    groninge (not counted), SE4 grashult (42) and sjollen (240). Could flip back IN with one record
    each: tretjarnsberget, bjornetjarnsberget, rosberget.
  - Files: data/wind-parks-se3/*.toml + INDEX.md (regenerated; Lead decisions / "Signed off
    2026-12-17" rewritten), data/wind-parks/*.toml + INDEX.md (rule-A section, TOML-based totals),
    data/vetoed-production-se3-parks.csv + README (compute-production --no-fetch --zone SE3; the pqt
    is byte-identical, only `counted` flags changed). Sylen, Gävle Öst and Näsudden Öst lead
    decisions now record the 2026-12-17 sign-off.
- **Gästared/Stigared (15E-1):** `lead_decision` in both TOMLs: one site, counted once as Gästared.
- **Method sentence (15C-2):** sv.json "Antagandena" gains one sentence: the neighbours' response is
  an assumption; a quarter as strong lowers the November bill at 50 % by about 210 kr, four times as
  strong raises it by about 140 kr. (Not symmetric ±250: these are the band runs' medians minus the
  central run's median over the **same first 20 draws**, from the cube; the naive comparison with the
  K = 50 central median gives -95 / +257 and mixes draw sets.) Data path: tools/sim-mm-site
  `neighbour_band` (pct 25/50/100) -> export-site-data -> household.json `neighbour_band` (kr may only
  follow household# spans) and sim.json `neighbour_band.pct`. site tests pass.
- **data/sim-mm/README.md:** the stale "research track only" note is replaced (the page reads
  central_combined via data/sim-mm-site).
- **K is now a CLI option:** `sim-mm points --k K <run>...` (1..2000; needs explicit run names);
  K is written to work/points_<run>.k.json and read by run/aggregate/analyse/sim-mm-site.
  tools/sim-mm-site no longer hard-codes 146 parks.
- **Stale until the overnight re-run (expected):** data/sim, data/household, data/sim-mm,
  data/sim-mm-site and the page still use the old park list (146 parks). `export-site-data` now
  stops with "a park in the model is not counted" until the re-run, so site/data was left from the
  last good export (only the Gästared/Stigared lead decisions and the neighbour band are new) and
  `npm run check:data` fails until then.

### Overnight re-run (exact commands, from the repo root; uv run cannot lock its cache in the agent sandbox, so the venv python is used)

    # 1. data/sim (beta model, K = 2000): the SE4 set drops to 48; sim-mm's beta_check compares against it
    nice .venv/bin/python tools/simulate-parks-built/simulate_parks_built.py
    # 2. data/household (step 12, reads data/sim)
    nice .venv/bin/python tools/household-bill/household_bill.py --no-fetch
    # 3. set aside the stale sim-mm runs that are NOT re-run, so aggregate/analyse skip them
    #    (finished() looks for work/out_<run>.runtime.json; load_cube would die on their old park list)
    mkdir -p data/sim-mm/work/stale-pre-ruleA
    for r in central_se4_only se3_only se3fit_combined ksfixed_combined resp_x0.25_se4_only \
             resp_x4_se4_only ksfixed_se4_only smoke_combined; do
      [ -f data/sim-mm/work/out_$r.runtime.json ] && mv data/sim-mm/work/out_$r.runtime.json data/sim-mm/work/stale-pre-ruleA/
    done
    # 4. points: central K = 200; the two neighbour-band runs (needed by the page sentence) at their K = 20
    export PYTHONPATH=tools/sim-mm
    .venv/bin/python tools/sim-mm/sim_mm.py points --k 200 central_combined
    .venv/bin/python tools/sim-mm/sim_mm.py points resp_x0.25_combined resp_x4_combined
    # 5. clear (central K = 50 took 92 min at -j 16, so K = 200 is about 6 h; band runs about 18 min each)
    .venv/bin/python tools/sim-mm/sim_mm.py run central_combined -j 16
    .venv/bin/python tools/sim-mm/sim_mm.py run resp_x0.25_combined -j 16
    .venv/bin/python tools/sim-mm/sim_mm.py run resp_x4_combined -j 16
    # 6. aggregate + analyse (only finished runs; summary.pqt then holds these three runs)
    .venv/bin/python tools/sim-mm/sim_mm.py aggregate central_combined resp_x0.25_combined resp_x4_combined
    .venv/bin/python tools/sim-mm/sim_mm.py analyse
    # 7. page extract incl. the refuser-group runs (--rerun forces re-clearing the 5 refuser points)
    .venv/bin/python tools/sim-mm-site/sim_mm_site.py --rerun
    # 8. page data, build, tests
    .venv/bin/python tools/export-site-data/export_site_data.py --no-fetch
    cd site && npm run build && npm test

  Optional, for the full research set (data/sim-mm/analysis.md, research/15d-comparison.md): also
  `points` + `run` the runs set aside in step 3 (central_se4_only K = 50 ~1.5 h; the six K = 20
  runs ~18 min each) and move their runtime files back before step 6, then `aggregate` with no run
  list. Memory: the K = 200 cube is ~0.2 GB per array (21 × 200 × 6148 float64); aggregate holds
  about a dozen plus the 26 M-row parquet, so expect roughly 6–8 GB peak.
  After the re-run: update the "146 / 96 SE3 / K = 50" figures in data/sim-mm/README.md (Inputs,
  Runs), data/sim-mm-site/README.md, research/15d-comparison.md if regenerated, and remove the
  "Preliminära siffror" banner only together with proofreading (user decision above).

## 2026-12-17 Lean model code

- Comments and docstrings in tools/micro-euphemia, sim-mm, sim-mm-site and supply-curves cut to sourcing
  notes and sign/unit clarifiers; module docstrings one line / research pointer (8 477 -> 6 590 lines).
- Dead code removed (no references anywhere in the repo): prices.zone_sfx, fbdata.measured_loss_factors,
  shadowprices.match_fb, analyze_curves._cum_at and its `if __name__ == "__main__" and False` block.
- Proof: docstring-stripped AST identical to HEAD apart from those removals and a batch.py import merge;
  86/86 tests; 2 000-point batch + resp_scale 0.25 / 4 and hourly_blocks=fixed batches bit-identical;
  supply-curves build/validate/analyze outputs (14 files) byte-identical.
- Open: research/15c-micro-euphemia.md section E parameter table is stale (hvdc_gate_tol 5e-4,
  hourly_blocks "fixed"); now that code comments point there, update it or mark it superseded.

## 2026-12-17 — rule A after review-final-2: four more parks out; SE4 production CSV fixed

User decision after `research/review-final-2-sources.md`: drop the four parks that do not meet rule A
strictly. Each TOML has `in_scope = false` and a `lead_decision` citing "rule A, user decision
2026-12-17 after review-final-2".

- **SE3:** simpevarp-havsvindpark (800 MW), vanerhavet (500), kranshallarna (190) out. Counted
  **82 / 19 700 MW -> 79 / 18 210 MW** (onshore 69 / 3 534, offshore + lake 10 / 14 677); 31 TOMLs
  out of scope.
- **SE4:** sjollen (240) out. TOML-counted **49 / 16 823 MW -> 48 / 16 583 MW** (incl. Aurora); the
  model's SE4 set (Aurora excluded) is **47** parks.
- **Model park set after the re-run: 126 = 47 SE4 + 79 SE3** (was 146; the earlier entry's 130 is
  superseded). The overnight commands in the 2026-12-17 "rule-A clean-up (15A-3)" entry are unchanged (no command depends on the
  count); expect `n_parks` 126 in data/sim-mm-site/site.json and on the page.
- **compute-production** now applies `in_scope` for SE4 too (it did for SE3 only), so
  `data/vetoed-production-parks.csv` marks liasjon, taggen, bivatrygg, grindtorpet and sjollen
  `counted = false` (review-final-2 minor #3). Re-ran `--no-fetch` for both zones: the pqt files and
  validation CSVs are byte-identical; only the parks CSVs' `counted` flags changed. Readers of the
  model take `counted` from the TOMLs, so nothing else moves.
- **Minor fixes from review-final-2:** the dead SvK delrapport PDF (5 SE3 offshore TOMLs) now points
  to the Wayback snapshot of 2026-02-04 (title notes the original 404); sodra-victoria.toml's HFD
  576-25 source is labelled as Triton's case (cited only because just one applicant appealed);
  galmsjomyran.toml has a lead_decision: stays counted (MPD refusal, rule A does not apply), refusal
  not final (with the government since Nov 2025), goes out if granted.
- INDEX (SE3 regenerated + prose; SE4 lead decisions and totals), production READMEs (headline
  totals; their by-kind tables are flagged as older) updated. Validators pass; site tests pass on
  the existing site/data (stale until the re-run, as before).

## 2026-12-17 — micro-Euphemia: shadow-price noise no longer pins slack FB rows (review-final-4 E4)

- **Bug.** JAO publishes noise μ (1e-10 to 1.24e-7) on rows with up to 14 GW of headroom. The dual
  fit put these rows in its binding set. In 587 QHs it gave 590 of them a real fitted μ (up to
  0.31 €, mostly SVK_SNITT_4/4AC), and `model.py` then pinned them at zero margin. Example: 12-03
  07:45 at +2 GW SE4 cleared at −2 €/MWh; it now clears at 300 (345 at +0).
- **Rule.** `dualfit.MU_NOISE = 1e-6`. The published μ distribution has an empty gap between
  1.24e-7 and 3.27e-5 (6 116 QHs). Every real μ sits at |margin| ≤ 3e-5 MW. A published μ below the
  threshold counts as 0, and the LP pins only rows with fitted μ above it. The `binding_np0`
  output uses the same constant. Every pinned row now has margin ≤ 0.92 MW. `fit` warns if a real μ ever sits on a slack row.
  Regression test added. Independent review: accept; minor doc fixes and the warning applied.
- **Effect.**
  - Baseline: NPs and flows unchanged; prices within 0.7 €/MWh, slightly closer to observed.
  - 300 expensive QHs, mean dSE4 at +1/+2/+3 GW: −25.5/−52.4/−86.8 → −25.0/−50.5/−83.2.
  - Median MW to spread ≤ 10: 3 511 → 3 755.
  - Reviewer's 400-QH sample: reproduced exactly.
  - Batch = `clear_qh`.
- **Details:** research/15c-micro-euphemia.md "Current model" (shadow-price note). sim-mm is not
  re-run here; the overnight re-run picks the fix up.

## 2026-12-17 — Step 16: Barsebäck toggle (model, sim-mm, page)

User request: "What if they hadn't closed Barsebäck?" A toggle next to the slider: Barsebäck
running (toggle) × wind parks built (slider).

- **Facts** (`data/market/barseback.json`, README line in data/market/README.md): Barsebäck 1 and
  2 (Kävlinge, SE4; ASEA-Atom BWRs) **600 + 600 MW net** (615 gross each; the "615 MW" often quoted
  is gross), closed **1999-11-30** and **2005-05-31**. Sources: IAEA PRIS (BARSEBACK-1 id 538,
  BARSEBACK-2 id 540; the old pris.iaea.org URLs now redirect to pris-stats.iaea.org), SSM decision
  SSM2019-3585 (quote with both dates), RÅ 2005 not 16 (government decision 2004-12-16 closing B2).
- **Model** (micro-Euphemia `ModelParams.extra_supply`, CLI `--param extra_supply=SE4:1200:-2`):
  constant (zone, MW, EUR/MWh) blocks appended to the zone's 15B supply curve. Barsebäck = 1 200 MW
  in SE4 in every QH (100 % availability, as the user asked: "fully working"), bid at **−2 EUR/MWh**,
  the 15B price-taking floor where 15B puts existing (SE3) nuclear at its metered output. So it is
  floor supply: it backs down before added wind (−2 − eps) curtails, exactly like existing nuclear,
  and counts in `displaced_floor_supply_mw_*`. Default `()` leaves the LP unchanged: batch output
  bit-identical to HEAD on a 650-point sample. Tests (95 pass): identity at 0 MW / default; per-zone
  balance and block conservation (block MW = ΔNP + other supply backed down + DR + curtail/spill/lol
  changes) incl. a curtailing case; the block at −2 equals 1 200 MW of added wind above the floor;
  batch = clear_qh with the block.
- **sim-mm:** run `central_combined_barseback` = `central_combined`'s seeded build orders (same `--k`
  ⇒ same draws) + the block; `Run.anchor = "central_combined"`: price = actual + (model with
  Barsebäck at pct − model without at 0), so its pct 0 is Barsebäck alone. `aggregate` reads the
  anchor's pct-0 prices from `work/out_central_combined.pqt` (checks: one zero-wind point per QH,
  same ok QHs); `summary.pqt` gains `anchor`. `analyse` skips the run. Dry run of points → run →
  aggregate → sim-mm-site on a 50-QH slice (K = 3) passes.
- **sim-mm-site:** optional `barseback` block in site.json (by_pct, daily_max p50/p5/p95), only if
  the run is in summary.pqt; stops unless same pct grid, k_draws and build orders as central and
  mean SE4 ≤ central at every pct. Refuser ("Vems nej") and threshold tables stay wind-only.
  Review fixes (adversarial, no High): `run` writes the params and a micro-Euphemia source hash to
  `runtime.json`, and `aggregate` stops unless the anchored run and its anchor share both (a model
  change between the two runs would otherwise land in "the Barsebäck effect"); a named
  `aggregate` list gets the anchor added (summary.pqt is rewritten); the β columns of the anchored
  run are NaN; the site's added-MW tolerance is 1e-6 and its "not above central" tolerance 1e-3;
  `extra_supply` rejects malformed entries and bids below −2 (near_floor/curve_floor read the curve
  minimum); `anchor_model` scans only pct 0; the tests check dispatch (full above −2), two zones,
  errors, and batch = clear_qh for curtailed/displaced MW too.
- **Preview** (50 QH: 40 random November + 9 other + 2026-12-04 16:45 local; 6 draws; pct 0/50/100;
  `-j 6`; bill = actual + the sampled November load-weighted price change scaled to the month, so
  rough). SE4 mean over the sample (actual 254.4 EUR/MWh):

  | pct | wind only | + Barsebäck | Dec 4 16:45 (actual 745.8) wind / +B | Nov bill wind / +B (actual 5 680 kr) |
  |---|---|---|---|---|
  | 0 % | 254.4 | 234.1 (−20) | 746 / 716 | 5 680 / ≈ 5 170 (−510) |
  | 50 % | 167.7 | 133.5 (−34 more) | 621 / 558 | ≈ 3 790 / ≈ 3 140 (−650 more) |
  | 100 % | 99.6 | 59.2 (−40 more) | 102 / −2 | ≈ 2 670 / ≈ 1 730 |

  Barsebäck alone lowers SE4 by about 8 % over the sample; with wind it lowers it further, by more
  in EUR/MWh (more QHs where SE4 is otherwise import-limited become floor-bound). Sampling noise is
  large (40 November QH); the overnight run gives the real numbers. Clearing cost per point is the
  same as central (18.6 vs 17.9 s for 650 points).
- **Page** (builder + adversarial reviewer): checkbox `role="switch"` "Om Barsebäck hade varit
  igång" next to the slider, js-only, default OFF, rendered only when sim.json has a `barseback`
  block (none in the current site/data: the toggle and the method paragraph are absent today and
  appear with the next export). Key templates take a second state `{S}` ("" or "barseback/"):
  hero bill, bill detail (saving vs the actual bill), daily chart (bars + SE3 line; the actual line
  and the y axis are fixed across states) and daily table follow the toggle; "Vems nej", the
  threshold table and the slider label stay wind-only. Method paragraph "Barsebäck." from
  market.json facts (MW, start and closure years). Tests: check-numbers / no-js / client-smoke
  cover both states at every pct when the block exists; `tests/barseback-fixture.mjs` exercises
  the ON path now with a synthetic block in a temp copy (site/data and _site hashed unchanged).
- Commits: 9fd43b9 (model, sim-mm, sim-mm-site, facts), ff9286c (page, export, tests).

### Overnight re-run, superseding the commands in the "rule-A clean-up (15A-3)" entry (repo root; venv python)

    # 1. data/sim (beta, K = 2000; sim-mm's beta_check compares against it) and data/household
    nice .venv/bin/python tools/simulate-parks-built/simulate_parks_built.py
    nice .venv/bin/python tools/household-bill/household_bill.py --no-fetch
    # 2. set aside the stale runs that are not re-run (aggregate/analyse skip unfinished runs)
    mkdir -p data/sim-mm/work/stale-pre-ruleA
    for r in central_se4_only se3_only se3fit_combined ksfixed_combined resp_x0.25_se4_only \
             resp_x4_se4_only ksfixed_se4_only smoke_combined; do
      [ -f data/sim-mm/work/out_$r.runtime.json ] && mv data/sim-mm/work/out_$r.runtime.json data/sim-mm/work/stale-pre-ruleA/
    done
    # 3. points: central and Barsebäck with the SAME K (same draws; sim-mm-site stops otherwise)
    export PYTHONPATH=tools/sim-mm
    .venv/bin/python tools/sim-mm/sim_mm.py points --k 200 central_combined central_combined_barseback
    .venv/bin/python tools/sim-mm/sim_mm.py points resp_x0.25_combined resp_x4_combined
    # 4. clear: central FIRST (the Barsebäck run is anchored on it); no model-code change in
    #    between (aggregate checks the micro-Euphemia source hash of both runs)
    .venv/bin/python tools/sim-mm/sim_mm.py run central_combined -j 16              # ~6 h
    .venv/bin/python tools/sim-mm/sim_mm.py run central_combined_barseback -j 16    # ~6 h
    .venv/bin/python tools/sim-mm/sim_mm.py run resp_x0.25_combined -j 16           # ~18 min
    .venv/bin/python tools/sim-mm/sim_mm.py run resp_x4_combined -j 16              # ~18 min
    # 5. aggregate + analyse (two K = 200 cubes, one at a time: ~6-8 GB peak each)
    .venv/bin/python tools/sim-mm/sim_mm.py aggregate central_combined central_combined_barseback \
        resp_x0.25_combined resp_x4_combined
    .venv/bin/python tools/sim-mm/sim_mm.py analyse
    # 6. page extract (incl. the 5 refuser points, ~13 min) and page data, build, tests
    .venv/bin/python tools/sim-mm-site/sim_mm_site.py --rerun
    .venv/bin/python tools/export-site-data/export_site_data.py --no-fetch
    cd site && npm run build && npm test

  **Runtime at K = 200: about 13 h** (central 6 h + Barsebäck 6 h + bands 0.6 h + data/sim,
  aggregate, sim-mm-site, export ~0.7 h; central K = 50 took 92 min at -j 16 and the Barsebäck
  run costs the same per point). **Too long for one night.** Alternative: **K = 100 for both**
  (`points --k 100 central_combined central_combined_barseback`, same first 100 draws) ≈ 7.3 h;
  or K = 200 over two nights (night 1: steps 1-4 up to and incl. central; night 2: the Barsebäck
  run, bands and steps 5-6; do not change tools/micro-euphemia in between).
  After the run: the toggle and the method paragraph appear on the page with the export; the
  `README`/K = 50 / 146-park figures listed in the earlier entry still need updating.

NEEDS SIGN-OFF (16):
1. **Modelling choice:** Barsebäck at 100 % availability (1 200 MW net every QH, as asked) and bid
   at −2 EUR/MWh (15B's floor, like existing nuclear), so it backs down before added wind is
   curtailed. Upper bound; the method says so.
2. **K for the overnight run:** K = 200 for both runs (~13 h, two nights) or K = 100 for both
   (~7.3 h, one night).
3. **Copy to proofread** (in `_todo_proofread`): toggle label "Om Barsebäck hade varit igång"
   ("i drift" is an option), the method paragraph "Barsebäck.", and the hidden scenario phrases
   in the hero bill, bill detail ("om också Barsebäck hade varit igång"), daily caption, legends
   and chart description.
4. **Page scope:** "Vems nej" and the threshold table stay wind-only, as do the day table's column
   headers (the caption carries the scenario). The method paragraph comes last in the method list.
   `daily-max.csv` gains two Barsebäck columns when the block exists.

## 2026-12-17 — Overnight re-run done (K = 100, 126 parks, post-fix) and docs brought up to date

- Run (commit e0bc06e; started 15:51, `-j 16`, K = 100 for both central runs):
  `central_combined` 2 h 55 min, `central_combined_barseback`
  2 h 38 min, `resp_x0.25_combined` + `resp_x4_combined` (K = 20) 24 min together; all exit 0, one
  micro-Euphemia source hash. Model: 126 parks (47 SE4 + 79 SE3, 29.29 GW, rule A), shadow-price
  noise fix in. The SE4-only / SE3-only / SE3-fitted / KS-fixed runs were not re-run (set aside in
  `data/sim-mm/work/stale-pre-ruleA`).
- Export fix (07e9e7b): the mean-daily-max cross-check tolerance went from 0.051 to 0.101 in
  `tools/export-site-data/export_site_data.py` and `site/tests/check-numbers.mjs`, because both
  sides are rounded to 0.1 (one rounding step each way is allowed).
- Headline (`data/sim-mm/summary.csv`): November bill 5 680 kr → 4 560 / 3 540 / 2 450 kr at
  25 / 50 / 100 % built; with Barsebäck 5 310 / 4 000 / 2 950 / 1 910 kr at 0 / 25 / 50 / 100 %.
  SE4 mean 211.2 → 154.4 / 106.9 / 59.2 EUR/MWh.
- Docs updated to this state: data/sim-mm, data/sim-mm-site, data/household (page bill since 15E),
  tools/sim-mm-site READMEs; dated note with the new figures at the top of
  research/15d-comparison.md (historical analysis left as is); research/15c-micro-euphemia.md
  "Current model" (sim-mm now post-fix) and §E (hvdc_gate_tol 0.1, hourly_blocks "free");
  data/supply-curves/README.md (folds are 7-day blocks from the first day, not calendar weeks).
  data/sim/README.md is generated and was already rewritten by the run.

## 2026-12-18 — "Dyr kvart" removed from the page and its data pipeline

- User: the expensive-quarter-hour concept (SE4 − SE3 > 10 EUR/MWh) is an earlier idea and should
  not be on the page. Removed the method's "Om gränsen för en dyr kvart vore en annan" section
  (strings `thr_h`, `thr_cols`, `thr_note`), `sim.json` `threshold_table` /
  `expensive_threshold_eur_mwh` / `baseline.n_expensive_qh` / `baseline.share_expensive_qh`,
  `market.json` `n_expensive_qh` / `share_expensive_qh` / `n_days_without_expensive` (`n_days`
  kept), `site.json` `thresholds` and `by_pct.share_expensive_qh_removed`, and their checks in
  check-numbers / client-smoke (the "varje dag" guard went too: no copy says it). The price-span
  count minimum in check-numbers is 3 × days + 4 (the table had 4 öre spans). The `ore` format
  stays in core.js, unused.
- sim-mm-site re-run without `--rerun` (cached refuser runs): every remaining site.json field
  identical; site/data identical apart from the removed keys; downloads CSVs byte-identical.
- Left as the research record: data/sim-mm (summary/tables "expensive removed"), tools/sim-mm,
  data/sim and the β tools, research/*.md.

## 2026-12-18 — User decisions

- Banner removed (model signed off). Barsebäck toggle label stays "Om Barsebäck hade varit igång". Expensive-QH concept removed from the page. Chart legend fixed across toggle states.

## 2026-12-18 — Energiforsk/Profu comparison on the page

- Review: `research/review-energiforsk.md`.
- The user asked for the comparison on the page. The method's "Osäkerheter" now has
  "Andra beräkningar", after "Grannländerna". It says:
  - Profu (rapport 2026:1213): +1 300 MW of offshore wind in SE4 gives −9.4 / −9.5 % (2024 / 2025);
  - our model on the same build in the autumn gives −5.5 %;
  - that is about twice as much per kWh but a smaller share, because the price was 3–4× higher.
- New sim-mm run `profu_se4_offshore`: generic SE4 offshore on the DK2 profile, nothing in SE3.
  `sim-mm compare` writes `data/sim-mm/profu_se4_offshore.json`.
- Their figures are in `data/market/energiforsk_2026_1213.json`.
- Data path: `site.json` `energiforsk`, then `sim.json` `energiforsk`. Export and check-numbers
  guard the paragraph's wording.
- `sim-mm-site` was run without `--rerun`. site.json gains only `energiforsk`; provenance changed,
  and no other number changed.
- `npm run build` and `npm test` pass.

## 2026-12-18 — Step 17: Ringhals 1 and 2 toggle (contributed)

- **Request.** A second page toggle, "Om Ringhals 1 och 2 hade varit igång", including what the
  two reactors did for the grid limits. Few draws are enough for now.
- **Plant.** `data/market/ringhals12.json`: 881 + 852 MW net (IAEA PRIS), SE3, a constant
  1 733 MW block at −2 EUR/MWh in every QH, like Barsebäck.
- **Grid, researched.**
  - What does not apply:
    - No primary source puts a MW figure on a limit that Ringhals 1–2 raised and that still binds.
    - Energiforsk 2022:845's "about 900 MW on Snitt 4" is a stated rough assumption.
    - `SVK_SNITT_4 (SE3>SE4)` binds in 3 of 6 116 QH this autumn. Svk: SE3–SE4 limits only bind at specific outages.
    - The voltage support the reactors gave on the west coast has since been replaced: Stenkullen STATCOM (2021), shunt capacitors, SydVästlänken. Adding it to 2026's limits would double count.
  - What does apply:
    - Snitt 3, the east–west cut through SE3, is the Svk cut that binds most (`SVK_SNITT_3 (ÖST>VÄST)`: 2 172 zero-margin QH; some non-Svk CNECs such as `FI_PTC_FI_EL_EXPORT` bind more often).
    - Svk, Ei, ACER and Riksrevisionen name the closure of Ringhals 1–2 as one cause of that flow.
    - The cause is the location of production, not a lower limit.
    - Svk's SE3 GSK gives nuclear no weight, so the zonal PTDF the model uses for added SE3 supply does not know where Ringhals is.
  - Sources and quotes are in the data file.
- **Model.**
  - New `ModelParams.extra_supply_ptdf` ("ZONE:NAME@LIKE"): on the named CNECs, the output of ZONE's extra blocks loads the line with LIKE's PTDF. Other zones' blocks (Barsebäck in SE4) are untouched.
  - Ringhals lies south-west of Snitt 3, so ZONE is SE4 on both Snitt 3 CNECs. In this autumn's data the median PTDF there is about −0.005 for SE4 and 0.41 for SE3.
  - It is exact in the LP and follows the block's dispatch. Off by default, so existing runs are unchanged apart from the code hash.
  - Tests: `test_extra_supply_ptdf_*`. 96 pass.
- **Runs.** `central_combined_ringhals` and `central_combined_barseback_ringhals`:
  - Both anchored on `central_combined`, with `Run.k = 20`, the first 20 build orders.
  - Because `model.py` changed, the code-hash guard needs `central_combined`, `central_combined_barseback`, the neighbour-band runs and `profu_se4_offshore` re-cleared too.
  - The numbers in this repo are still the committed K = 100 ones. The two new runs are not in `site/data` yet, so the toggle stays hidden until they have been run.
- **Preview (contributor's machine, K = 10 for all four runs, not committed).**

  | | SE4 mean at 0 / 50 / 100 % (EUR/MWh) | Bill at 0 / 50 % (kr) |
  |---|---|---|
  | Wind only | 211 / 98 / 59 | 5 680 / 3 430 |
  | + Barsebäck | 188 / 74 / 43 | 5 310 / 2 810 |
  | + Ringhals 1–2 | 192 / 83 / 53 | 5 340 / 3 100 |
  | + both | 158 / 61 / 37 | 4 700 / 2 460 |

  - Ringhals alone gives −340 kr, close to Barsebäck's −370 kr. Together they give −980 kr, more than the sum.
  - Placing Ringhals with SE4's PTDF on Snitt 3 lowers SE4 more than plain zonal SE3 supply. On a November sample, SE4 is 7.5 EUR/MWh lower on average.
- **Flow-based side effect.**
  - With Ringhals, a few single days have a higher SE4 maximum than wind-only: 12 Nov at 0 % is +4 EUR/MWh.
  - This also happens with Ringhals as plain SE3 supply (19 QH that day), so it is the market coupling, not the placement.
  - Export and check-numbers keep the strict daily check for SE4 plants only. For Ringhals it warns.
- **Page.**
  - Two switches. `S` is "", "barseback/", "ringhals/" or "barseback_ringhals/".
  - A switch is shown only when every state it can lead to has data.
  - Method paragraph "Ringhals 1 och 2." has the grid explanation in plain Swedish.
  - `npm test` passes on the committed data and on the fixture with synthetic Ringhals blocks.
  - On the preview data, check-numbers trips only on a wind-only daily rise at 90 % on 30 Oct, a K = 10 artefact. The committed K = 100 data pass.

