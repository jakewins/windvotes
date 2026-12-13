# Review of step 7c (site plan)

Reviewer: agent 7c-review, 2026-12-13. Scope: `research/7c-site-plan.md`, checked against
TASK.md, `research/7a-explainers.md`, `research/7b-argument-path.md`,
`research/review-5-market.md`, the step 6 code (`tools/simulate-parks-built/`, which writes
`data/sim/site.json`) and the market parquet files. I tried to find errors, not to approve.

Lead decisions applied as given:
- `share_qh_beyond_observed` comes from step 6 (`data/sim/summary.*` and `site.json`).
- The heatmap data comes from `tools/export-site-data`.
- The €10 threshold sensitivity is a static table in "Så räknade vi", not a page control.

## Verdict

**Not ready to build. Build only after the edits below, which are now applied to the plan.**

- The framework choice and the data-contract idea are sound.
- **Three blocking problems:**
  1. The hero claim is false.
  2. The `sim.json` contract does not match what step 6 actually writes.
  3. The example-day default breaks the plan's own pick rule.
- **The biggest honesty problem:** the "cautious" headline is cautious only about β. Most of
  the effect at 50–100 % built comes from extrapolating a slope measured on 0–2.5 GW out to
  5–15 GW, and the page calls that result "försiktigt räknat".
- **The biggest attention problem:** the payoff sits in section 6 of 10, behind a guess gate.
  Most readers will never reach it.

## Findings by severity

### Blocking

**B1. The hero headline "Dyrare än grannen, varje dag i höstas" is false.** I checked it
against `data/market/prices.pqt`, using Europe/Stockholm days:
- 2026-10-24 had **0** expensive QHs (mean spread €1.05).
- 2026-10-25 had 21 of 100.
- 63 of the 64 days have at least one expensive QH.

A hostile reader needs one day to discredit the page. Fix: "i 9 av 10 kvartar", taken from
`share_expensive` through `data-k`. No "every day" claim unless a data check computes it.

**B2. §2.1 calls `sim.json` a "validated copy of `data/sim/site.json`", but the shape does
not match what step 6 writes.** The table compares the actual `write_site_json` in
`simulate_parks_built.py` with the plan.

| plan §2.1 | step 6 `site.json` (actual) |
|---|---|
| `schema_version`, `generated_utc`, `period{…}` | none of these. `baseline.period_start_utc/period_end_utc/n_qh` |
| `expensive_threshold_eur_mwh` | `expensive_spread_eur_mwh` |
| `betas`, `beta_central`, `headline` | only `cautious_beta`. Rule keys are `"0.020"`, `"0.0285"`, `"0.040"`, `"binary"`, `"binary_step5"` |
| `variants.<v>.{n_parks_counted, nameplate_gw}` | `variants.<v>.{n_parks, total_gw, n_parks_at_pct, mean_gw, mean_added_mw}` |
| `baseline.{n_expensive_qh, share_expensive_qh, mean_price_se4_eur_mwh, …}` | `baseline.{n_expensive, share_expensive, mean_price_se4, mean_price_se3, mean_spread}` |
| `results.<v>.<beta>.share_expensive_qh_removed.{mean,p5,p95}` | `variants.<v>.rules.<beta>.{share_removed, share_removed_p5, share_removed_p95}` |
| `mean_added_gw` per beta | `mean_added_mw` per **variant** (beta-independent) |
| `share_qh_beyond_observed` per beta | per **variant** (beta-independent, which is correct) |
| (absent) | `observed_se4_wind_max_mw`, `provisional`, `mean_price_se4_p5/p95` |

Fix: define the site-facing `sim.json` as an **export output** with an explicit mapping from
the step 6 keys. The export hard-fails on missing source keys. Drop `binary_step5`, the
rejected method, from the site. Keep `binary` only as a cross-check number in Så räknade vi.

**B3. The example-day default does not follow the plan's own pick rule, and the rule itself
is a selection.**
- The rule is "days with Nord Pool SE4 actual wind (Dec 6–13), closest to the median daily
  mean spread". The period median is €62.6. That picks **2026-12-10** (€62.5), not
  2026-12-12 (€56.0).
- 2026-12-12 is the lead's exploration day from before any data existed (JOURNAL setup).
- Limiting the pick to 8 December days with actual wind is a selection that the page never
  needs: S2 and S5 don't depend on actual SE4 wind.
- The rule picks a typical market day, but S5's drama depends on the refused parks' wind
  that day. A windy median-spread day would still flatter us.

New rule, applied in the plan:
- Over **all** study days, compute the daily share of expensive QHs removed at 100 % built,
  using the headline variant and the cautious β (deterministic, no draws).
- Pick the day closest to the **median of that daily share**. Ties go to the day with the
  most baseline expensive QHs.
- Show the day's rank on the page: "en typisk dag: hälften av dagarna såg bättre ut, hälften
  sämre". Add a 64-dot strip of the daily shares with the chosen day highlighted, so the
  reader can see that it was not cherry-picked.
- `--example-day` overrides stay possible, but the export then writes `reason = "manual"`
  and the page says so.
- Drop `se4_wind_actual_mw` from the example-day figure. It forced the December
  restriction.

### High

**H1. The headline mostly comes from extrapolation, and "försiktigt räknat" hides that.**
- β was estimated on an SE4 wind proxy of about 0–2.5 GW. The headline variant still adds
  roughly 5 GW at 100 % built (step 4: mean 4.9 GW excluding Aurora). At the median spread
  of about €63–75, β = 0.020 needs only 3–4 GW to erase the whole spread, and the SE3
  floor then makes β nearly irrelevant.
- So at high pct the "cautious β" protects against almost nothing. The result rests on the
  linear extrapolation plus the grid being able to absorb the added power.
- Step 6's `share_qh_beyond_observed` counts QHs where the **added MW alone** exceeds
  2.5 GW. The observed range refers to the **total** SE4 wind level (proxy plus added), so
  the field understates the extrapolation.

Fixes:
- (a) Copy must say what the field measures: "tillskottet ensamt var större än den största
  vindmängd vi har sett effekten av".
- (b) Request to step 6: add a non-extrapolating rule `0.020_cap`, with
  `reduction = min(spread⁺, β·min(added, max(0, 2500 − se4_wind_proxy_mw)))`, plus a field
  `share_qh_total_beyond_observed`.
- (c) If `0.020_cap` exists, the hero shows both numbers: "{cap} % om effekten slutar där
  vi kan mäta den, {mean} % om den fortsätter lika". If not, the hero sentence must carry
  the extrapolation share inline, not only below the slider.
- (d) Use "med den lägre skattningen" in copy. Use "försiktigt räknat" only for the capped
  figure.

**H2. The S3 binned chart is confounded and shows a different relation from the β it is
captioned with.**
- Review-5 B1 bins are raw: German wind rises from about 10 GW to 38 GW across the bins.
  The ≥2250 MW bin's 55 % SE3-coupling happens when the whole region is cheap
  (review-5 note).
- An economist will say "this is German wind". The caption "≈ 3 €/MWh per 100 MW" is the
  controlled estimate and is not what the bars show.

Fixes:
- Plot the β line, with its CI band, as the claim.
- Show the raw bins as faint context, captioned "rådata – när det blåser i SE4 blåser det
  ofta i Tyskland också; linjen är skattad med hänsyn till det".
- If `calibrate-headroom` can emit partial-residual bins (spread residualised on the
  controls), use those instead. That is a small request.

**H3. Predict-then-reveal costs most readers the payoff and reads as a trick.**
- The guess sits in S6 of 10, and the hero deliberately withholds the result.
- It defaults to 0, so almost any result will feel big. A hostile reader calls that
  anchoring.
- 7a itself recommends "payoff in the first viewport" (Distill) and a 3–5 minute read.

Fix: **cut the guess from the MVP.** Put the cautious result and the slider in the hero. If
the guess is wanted later (v2), make it an optional "Gissa först" link in the hero that
never hides the number from people who skip it.

**H4. Ten sections are too many for the audience.** The minimum page and the time-to-payoff
estimate are below. Old S2 (class bar), S5 (production day) and S7 (assumptions) merge into
other sections or collapse.

**H5. The "spann {p5}–{p95}" reads as the uncertainty, but it is only the variance of which
parks were drawn.**
- Draws are by count, and a few offshore parks dominate the GW.
- At "50 %" the built GW differs a lot between draws (`counted_gw_p5/p95`).

Fixes:
- The reactive sentence states "{n} av {N} parker, i snitt {gw} GW" (`n_parks_at_pct`,
  `mean_gw`).
- Label the band "beroende på vilka parker som byggts".
- Show the β alternatives as a separate line: "med den centrala skattningen: {x} %".

**H6. Isomorphic SVG with `viewBox` and `width: 100%` makes chart text unreadable on
phones.** A 720-unit-wide chart drawn at 328 px scales 12 px labels down to about 5 px.

Fixes:
- Chart functions take `width`.
- The build prerenders at 360 (mobile-first). The client re-renders at the container
  width on load and on resize (ResizeObserver, debounced).
- Without JS, the figure keeps `max-width: 540px`.

**H7. The CI freshness check cannot run as specified.**
- `data/raw/` is gitignored, so the basemap inputs (Natural Earth, kommun polygons) are
  absent in CI.
- Whether `data/sim/pct_*.pqt` (101 files) will be committed is undecided.
- Re-running the export in CI also requires bit-identical shapely and polars output.

Fixes:
- `basemap.svg` is generated by a separate `--basemap` step and committed. CI never
  regenerates it.
- CI checks `site/data/manifest.json`: every listed input that is committed must have the
  recorded sha256, and the recorded git commit must be an ancestor.
- The full `export → git diff --exit-code` runs locally (`npm run check:data`). It is not a
  deploy gate.

### Medium

**M1. The class bar copy adds up to 103 %.**
- "kontinenten 28 % · mittemellan 72 % · SE3 3 %" counts `both_equal` (2.9 %) twice.
- "Kontinenten" is not defined: is it DK2, DE, LT or PL, and with what tolerance?

Fix:
- Drop the bar (attention budget) and keep one sentence: "Bara i {continent_only+both} av
  kvartarna hade SE4 samma pris som Danmark, Tyskland eller Litauen".
- The `market.json` key names the definition (`coupled_to_continent`, step 5 README: PL
  excluded).

**M2. The heatmap spec mixes time conventions and doesn't match the expensive definition.**
- "CET local hours" and "hour 02 averages 8 QHs on the DST day" contradict each other.
  Only Europe/Stockholm local time repeats an hour, and Oct 12–24 is CEST.
- Fix the time zone: use Europe/Stockholm local clock time and label it "svensk tid".
- Classes 0 (≤0) and 1 (0–10) are both "not expensive", and their colours (#F2F2F2 and
  #FDE4D0) are indistinguishable at 4 px. Merge them: ≤10, 10–50, 50–100, >100.
- Cells are hourly means, while "expensive" is a per-QH test. Caption it "timmedel".
- Hatched 4-px rows for the missing days are unreadable. Start the heatmap at the first
  day with data and state the range in the caption.

**M3. The strip recolouring formula is wrong for partly expensive hours.**
- The plan's formula, "Removed = baseline expensive × (1 − digit/9)", treats every
  baseline-expensive hour as fully expensive.
- Fix: also export the pct = 0 string, d₀, which is exactly the baseline share of each
  hour's QHs that are expensive.
- Each cell then draws `--se4` at d_p/9, `--wind` at (d₀ − d_p)/9 and `--muted` for the
  rest, as a stacked mini-bar or mixed fill.

**M4. Map data licence.**
- electricitymaps-contrib is **AGPL-3.0** (checked through the GitHub API on 2026-12-13),
  and its zone geometries have mixed provenance. Do not copy them.
- Natural Earth (public domain) is fine for land and län.
- For the SE4 outline: union kommun polygons from **Lantmäteriet's open data**
  (administrative boundaries, published as CC0; record the licence and URL at download in
  `tools/export-site-data/README.md`).
- The SE4 border cuts through some kommuner (2a: Gislaved, Gnosjö, Sävsjö, Vetlanda). List
  them in `se4_kommuner.csv` with `split = true`, and draw the border as a dashed
  "ungefärlig" line.
- Fallback if that licence check fails: no SE4 polygon at all. Use Natural Earth län
  outlines plus the label "SE4 (ungefär Skåne, Blekinge, Kronoberg, södra Halland, Kalmar
  och Jönköping)".
- Park membership comes from VBK `ELID`, not the polygon, so a dot can fall just outside
  the drawn line. Caption it.

**M5. The map interaction does not scale to 53 parks.**
- 53 focusable `<a>` circles make 53 tab stops before the table.
- Circles in the Skåne cluster are far below 44 px, so tapping misses.

Fixes:
- The SVG circles are pointer-only (`aria-hidden`, not focusable). Tap selects the nearest
  park within 22 px.
- The table is the keyboard and screen-reader interface. Selecting a row highlights its
  dot.
- The table shows 10 rows, followed by a "Visa alla {n}" button.

**M6. Slider ARIA.**
- Setting `aria-valuetext` to the whole reactive sentence means screen readers read about
  40 words on every arrow press.
- Fix: `aria-valuetext="{pct} % – {n} av {N} parker"`.
- The result sentence goes in an `aria-live="polite"` region, updated 400 ms after input
  stops.

**M7. The threshold sensitivity table has no data source.** It is static, per the lead.

Fixes:
- Ask step 6 to add `--thresholds 5,10,20`, which writes the summary rows for pct 50 and
  100 at the cautious β and headline variant.
- Fallback: the export imports `reduction()` from `simulate_parks_built`, so there is no
  re-implementation, and computes pct = 100 only. That case is deterministic and needs no
  draws.
- Columns: threshold, baseline share expensive, removed at 50 % (if available), removed at
  100 %.

**M8. Nord Pool redistribution.** `downloads/example-day.csv` and the example-day JSON are
raw Nord Pool prices, which is redistribution, not a derived figure. This blocks deploy, not
the build.

Fix: until the terms are cleared, downloads hold only derived aggregates. Raw prices are
linked to the source, not re-hosted. Note that the step 5 review showed energy-charts
matches Nord Pool exactly. Check whether that source, or ENTSO-E Transparency, has a
clearer reuse licence.

**M9. Missing objections.**
- "SE4 hade inte kunnat ta emot 5–10 GW extra" (grid connection, local network,
  curtailment). This is the honest twin of H1. Answer it by conceding that we assume the
  grid and the markets absorb it, and that this is what the capped figure is for.
- "Det är ett samband, inte ett experiment". β is a regression with controls, and DK2 wind
  is not controlled (review-5 caveat, direction of bias unknown).

**M10. "I höstas" vs the data period.** The data runs 2026-10-12 → 2026-12-14. The copy
must state the dates with `data-k`. If Oct 1–11 is backfilled, the strings update
automatically.

**M11. Two "observed" constants.** `wind-spread.json` `observed_p99_mw: 2432` and step 6's
`observed_se4_wind_max_mw: 2500`. Use one: step 6's value, read through the export.

**M12. Mechanism wording.**
- Review-5 B4: the binding constraints are SE3-internal and Småland CNECs. `SVK_SNITT_4`
  never binds.
- "Ledningarna norrifrån är fulla" is acceptable as a lay summary. "Kabeln mellan SE3 och
  SE4 är full" is not.
- S1's "skillnaden uppstår här" becomes "skillnaden uppstår i elnätet i södra Sverige".

### Low

- **L1.** `Intl.NumberFormat('sv')` emits U+00A0 before "%" and U+2212 for minus signs.
  `check-numbers` must normalise both, or every Swedish negative number will "mismatch".
- **L2.** `toml_url` has `<owner>`. Put `repo_url` and `path_prefix` in one config read
  by both the export and Eleventy.
- **L3.** The dark heat ramp says only "reversed lightness". Give the hex values, and
  check 3:1 contrast between adjacent classes on #1B1B1B.
- **L4.** The example day is computed at 100 % built while the slider defaults to 50 %.
  Label it "om alla (utom de två osäkra) byggts".
- **L5.** The hero "{gw} GW stoppade" must use the same variant as the headline result
  (`excl_uncertain_zone`), with "{gw_all} GW om man räknar med de två osäkra" in S3.
- **L6.** The big number is rounded to 5 % while p5/p95 are unrounded. Round every number
  in the slider block to the nearest 5 %, with the same formatter.
- **L7.** Add `<link rel="alternate" hreflang>` for sv and en, and set `lang` on the
  language toggle link text.
- **L8.** The last 1–2 days of weather are day-ahead forecasts (step 3). Mention this in
  Så räknade vi.
- **L9.** Build scope. One agent pass for export + 5 charts + map + i18n + tests + CI is
  ambitious. Split 7d into 7d-1 (export, hero/slider, band chart, parks table, no-JS,
  tests) and 7d-2 (heatmap with strip, bins, map, example day, en, CI). 7d-1 alone is a
  shippable page.

## Minimum viable page and time to payoff

Open by default (about 600 words of prose):

0. **Hero = result.**
   - H1: "Dyrare än SE3 i 9 av 10 kvartar".
   - One result sentence (cautious β, plus the capped figure or the extrapolation share).
   - The big number, the slider (prerendered at 50 %), and "{n} av {N} parker, i snitt
     {gw} GW".
   - "Ändra antaganden" stays collapsed in the hero: the β radio and the uncertain-zone
     checkbox.
   - The band chart sits directly below.
   - Above the fold at 360×640: H1, sentence, big number, slider.
1. **Dyrare än SE3.** Heatmap with a "Faktiskt / Med {pct} % byggda" toggle synced to the
   slider, plus one "mittemellan" sentence.
2. **Egen el drar mot SE3.** β line with CI over the faint raw bins, and the observed-range
   marker.
3. **De stoppade parkerna.** Map and table (10 rows + "Visa alla"), totals with and without
   the uncertain-zone parks.

Collapsed (`<details>`):

4. **En typisk dag** (prices + refused production + spread before/after, plus the 64-dot
   rank strip).
5. **Invändningar.**
6. **Så räknade vi** (method, extrapolation, threshold table, binary cross-check, sources,
   SVT primer).
7. **Footer.**

Time to payoff:
- About 10 s to the claim and the number.
- About 2 min for the open evidence chain (about 600 words at roughly 250 wpm, plus 3
  figures).
- About 6–8 min with every `<details>` open.

## Concrete edits

All of these are applied in `research/7c-site-plan.md`. The plan's §0, §2.1–2.5, §2.7, §3,
the §4 points and §5 CI are rewritten in place, and its "Review changes" section lists each
edit with its finding number.

Requests to other steps:
- Step 6: add `0.020_cap` and `share_qh_total_beyond_observed` (H1), and `--thresholds`
  (M7).
- Calibrate-headroom: partial-residual bins, optional (H2).
- Lead: Nord Pool terms before deploy (M8).
