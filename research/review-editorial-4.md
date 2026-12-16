# Review: editorial pass 4 (46839be)

Scope: Vems nej? trimmed to one price column, and every reader-facing price shown in kr/kWh
(öre/kWh for thresholds and β per 100 MW). The rate is Riksbank SEKEURPMI 2026-12-16, recorded
in site/data/display.json. The user decisions themselves (columns, units, rates, heading) are
not reviewed.

**Verdict.** The conversions are right, the rate is right, and the mechanism is sound. There
are no high findings. The medium items are a11y fixes and a gap in the test guards. Two
caveats the reviews asked for earlier are now absent from the page, which is the lead's call.

## Recomputed (from site/data, rate 11.3685; kr/kWh = €/MWh × 11.3685 / 1000)

| item | €/MWh | exact | page |
|---|---|---|---|
| hero desc, mean daily max at 50 % / actual | 277.1 / 301.0 | 3.150 / 3.422 | 3,15 / 3,42 kr/kWh ✓ |
| days-lower threshold | 5 | 5.684 öre | "cirka 5,7 öre/kWh" ✓ (see L1) |
| Vems: kommuner / domstolar / regeringen / alla | −8.5 / −1.4 / −35.1 / −39.6 | −0.0966 / −0.0159 / −0.3990 / −0.4502 | −0,10 / −0,02 / −0,40 / −0,45 ✓ |
| Vems deltas vs (mean − baseline 211.5) | 203.0, 210.1, 176.4, 171.9 | equal to the delta | ✓ |
| expensive threshold | 10 | 11.37 öre | "cirka 11" ✓ |
| lag-24 filter | 30 | 34.1 öre | "cirka 34" ✓ |
| β per 100 MW (page 0.011) | 1.1 | 1.2505 öre | "ungefär 1,3" ✓ |
| CI per 100 MW | 0.49–2.04 | 0.557–2.319 | 0,6–2,3 ✓ |
| week / day FE | 1.13 / 1.20 | 1.285 / 1.364 | 1,3 / 1,4 ✓ |
| sensitivity (0.016) | 1.6 | 1.819 | 1,8 ✓ |
| sensitivity daily max / page | 268.4 / 277.1 | 3.051 / 3.150 | 3,05 / 3,15 ✓ |
| sensitivity mean / page | 179.6 / 187.7 | 2.042 / 2.134 | 2,04 / 2,13 ✓ |
| capped 50 % / page / actual | 201.2 / 187.7 / 211.5 | 2.287 / 2.134 / 2.404 | 2,29 / 2,13 / 2,40 ✓ |
| capped all / page all | 199.9 / 171.9 | 2.273 / 1.954 | 2,27 / 1,95 ✓ |
| threshold table | 5 / 10 / 20 | 5.68 / 11.37 / 22.74 | 5,7 / 11 / 23 ✓ |
| chart axis | max 745.8 | 8.48 kr | 0–10, step 2 ✓ |

No rounding reverses an ordering or a sign. Capped vs uncapped, sensitivity vs page and the
Vems signs are all preserved.

**Rate.** I checked it live against the SWEA API (TLS verified):

- `Observations/Latest/SEKEURPMI` returns `{"date":"2026-12-16","value":11.3685}`.
- The series metadata says "EUR Euroland, euro", which is SEK per EUR, the right direction.
- The method text shows 11,37 (dec2), and the bill rate 11,10, which is the 11.10174 November
  average rounded to 2 decimals in household.json.
- An `export-site-data --final` run that fetched the rate reproduced the same rate. The only
  diffs were `fetched_utc` and the git head, and both were reverted.

**Reproducibility.** `export-site-data --final --no-fetch` gave 0 warnings and byte-identical
output, except `manifest.git_head`. That field differs on every commit (pre-existing), so
`npm run check:data` fails after any commit. See O4.

## Findings

### High
None.

### Medium
- **M1 (fixed). The chart is announced three times.**
  - The h3 "Dygnets högsta elpris i SE4, dag för dag" names the figure through
    `aria-labelledby`.
  - The SVG `role="img"` was named by `daily-t daily-d`, and daily-t ("… per dag") nearly
    duplicates the heading.
  - The SVG is now named by its `<desc>` alone. The `<title>` stays for the tooltip.
  - Test: no-js.
- **M2 (fixed). The Vems table has no name.** Its caption was removed, and
  `aria-describedby` gives a description, not a name. Added `aria-labelledby="vems-h"`.
  Test: no-js.
- **M3 (fixed, test). The method's capped comparison is unguarded.**
  - With the Vems note gone, the capped all-parks comparison in "Antagandena" (2,27 vs 1,95
    kr/kWh) is the only place that says how much of the "Alla parker" drop (−0,45) rests on
    the 2 GW extrapolation (review-11 M2).
  - Nothing guarded it. A no-js check now requires both spans in the method.
- **M4 (open, lead/user). Two earlier caveats are no longer on the page.**
  - The *share* of quarter-hours beyond the observed range (`share_qh_total_beyond_observed`,
    required by reviews 6 M1 and 11) no longer appears anywhere on the page. Pass 3 removed it
    from the hero, and pass 4 from Vems. Only the qualitative assumption sentence and the
    capped comparison remain.
  - The Vems table no longer says that the rows don't add up. −0,10 − 0,02 − 0,40 = −0,52,
    which is not −0,45.
  - Both were user decisions. They are listed so the lead can confirm the user accepts them.
- **M5 (open, copy). The Vems column does not say "utan moms".**
  - The column is "Medelpris SE4, ändring (kr/kWh)", and Vems sits above the method's
    "Priser i kr/kWh" paragraph.
  - The column does not say the price is a spot price without VAT, and it does not give the
    period (12 okt–14 dec). With VAT, −0,45 would be −0,56.
  - Suggestion: "Medelpris SE4, ändring (kr/kWh utan moms)". This was not applied, because
    the user chose the column label.

### Low
- **L1. The "cirka 5,7 öre/kWh" threshold.**
  - The days are counted at ≥ 5 €/MWh = 5,68 öre. At 9 slider positions (13, 14, 19, 20, 25,
    26, 30, 65, 66), one counted day has a drop of exactly 5,0 € = 5,68 öre, which is below a
    literal 5,7.
  - "cirka" makes the claim honest, and nothing flips meaning. The same applies to "cirka 11"
    (11,37) and "cirka 34" (34,1).
- **L2 (fixed). `--no-fetch` did not validate the recorded rate.**
  - A string rate raised a TypeError, and a non-ISO or future date passed.
  - It now stops with a message on a non-numeric rate, a bad date or a future date. Both
    cases were checked by mutation.
- **L3 (fixed). The unit guard in check-numbers had two holes.**
  - It exempted any price span followed by "–", and it matched with a 12-character consuming
    tail. The span after "–" or "och" was therefore never checked itself.
  - It now uses a lookahead, and the range or pair exemption requires a second span of the
    same format followed by the unit.
  - Mutation checks: dropping the unit after the CI's upper end, or after the sensitivity's
    daily max, now fails.
- **L4. The rate can differ between the prerender and the client.**
  - The client fetches `data/display.json` separately from the HTML. If a CDN serves a
    display.json from another deploy, the live cells and the chart would use another rate
    than the static method text. sim.json already carries the same risk.
  - Fetch failure is handled: the slider is hidden and the prerendered kr values stay.
  - Optional hardening: put `fx.eur_sek` in page-cfg and use that.
- **L5. The heading jumps a level.** The h3 sits directly under the h1 in the hero, with no h2.
  It is not a WCAG failure, and the user chose h3.
- **L6. The method states one display rate.**
  - Prices from 12 Oct–14 Dec are converted at the 16 Dec rate. Over that period SEKEURPMI
    ranged 10.95–11.29 and averaged 11.135 (46 fixings, checked against the API), so the
    converted prices are about 2 % higher than at the period average (up to 3.8 % on the
    lowest-rate days).
  - The user decided this, and the method states the rate. It is noted only so that "omräknade
    med Riksbankens kurs den 16 december" is not read as rate-of-the-day.
- **L7. The footer cites an older commit.** "Datafiler från commit 1579592": manifest.git_head
  is the commit before the export (pre-existing; see O4).

## Mechanism (point 3)
- `format(v, fmt, lang, fx)`: the price formats throw without a rate (`needFx`).
- `numberSpan` passes `fxOf(data)` only for `krkwh`/`ore`.
- These callers pass the display rate:
  - the Eleventy `fmt` shortcode;
  - `dailyChart` (`opts.eurSek`, which throws if missing);
  - `main.js` `updateSpans` and `renderChart`, including the ResizeObserver path set up after
    data loads;
  - check-numbers, client-smoke and no-js.
- The bill rate (`household.eur_sek`) is used only as a dec2 display value. No path formats a
  price with it.
- I found no price key formatted as `int` and no remaining €/MWh in copy except the three
  allowed ones.
- No href points to a removed anchor (`#method` is the only in-page link). No text refers to
  removed content ("ovan", "tabellen" or "överst" pointing at Vems).

## Copy (point 7): proposals, not applied
- **Chart desc** ("… i stället för 3,42 kr/kWh, och cirka 5,7 öre/kWh eller mer lägre under
  53 av 64 dagar"). The "eller mer lägre" construction is clumsy. Proposal: "… i stället för
  3,42 kr/kWh. Under 53 av 64 dagar var det cirka 5,7 öre/kWh lägre eller mer."
- **"Priser i kr/kWh"** uses "november" three times in one sentence. Proposal: "Novemberräkningen
  räknar vi i stället om med Riksbankens snitt för november, 11,10 kr per euro." Also:
  "Filerna att ladda ner har priserna i €/MWh." The test regex
  `Filerna att ladda ner är i €\/MWh` would need the same change.
- **The bold lead-in "Varför 0,011."** names the model β without a unit, right after a
  paragraph that leads with 1,3 öre/kWh per 100 MW. Proposal: "Varför just den siffran." or
  "Varför 1,3 öre/kWh per 100 MW." The paragraph has no other model-unit mention.
- **bill_detail** ("Modellerad novemberräkning 2026 för en villa … blir 540 kr lägre") and the
  h3 ("Dygnets högsta elpris i SE4, dag för dag") read fine.
- **The threshold table header** "Gräns (öre/kWh, ungefär)" is fine. "5,7" next to "ungefär" is
  slightly odd. Showing "6 / 11 / 23" would be cleaner but rounds 5,68 up by 6 %. Keep it.

## Changes in this review
- `site/src/js/charts/daily.js`: the SVG `aria-labelledby="daily-d"` (M1).
- `site/src/_includes/sections/s0b-refusers.njk`: `aria-labelledby="vems-h"` on the table (M2).
- `site/src/_includes/sections/s0-hero.njk`: comment.
- `site/tests/no-js.mjs`: guards for M1, M2 and M3.
- `site/tests/check-numbers.mjs`: the unit guard (L3).
- `tools/export-site-data/export_site_data.py`: `--no-fetch` validation (L2).

Reruns: the export `--final --no-fetch` gives 0 warnings, with site/data byte-identical except
the git head. `npm run build && npm test` pass (481 spans).

## Open items for the lead
- **O1.** M4: confirm with the user that the beyond-observed share and the non-additivity note
  may stay off the page.
- **O2.** M5: add "utan moms" to the Vems column header?
- **O3.** The copy proposals above.
- **O4.** `check:data` fails after any commit, because `manifest.git_head` changes (pre-existing).
  Either exclude git_head from the diff, or accept it.
- **O5.** Optional: L4 hardening (the rate in page-cfg).
