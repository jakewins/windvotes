# data/sim — Monte Carlo: SE4 prices if N% of the refused parks had been built

Step 6 in TASK.md. Made by `tools/simulate-parks-built/simulate_parks_built.py`:

    uv run --package simulate-parks-built simulate-parks-built

It is deterministic (seeded) and rewrites everything in this folder from the inputs below,
including this README. Runtime of the last run: 691 s. Status: Inputs are not flagged provisional.
Reviewed adversarially on 2026-12-14 (research/review-6-sim.md): the numbers reproduce
independently. The lead's decisions on that review (JOURNAL.md 2026-12-14) are applied:
K = 2000, refuser variants and the "built all of X" table, Aurora as the only uncertain-zone
park, the cap-level sensitivity and the median across draws. The daily-max output (method 7,
`daily_max.pqt`, step 7e) was added afterwards and has not been reviewed adversarially yet.
**Step 11 (user decision 2026-12-14):** beta was {0.010, 0.016, 0.022}
(central 0.016, from history with DK controls), and the cap and the
extrapolation flags use actual SE4 wind with the line at 2000 MW
(method 4b). The step 11 changes were reviewed adversarially on 2026-12-14
(research/review-11-beta-adoption.md, ok_with_fixes; every number reproduced; the fixes were copy
and docs).
**Step 14 (user decision 2026-12-16, review-13a H1):** central beta 0.011
(SE3 wind controlled, physically constrained; method 4), sweep
{0.005, 0.011, 0.016, 0.022}, with 0.016 (the step-11
central) kept as a named sensitivity. The cap rule now uses the new central beta. Reviewed
adversarially on 2026-12-16 (research/review-14-beta-0011.md; every number reproduced).

## Inputs (last run; git HEAD 22619db (inputs/tool uncommitted or modified))

| file | mtime | sha256[:16] |
|---|---|---|
| `data/market/prices.pqt` | 2026-12-13 22:46 | `d38375080ef4f46d` |
| `data/market/headroom_alt.pqt` | 2026-12-14 09:01 | `cdddc6063c1c0a57` |
| `data/market/headroom.pqt` | 2026-12-13 22:46 | `5180d998b1d0bceb` |
| `data/market-history/q4_2026.pqt` | 2026-12-14 09:38 | `5a373c2dd57d3129` |
| `data/market/se4_prodcons.pqt` | 2026-12-14 08:58 | `d6c54b41ba0d7772` |
| `data/market/beta_history.csv` | 2026-12-16 15:01 | `f456bdeb8bba3c09` |
| `data/vetoed-production.pqt` | 2026-12-14 00:08 | `f0a009c7cf48b0b8` |
| `data/vetoed-production-parks.csv` | 2026-12-14 00:08 | `c8a9073d204f2014` |
| `data/wind-parks/INDEX.md` | 2026-12-13 23:23 | `6e9c96d63ed11326` |
| `data/wind-parks/arkona.toml` | 2026-12-13 23:54 | `f1ea723e7a52fb34` |
| `data/wind-parks/asmoarp-navlinge.toml` | 2026-12-13 23:31 | `2684076d474321a1` |
| `data/wind-parks/aspeland.toml` | 2026-12-13 23:44 | `f7bdffb7e2caf727` |
| `data/wind-parks/aurora.toml` | 2026-12-13 23:56 | `83c0edc970a4f4cb` |
| `data/wind-parks/baltic-offshore-beta.toml` | 2026-12-13 23:58 | `b25b3c9d762fd3e9` |
| `data/wind-parks/berg-floxhult.toml` | 2026-12-13 23:52 | `1899862b7ebf682d` |
| `data/wind-parks/bivatrygg.toml` | 2026-12-13 23:48 | `026355fc7cf366fc` |
| `data/wind-parks/blekinge-offshore-2016.toml` | 2026-12-13 23:54 | `49dafc4dcc5a8b23` |
| `data/wind-parks/blekinge-offshore-2024.toml` | 2026-12-13 23:54 | `b6d352de1f09c00f` |
| `data/wind-parks/blotskog.toml` | 2026-12-13 23:52 | `4d84e1c84789d2a1` |
| `data/wind-parks/boon-kistiga.toml` | 2026-12-13 23:49 | `d640f037e2f86ed3` |
| `data/wind-parks/bostorp-2017.toml` | 2026-12-13 23:53 | `4707cfed202b9e37` |
| `data/wind-parks/bostorp-2025.toml` | 2026-12-13 23:53 | `44491af917db2d6e` |
| `data/wind-parks/brakne-hoby.toml` | 2026-12-13 23:47 | `d7c4672e45410a20` |
| `data/wind-parks/byholma.toml` | 2026-12-13 23:53 | `3555e844aafde4d3` |
| `data/wind-parks/cirrus.toml` | 2026-12-13 23:56 | `b2e8ec9fb523d54b` |
| `data/wind-parks/ebbegarde.toml` | 2026-12-13 23:47 | `feb7d199c0e356a7` |
| `data/wind-parks/falkenbergsmotet.toml` | 2026-12-13 23:48 | `834b2bb24c61c194` |
| `data/wind-parks/fallnaveka.toml` | 2026-12-13 23:51 | `4cf2298c328233c4` |
| `data/wind-parks/grano.toml` | 2026-12-13 23:46 | `c484fd97fd5b1264` |
| `data/wind-parks/grasgarde.toml` | 2026-12-13 23:50 | `60c9bb162f0040ec` |
| `data/wind-parks/grashult.toml` | 2026-12-13 23:51 | `64d568a4eb3ed40c` |
| `data/wind-parks/grindtorpet.toml` | 2026-12-13 23:47 | `3cfe63d600c537fd` |
| `data/wind-parks/hanger.toml` | 2026-12-13 23:52 | `c684ac7483e80c17` |
| `data/wind-parks/herrakra-vraneke.toml` | 2026-12-14 00:07 | `4a5abdbdd89f86aa` |
| `data/wind-parks/hogehult.toml` | 2026-12-13 23:50 | `a9558cc908876272` |
| `data/wind-parks/holm-tonshult-1-5.toml` | 2026-12-13 23:50 | `858527b74602a366` |
| `data/wind-parks/hyllstorp.toml` | 2026-12-13 23:29 | `840e7674e214c3a9` |
| `data/wind-parks/kanna.toml` | 2026-12-13 23:51 | `496b39063de50f44` |
| `data/wind-parks/karnebo.toml` | 2026-12-13 23:44 | `cfb0b79827e8087a` |
| `data/wind-parks/karsamala.toml` | 2026-12-13 23:51 | `43fd9f13215119a9` |
| `data/wind-parks/kronoback.toml` | 2026-12-14 00:07 | `3070eeaa92d95689` |
| `data/wind-parks/liasjon.toml` | 2026-12-14 00:07 | `b471df7811862ccb` |
| `data/wind-parks/ljunga.toml` | 2026-12-13 23:50 | `51a0bdba9b63945b` |
| `data/wind-parks/mortelek.toml` | 2026-12-13 23:53 | `12a9b314212772fa` |
| `data/wind-parks/mortorp.toml` | 2026-12-13 23:49 | `9c941efbb1141b16` |
| `data/wind-parks/mosjoberg.toml` | 2026-12-13 23:51 | `e05a7173d33ca678` |
| `data/wind-parks/neptunus.toml` | 2026-12-13 23:55 | `7e5df87cb57e6701` |
| `data/wind-parks/nycklemossen.toml` | 2026-12-13 23:47 | `d8e05495bc93cdc6` |
| `data/wind-parks/rosendal-lydinge-benarp.toml` | 2026-12-13 23:44 | `91c28407f51b52a9` |
| `data/wind-parks/sallebraten.toml` | 2026-12-13 23:51 | `0b46120a52ad9576` |
| `data/wind-parks/simmarp.toml` | 2026-12-13 23:51 | `0f8317e775667b87` |
| `data/wind-parks/sjollen.toml` | 2026-12-13 23:55 | `652b589df4330772` |
| `data/wind-parks/skackarp.toml` | 2026-12-13 23:49 | `1d8334c26481533d` |
| `data/wind-parks/skane-havsvindpark.toml` | 2026-12-13 23:54 | `00a1d39f765fa5d4` |
| `data/wind-parks/skarvesjo.toml` | 2026-12-14 00:07 | `bc57f6a16bceb1bb` |
| `data/wind-parks/skogle.toml` | 2026-12-13 23:56 | `7b9b6bd3f9e026a2` |
| `data/wind-parks/sodra-victoria.toml` | 2026-12-14 00:06 | `bd7c4daac9cb4a0c` |
| `data/wind-parks/stora-middelgrund.toml` | 2026-12-13 23:56 | `23644ad46d4cb0f3` |
| `data/wind-parks/stora-moshult-2015.toml` | 2026-12-13 23:53 | `cf2e71edcf547b55` |
| `data/wind-parks/stora-moshult.toml` | 2026-12-13 23:55 | `3b041d933690d1ae` |
| `data/wind-parks/sydkustens-vind.toml` | 2026-12-13 23:56 | `ca28d37635b672ac` |
| `data/wind-parks/taggen.toml` | 2026-12-14 00:07 | `147d47adec427156` |
| `data/wind-parks/tonshult.toml` | 2026-12-13 23:44 | `1bf65f7972d65992` |
| `data/wind-parks/triton.toml` | 2026-12-13 23:53 | `358418f801f1e8aa` |
| `data/wind-parks/trolleholm.toml` | 2026-12-13 23:45 | `dcb2a354066262e7` |
| `data/wind-parks/trollestorp.toml` | 2026-12-13 23:56 | `dcebab3b9fa2b75e` |
| `data/wind-parks/ulatofta.toml` | 2026-12-13 23:47 | `66d2bb233c736a54` |
| `data/wind-parks/urasa.toml` | 2026-12-13 23:50 | `448d3606566a1d49` |
| `data/wind-parks/valgrundet.toml` | 2026-12-14 00:00 | `b30d1f16f7a9917d` |
| `data/wind-parks/vimmelstorp.toml` | 2026-12-13 23:54 | `d86dbe9e561e4016` |

## Method

1. **Parks.** For each slug in `data/wind-parks/INDEX.md` or `data/wind-parks/*.toml`: if a
   TOML exists, `counted = overlap.counted` (true if there is no `[overlap]`) and not
   `in_scope = false` (lead decision 2026-12-14: taggen, liasjon), `kind` and
   `bidding_zone` come from it; otherwise the INDEX.md `counted` and `kind` columns are used.
   Nameplate comes from `data/vetoed-production-parks.csv`, i.e. the nameplate that the
   production run actually used, so GW and MW stay consistent (a warning is printed if a TOML
   nameplate disagrees — then re-run compute-production). Counted parks with no production
   rows are dropped (logged below). A TOML `bidding_zone` other than SE4 drops the park.
2. **Period.** QHs present in `prices.pqt`, `headroom_alt.pqt`, `headroom.pqt` and in the
   production of every counted park: 2026-10-11 22:00:00+00:00 to
   2026-12-14 23:00:00+00:00 (UTC, end exclusive), **6148 QH**.
   0 market QH had no production. (2026-10-01..11 have no market data; see
   data/market/README.md.)
3. **Draws.** For pct = 0..100 and each variant: m = round-half-up(pct/100 · n) parks
   (n = the variant's parks, so for a refuser variant pct is the share of *that group's*
   parks); K = 2000 draws. Results depend on pct only through m, so each distinct m is computed
   once and reused for the pcts that share it. Each draw is a random permutation ("build order") of the n parks
   (`numpy.random.default_rng([20261213, variant_no])`), and the subset at pct is its first m
   parks. So at every pct the K subsets are uniform random m-subsets, and across pct they are
   nested (common random numbers): results are monotone in pct per draw and the slider has no
   sampling jitter. Draws at different pct are therefore not independent. The same subsets
   are used for every rule, so the rules are directly comparable. Subsets are by
   **count**, not GW: a 25% draw may or may not include Aurora (5.5 GW); the GW spread is in
   `counted_gw_p5/p95`. The same build orders are used for every production case.
3b. **Production cases (step 4 review, research/review-4-production.md).** `production_mw`
   from `data/vetoed-production.pqt` is multiplied per kind:
   - `low`: onshore × 0.92, offshore × 1
   - `central`: onshore × 1, offshore × 1.171
   - `high`: onshore × 1.15, offshore × 1.25

   central offshore × 1.171 = NREL offshore loss only (validated against DK2 offshore
   actuals); low onshore × 0.92 = VBK-gap / one-week-calibration noise; high = per-QH-α onshore
   (approximated as a scalar) and DK2-fitted offshore. The whole case × variant × beta grid is
   in `summary.*`; **site headlines**: central = production central, all, rule 0.011; central_excl = production central, excl_uncertain_zone, rule 0.011; capped = production central, excl_uncertain_zone, rule 0.011_cap2000.
4. **Rule (partial decoupling, JOURNAL.md 2026-12-13).** Per draw and QH,
   `added_mw = Σ production_mw` of the drawn parks, `spread = price_se4 − price_se3`,
   `spread_new = max(0, spread − beta·added_mw)` where spread > 0 (QHs with SE4 at or below SE3
   are left unchanged — the rule is about closing a positive spread), and
   `price_se4_new = price_se3 + spread_new`. It is computed as
   `price_se4 − min(spread⁺, beta·added_mw)` so that added = 0 gives back `price_se4` bit for
   bit. beta ∈ {0.005, 0.011, 0.016, 0.022} EUR/MWh per MW, central
   **0.011** (user decision 2026-12-16, step 14, research/review-13a-se3-beta.md
   H1). Source: `data/market/beta_history.csv` row `pooled_2021_2026/lag24_spread_gt30/c13_cons:se4_wind`
   (tools/calibrate-headroom/history_beta.py): least squares of the SE4−SE3 spread on actual
   SE4, SE3 and SE1+SE2 wind (eSett; SE4 from Nord Pool on 2026-12-12..13 where eSett is nulled;
   the SE1–SE3 null days drop out), DK1 and DK2 wind, DE wind, DE load, SE load, hour and year
   fixed effects, **subject to β_SE4 ≥ β_DK2 ≥ 0 and β_SE3 ≤ 0**, on the QHs of Q4 2021–2026
   whose spread 24 h earlier was > €30 (a state known before the auction;
   research/review-8-history.md Q3), with a day-block bootstrap (see the run log for the CI;
   approximate, because the estimate sits on a constraint boundary). Why constrained: with SE3
   wind as its own regressor the data identify only about β_SE4 + 1.44·β_SE3; the unconstrained
   fit (0.003) needs SE3 wind to narrow the spread, which is the wrong sign. The constraints are
   the physical minimum: an SE4 MW narrows the spread at least as much as a DK2 MW, and SE3 wind
   does not narrow it. Week FE gives 0.0113 and day FE 0.0120 (rows `c13_cons_weekfe:se4_wind`,
   `c13_cons_dayfe:se4_wind`). Sweep: 0.005 ≈ the constrained CI's low end; 0.022 ≈ its 3-day
   high end; **0.016 is a named sensitivity**: row
   `pooled_2021_2026/lag24_spread_gt30/c` (the step-11 central, spec (c): SE3 wind pooled with the rest
   of Sweden, which amounts to imposing β_SE3 = β_SE1+SE2 ≈ −0.0065, just outside the data's CI;
   review-13a H1). The previous estimate
   0.0285 (step 5, proxy wind, no DK controls) is kept as a sensitivity rule
   only for the central case of `all` and `excl_uncertain_zone`, next to the binary cross-check.
4b. **Capped rule `0.011_cap2000`** (method section only): beta = 0.011 is
   applied only to the part of the added wind that keeps **total** SE4 wind inside the observed
   range: `reduction = min(spread⁺, 0.011·min(added_mw, max(0, 2000 − base_wind_mw)))`.
   `base_wind_mw` is **actual** SE4 wind (step 11, review-8 M4): eSett
   (`data/market-history/q4_2026.pqt`, day-guarded) for 5860 QH,
   Nord Pool SE4 actual wind (`data/market/se4_prodcons.pqt`) for
   192 QH (2026-12-12, 2026-12-13),
   and the step-5 Open-Meteo proxy only for the 96 QH that
   neither covers (2026-12-14). Base wind: mean
   724 MW, p99 1770 MW, max
   1940 MW; above 2000 MW in
   0.0% of QH. (The proxy, used before step 11, has max
   3159 MW and p99 2432 MW: its high tail is about
   1 GW too high.) Wind beyond the line is credited with **zero** effect, which is deliberately
   pessimistic. The line: actual SE4 wind has never exceeded 2154 MW in six Q4s (2025); the
   beta sample's maximum is in the run log. Cap-level sensitivity:
   2000 MW (`0.011_cap2000`), 2150 MW (`0.011_cap2150`),
   for central × all, central × excl_uncertain_zone, low × all, low × excl_uncertain_zone (table below).
5. **Expensive QH:** `spread > 10` EUR/MWh (strict). Baseline:
   **5582 of 6148 QH (90.8%)**.
   Mean SE4 211.50, mean SE3 139.44, mean
   spread 72.06 EUR/MWh. The rule can only shrink a spread, so no QH
   becomes expensive. Because 91% of QHs exceed €10, the summary
   also has the threshold sensitivity €5, €10, €20 (`--thresholds`) for the
   central production case (`expensive_threshold_eur_mwh`, `n_expensive_before`; expensive QH
   before: €5: 5691, €10: 5582, €20: 5320).
6. **Cross-checks (summary only, `beta` column; central production case of `all` and
   `excl_uncertain_zone` only; not shown on the page, lead 2026-12-14):**
   - `binary`: in an expensive QH, SE4 gets the SE3 price if `added_mw ≥ headroom_alt_to_10_mw`
     (`(spread − 10)/β_step5`, step 5 review), otherwise unchanged. **This is not an
     independent check**: with β_step5 = 0.028477 the "stops being expensive" condition is
     the same as for the previous-estimate beta = 0.0285 rule, so its share removed matches that rule up to
     the β rounding. It differs in price (all-or-nothing to SE3), so its mean price is lower.
     It is only reported at the €10 threshold.
   - `binary_step5`: SE4 gets the SE3 price if `headroom_mw > 0` and `added_mw ≥ headroom_mw`
     (step 5 flow-based export room + 300 MW local slack). That headroom was **rejected** as
     the central estimate (JOURNAL.md); shown only as the optimistic structural bound.
7. **Daily maximum SE4 price (step 7e, the page's centrepiece chart; user decision 2026-12-14).**
   One setup only: the site's single ("optimistic") model, headline `central_excl` =
   production central, excl_uncertain_zone, rule 0.011 (uncapped). Days are
   local calendar days (Europe/Stockholm), 64 days 2026-10-12..2026-12-14
   (63 day(s) with 96 QH, 1 day(s) with 100 QH;
   the run stops on a partial day). **Statistic:** for each
   pct and each of the K draws, take the maximum of that draw's simulated SE4 price over the
   day's QHs; then take p5 / **p50 (median)** / p95 of those K daily maxima. It is **not** the
   daily maximum of the per-QH medians (that would mix different draws' peaks). The actual
   daily max is the max of the real SE4 price; pct = 0 reproduces it bit for bit (checked). The same
   p50 is also computed with the named sensitivity beta 0.016 (same draws;
   `site.json` `daily_max.sensitivity`, not in `daily_max.pqt`); it is never above the central
   one (checked). With
   nested build orders each draw's daily max is non-increasing in pct, and so is p50 (both
   checked). The real SE3 daily max is exported for context: the model floor is per QH (SE4
   cannot go below SE3 where spread > 0, and a QH with SE4 already below SE3 is unchanged), so
   the SE3 daily max is not a strict floor for the counterfactual daily max (see the run log).
8. **Exploratory rule `se3_moves` (step 10, keep/revert test; not on the page).** SE3 falls
   too, floored at SE2 (Nord Pool day-ahead, `prices.pqt`):
   `SE3_new = max(min(SE2, SE3), SE3 − 0.032·added_mw)`,
   `SE4_new = SE4 − min(spread⁺, 0.011·added_mw) − (SE3 − SE3_new)`, i.e.
   `SE3_new + max(0, spread − 0.011·added_mw)` where spread > 0; where SE4 is at
   or below SE3 it moves down with SE3 (spread unchanged). The floor is `min(SE2, SE3)` so
   that pct = 0 reproduces the actual prices where SE3 is already below SE2. β_SE3 = 0.032
   is the SE3-level regression of spec (c) on the step-6 sample (beta_history.csv
   `pooled_2021_2026/lag24_spread_gt30/c`, `outcome = se3`); the spread rule inside it uses the central beta. The spread, and therefore the share of expensive QH removed, is the same as
   the spread-only rule's; SE4 is never higher than under it (checked). Run for
   central × all, central × excl_uncertain_zone; results only in `se3_moves.csv`
   and `daily_max_se3moves.pqt` (nothing else changes). Two sensitivities use the same
   machinery: `se3_moves_b016` (β_SE3 = 0.016, about the CI low end and the day-FE estimate)
   and `se3_after_close` (β_SE3 = 0.032, but SE3 only falls with the MW left after
   the spread is closed, `max(0, added − spread⁺/0.011)`). `se3_after_close`
   is NTC logic and a lower bound: under flow-based coupling an SE4 injection also relieves
   SE2→SE3 constraints, so SE3 can fall before the spread closes, by an unknown amount
   (review-10 M1). `se3_moves` is the upper bound given β_SE3. Neither is the mechanism.
   **Not usable on the page:** β_SE3 fails a sanity check (SE3 falls 0.032 per MW of SE4 wind
   but only 0.005 per MW of rest-of-SE wind, so it picks up southern weather; review-10 H1).
   The size of the effect is set by the SE2 floor (SE2 held fixed; it binds in about half of
   the cells) and by applying β_SE3 with no cap far beyond the observed ~2 GW (review-10 M2).
   See research/10-se3-response.md.

Variants:
- **all**: 51 parks (9 offshore), 17.01 GW nameplate.
- **excl_uncertain_zone**: 50 parks (8 offshore), 11.51 GW nameplate.
- **municipality_only**: 34 parks (3 offshore), 2.48 GW nameplate.
- **government_only**: 7 parks (6 offshore), 14.12 GW nameplate.
- **courts_and_county**: 10 parks (0 offshore), 0.42 GW nameplate.
- **government_only_excl_uncertain_zone**: 6 parks (5 offshore), 8.62 GW nameplate.
- `excl_uncertain_zone` drops aurora (explicit list in the script,
  `UNCERTAIN_ZONE`). Aurora: the TOML settles on an SE4 point (Vackamo, between Emmaboda and
  Nybro) but notes that stages could have gone to Ekhyddan or Gotland (SE3).
  Stora Middelgrund was in this list until 2026-12-14; the lead removed it (review 6 M5)
  because its reviewed TOML cites the 2023 Svenska kraftnät connection at Kårarp (Laholm,
  SE4). `bidding_zone_basis` is free text, so it is not parsed.
- Refuser variants (lead 2026-12-14, review 6 H1), by the TOML's `rejection.decided_by`:
  `municipality_only` = municipality;
  `government_only` = government;
  `courts_and_county` = county_board or court;
  they partition the `all` set (checked), so they include Aurora. Grounds per variant:
  `municipality_only`: municipal_veto 34;
  `government_only`: defence 6, nature 1;
  `courts_and_county`: nature 8, other 2;
  `government_only_excl_uncertain_zone` (step 7e review M3) is `government_only` without
  aurora; with `municipality_only` and `courts_and_county` it partitions
  `excl_uncertain_zone` (checked), so the page's "Vems nej?" uses the slider's park set.
  The "built all of X" table below is pct = 100 of each, under the setups
  central = production central, rule 0.011; capped = production central, rule 0.011_cap2000.

## Files

| file | content |
|---|---|
| `pct_NNN.pqt` (101 files) | one row per (production_case, variant, QH, beta): `production_case`, `variant`, `ts_utc`, `beta` (rule label, string as in the summary), `price_se4_min/median/mean/max_eur_mwh` across the K draws (rounded to 0.01 €), `share_draws_expensive` (threshold €10), `added_mw_median` (rounded to 1 MW). Float32. Partial rule only, and only for the pairs central × excl_uncertain_zone × 0.011/0.011_cap2000, central × all × 0.011 (to keep the folder small). |
| `summary.pqt`, `summary.csv` | one row per (production_case, variant, expensive_threshold_eur_mwh, pct, beta); thresholds other than €10 only for the central case. beta is a string (`"0.005"`, `"0.011"`, `"0.016"`, `"0.022"`, `"0.0285"` (previous estimate; central case of the main variants only), the cap rules `0.011_cap2000`, `0.011_cap2150` (all but `0.011_cap2000` only for the cap-sensitivity pairs), `"binary"`, `"binary_step5"` (central case of the main variants)). Columns: `n_parks` (drawn), `n_counted`, `mean_counted_gw` and `counted_gw_p5/p95` (nameplate of the drawn subsets), `share_expensive_qh_removed` = mean over draws of 1 − expensive_after/expensive_before, with `_median` and `_p5/_p95` across draws; `mean_price_se4` (mean over QH, then over draws) with `_median` (median over draws of each draw's period mean; the page uses this, step 7e review M2) and `_p5/_p95`; `mean_spread`; `mean_added_mw`; `share_qh_beyond_observed` = share of (draw, QH) with added_mw > 2000 MW; `share_qh_total_beyond_observed` = share of (draw, QH) with actual base wind (method 4b) + added_mw > 2000 MW (the relevant one: beta was fitted on total SE4 wind). |
| `daily_max.pqt` | one row per (pct, local day) for the single daily-max setup (method 7): `production_case`, `variant`, `beta`, `pct`, `day_local` (date, Europe/Stockholm), `n_qh`, `price_se4_actual_max_eur_mwh`, `price_se3_actual_max_eur_mwh`, `price_se4_max_p5/p50/p95_eur_mwh` (quantiles across draws of each draw's daily max). Float64, not rounded. |
| `site.json` | for the website (shape below). |
| `se3_moves.csv` | step 10 (method 8): one row per (production_case, variant, pct, rule ∈ {`spread_only` (beta 0.011, the page's rule), `se3_moves`}) for central × all, central × excl_uncertain_zone: `n_parks`, `beta_spread`, `beta_se3`, `mean_added_mw`, `mean_price_se4` (mean over draws) with `_median`/`_p5`/`_p95`, `mean_price_se3` and `_median`, `mean_daily_max_se4_p50` and `mean_daily_max_se3_p50` (mean over days of the per-day p50 across draws of each draw's daily max, as on the page), `share_expensive_qh_removed` (identical for both rules). |
| `daily_max_se3moves.pqt` | step 10: as `daily_max.pqt` (central, excl_uncertain_zone) for **all three** SE3 rules, column `rule` ∈ {`se3_moves`, `se3_moves_b016`, `se3_after_close`} (review-10 L2), plus `price_se3_max_p5/p50/p95_eur_mwh` (the moving SE3 line). |

Parquet files carry key-value metadata `provisional`, `made_by`, `readme`.

### `site.json` shape

All arrays are indexed like `pct` (101 entries, pct = 0..100). Shares are fractions (0..1),
prices EUR/MWh, power MW unless the key says GW. `<rule>` is one of `"0.005"`, `"0.011"`, `"0.016"`, `"0.022"`,
`"0.011_cap2000"` (every case and variant), the other cap levels (cap-sensitivity
pairs only), and `"0.0285"`, `"binary"`, `"binary_step5"` (central case of `all`/`excl_uncertain_zone` only).

```
{
  provisional: bool,                 # inputs flagged provisional
  generated_by, readme: str,
  k_draws: int,                      # K
  expensive_spread_eur_mwh: 10,      # threshold used everywhere except threshold_sensitivity
  observed_se4_wind_max_mw: 2000,   # extrapolation line, total actual SE4 wind
  betas: ["0.005", "0.011", "0.016", "0.022"], beta_central: "0.011", beta_previous: "0.0285",
  beta_source: {file, sample, filter, spec},       # the beta_history.csv row of the central beta
  production_cases: {low|central|high: {onshore: mult, offshore: mult}},
  cap: {rule: "0.011_cap2000", beta: 0.011, formula: str, base_wind: str, cap_mw: 2000},
  cap_levels: {<cap rule>: cap_mw},              # cap-level sensitivity
  cap_sensitivity_for: [{production_case, variant}],  # where all cap levels were run
  headlines: {central|central_excl|capped: {production_case, variant, rule}},
  baseline: {n_qh, n_expensive, share_expensive, mean_price_se4, mean_price_se3, mean_spread,
             period_start_utc, period_end_utc (exclusive), n_expensive_by_threshold: {"5": n, ...},
             share_qh_base_beyond_observed, mean_base_wind_mw, max_base_wind_mw, p99_base_wind_mw,
             n_qh_base_wind_by_source: {esett, nordpool, proxy}, days_base_wind_nordpool,
             days_base_wind_proxy, mean_proxy_mw, max_proxy_mw, p99_proxy_mw},
  pct: [0..100],
  variants: {
    all|excl_uncertain_zone|municipality_only|government_only|courts_and_county|government_only_excl_uncertain_zone: {
      n_parks: int, total_gw: float,             # counted parks in this variant
      n_offshore: int, decided_by: [str],        # decided_by: [] for the main variants
      grounds: {<rejection.grounds>: n},
      n_parks_at_pct: [int],                     # parks drawn at each pct
      mean_gw: [float],                          # mean nameplate GW of the drawn subsets
      cases: {
        low|central|high: {
          mean_added_mw: [float],
          share_qh_beyond_observed: [float],       # added > 2000 MW
          share_qh_total_beyond_observed: [float], # actual base wind + added > 2000 MW
          rules: { <rule>: {share_removed, share_removed_median, share_removed_p5, share_removed_p95,
                              mean_price_se4, mean_price_se4_median (median over draws of the
                              draw's period-mean price), mean_price_se4_p5, mean_price_se4_p95: [float]} }
        }
      }
    }
  },
  threshold_sensitivity: {           # central production case, main variants only
    all|excl_uncertain_zone: { "<thr>": {n_expensive_before: int,
                                         "0.005"|"0.011"|"0.016"|"0.022": [share_removed]} }
  },
  refuser_variants: {<variant>: [decided_by values]},
  built_all_setups: {central|capped: {production_case, rule}},
  built_all: {                       # pct = 100 of each variant (scalars, not arrays)
    <variant>: {n_parks, total_gw,
                central|capped: {production_case, rule, share_removed, mean_price_se4,
                                    share_qh_total_beyond_observed}}
  },
  daily_max: {                       # method 7; EUR/MWh rounded to 0.01
    headline, production_case, variant, rule, tz, statistic: str,
    days: [iso date], n_qh: [int],    # per local day
    actual_se4, actual_se3: [float],  # real daily max per day
    p5, p50, p95: [[float per day] per pct]   # 101 x days
  }
}
```

## Headline tables (expensive threshold €10 unless stated)

### Site headline: central (production central, all, rule 0.011)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] (median) | mean added MW | added > 2 GW | actual + added > 2 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| central | all | 0.011 | 10 | 10 | 5 | 1.70 | 6.9% [0.2%–29.0%] | 2.0% | 203.7 [183.6–211.0] (207.9) | 830 | 12.3% | 24.8% |
| central | all | 0.011 | 10 | 25 | 13 | 4.42 | 19.7% [1.0%–50.1%] | 15.2% | 192.5 [172.7–209.2] (194.5) | 2161 | 41.3% | 55.3% |
| central | all | 0.011 | 10 | 50 | 26 | 8.76 | 40.0% [13.7%–60.6%] | 43.5% | 178.3 [166.4–196.0] (175.8) | 4280 | 73.4% | 79.0% |
| central | all | 0.011 | 10 | 100 | 51 | 17.01 | 65.8% [65.8%–65.8%] | 65.8% | 163.0 [163.0–163.0] (163.0) | 8305 | 90.3% | 91.7% |

### Site headline: central_excl (production central, excl_uncertain_zone, rule 0.011)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] (median) | mean added MW | added > 2 GW | actual + added > 2 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| central | excl_uncertain_zone | 0.011 | 10 | 10 | 5 | 1.09 | 3.6% [0.2%–12.8%] | 0.7% | 206.5 [196.5–211.1] (209.9) | 501 | 4.6% | 17.5% |
| central | excl_uncertain_zone | 0.011 | 10 | 25 | 13 | 2.90 | 11.1% [0.9%–26.0%] | 10.5% | 198.7 [185.8–209.4] (198.5) | 1334 | 25.8% | 44.0% |
| central | excl_uncertain_zone | 0.011 | 10 | 50 | 25 | 5.68 | 23.8% [7.5%–42.4%] | 23.5% | 188.1 [176.6–201.4] (187.7) | 2610 | 57.8% | 68.3% |
| central | excl_uncertain_zone | 0.011 | 10 | 100 | 50 | 11.51 | 50.3% [50.3%–50.3%] | 50.3% | 171.9 [171.9–171.9] (171.9) | 5299 | 84.4% | 86.1% |

### Site headline: capped (production central, excl_uncertain_zone, rule 0.011_cap2000)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] (median) | mean added MW | added > 2 GW | actual + added > 2 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| central | excl_uncertain_zone | 0.011_cap2000 | 10 | 10 | 5 | 1.09 | 1.9% [0.2%–5.1%] | 0.7% | 208.0 [202.7–211.1] (209.9) | 501 | 4.6% | 17.5% |
| central | excl_uncertain_zone | 0.011_cap2000 | 10 | 25 | 13 | 2.90 | 4.0% [0.8%–6.3%] | 4.7% | 204.3 [201.0–209.5] (203.3) | 1334 | 25.8% | 44.0% |
| central | excl_uncertain_zone | 0.011_cap2000 | 10 | 50 | 25 | 5.68 | 5.8% [3.4%–6.6%] | 6.2% | 201.5 [200.2–204.5] (201.1) | 2610 | 57.8% | 68.3% |
| central | excl_uncertain_zone | 0.011_cap2000 | 10 | 100 | 50 | 11.51 | 6.7% [6.7%–6.7%] | 6.7% | 199.9 [199.9–199.9] (199.9) | 5299 | 84.4% | 86.1% |

### Built all of each group (pct = 100; refuser variants include Aurora)

| variant (refuser) | parks | GW | central (central, 0.011): removed / mean SE4 € | capped (central, 0.011_cap2000): removed / mean SE4 € |
|---|---|---|---|---|
| all | 51 | 17.01 | 65.8% / 163.0 | 7.0% / 199.3 |
| excl_uncertain_zone | 50 | 11.51 | 50.3% / 171.9 | 6.7% / 199.9 |
| municipality_only | 34 | 2.48 | 6.1% / 203.0 | 3.0% / 205.3 |
| government_only | 7 | 14.12 | 63.1% / 165.2 | 7.0% / 199.4 |
| courts_and_county | 10 | 0.42 | 0.6% / 210.1 | 0.6% / 210.1 |
| government_only_excl_uncertain_zone | 6 | 8.62 | 42.8% / 176.4 | 6.6% / 200.2 |

### Cap-level sensitivity (beta 0.011 capped at each level of total SE4 wind)

| case | variant | pct | 0.011_cap2000 (2000 MW): removed mean (median) / mean SE4 median € | 0.011_cap2150 (2150 MW): removed mean (median) / mean SE4 median € | uncapped 0.011 |
|---|---|---|---|---|---|
| central | all | 10 | 2.4% (1.7%) / 208.1 | 2.8% (1.8%) / 208.0 | 6.9% (2.0%) / 207.9 |
| central | all | 25 | 4.8% (5.3%) / 202.2 | 5.7% (6.2%) / 201.4 | 19.7% (15.2%) / 194.5 |
| central | all | 50 | 6.4% (6.8%) / 200.2 | 7.6% (8.0%) / 199.0 | 40.0% (43.5%) / 175.8 |
| central | all | 100 | 7.0% (7.0%) / 199.3 | 8.4% (8.4%) / 197.9 | 65.8% (65.8%) / 163.0 |
| central | excl_uncertain_zone | 10 | 1.9% (0.7%) / 209.9 | 2.1% (0.7%) / 209.9 | 3.6% (0.7%) / 209.9 |
| central | excl_uncertain_zone | 25 | 4.0% (4.7%) / 203.3 | 4.7% (5.4%) / 202.5 | 11.1% (10.5%) / 198.5 |
| central | excl_uncertain_zone | 50 | 5.8% (6.2%) / 201.1 | 6.8% (7.3%) / 200.1 | 23.8% (23.5%) / 187.7 |
| central | excl_uncertain_zone | 100 | 6.7% (6.7%) / 199.9 | 7.9% (7.9%) / 198.6 | 50.3% (50.3%) / 171.9 |
| low | all | 10 | 2.2% (1.4%) / 208.5 | 2.5% (1.5%) / 208.4 | 5.7% (1.6%) / 208.4 |
| low | all | 25 | 4.6% (4.9%) / 202.7 | 5.3% (5.7%) / 202.0 | 16.6% (12.8%) / 196.7 |
| low | all | 50 | 6.3% (6.7%) / 200.4 | 7.5% (7.9%) / 199.2 | 35.0% (36.3%) / 179.4 |
| low | all | 100 | 7.0% (7.0%) / 199.4 | 8.3% (8.3%) / 198.1 | 62.4% (62.4%) / 165.6 |
| low | excl_uncertain_zone | 10 | 1.7% (0.6%) / 210.1 | 1.8% (0.6%) / 210.1 | 2.9% (0.6%) / 210.1 |
| low | excl_uncertain_zone | 25 | 3.7% (4.2%) / 203.8 | 4.3% (4.7%) / 203.2 | 9.3% (8.6%) / 200.2 |
| low | excl_uncertain_zone | 50 | 5.6% (5.9%) / 201.5 | 6.5% (6.9%) / 200.5 | 20.1% (19.9%) / 190.5 |
| low | excl_uncertain_zone | 100 | 6.6% (6.6%) / 200.1 | 7.9% (7.9%) / 198.8 | 44.8% (44.8%) / 175.1 |

### Central production case, all rules, main variants

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] (median) | mean added MW | added > 2 GW | actual + added > 2 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| central | all | 0.005 | 10 | 10 | 5 | 1.70 | 2.6% [0.1%–12.5%] | 0.8% | 207.7 [197.4–211.3] (209.8) | 830 | 12.3% | 24.8% |
| central | all | 0.005 | 10 | 25 | 13 | 4.42 | 7.7% [0.4%–21.3%] | 4.7% | 201.8 [190.0–210.4] (203.4) | 2161 | 41.3% | 55.3% |
| central | all | 0.005 | 10 | 50 | 26 | 8.76 | 17.2% [4.0%–29.1%] | 17.7% | 193.1 [183.5–204.2] (192.4) | 4280 | 73.4% | 79.0% |
| central | all | 0.005 | 10 | 100 | 51 | 17.01 | 36.9% [36.9%–36.9%] | 36.9% | 179.2 [179.2–179.2] (179.2) | 8305 | 90.3% | 91.7% |
| central | all | 0.011 | 10 | 10 | 5 | 1.70 | 6.9% [0.2%–29.0%] | 2.0% | 203.7 [183.6–211.0] (207.9) | 830 | 12.3% | 24.8% |
| central | all | 0.011 | 10 | 25 | 13 | 4.42 | 19.7% [1.0%–50.1%] | 15.2% | 192.5 [172.7–209.2] (194.5) | 2161 | 41.3% | 55.3% |
| central | all | 0.011 | 10 | 50 | 26 | 8.76 | 40.0% [13.7%–60.6%] | 43.5% | 178.3 [166.4–196.0] (175.8) | 4280 | 73.4% | 79.0% |
| central | all | 0.011 | 10 | 100 | 51 | 17.01 | 65.8% [65.8%–65.8%] | 65.8% | 163.0 [163.0–163.0] (163.0) | 8305 | 90.3% | 91.7% |
| central | all | 0.011_cap2000 | 10 | 10 | 5 | 1.70 | 2.4% [0.2%–6.3%] | 1.7% | 207.1 [201.0–211.0] (208.1) | 830 | 12.3% | 24.8% |
| central | all | 0.011_cap2000 | 10 | 25 | 13 | 4.42 | 4.8% [0.9%–6.9%] | 5.3% | 203.0 [199.9–209.3] (202.2) | 2161 | 41.3% | 55.3% |
| central | all | 0.011_cap2000 | 10 | 50 | 26 | 8.76 | 6.4% [5.0%–7.0%] | 6.8% | 200.5 [199.5–202.6] (200.2) | 4280 | 73.4% | 79.0% |
| central | all | 0.011_cap2000 | 10 | 100 | 51 | 17.01 | 7.0% [7.0%–7.0%] | 7.0% | 199.3 [199.3–199.3] (199.3) | 8305 | 90.3% | 91.7% |
| central | all | 0.011_cap2150 | 10 | 10 | 5 | 1.70 | 2.8% [0.2%–7.4%] | 1.8% | 206.7 [199.9–211.0] (208.0) | 830 | 12.3% | 24.8% |
| central | all | 0.011_cap2150 | 10 | 25 | 13 | 4.42 | 5.7% [1.0%–8.2%] | 6.2% | 202.3 [198.7–209.2] (201.4) | 2161 | 41.3% | 55.3% |
| central | all | 0.011_cap2150 | 10 | 50 | 26 | 8.76 | 7.6% [5.8%–8.3%] | 8.0% | 199.4 [198.2–201.8] (199.0) | 4280 | 73.4% | 79.0% |
| central | all | 0.011_cap2150 | 10 | 100 | 51 | 17.01 | 8.4% [8.4%–8.4%] | 8.4% | 197.9 [197.9–197.9] (197.9) | 8305 | 90.3% | 91.7% |
| central | all | 0.016 | 10 | 10 | 5 | 1.70 | 10.6% [0.3%–45.4%] | 2.8% | 200.9 [175.0–210.8] (206.3) | 830 | 12.3% | 24.8% |
| central | all | 0.016 | 10 | 25 | 13 | 4.42 | 28.2% [1.7%–62.8%] | 23.3% | 186.7 [165.3–208.2] (187.9) | 2161 | 41.3% | 55.3% |
| central | all | 0.016 | 10 | 50 | 26 | 8.76 | 52.2% [20.8%–70.5%] | 57.6% | 171.1 [160.2–189.9] (168.0) | 4280 | 73.4% | 79.0% |
| central | all | 0.016 | 10 | 100 | 51 | 17.01 | 74.8% [74.8%–74.8%] | 74.8% | 157.5 [157.5–157.5] (157.5) | 8305 | 90.3% | 91.7% |
| central | all | 0.022 | 10 | 10 | 5 | 1.70 | 14.3% [0.4%–56.4%] | 4.1% | 198.1 [168.5–210.6] (204.4) | 830 | 12.3% | 24.8% |
| central | all | 0.022 | 10 | 25 | 13 | 4.42 | 36.1% [2.3%–70.3%] | 33.1% | 181.5 [160.2–207.0] (181.2) | 2161 | 41.3% | 55.3% |
| central | all | 0.022 | 10 | 50 | 26 | 8.76 | 61.4% [28.8%–77.4%] | 67.0% | 165.5 [155.8–183.4] (162.5) | 4280 | 73.4% | 79.0% |
| central | all | 0.022 | 10 | 100 | 51 | 17.01 | 80.2% [80.2%–80.2%] | 80.2% | 153.5 [153.5–153.5] (153.5) | 8305 | 90.3% | 91.7% |
| central | all | 0.0285 | 10 | 10 | 5 | 1.70 | 17.7% [0.5%–65.2%] | 6.7% | 195.6 [163.9–210.3] (202.4) | 830 | 12.3% | 24.8% |
| central | all | 0.0285 | 10 | 25 | 13 | 4.42 | 42.9% [3.0%–76.1%] | 44.8% | 177.2 [156.6–205.7] (175.2) | 2161 | 41.3% | 55.3% |
| central | all | 0.0285 | 10 | 50 | 26 | 8.76 | 67.9% [39.8%–81.2%] | 72.9% | 161.4 [152.8–177.6] (158.8) | 4280 | 73.4% | 79.0% |
| central | all | 0.0285 | 10 | 100 | 51 | 17.01 | 83.6% [83.6%–83.6%] | 83.6% | 150.7 [150.7–150.7] (150.7) | 8305 | 90.3% | 91.7% |
| central | all | binary | 10 | 10 | 5 | 1.70 | 17.6% [0.5%–65.2%] | 6.7% | 204.4 [176.7–211.4] (210.3) | 830 | 12.3% | 24.8% |
| central | all | binary | 10 | 25 | 13 | 4.42 | 42.9% [3.0%–76.1%] | 44.7% | 191.1 [167.6–211.1] (192.9) | 2161 | 41.3% | 55.3% |
| central | all | binary | 10 | 50 | 26 | 8.76 | 67.9% [39.8%–81.1%] | 72.9% | 174.0 [162.3–195.7] (170.6) | 4280 | 73.4% | 79.0% |
| central | all | binary | 10 | 100 | 51 | 17.01 | 83.6% [83.6%–83.6%] | 83.6% | 159.8 [159.8–159.8] (159.8) | 8305 | 90.3% | 91.7% |
| central | all | binary_step5 | 10 | 10 | 5 | 1.70 | 34.2% [0.0%–86.2%] | 34.4% | 187.7 [151.1–211.5] (189.7) | 830 | 12.3% | 24.8% |
| central | all | binary_step5 | 10 | 25 | 13 | 4.42 | 69.5% [21.1%–93.9%] | 75.2% | 162.6 [145.0–199.2] (158.1) | 2161 | 41.3% | 55.3% |
| central | all | binary_step5 | 10 | 50 | 26 | 8.76 | 89.5% [71.7%–97.0%] | 92.5% | 148.0 [142.2–160.6] (146.0) | 4280 | 73.4% | 79.0% |
| central | all | binary_step5 | 10 | 100 | 51 | 17.01 | 98.1% [98.1%–98.1%] | 98.1% | 141.3 [141.3–141.3] (141.3) | 8305 | 90.3% | 91.7% |
| central | excl_uncertain_zone | 0.005 | 10 | 10 | 5 | 1.09 | 1.2% [0.1%–3.8%] | 0.3% | 209.2 [204.5–211.3] (210.8) | 501 | 4.6% | 17.5% |
| central | excl_uncertain_zone | 0.005 | 10 | 25 | 13 | 2.90 | 3.9% [0.4%–10.1%] | 3.2% | 205.4 [198.7–210.6] (205.4) | 1334 | 25.8% | 44.0% |
| central | excl_uncertain_zone | 0.005 | 10 | 50 | 25 | 5.68 | 9.3% [2.5%–17.1%] | 8.9% | 199.8 [192.8–206.8] (199.8) | 2610 | 57.8% | 68.3% |
| central | excl_uncertain_zone | 0.005 | 10 | 100 | 50 | 11.51 | 21.9% [21.9%–21.9%] | 21.9% | 189.1 [189.1–189.1] (189.1) | 5299 | 84.4% | 86.1% |
| central | excl_uncertain_zone | 0.011 | 10 | 10 | 5 | 1.09 | 3.6% [0.2%–12.8%] | 0.7% | 206.5 [196.5–211.1] (209.9) | 501 | 4.6% | 17.5% |
| central | excl_uncertain_zone | 0.011 | 10 | 25 | 13 | 2.90 | 11.1% [0.9%–26.0%] | 10.5% | 198.7 [185.8–209.4] (198.5) | 1334 | 25.8% | 44.0% |
| central | excl_uncertain_zone | 0.011 | 10 | 50 | 25 | 5.68 | 23.8% [7.5%–42.4%] | 23.5% | 188.1 [176.6–201.4] (187.7) | 2610 | 57.8% | 68.3% |
| central | excl_uncertain_zone | 0.011 | 10 | 100 | 50 | 11.51 | 50.3% [50.3%–50.3%] | 50.3% | 171.9 [171.9–171.9] (171.9) | 5299 | 84.4% | 86.1% |
| central | excl_uncertain_zone | 0.011_cap2000 | 10 | 10 | 5 | 1.09 | 1.9% [0.2%–5.1%] | 0.7% | 208.0 [202.7–211.1] (209.9) | 501 | 4.6% | 17.5% |
| central | excl_uncertain_zone | 0.011_cap2000 | 10 | 25 | 13 | 2.90 | 4.0% [0.8%–6.3%] | 4.7% | 204.3 [201.0–209.5] (203.3) | 1334 | 25.8% | 44.0% |
| central | excl_uncertain_zone | 0.011_cap2000 | 10 | 50 | 25 | 5.68 | 5.8% [3.4%–6.6%] | 6.2% | 201.5 [200.2–204.5] (201.1) | 2610 | 57.8% | 68.3% |
| central | excl_uncertain_zone | 0.011_cap2000 | 10 | 100 | 50 | 11.51 | 6.7% [6.7%–6.7%] | 6.7% | 199.9 [199.9–199.9] (199.9) | 5299 | 84.4% | 86.1% |
| central | excl_uncertain_zone | 0.011_cap2150 | 10 | 10 | 5 | 1.09 | 2.1% [0.2%–5.9%] | 0.7% | 207.7 [201.9–211.1] (209.9) | 501 | 4.6% | 17.5% |
| central | excl_uncertain_zone | 0.011_cap2150 | 10 | 25 | 13 | 2.90 | 4.7% [0.9%–7.5%] | 5.4% | 203.6 [199.9–209.5] (202.5) | 1334 | 25.8% | 44.0% |
| central | excl_uncertain_zone | 0.011_cap2150 | 10 | 50 | 25 | 5.68 | 6.8% [4.0%–7.8%] | 7.3% | 200.5 [199.0–204.0] (200.1) | 2610 | 57.8% | 68.3% |
| central | excl_uncertain_zone | 0.011_cap2150 | 10 | 100 | 50 | 11.51 | 7.9% [7.9%–7.9%] | 7.9% | 198.6 [198.6–198.6] (198.6) | 5299 | 84.4% | 86.1% |
| central | excl_uncertain_zone | 0.016 | 10 | 10 | 5 | 1.09 | 5.9% [0.3%–19.8%] | 1.0% | 204.4 [190.5–210.9] (209.2) | 501 | 4.6% | 17.5% |
| central | excl_uncertain_zone | 0.016 | 10 | 25 | 13 | 2.90 | 17.3% [1.5%–40.8%] | 16.9% | 193.9 [177.4–208.5] (193.1) | 1334 | 25.8% | 44.0% |
| central | excl_uncertain_zone | 0.016 | 10 | 50 | 25 | 5.68 | 35.5% [12.4%–56.2%] | 36.0% | 180.8 [168.7–197.2] (179.6) | 2610 | 57.8% | 68.3% |
| central | excl_uncertain_zone | 0.016 | 10 | 100 | 50 | 11.51 | 62.9% [62.9%–62.9%] | 62.9% | 164.7 [164.7–164.7] (164.7) | 5299 | 84.4% | 86.1% |
| central | excl_uncertain_zone | 0.022 | 10 | 10 | 5 | 1.09 | 8.6% [0.4%–27.7%] | 1.6% | 202.2 [184.3–210.6] (208.4) | 501 | 4.6% | 17.5% |
| central | excl_uncertain_zone | 0.022 | 10 | 25 | 13 | 2.90 | 24.2% [2.0%–52.7%] | 24.2% | 189.0 [170.6–207.4] (187.3) | 1334 | 25.8% | 44.0% |
| central | excl_uncertain_zone | 0.022 | 10 | 50 | 25 | 5.68 | 46.4% [17.1%–65.7%] | 49.3% | 174.3 [163.1–192.5] (172.5) | 2610 | 57.8% | 68.3% |
| central | excl_uncertain_zone | 0.022 | 10 | 100 | 50 | 11.51 | 71.1% [71.1%–71.1%] | 71.1% | 159.7 [159.7–159.7] (159.7) | 5299 | 84.4% | 86.1% |
| central | excl_uncertain_zone | 0.0285 | 10 | 10 | 5 | 1.09 | 11.3% [0.5%–38.1%] | 2.1% | 200.0 [178.3–210.4] (207.5) | 501 | 4.6% | 17.5% |
| central | excl_uncertain_zone | 0.0285 | 10 | 25 | 13 | 2.90 | 31.0% [2.6%–61.7%] | 31.5% | 184.6 [165.7–206.3] (181.8) | 1334 | 25.8% | 44.0% |
| central | excl_uncertain_zone | 0.0285 | 10 | 50 | 25 | 5.68 | 54.8% [22.5%–71.9%] | 58.4% | 169.4 [159.3–187.8] (167.3) | 2610 | 57.8% | 68.3% |
| central | excl_uncertain_zone | 0.0285 | 10 | 100 | 50 | 11.51 | 76.4% [76.4%–76.4%] | 76.4% | 156.2 [156.2–156.2] (156.2) | 5299 | 84.4% | 86.1% |
| central | excl_uncertain_zone | binary | 10 | 10 | 5 | 1.09 | 11.3% [0.5%–38.1%] | 2.1% | 208.0 [197.2–211.4] (211.2) | 501 | 4.6% | 17.5% |
| central | excl_uncertain_zone | binary | 10 | 25 | 13 | 2.90 | 30.9% [2.6%–61.7%] | 31.5% | 199.1 [180.0–211.2] (201.1) | 1334 | 25.8% | 44.0% |
| central | excl_uncertain_zone | binary | 10 | 50 | 25 | 5.68 | 54.7% [22.5%–71.9%] | 58.4% | 184.6 [171.3–205.1] (182.8) | 2610 | 57.8% | 68.3% |
| central | excl_uncertain_zone | binary | 10 | 100 | 50 | 11.51 | 76.4% [76.4%–76.4%] | 76.4% | 167.3 [167.3–167.3] (167.3) | 5299 | 84.4% | 86.1% |
| central | excl_uncertain_zone | binary_step5 | 10 | 10 | 5 | 1.09 | 26.4% [0.0%–71.9%] | 3.3% | 193.1 [160.4–211.5] (210.2) | 501 | 4.6% | 17.5% |
| central | excl_uncertain_zone | binary_step5 | 10 | 25 | 13 | 2.90 | 60.1% [16.5%–86.0%] | 67.0% | 169.3 [151.2–202.0] (164.1) | 1334 | 25.8% | 44.0% |
| central | excl_uncertain_zone | binary_step5 | 10 | 50 | 25 | 5.68 | 81.8% [61.4%–92.5%] | 84.5% | 153.5 [145.7–167.1] (151.8) | 2610 | 57.8% | 68.3% |
| central | excl_uncertain_zone | binary_step5 | 10 | 100 | 50 | 11.51 | 95.5% [95.5%–95.5%] | 95.5% | 143.3 [143.3–143.3] (143.3) | 5299 | 84.4% | 86.1% |

### Production-case sensitivity (variant all, beta 0.011)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] (median) | mean added MW | added > 2 GW | actual + added > 2 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| central | all | 0.011 | 10 | 10 | 5 | 1.70 | 6.9% [0.2%–29.0%] | 2.0% | 203.7 [183.6–211.0] (207.9) | 830 | 12.3% | 24.8% |
| central | all | 0.011 | 10 | 25 | 13 | 4.42 | 19.7% [1.0%–50.1%] | 15.2% | 192.5 [172.7–209.2] (194.5) | 2161 | 41.3% | 55.3% |
| central | all | 0.011 | 10 | 50 | 26 | 8.76 | 40.0% [13.7%–60.6%] | 43.5% | 178.3 [166.4–196.0] (175.8) | 4280 | 73.4% | 79.0% |
| central | all | 0.011 | 10 | 100 | 51 | 17.01 | 65.8% [65.8%–65.8%] | 65.8% | 163.0 [163.0–163.0] (163.0) | 8305 | 90.3% | 91.7% |
| high | all | 0.011 | 10 | 10 | 5 | 1.70 | 7.4% [0.2%–31.1%] | 2.1% | 203.2 [182.1–211.0] (207.6) | 891 | 13.6% | 26.0% |
| high | all | 0.011 | 10 | 25 | 13 | 4.42 | 21.1% [1.2%–52.4%] | 16.4% | 191.4 [171.3–208.9] (193.4) | 2320 | 44.2% | 57.2% |
| high | all | 0.011 | 10 | 50 | 26 | 8.76 | 42.4% [14.9%–63.3%] | 46.6% | 176.9 [165.1–194.8] (174.2) | 4594 | 75.3% | 80.3% |
| high | all | 0.011 | 10 | 100 | 51 | 17.01 | 67.8% [67.8%–67.8%] | 67.8% | 161.9 [161.9–161.9] (161.9) | 8916 | 91.2% | 92.4% |
| low | all | 0.011 | 10 | 10 | 5 | 1.70 | 5.7% [0.2%–24.8%] | 1.6% | 204.7 [186.8–211.1] (208.4) | 713 | 9.5% | 22.3% |
| low | all | 0.011 | 10 | 25 | 13 | 4.42 | 16.6% [0.9%–43.3%] | 12.8% | 194.6 [176.2–209.4] (196.7) | 1856 | 35.4% | 51.5% |
| low | all | 0.011 | 10 | 50 | 26 | 8.76 | 35.0% [11.3%–55.9%] | 36.3% | 181.3 [169.3–197.9] (179.4) | 3675 | 69.2% | 76.0% |
| low | all | 0.011 | 10 | 100 | 51 | 17.01 | 62.4% [62.4%–62.4%] | 62.4% | 165.6 [165.6–165.6] (165.6) | 7133 | 88.9% | 90.3% |

### Expensive-threshold sensitivity (central case, variant all)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] (median) | mean added MW | added > 2 GW | actual + added > 2 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| central | all | 0.005 | 5 | 25 | 13 | 4.42 | 6.6% [0.8%–18.5%] | 4.1% | 201.8 [190.0–210.4] (203.4) | 2161 | 41.3% | 55.3% |
| central | all | 0.005 | 5 | 100 | 51 | 17.01 | 32.8% [32.8%–32.8%] | 32.8% | 179.2 [179.2–179.2] (179.2) | 8305 | 90.3% | 91.7% |
| central | all | 0.005 | 10 | 25 | 13 | 4.42 | 7.7% [0.4%–21.3%] | 4.7% | 201.8 [190.0–210.4] (203.4) | 2161 | 41.3% | 55.3% |
| central | all | 0.005 | 10 | 100 | 51 | 17.01 | 36.9% [36.9%–36.9%] | 36.9% | 179.2 [179.2–179.2] (179.2) | 8305 | 90.3% | 91.7% |
| central | all | 0.005 | 20 | 25 | 13 | 4.42 | 11.0% [0.5%–25.2%] | 9.1% | 201.8 [190.0–210.4] (203.4) | 2161 | 41.3% | 55.3% |
| central | all | 0.005 | 20 | 100 | 51 | 17.01 | 43.7% [43.7%–43.7%] | 43.7% | 179.2 [179.2–179.2] (179.2) | 8305 | 90.3% | 91.7% |
| central | all | 0.011 | 5 | 25 | 13 | 4.42 | 17.8% [1.3%–47.5%] | 13.1% | 192.5 [172.7–209.2] (194.5) | 2161 | 41.3% | 55.3% |
| central | all | 0.011 | 5 | 100 | 51 | 17.01 | 65.1% [65.1%–65.1%] | 65.1% | 163.0 [163.0–163.0] (163.0) | 8305 | 90.3% | 91.7% |
| central | all | 0.011 | 10 | 25 | 13 | 4.42 | 19.7% [1.0%–50.1%] | 15.2% | 192.5 [172.7–209.2] (194.5) | 2161 | 41.3% | 55.3% |
| central | all | 0.011 | 10 | 100 | 51 | 17.01 | 65.8% [65.8%–65.8%] | 65.8% | 163.0 [163.0–163.0] (163.0) | 8305 | 90.3% | 91.7% |
| central | all | 0.011 | 20 | 25 | 13 | 4.42 | 23.8% [1.8%–53.7%] | 19.8% | 192.5 [172.7–209.2] (194.5) | 2161 | 41.3% | 55.3% |
| central | all | 0.011 | 20 | 100 | 51 | 17.01 | 68.0% [68.0%–68.0%] | 68.0% | 163.0 [163.0–163.0] (163.0) | 8305 | 90.3% | 91.7% |
| central | all | 0.016 | 5 | 25 | 13 | 4.42 | 26.3% [1.6%–61.2%] | 20.9% | 186.7 [165.3–208.2] (187.9) | 2161 | 41.3% | 55.3% |
| central | all | 0.016 | 5 | 100 | 51 | 17.01 | 73.9% [73.9%–73.9%] | 73.9% | 157.5 [157.5–157.5] (157.5) | 8305 | 90.3% | 91.7% |
| central | all | 0.016 | 10 | 25 | 13 | 4.42 | 28.2% [1.7%–62.8%] | 23.3% | 186.7 [165.3–208.2] (187.9) | 2161 | 41.3% | 55.3% |
| central | all | 0.016 | 10 | 100 | 51 | 17.01 | 74.8% [74.8%–74.8%] | 74.8% | 157.5 [157.5–157.5] (157.5) | 8305 | 90.3% | 91.7% |
| central | all | 0.016 | 20 | 25 | 13 | 4.42 | 32.0% [3.2%–64.8%] | 27.6% | 186.7 [165.3–208.2] (187.9) | 2161 | 41.3% | 55.3% |
| central | all | 0.016 | 20 | 100 | 51 | 17.01 | 76.2% [76.2%–76.2%] | 76.2% | 157.5 [157.5–157.5] (157.5) | 8305 | 90.3% | 91.7% |
| central | all | 0.022 | 5 | 25 | 13 | 4.42 | 34.3% [2.2%–69.6%] | 29.6% | 181.5 [160.2–207.0] (181.2) | 2161 | 41.3% | 55.3% |
| central | all | 0.022 | 5 | 100 | 51 | 17.01 | 79.8% [79.8%–79.8%] | 79.8% | 153.5 [153.5–153.5] (153.5) | 8305 | 90.3% | 91.7% |
| central | all | 0.022 | 10 | 25 | 13 | 4.42 | 36.1% [2.3%–70.3%] | 33.1% | 181.5 [160.2–207.0] (181.2) | 2161 | 41.3% | 55.3% |
| central | all | 0.022 | 10 | 100 | 51 | 17.01 | 80.2% [80.2%–80.2%] | 80.2% | 153.5 [153.5–153.5] (153.5) | 8305 | 90.3% | 91.7% |
| central | all | 0.022 | 20 | 25 | 13 | 4.42 | 39.8% [4.8%–71.9%] | 39.8% | 181.5 [160.2–207.0] (181.2) | 2161 | 41.3% | 55.3% |
| central | all | 0.022 | 20 | 100 | 51 | 17.01 | 80.8% [80.8%–80.8%] | 80.8% | 153.5 [153.5–153.5] (153.5) | 8305 | 90.3% | 91.7% |

### Daily maximum SE4 price (method 7: production central, excl_uncertain_zone, rule 0.011)

| pct | mean of daily max SE4, p50 [p5–p95 per day, averaged] €/MWh | days with p50 below actual | same p50 with beta 0.016 (sensitivity) € | mean actual daily max SE3 € |
|---|---|---|---|---|
| 0 | 301.0 [301.0–301.0] | 0 of 64 | 301.0 | 215.7 |
| 10 | 299.4 [285.6–300.6] | 63 of 64 | 298.7 | 215.7 |
| 25 | 288.3 [274.5–299.0] | 63 of 64 | 283.0 | 215.7 |
| 50 | 277.1 [264.6–291.3] | 63 of 64 | 268.4 | 215.7 |
| 75 | 266.1 [259.9–277.9] | 63 of 64 | 255.9 | 215.7 |
| 100 | 258.9 [258.9–258.9] | 63 of 64 | 249.2 | 215.7 |

The "p5–p95" column is the mean over days of each day's p5 and p95 across draws.

### Step 10: `spread_only` (beta 0.011) vs `se3_moves` (central production; method 8)

| variant | pct | rule | mean SE4 (median over draws) € (vs spread_only) | mean daily max SE4 (p50) € (vs spread_only) | mean SE3 (median) € | mean daily max SE3 (p50) € |
|---|---|---|---|---|---|---|
| all | 25 | spread_only | 194.5 (+0.0%) | 284.2 (+0.0%) | 139.4 | 215.7 |
| all | 25 | se3_moves | 154.2 (-20.7%) | 244.9 (-13.8%) | 99.1 | 175.0 |
| all | 25 | se3_moves_b016 | 171.9 (-11.6%) | 262.7 (-7.6%) | 116.8 | 192.8 |
| all | 25 | se3_after_close | 192.3 (-1.1%) | 283.5 (-0.2%) | 137.3 | 214.3 |
| all | 50 | spread_only | 175.8 (+0.0%) | 262.6 (+0.0%) | 139.4 | 215.7 |
| all | 50 | se3_moves | 112.6 (-36.0%) | 192.2 (-26.8%) | 76.3 | 145.1 |
| all | 50 | se3_moves_b016 | 129.4 (-26.4%) | 215.4 (-18.0%) | 93.1 | 166.2 |
| all | 50 | se3_after_close | 161.3 (-8.3%) | 256.5 (-2.3%) | 124.8 | 208.1 |
| all | 100 | spread_only | 163.0 (+0.0%) | 247.3 (+0.0%) | 139.4 | 215.7 |
| all | 100 | se3_moves | 87.7 (-46.2%) | 161.1 (-34.9%) | 64.1 | 128.4 |
| all | 100 | se3_moves_b016 | 100.5 (-38.3%) | 179.6 (-27.4%) | 76.9 | 146.3 |
| all | 100 | se3_after_close | 124.8 (-23.4%) | 215.9 (-12.7%) | 101.3 | 182.1 |
| excl_uncertain_zone | 25 | spread_only | 198.5 (+0.0%) | 288.3 (+0.0%) | 139.4 | 215.7 |
| excl_uncertain_zone | 25 | se3_moves | 166.2 (-16.3%) | 257.9 (-10.5%) | 107.1 | 183.7 |
| excl_uncertain_zone | 25 | se3_moves_b016 | 181.1 (-8.7%) | 272.0 (-5.7%) | 122.1 | 198.1 |
| excl_uncertain_zone | 25 | se3_after_close | 197.3 (-0.6%) | 287.8 (-0.2%) | 138.3 | 214.6 |
| excl_uncertain_zone | 50 | spread_only | 187.7 (+0.0%) | 277.1 (+0.0%) | 139.4 | 215.7 |
| excl_uncertain_zone | 50 | se3_moves | 137.0 (-27.0%) | 224.3 (-19.0%) | 88.7 | 162.1 |
| excl_uncertain_zone | 50 | se3_moves_b016 | 155.8 (-17.0%) | 246.0 (-11.2%) | 107.5 | 183.3 |
| excl_uncertain_zone | 50 | se3_after_close | 182.2 (-2.9%) | 275.3 (-0.6%) | 134.0 | 213.1 |
| excl_uncertain_zone | 100 | spread_only | 171.9 (+0.0%) | 258.9 (+0.0%) | 139.4 | 215.7 |
| excl_uncertain_zone | 100 | se3_moves | 104.7 (-39.1%) | 185.5 (-28.3%) | 72.2 | 141.8 |
| excl_uncertain_zone | 100 | se3_moves_b016 | 120.6 (-29.9%) | 205.6 (-20.6%) | 88.0 | 160.7 |
| excl_uncertain_zone | 100 | se3_after_close | 151.0 (-12.2%) | 247.8 (-4.3%) | 118.5 | 203.3 |

## Run log

- counted flag source: 61 parks from TOML (arkona, asmoarp-navlinge, aspeland, aurora, baltic-offshore-beta, berg-floxhult, bivatrygg, blekinge-offshore-2016, blekinge-offshore-2024, blotskog, boon-kistiga, bostorp-2017, bostorp-2025, brakne-hoby, byholma, cirrus, ebbegarde, falkenbergsmotet, fallnaveka, grano, grasgarde, grashult, grindtorpet, hanger, herrakra-vraneke, hogehult, holm-tonshult-1-5, hyllstorp, kanna, karnebo, karsamala, kronoback, liasjon, ljunga, mortelek, mortorp, mosjoberg, neptunus, nycklemossen, rosendal-lydinge-benarp, sallebraten, simmarp, sjollen, skackarp, skane-havsvindpark, skarvesjo, skogle, sodra-victoria, stora-middelgrund, stora-moshult, stora-moshult-2015, sydkustens-vind, taggen, tonshult, triton, trolleholm, trollestorp, ulatofta, urasa, valgrundet, vimmelstorp), 0 from INDEX.md
- check ok: BETA_CENTRAL 0.011 = beta_history.csv pooled_2021_2026/lag24_spread_gt30/c13_cons:se4_wind 0.0105 [0.0049, 0.0204] (1-day blocks; 3-day [0.0038, 0.0223]; constrained fit, approximate CI), 9387 QH / 200 days, max actual SE4 wind on the sample 2058 MW; sensitivity BETA_SENSITIVITY 0.016 = pooled_2021_2026/lag24_spread_gt30/c 0.0164 [0.0043, 0.0279], 9536 QH / 202 days
- check ok: refuser variants partition the counted set (municipality_only 34, government_only 7, courts_and_county 10 = 51 parks, 17.01 GW); municipality_only 34, courts_and_county 10, government_only_excl_uncertain_zone 6 partition excl_uncertain_zone (50 parks)
- check ok: pct=0 reproduces actual SE4 prices exactly (min/median/max bit-exact, mean to 1e-9; all cases, variants, betas, binary rules, thresholds)
- check ok: share removed (mean) is non-decreasing in pct for every case/variant/threshold/rule; with nested subsets this holds per draw, not only in expectation
- check ok (central, all): beta ordering holds at every pct; binary(headroom_alt_to_10) vs beta 0.0285 (previous estimate) share removed max |diff| = 0.0002
- check ok (central, excl_uncertain_zone): beta ordering holds at every pct; binary(headroom_alt_to_10) vs beta 0.0285 (previous estimate) share removed max |diff| = 0.0003
- check ok: beta ordering (share removed up, mean price and its median down) at every threshold over 0.005, 0.011, 0.016, 0.022 (+0.0285 where run); capped rules ordered by cap level and never beat the uncapped beta 0.011 (the cap binds in 2482 (group, pct) cells)
- check ok: production-case ordering low <= central <= high at every pct/rule
- check ok: pct=100 has a single subset (p5 == p95)
- check ok: share_qh_total_beyond_observed (actual base wind + added) >= share_qh_beyond_observed (added alone) everywhere
- check ok (central, excl_uncertain_zone, 0.011): daily max at pct=0 equals the actual SE4 daily max bit-exactly (every draw, p5/p50/p95); each draw's daily max is non-increasing from one subset size to the next (nested subsets), so p50 is non-increasing in pct
- note: the real SE4 daily max is below the real SE3 daily max on 2 of 64 days (2026-11-17, 2026-12-09); the bars (p50) are below the SE3 daily max on exactly 2 days (2026-11-17, 2026-12-09), 202 of 6464 (pct, day) cells. The model only closes a positive spread per QH, so it never pushes a day below the SE3 line by itself
- check ok: daily max p50 with the sensitivity beta 0.016 (same draws) is <= the central 0.011 one in every (pct, day), equal to the actual at pct=0 and non-increasing in pct; mean over days at 50 %: 268.4 vs 277.1 €/MWh
- check ok: BETA_SE3_CENTRAL 0.032 = beta_history.csv pooled_2021_2026/lag24_spread_gt30/c/se3 0.0322 [0.0157, 0.0481]
- check ok (se3 rules se3_moves, se3_moves_b016, se3_after_close; central x all, central x excl_uncertain_zone): pct=0 reproduces the actual SE4 price and the SE4/SE3 daily max bit-exactly; SE4_new >= SE3_new (where spread > 0) and SE3_new >= min(SE2, SE3) in every (draw, QH); SE4_new <= spread-only SE4 everywhere (max diff 0.00e+00); per draw the daily max is <= spread-only and non-increasing in subset size; the SE4-SE3 spread equals the spread-only rule's (share removed identical); for se3_moves the SE2 floor binds in 49.8% of (draw, QH) cells
- note: SE3 is at or below SE2 in 246 of 6148 QH (below by > €0.001 in 213); there SE3 cannot fall (floor = min(SE2, SE3), so pct = 0 stays the actual price)

## Assumptions and caveats

- **Extrapolation.** beta was estimated on actual SE4 wind of about 0–2
  GW (six Q4s never exceeded 2.15 GW). The column `share_qh_beyond_observed` shows how often the added MW alone goes beyond
  that range; `share_qh_total_beyond_observed` (actual SE4 wind + added) is the relevant
  one, because beta was fitted on total SE4 wind, and it is always the larger of the two. It
  grows quickly with pct, driven by the large offshore parks (see the headline tables). A linear spread response far outside the observed range
  is an assumption, not a finding; the true response may saturate (export limits, SE3→SE4
  flow reversal) or steepen. History (step 8 review M3) shows the per-MW effect flattening
  above ~1.5 GW of total SE4 wind, and the state-dependent beta is lower (~0.009–0.012) in
  low-spread states, so a constant beta tends to overstate the reduction as added wind pulls
  a QH towards the SE3 price.
- **Floor at the SE3 price.** More wind cannot take SE4 below SE3 in this model. In reality
  a large SE4 surplus could push SE4 below SE3 or make SE3 cheaper too; ignored.
- **No second-order effects.** DE/DK2/LT/PL and SE3 prices are held at their actual values;
  flows, flow-based domains, hydro scheduling and grid reinforcements do not respond.
- **Co-movement, not structure.** beta is a regression slope of the spread on SE4 wind with
  controls (DE and DK1/DK2 wind among them; research/9-dk-controls.md, research/review-8-history.md),
  not a market model.
- **"As if built".** All drawn parks run with Q4 2026 weather at modern turbines; refused
  parks would not all exist by 2026 even if approved (TASK.md caveats).
- **By count, not capacity.** The counted set is dominated in GW by a few offshore parks
  (variant all: 9 offshore parks hold most of the
  17.0 GW), so outcomes at a given pct vary widely between draws
  (see p5/p95), and at low pct the mean is well above the median draw (whether a large
  offshore park is in the subset). The p5–p95 band is park-choice variance only; it does not
  include beta, production or model uncertainty. Review 6 measured, at K = 500, a Monte Carlo
  error of about ±1.5–2 points on the mean and several points on p5/p95; with K = 2000 that
  is roughly halved (±1 point on the mean). The median is reported next to the mean because
  at low pct they differ a lot.
- **Cap level.** The `0.011_cap2000` comparison depends on the chosen line
  (2000 MW of total actual SE4 wind); see the cap-level sensitivity table.
- **Who refused.** Most of the GW are offshore parks refused by the government (see the
  "built all of each group" table); the municipal vetoes alone are a much smaller effect.
- **Inputs.** Park TOMLs (step 2b) and production (step 4) are final and reviewed.
  Market data has a gap on 2026-10-01..11 (not fetched; see data/market/README.md).
