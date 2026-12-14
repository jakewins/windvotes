# Review 7e — daily max price chart (adversarial)

Reviewer: agent 7e-review, 2026-12-14. Scope: the step 7e changes in `tools/simulate-parks-built`,
`data/sim` (method 7, `daily_max.pqt`, `site.json.daily_max`), `tools/export-site-data`,
`site/` (daily.js, templates, sv.json, tests). Not reviewed: tools/calibrate-headroom,
data/market*, tools/fetch-market-history, uv.lock.

**Verdict: ok_with_fixes.** The statistic reproduces exactly, and the data flow is clean. I
found no high-severity problems. Three medium copy and consistency issues should be fixed
before the page is trusted.

## Independent recomputation

The scratch script `$TMPDIR/rev7e/recompute.py` reads the park TOMLs (counted, in_scope, SE4,
no Aurora → 50 parks), `data/vetoed-production.pqt` (offshore ×1.171) and
`data/market/prices.pqt`. It rebuilds the build orders from `default_rng([20261213, 1])`
(variant index 1 = `excl_uncertain_zone`) and applies `se4 − min(max(spread,0), 0.0285·added)`.
Local days come from `zoneinfo` (not polars), and each day's max is taken by an explicit mask.
It does not read `daily_max.pqt` back.

- **Days:** there are 64 days, 2026-10-12..2026-12-14. The first QH is 2026-10-11 22:00 UTC
  (00:00 CEST) and the last is 2026-12-14 22:45 UTC (23:45 CET). Neither end is a partial day.
  2026-10-25 has 100 QH (the DST change) and every other day has 96. These match `days` and
  `n_qh`.
- **pct 0:** the daily max equals the actual SE4 daily max bit-exactly for every draw.
- **pct 0/10/25/50/75/100:** p5, p50 and p95 match `daily_max.pqt` with a max abs diff of
  0.0, and `site.json` after rounding with a diff of 0.0. The means of p50 are 301.0, 296.85,
  271.59, 253.20, 243.60 and 240.14, the same as the README.
- **Median of daily maxima vs max of medians:** the two are computed differently and give
  different numbers. At 50 %, the median of daily maxima is 253.20 and the max of per-QH
  medians is 252.85, so the implementation is the median of daily maxima, as specified.
- **Keys:** `DAILY_MAX_SETUP = HEADLINES["central_excl"] = (central, excl_uncertain_zone,
  0.0285)` is `hero_central`. The export and check-numbers both check this.
- **Data flow:** `site/data/sim.json` has p50 at 0.1 €. The hero shows 253 vs 301 and the
  table and desc show 63 of 64. The values at 50 % match the reactive mean price 169.4 vs 211.5
  in summary.csv, the GW 5.68 and the extrapolation share 59.8 %. `downloads/daily-max.csv` has
  6464 rows and matches as well.
- `summary.csv` and `pct_*.pqt` are unchanged in git. `npm run build && npm test` passes:
  468 spans, no-js ok, client-smoke ok.

## Findings

| # | Sev | Finding | Evidence | Fix |
|---|---|---|---|---|
| M1 | medium | **"lägre under N av 64 dagar" overstates small effects at low pct.** `n_days_lower` counts any drop of ≥ €0.1, so at low pct it counts days where the max fell by cents. | At pct 1 the copy says 54 of 64 days lower, but the largest drop on any day is €0.8 and the mean drop is €0.33. At pct 5 it says 63 of 64, with no day down by ≥ €5 (max €3.5). At pct 10 it says 63 of 64, but only 25 days are down by ≥ €5. | Count only days whose bar is lower by at least a stated amount, for example ≥ €5 or ≥ 5 %, and say so ("minst 5 €/MWh lägre"). Or replace the count with "i snitt X €/MWh lägre". Update `n_days_lower` in the export, check-numbers and `daily_desc`. |
| M2 | medium | **The reactive "Medelpriset" uses the mean across draws, while everything else on the page is p50.** The user's decision was p50 across draws. | `reactive` reads `variants/{V}/cases/{C}/rules/{B}/mean_price_se4/{P}`, which is the mean over draws. Recomputed (median over draws of each draw's mean price vs the mean over draws): pct 5: 209.9 vs 204.6; pct 10: 207.5 vs 200.0; pct 25: 181.8 vs 184.6; pct 50: 167.3 vs 169.4. At low pct, the sentence under the slider shows a clearly lower price than the near-unchanged bars beside it. Big offshore parks drawn into only some subsets pull the mean down. | Export the median across draws of the mean price (add `mean_price_se4_median` in step 6 and the export) and use it in `reactive`. Or say in the copy that this figure is a mean across draws. |
| M3 | medium | **"Vems nej?" and `hero_who` use a second model (with Aurora). Two different "all built" figures appear on one page.** | Vems "Alla parker": 51 parks, 17.0 GW, mean price 151. With the slider at 100 % the reactive line says 156 (50 parks, 11.5 GW). Government row: 14.1 GW, 80 % removed, including Aurora's 5.5 GW. This is disclosed ("här räknas Aurora med"), but it breaks "one model" (task item 3). The claim in `hero_who` ("det mesta av effekten … regeringen") still holds without Aurora: 8.6 of 11.5 GW. | Add an excl-Aurora government refuser variant to step 6 (for example `government_only` filtered by `UNCERTAIN_ZONE`) and make the Vems total row the `excl_uncertain_zone` 100 % row. Then drop "men här räknas Aurora med". At the least, make the total row equal the slider's 100 % figure. |
| L1 | low | The "SE3 is not a floor" note in the run log and README suggests a counterfactual effect. It is purely a property of the actual data. | The 202 cells are exactly 2 days × 101 pct (2026-11-17: SE4 277.2 vs SE3 280.9; 2026-12-09: 252.5 vs 256.4). Both are already below SE3 at pct 0. The model never pushes a bar below the SE3 line by itself. | Reword the run log note: "the real SE4 daily max is below the real SE3 daily max on 2 days (11-17, 12-09); the bars stay there at every pct." This also supports the "sällan" claim, which is true (2 of 64 days). |
| L2 | low | The README text "92/100 on DST days" is hardcoded and wrong for this period. The sim also has no guard against a partial day. | Only 2026-10-25 (100 QH) occurs in this period; no day has 92. The f-string in `write_readme` hardcodes it. A future run whose inputs end mid-day would silently produce a partial-day "max". | Generate the text from `n_qh`. Add `sys.exit` if any `n_qh ∉ {92, 96, 100}`, or drop partial edge days and log them. |
| L3 | low | The per-day table does not say which % or which statistic it shows. | The caption is `daily_title` and the column is "Om parkerna hade byggts (€/MWh)". There is no pct and no "median". A no-JS reader sees the 50 % values with nothing to say so. | Add the pct (a `{P}` span) and "median av urvalen" to the caption or the column header. |
| L4 | low | The caveat "Med den lägre skattningen … hade priserna sjunkit mindre" gives no size. The drop is about half as large. | At 50 %, the old cautious setup (low production, capped β 0.020) gives a mean price of 189 €/MWh, against 169 for the page's model and 212 actual. So the drop is €22 instead of €42. | In the method section, give the size once ("ungefär hälften så mycket"), or link to the CSV that holds it. This respects the one-model decision and still keeps the copy honest. |
| L5 | low | The "sällan under den blå linjen" claim is not tested. | check-numbers has no check on bars vs SE3. | Add a check that the share of (pct, day) cells with p50 < SE3 is below a small bound, for example 5 %. If a re-run breaks the claim, the build should fail. |
| L6 | low | Stale or orphaned items. | `tools/export-site-data/README.md` still calls `hero_central` 'the hero's "om sambandet håller" figure', a phrase now banned on the page. Unused CSS: `--band` (×3), `.big-caption .range`, `table.capt`. `sim.json` grew from 123 KB to 165 KB, and the client downloads it. Its `variants` block (136 KB: all/low/high cases, other β and cap rules), `headline` (cautious), `cap_table` and the `cautious*` fields of `by_refuser` are no longer used by the page. | Update the README phrase and delete the dead CSS. Optionally trim the variants block in `sim.json` to the page model, leaving the rest in `data/sim`. |
| L7 | low | In dark mode the thin SE3 line is hard to see where it crosses the bars. | It is #56B4E9 at 1.25 px over #3CC9A0 bars. The 280 px dark render shows this. | Use a 1.5–2 px stroke, or a `--bg`-coloured halo under the SE3 path (paint-order stroke). |
| I1 | info | The chart axes are fine. | The y axis starts at 0 (`sy` uses v/max from 0) and is fixed at 0–800 (step 200) for every pct, so the effect is not exaggerated. The unit "€/MWh" is labelled. The x ticks are the first day and the 1st of each month. At 280 px the bars are 3.6 px wide and the labels do not collide. Rendered light/dark at 280/328/720. | none |
| I2 | info | Accessibility is fine. | The chart has `role="img"` with `<title>`/`<desc>`, and the desc follows the slider. Each bar has a `<title>` (mouse only). The `<details>` table is the keyboard and no-JS fallback, and its `{P}` spans update. | none |
| I3 | info | The copy reads honestly. | "dygnets högsta pris … i snitt" is clearly a mean of daily maxima and is not presented as a mean price. The mean price is a separate, labelled figure. The extrapolation line is right under the slider sentence, above the chart, and updates live (60 % at 50 %, 0.9 % at 0). It is accurate: β was measured up to about 2.5 GW total SE4 wind, and the share is of (draw, QH) with proxy + added > 2.5 GW. No string refers to the cautious figure, cap, median note or "Ändra antaganden". The banned phrases are enforced. | none |
| I4 | info | band.js was removed cleanly. | There are no references to `band.js`, `bandChart`, `mednote`, `medianDiffers`, `fillHeadline`, `{H…}` or `{CAP}` in `src/`, the tests or the config. All sv.json keys are used. | none |
| I5 | info | M8 now also covers derived real prices. | `sim.json` and `daily-max.csv` carry the real SE4/SE3 daily max per day. This is already noted in site/README. | resolve before going public |

## Not checked
- A real browser (same limitation as 7d-1). I rendered the SVGs with Inkscape only.
- The β / headroom model itself (steps 8–9).
