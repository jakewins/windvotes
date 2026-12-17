# data/sim — Monte Carlo: SE4 prices if N% of the refused parks had been built

Step 6 in TASK.md. Made by `tools/simulate-parks-built/simulate_parks_built.py`:

    uv run --package simulate-parks-built simulate-parks-built

It is deterministic (seeded) and rewrites everything in this folder from the inputs below,
including this README. Runtime of the last run: 627 s. Status: Inputs are not flagged provisional.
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

## Inputs (last run; git HEAD 6f0e5bb)

| file | mtime | sha256[:16] |
|---|---|---|
| `data/market/prices.pqt` | 2026-12-13 22:46 | `d38375080ef4f46d` |
| `data/market/headroom_alt.pqt` | 2026-12-14 09:01 | `cdddc6063c1c0a57` |
| `data/market/headroom.pqt` | 2026-12-13 22:46 | `5180d998b1d0bceb` |
| `data/market-history/q4_2026.pqt` | 2026-12-14 09:38 | `5a373c2dd57d3129` |
| `data/market/se4_prodcons.pqt` | 2026-12-14 08:58 | `d6c54b41ba0d7772` |
| `data/market/beta_history.csv` | 2026-12-16 15:01 | `f456bdeb8bba3c09` |
| `data/vetoed-production.pqt` | 2026-12-17 14:13 | `f0a009c7cf48b0b8` |
| `data/vetoed-production-parks.csv` | 2026-12-17 14:13 | `d24dd38070ca1e43` |
| `data/wind-parks/INDEX.md` | 2026-12-17 14:18 | `88bbccf0876cf325` |
| `data/wind-parks/arkona.toml` | 2026-12-13 23:54 | `f1ea723e7a52fb34` |
| `data/wind-parks/asmoarp-navlinge.toml` | 2026-12-13 23:31 | `2684076d474321a1` |
| `data/wind-parks/aspeland.toml` | 2026-12-13 23:44 | `f7bdffb7e2caf727` |
| `data/wind-parks/aurora.toml` | 2026-12-13 23:56 | `83c0edc970a4f4cb` |
| `data/wind-parks/baltic-offshore-beta.toml` | 2026-12-13 23:58 | `b25b3c9d762fd3e9` |
| `data/wind-parks/berg-floxhult.toml` | 2026-12-13 23:52 | `1899862b7ebf682d` |
| `data/wind-parks/bivatrygg.toml` | 2026-12-17 12:58 | `20e0edb6dc830663` |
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
| `data/wind-parks/fallnaveka.toml` | 2026-12-17 12:58 | `492d86aa9ee32ace` |
| `data/wind-parks/grano.toml` | 2026-12-13 23:46 | `c484fd97fd5b1264` |
| `data/wind-parks/grasgarde.toml` | 2026-12-13 23:50 | `60c9bb162f0040ec` |
| `data/wind-parks/grashult.toml` | 2026-12-17 12:58 | `f1be2601e26b6f69` |
| `data/wind-parks/grindtorpet.toml` | 2026-12-17 12:58 | `ca6cfda5b5a42faa` |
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
| `data/wind-parks/sallebraten.toml` | 2026-12-17 12:58 | `ca02825c6583a78c` |
| `data/wind-parks/simmarp.toml` | 2026-12-13 23:51 | `0f8317e775667b87` |
| `data/wind-parks/sjollen.toml` | 2026-12-17 14:13 | `345a95b54a774fc9` |
| `data/wind-parks/skackarp.toml` | 2026-12-13 23:49 | `1d8334c26481533d` |
| `data/wind-parks/skane-havsvindpark.toml` | 2026-12-13 23:54 | `00a1d39f765fa5d4` |
| `data/wind-parks/skarvesjo.toml` | 2026-12-14 00:07 | `bc57f6a16bceb1bb` |
| `data/wind-parks/skogle.toml` | 2026-12-13 23:56 | `7b9b6bd3f9e026a2` |
| `data/wind-parks/sodra-victoria.toml` | 2026-12-17 14:15 | `cfe6bcf6b186b413` |
| `data/wind-parks/stora-middelgrund.toml` | 2026-12-13 23:56 | `23644ad46d4cb0f3` |
| `data/wind-parks/stora-moshult-2015.toml` | 2026-12-13 23:53 | `cf2e71edcf547b55` |
| `data/wind-parks/stora-moshult.toml` | 2026-12-13 23:55 | `3b041d933690d1ae` |
| `data/wind-parks/sydkustens-vind.toml` | 2026-12-13 23:56 | `ca28d37635b672ac` |
| `data/wind-parks/taggen.toml` | 2026-12-14 00:07 | `147d47adec427156` |
| `data/wind-parks/tonshult.toml` | 2026-12-13 23:44 | `1bf65f7972d65992` |
| `data/wind-parks/triton.toml` | 2026-12-13 23:53 | `358418f801f1e8aa` |
| `data/wind-parks/trolleholm.toml` | 2026-12-13 23:45 | `dcb2a354066262e7` |
| `data/wind-parks/trollestorp.toml` | 2026-12-17 12:58 | `7347bd094467e0e3` |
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
- **all**: 48 parks (8 offshore), 16.58 GW nameplate.
- **excl_uncertain_zone**: 47 parks (7 offshore), 11.08 GW nameplate.
- **municipality_only**: 31 parks (2 offshore), 2.05 GW nameplate.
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
  `municipality_only`: municipal_veto 31;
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
| central | all | 0.011 | 10 | 10 | 5 | 1.78 | 7.3% [0.2%–30.6%] | 2.3% | 203.3 [182.6–211.0] (207.0) | 878 | 13.3% | 26.2% |
| central | all | 0.011 | 10 | 25 | 12 | 4.25 | 19.1% [0.9%–49.4%] | 14.2% | 193.0 [173.1–209.6] (195.4) | 2096 | 39.7% | 53.9% |
| central | all | 0.011 | 10 | 50 | 24 | 8.35 | 38.5% [12.3%–60.1%] | 41.0% | 179.3 [166.6–197.3] (177.2) | 4113 | 71.6% | 77.8% |
| central | all | 0.011 | 10 | 100 | 48 | 16.58 | 65.6% [65.6%–65.6%] | 65.6% | 163.2 [163.2–163.2] (163.2) | 8166 | 90.1% | 91.4% |

### Site headline: central_excl (production central, excl_uncertain_zone, rule 0.011)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] (median) | mean added MW | added > 2 GW | actual + added > 2 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| central | excl_uncertain_zone | 0.011 | 10 | 10 | 5 | 1.18 | 4.1% [0.2%–14.5%] | 1.1% | 206.1 [195.1–211.1] (209.1) | 549 | 6.0% | 19.2% |
| central | excl_uncertain_zone | 0.011 | 10 | 25 | 12 | 2.79 | 10.8% [0.7%–25.7%] | 9.8% | 199.1 [185.9–209.9] (198.8) | 1295 | 24.3% | 42.7% |
| central | excl_uncertain_zone | 0.011 | 10 | 50 | 24 | 5.64 | 24.0% [6.6%–42.4%] | 23.9% | 188.1 [176.6–202.3] (187.5) | 2624 | 57.7% | 68.3% |
| central | excl_uncertain_zone | 0.011 | 10 | 100 | 47 | 11.08 | 49.7% [49.7%–49.7%] | 49.7% | 172.5 [172.5–172.5] (172.5) | 5160 | 84.0% | 85.8% |

### Site headline: capped (production central, excl_uncertain_zone, rule 0.011_cap2000)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] (median) | mean added MW | added > 2 GW | actual + added > 2 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| central | excl_uncertain_zone | 0.011_cap2000 | 10 | 10 | 5 | 1.18 | 2.0% [0.2%–5.3%] | 1.0% | 207.8 [202.3–211.1] (209.1) | 549 | 6.0% | 19.2% |
| central | excl_uncertain_zone | 0.011_cap2000 | 10 | 25 | 12 | 2.79 | 3.9% [0.6%–6.3%] | 4.7% | 204.4 [201.0–209.9] (203.4) | 1295 | 24.3% | 42.7% |
| central | excl_uncertain_zone | 0.011_cap2000 | 10 | 50 | 24 | 5.64 | 5.8% [3.2%–6.6%] | 6.2% | 201.6 [200.2–204.8] (201.1) | 2624 | 57.7% | 68.3% |
| central | excl_uncertain_zone | 0.011_cap2000 | 10 | 100 | 47 | 11.08 | 6.7% [6.7%–6.7%] | 6.7% | 199.9 [199.9–199.9] (199.9) | 5160 | 84.0% | 85.8% |

### Built all of each group (pct = 100; refuser variants include Aurora)

| variant (refuser) | parks | GW | central (central, 0.011): removed / mean SE4 € | capped (central, 0.011_cap2000): removed / mean SE4 € |
|---|---|---|---|---|
| all | 48 | 16.58 | 65.6% / 163.2 | 7.0% / 199.3 |
| excl_uncertain_zone | 47 | 11.08 | 49.7% / 172.5 | 6.7% / 199.9 |
| municipality_only | 31 | 2.05 | 4.2% / 204.3 | 2.8% / 205.8 |
| government_only | 7 | 14.12 | 63.1% / 165.2 | 7.0% / 199.4 |
| courts_and_county | 10 | 0.42 | 0.6% / 210.1 | 0.6% / 210.1 |
| government_only_excl_uncertain_zone | 6 | 8.62 | 42.8% / 176.4 | 6.6% / 200.2 |

### Cap-level sensitivity (beta 0.011 capped at each level of total SE4 wind)

| case | variant | pct | 0.011_cap2000 (2000 MW): removed mean (median) / mean SE4 median € | 0.011_cap2150 (2150 MW): removed mean (median) / mean SE4 median € | uncapped 0.011 |
|---|---|---|---|---|---|
| central | all | 10 | 2.6% (1.9%) / 207.4 | 2.9% (2.0%) / 207.2 | 7.3% (2.3%) / 207.0 |
| central | all | 25 | 4.7% (5.2%) / 202.4 | 5.5% (6.1%) / 201.6 | 19.1% (14.2%) / 195.4 |
| central | all | 50 | 6.4% (6.6%) / 200.2 | 7.5% (7.9%) / 199.0 | 38.5% (41.0%) / 177.2 |
| central | all | 100 | 7.0% (7.0%) / 199.3 | 8.4% (8.4%) / 198.0 | 65.6% (65.6%) / 163.2 |
| central | excl_uncertain_zone | 10 | 2.0% (1.0%) / 209.1 | 2.2% (1.1%) / 209.1 | 4.1% (1.1%) / 209.1 |
| central | excl_uncertain_zone | 25 | 3.9% (4.7%) / 203.4 | 4.5% (5.3%) / 202.7 | 10.8% (9.8%) / 198.8 |
| central | excl_uncertain_zone | 50 | 5.8% (6.2%) / 201.1 | 6.8% (7.4%) / 200.1 | 24.0% (23.9%) / 187.5 |
| central | excl_uncertain_zone | 100 | 6.7% (6.7%) / 199.9 | 7.9% (7.9%) / 198.6 | 49.7% (49.7%) / 172.5 |
| low | all | 10 | 2.3% (1.6%) / 207.9 | 2.6% (1.8%) / 207.7 | 6.0% (2.0%) / 207.6 |
| low | all | 25 | 4.5% (4.8%) / 202.9 | 5.2% (5.5%) / 202.2 | 16.0% (11.7%) / 197.5 |
| low | all | 50 | 6.2% (6.5%) / 200.5 | 7.4% (7.8%) / 199.3 | 33.6% (33.5%) / 180.8 |
| low | all | 100 | 7.0% (7.0%) / 199.4 | 8.3% (8.3%) / 198.1 | 61.6% (61.6%) / 165.9 |
| low | excl_uncertain_zone | 10 | 1.8% (0.9%) / 209.4 | 2.0% (1.0%) / 209.4 | 3.3% (1.0%) / 209.4 |
| low | excl_uncertain_zone | 25 | 3.6% (4.1%) / 203.9 | 4.2% (4.6%) / 203.3 | 8.9% (8.2%) / 200.5 |
| low | excl_uncertain_zone | 50 | 5.6% (6.0%) / 201.5 | 6.5% (7.1%) / 200.5 | 20.3% (20.4%) / 190.3 |
| low | excl_uncertain_zone | 100 | 6.6% (6.6%) / 200.1 | 7.8% (7.8%) / 198.9 | 43.8% (43.8%) / 175.7 |

### Central production case, all rules, main variants

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] (median) | mean added MW | added > 2 GW | actual + added > 2 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| central | all | 0.005 | 10 | 10 | 5 | 1.78 | 2.8% [0.1%–13.3%] | 0.9% | 207.5 [196.7–211.3] (209.4) | 878 | 13.3% | 26.2% |
| central | all | 0.005 | 10 | 25 | 12 | 4.25 | 7.5% [0.4%–20.7%] | 4.3% | 202.1 [190.3–210.6] (203.9) | 2096 | 39.7% | 53.9% |
| central | all | 0.005 | 10 | 50 | 24 | 8.35 | 16.4% [3.6%–28.6%] | 16.6% | 193.8 [183.8–204.9] (193.4) | 4113 | 71.6% | 77.8% |
| central | all | 0.005 | 10 | 100 | 48 | 16.58 | 35.9% [35.9%–35.9%] | 35.9% | 179.5 [179.5–179.5] (179.5) | 8166 | 90.1% | 91.4% |
| central | all | 0.011 | 10 | 10 | 5 | 1.78 | 7.3% [0.2%–30.6%] | 2.3% | 203.3 [182.6–211.0] (207.0) | 878 | 13.3% | 26.2% |
| central | all | 0.011 | 10 | 25 | 12 | 4.25 | 19.1% [0.9%–49.4%] | 14.2% | 193.0 [173.1–209.6] (195.4) | 2096 | 39.7% | 53.9% |
| central | all | 0.011 | 10 | 50 | 24 | 8.35 | 38.5% [12.3%–60.1%] | 41.0% | 179.3 [166.6–197.3] (177.2) | 4113 | 71.6% | 77.8% |
| central | all | 0.011 | 10 | 100 | 48 | 16.58 | 65.6% [65.6%–65.6%] | 65.6% | 163.2 [163.2–163.2] (163.2) | 8166 | 90.1% | 91.4% |
| central | all | 0.011_cap2000 | 10 | 10 | 5 | 1.78 | 2.6% [0.2%–6.3%] | 1.9% | 206.9 [200.8–211.0] (207.4) | 878 | 13.3% | 26.2% |
| central | all | 0.011_cap2000 | 10 | 25 | 12 | 4.25 | 4.7% [0.8%–6.8%] | 5.2% | 203.2 [199.9–209.6] (202.4) | 2096 | 39.7% | 53.9% |
| central | all | 0.011_cap2000 | 10 | 50 | 24 | 8.35 | 6.4% [4.7%–7.0%] | 6.6% | 200.6 [199.5–202.9] (200.2) | 4113 | 71.6% | 77.8% |
| central | all | 0.011_cap2000 | 10 | 100 | 48 | 16.58 | 7.0% [7.0%–7.0%] | 7.0% | 199.3 [199.3–199.3] (199.3) | 8166 | 90.1% | 91.4% |
| central | all | 0.011_cap2150 | 10 | 10 | 5 | 1.78 | 2.9% [0.2%–7.5%] | 2.0% | 206.5 [199.7–211.0] (207.2) | 878 | 13.3% | 26.2% |
| central | all | 0.011_cap2150 | 10 | 25 | 12 | 4.25 | 5.5% [0.9%–8.2%] | 6.1% | 202.5 [198.7–209.6] (201.6) | 2096 | 39.7% | 53.9% |
| central | all | 0.011_cap2150 | 10 | 50 | 24 | 8.35 | 7.5% [5.5%–8.3%] | 7.9% | 199.5 [198.2–202.2] (199.0) | 4113 | 71.6% | 77.8% |
| central | all | 0.011_cap2150 | 10 | 100 | 48 | 16.58 | 8.4% [8.4%–8.4%] | 8.4% | 198.0 [198.0–198.0] (198.0) | 8166 | 90.1% | 91.4% |
| central | all | 0.016 | 10 | 10 | 5 | 1.78 | 11.2% [0.3%–47.4%] | 3.6% | 200.3 [174.0–210.9] (205.0) | 878 | 13.3% | 26.2% |
| central | all | 0.016 | 10 | 25 | 12 | 4.25 | 27.4% [1.4%–62.2%] | 21.5% | 187.3 [165.7–208.7] (189.1) | 2096 | 39.7% | 53.9% |
| central | all | 0.016 | 10 | 50 | 24 | 8.35 | 50.7% [18.7%–70.3%] | 55.4% | 172.0 [160.4–191.7] (169.2) | 4113 | 71.6% | 77.8% |
| central | all | 0.016 | 10 | 100 | 48 | 16.58 | 74.4% [74.4%–74.4%] | 74.4% | 157.7 [157.7–157.7] (157.7) | 8166 | 90.1% | 91.4% |
| central | all | 0.022 | 10 | 10 | 5 | 1.78 | 15.2% [0.4%–58.6%] | 6.5% | 197.3 [167.5–210.6] (202.7) | 878 | 13.3% | 26.2% |
| central | all | 0.022 | 10 | 25 | 12 | 4.25 | 35.2% [1.9%–69.8%] | 30.2% | 182.2 [160.6–207.7] (182.5) | 2096 | 39.7% | 53.9% |
| central | all | 0.022 | 10 | 50 | 24 | 8.35 | 59.9% [25.9%–77.0%] | 65.4% | 166.4 [156.1–185.6] (163.4) | 4113 | 71.6% | 77.8% |
| central | all | 0.022 | 10 | 100 | 48 | 16.58 | 79.9% [79.9%–79.9%] | 79.9% | 153.7 [153.7–153.7] (153.7) | 8166 | 90.1% | 91.4% |
| central | all | 0.0285 | 10 | 10 | 5 | 1.78 | 18.8% [0.5%–66.6%] | 8.7% | 194.7 [163.1–210.4] (200.2) | 878 | 13.3% | 26.2% |
| central | all | 0.0285 | 10 | 25 | 12 | 4.25 | 41.7% [2.5%–75.5%] | 41.6% | 178.0 [157.0–206.6] (176.6) | 2096 | 39.7% | 53.9% |
| central | all | 0.0285 | 10 | 50 | 24 | 8.35 | 66.5% [35.4%–80.9%] | 71.4% | 162.3 [153.1–179.8] (159.5) | 4113 | 71.6% | 77.8% |
| central | all | 0.0285 | 10 | 100 | 48 | 16.58 | 83.4% [83.4%–83.4%] | 83.4% | 150.9 [150.9–150.9] (150.9) | 8166 | 90.1% | 91.4% |
| central | all | binary | 10 | 10 | 5 | 1.78 | 18.8% [0.5%–66.6%] | 8.7% | 203.9 [175.7–211.4] (209.8) | 878 | 13.3% | 26.2% |
| central | all | binary | 10 | 25 | 12 | 4.25 | 41.7% [2.5%–75.5%] | 41.6% | 191.7 [168.0–211.2] (194.9) | 2096 | 39.7% | 53.9% |
| central | all | binary | 10 | 50 | 24 | 8.35 | 66.5% [35.3%–80.8%] | 71.3% | 175.0 [162.6–198.7] (171.8) | 4113 | 71.6% | 77.8% |
| central | all | binary | 10 | 100 | 48 | 16.58 | 83.4% [83.4%–83.4%] | 83.4% | 160.1 [160.1–160.1] (160.1) | 8166 | 90.1% | 91.4% |
| central | all | binary_step5 | 10 | 10 | 5 | 1.78 | 36.1% [0.0%–87.6%] | 41.4% | 186.2 [150.1–211.5] (182.4) | 878 | 13.3% | 26.2% |
| central | all | binary_step5 | 10 | 25 | 12 | 4.25 | 67.8% [12.4%–93.8%] | 73.6% | 163.8 [145.2–204.4] (159.3) | 2096 | 39.7% | 53.9% |
| central | all | binary_step5 | 10 | 50 | 24 | 8.35 | 88.6% [69.4%–96.8%] | 91.9% | 148.7 [142.5–162.0] (146.6) | 4113 | 71.6% | 77.8% |
| central | all | binary_step5 | 10 | 100 | 48 | 16.58 | 98.0% [98.0%–98.0%] | 98.0% | 141.4 [141.4–141.4] (141.4) | 8166 | 90.1% | 91.4% |
| central | excl_uncertain_zone | 0.005 | 10 | 10 | 5 | 1.18 | 1.4% [0.1%–4.4%] | 0.5% | 209.0 [203.8–211.3] (210.4) | 549 | 6.0% | 19.2% |
| central | excl_uncertain_zone | 0.005 | 10 | 25 | 12 | 2.79 | 3.8% [0.3%–10.0%] | 3.1% | 205.6 [198.8–210.7] (205.6) | 1295 | 24.3% | 42.7% |
| central | excl_uncertain_zone | 0.005 | 10 | 50 | 24 | 5.64 | 9.4% [2.2%–17.1%] | 9.0% | 199.7 [192.8–207.2] (199.7) | 2624 | 57.7% | 68.3% |
| central | excl_uncertain_zone | 0.005 | 10 | 100 | 47 | 11.08 | 21.4% [21.4%–21.4%] | 21.4% | 189.6 [189.6–189.6] (189.6) | 5160 | 84.0% | 85.8% |
| central | excl_uncertain_zone | 0.011 | 10 | 10 | 5 | 1.18 | 4.1% [0.2%–14.5%] | 1.1% | 206.1 [195.1–211.1] (209.1) | 549 | 6.0% | 19.2% |
| central | excl_uncertain_zone | 0.011 | 10 | 25 | 12 | 2.79 | 10.8% [0.7%–25.7%] | 9.8% | 199.1 [185.9–209.9] (198.8) | 1295 | 24.3% | 42.7% |
| central | excl_uncertain_zone | 0.011 | 10 | 50 | 24 | 5.64 | 24.0% [6.6%–42.4%] | 23.9% | 188.1 [176.6–202.3] (187.5) | 2624 | 57.7% | 68.3% |
| central | excl_uncertain_zone | 0.011 | 10 | 100 | 47 | 11.08 | 49.7% [49.7%–49.7%] | 49.7% | 172.5 [172.5–172.5] (172.5) | 5160 | 84.0% | 85.8% |
| central | excl_uncertain_zone | 0.011_cap2000 | 10 | 10 | 5 | 1.18 | 2.0% [0.2%–5.3%] | 1.0% | 207.8 [202.3–211.1] (209.1) | 549 | 6.0% | 19.2% |
| central | excl_uncertain_zone | 0.011_cap2000 | 10 | 25 | 12 | 2.79 | 3.9% [0.6%–6.3%] | 4.7% | 204.4 [201.0–209.9] (203.4) | 1295 | 24.3% | 42.7% |
| central | excl_uncertain_zone | 0.011_cap2000 | 10 | 50 | 24 | 5.64 | 5.8% [3.2%–6.6%] | 6.2% | 201.6 [200.2–204.8] (201.1) | 2624 | 57.7% | 68.3% |
| central | excl_uncertain_zone | 0.011_cap2000 | 10 | 100 | 47 | 11.08 | 6.7% [6.7%–6.7%] | 6.7% | 199.9 [199.9–199.9] (199.9) | 5160 | 84.0% | 85.8% |
| central | excl_uncertain_zone | 0.011_cap2150 | 10 | 10 | 5 | 1.18 | 2.2% [0.2%–6.1%] | 1.1% | 207.5 [201.5–211.1] (209.1) | 549 | 6.0% | 19.2% |
| central | excl_uncertain_zone | 0.011_cap2150 | 10 | 25 | 12 | 2.79 | 4.5% [0.7%–7.5%] | 5.3% | 203.8 [199.9–209.9] (202.7) | 1295 | 24.3% | 42.7% |
| central | excl_uncertain_zone | 0.011_cap2150 | 10 | 50 | 24 | 5.64 | 6.8% [3.7%–7.8%] | 7.4% | 200.6 [199.0–204.3] (200.1) | 2624 | 57.7% | 68.3% |
| central | excl_uncertain_zone | 0.011_cap2150 | 10 | 100 | 47 | 11.08 | 7.9% [7.9%–7.9%] | 7.9% | 198.6 [198.6–198.6] (198.6) | 5160 | 84.0% | 85.8% |
| central | excl_uncertain_zone | 0.016 | 10 | 10 | 5 | 1.18 | 6.6% [0.3%–22.7%] | 1.8% | 203.8 [188.7–210.9] (208.0) | 549 | 6.0% | 19.2% |
| central | excl_uncertain_zone | 0.016 | 10 | 25 | 12 | 2.79 | 16.7% [1.0%–40.5%] | 16.2% | 194.4 [177.6–209.1] (193.6) | 1295 | 24.3% | 42.7% |
| central | excl_uncertain_zone | 0.016 | 10 | 50 | 24 | 5.64 | 35.8% [10.9%–56.3%] | 36.5% | 180.7 [168.7–198.3] (179.4) | 2624 | 57.7% | 68.3% |
| central | excl_uncertain_zone | 0.016 | 10 | 100 | 47 | 11.08 | 62.2% [62.2%–62.2%] | 62.2% | 165.1 [165.1–165.1] (165.1) | 5160 | 84.0% | 85.8% |
| central | excl_uncertain_zone | 0.022 | 10 | 10 | 5 | 1.18 | 9.6% [0.4%–31.2%] | 2.6% | 201.4 [182.1–210.7] (206.7) | 549 | 6.0% | 19.2% |
| central | excl_uncertain_zone | 0.022 | 10 | 25 | 12 | 2.79 | 23.6% [1.6%–52.4%] | 23.3% | 189.6 [170.7–208.3] (188.0) | 1295 | 24.3% | 42.7% |
| central | excl_uncertain_zone | 0.022 | 10 | 50 | 24 | 5.64 | 46.6% [15.5%–65.8%] | 49.9% | 174.3 [163.1–193.9] (172.3) | 2624 | 57.7% | 68.3% |
| central | excl_uncertain_zone | 0.022 | 10 | 100 | 47 | 11.08 | 70.7% [70.7%–70.7%] | 70.7% | 160.1 [160.1–160.1] (160.1) | 5160 | 84.0% | 85.8% |
| central | excl_uncertain_zone | 0.0285 | 10 | 10 | 5 | 1.18 | 12.5% [0.5%–43.4%] | 3.3% | 199.1 [176.1–210.4] (205.4) | 549 | 6.0% | 19.2% |
| central | excl_uncertain_zone | 0.0285 | 10 | 25 | 12 | 2.79 | 30.0% [2.1%–61.6%] | 30.1% | 185.4 [165.7–207.3] (182.6) | 1295 | 24.3% | 42.7% |
| central | excl_uncertain_zone | 0.0285 | 10 | 50 | 24 | 5.64 | 54.8% [20.5%–71.9%] | 59.0% | 169.4 [159.3–189.5] (167.2) | 2624 | 57.7% | 68.3% |
| central | excl_uncertain_zone | 0.0285 | 10 | 100 | 47 | 11.08 | 76.1% [76.1%–76.1%] | 76.1% | 156.5 [156.5–156.5] (156.5) | 5160 | 84.0% | 85.8% |
| central | excl_uncertain_zone | binary | 10 | 10 | 5 | 1.18 | 12.5% [0.5%–43.4%] | 3.3% | 207.4 [193.9–211.5] (211.0) | 549 | 6.0% | 19.2% |
| central | excl_uncertain_zone | binary | 10 | 25 | 12 | 2.79 | 30.0% [2.1%–61.6%] | 30.1% | 199.5 [180.1–211.2] (201.9) | 1295 | 24.3% | 42.7% |
| central | excl_uncertain_zone | binary | 10 | 50 | 24 | 5.64 | 54.8% [20.5%–71.9%] | 59.0% | 184.5 [171.2–206.0] (182.3) | 2624 | 57.7% | 68.3% |
| central | excl_uncertain_zone | binary | 10 | 100 | 47 | 11.08 | 76.1% [76.1%–76.1%] | 76.1% | 167.6 [167.6–167.6] (167.6) | 5160 | 84.0% | 85.8% |
| central | excl_uncertain_zone | binary_step5 | 10 | 10 | 5 | 1.18 | 28.5% [0.0%–74.1%] | 23.8% | 191.6 [158.9–211.5] (197.6) | 549 | 6.0% | 19.2% |
| central | excl_uncertain_zone | binary_step5 | 10 | 25 | 12 | 2.79 | 58.1% [2.8%–86.0%] | 66.1% | 170.7 [151.2–210.0] (164.7) | 1295 | 24.3% | 42.7% |
| central | excl_uncertain_zone | binary_step5 | 10 | 50 | 24 | 5.64 | 81.7% [58.6%–92.4%] | 84.6% | 153.7 [145.8–169.0] (151.8) | 2624 | 57.7% | 68.3% |
| central | excl_uncertain_zone | binary_step5 | 10 | 100 | 47 | 11.08 | 95.3% [95.3%–95.3%] | 95.3% | 143.5 [143.5–143.5] (143.5) | 5160 | 84.0% | 85.8% |

### Production-case sensitivity (variant all, beta 0.011)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] (median) | mean added MW | added > 2 GW | actual + added > 2 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| central | all | 0.011 | 10 | 10 | 5 | 1.78 | 7.3% [0.2%–30.6%] | 2.3% | 203.3 [182.6–211.0] (207.0) | 878 | 13.3% | 26.2% |
| central | all | 0.011 | 10 | 25 | 12 | 4.25 | 19.1% [0.9%–49.4%] | 14.2% | 193.0 [173.1–209.6] (195.4) | 2096 | 39.7% | 53.9% |
| central | all | 0.011 | 10 | 50 | 24 | 8.35 | 38.5% [12.3%–60.1%] | 41.0% | 179.3 [166.6–197.3] (177.2) | 4113 | 71.6% | 77.8% |
| central | all | 0.011 | 10 | 100 | 48 | 16.58 | 65.6% [65.6%–65.6%] | 65.6% | 163.2 [163.2–163.2] (163.2) | 8166 | 90.1% | 91.4% |
| high | all | 0.011 | 10 | 10 | 5 | 1.78 | 7.9% [0.2%–32.9%] | 2.6% | 202.7 [181.1–211.0] (206.7) | 943 | 14.6% | 27.6% |
| high | all | 0.011 | 10 | 25 | 12 | 4.25 | 20.5% [0.9%–51.9%] | 15.5% | 192.0 [171.7–209.3] (194.3) | 2249 | 42.8% | 55.8% |
| high | all | 0.011 | 10 | 50 | 24 | 8.35 | 40.8% [13.4%–62.8%] | 44.0% | 177.8 [165.3–196.3] (175.6) | 4413 | 73.6% | 79.2% |
| high | all | 0.011 | 10 | 100 | 48 | 16.58 | 67.3% [67.3%–67.3%] | 67.3% | 162.1 [162.1–162.1] (162.1) | 8763 | 90.9% | 92.2% |
| low | all | 0.011 | 10 | 10 | 5 | 1.78 | 6.0% [0.2%–25.8%] | 2.0% | 204.3 [185.9–211.1] (207.6) | 754 | 10.5% | 23.7% |
| low | all | 0.011 | 10 | 25 | 12 | 4.25 | 16.0% [0.8%–42.3%] | 11.7% | 195.1 [176.6–209.7] (197.5) | 1799 | 33.9% | 50.1% |
| low | all | 0.011 | 10 | 50 | 24 | 8.35 | 33.6% [9.8%–55.3%] | 33.5% | 182.3 [169.6–199.1] (180.8) | 3531 | 67.3% | 74.7% |
| low | all | 0.011 | 10 | 100 | 48 | 16.58 | 61.6% [61.6%–61.6%] | 61.6% | 165.9 [165.9–165.9] (165.9) | 7010 | 88.7% | 90.0% |

### Expensive-threshold sensitivity (central case, variant all)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] (median) | mean added MW | added > 2 GW | actual + added > 2 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| central | all | 0.005 | 5 | 25 | 12 | 4.25 | 6.4% [0.6%–18.1%] | 3.8% | 202.1 [190.3–210.6] (203.9) | 2096 | 39.7% | 53.9% |
| central | all | 0.005 | 5 | 100 | 48 | 16.58 | 32.1% [32.1%–32.1%] | 32.1% | 179.5 [179.5–179.5] (179.5) | 8166 | 90.1% | 91.4% |
| central | all | 0.005 | 10 | 25 | 12 | 4.25 | 7.5% [0.4%–20.7%] | 4.3% | 202.1 [190.3–210.6] (203.9) | 2096 | 39.7% | 53.9% |
| central | all | 0.005 | 10 | 100 | 48 | 16.58 | 35.9% [35.9%–35.9%] | 35.9% | 179.5 [179.5–179.5] (179.5) | 8166 | 90.1% | 91.4% |
| central | all | 0.005 | 20 | 25 | 12 | 4.25 | 10.6% [0.4%–24.8%] | 8.4% | 202.1 [190.3–210.6] (203.9) | 2096 | 39.7% | 53.9% |
| central | all | 0.005 | 20 | 100 | 48 | 16.58 | 43.0% [43.0%–43.0%] | 43.0% | 179.5 [179.5–179.5] (179.5) | 8166 | 90.1% | 91.4% |
| central | all | 0.011 | 5 | 25 | 12 | 4.25 | 17.2% [1.2%–46.7%] | 11.8% | 193.0 [173.1–209.6] (195.4) | 2096 | 39.7% | 53.9% |
| central | all | 0.011 | 5 | 100 | 48 | 16.58 | 64.9% [64.9%–64.9%] | 64.9% | 163.2 [163.2–163.2] (163.2) | 8166 | 90.1% | 91.4% |
| central | all | 0.011 | 10 | 25 | 12 | 4.25 | 19.1% [0.9%–49.4%] | 14.2% | 193.0 [173.1–209.6] (195.4) | 2096 | 39.7% | 53.9% |
| central | all | 0.011 | 10 | 100 | 48 | 16.58 | 65.6% [65.6%–65.6%] | 65.6% | 163.2 [163.2–163.2] (163.2) | 8166 | 90.1% | 91.4% |
| central | all | 0.011 | 20 | 25 | 12 | 4.25 | 23.1% [1.4%–53.3%] | 18.6% | 193.0 [173.1–209.6] (195.4) | 2096 | 39.7% | 53.9% |
| central | all | 0.011 | 20 | 100 | 48 | 16.58 | 67.6% [67.6%–67.6%] | 67.6% | 163.2 [163.2–163.2] (163.2) | 8166 | 90.1% | 91.4% |
| central | all | 0.016 | 5 | 25 | 12 | 4.25 | 25.6% [1.4%–60.7%] | 19.2% | 187.3 [165.7–208.7] (189.1) | 2096 | 39.7% | 53.9% |
| central | all | 0.016 | 5 | 100 | 48 | 16.58 | 73.6% [73.6%–73.6%] | 73.6% | 157.7 [157.7–157.7] (157.7) | 8166 | 90.1% | 91.4% |
| central | all | 0.016 | 10 | 25 | 12 | 4.25 | 27.4% [1.4%–62.2%] | 21.5% | 187.3 [165.7–208.7] (189.1) | 2096 | 39.7% | 53.9% |
| central | all | 0.016 | 10 | 100 | 48 | 16.58 | 74.4% [74.4%–74.4%] | 74.4% | 157.7 [157.7–157.7] (157.7) | 8166 | 90.1% | 91.4% |
| central | all | 0.016 | 20 | 25 | 12 | 4.25 | 31.2% [2.3%–64.3%] | 25.9% | 187.3 [165.7–208.7] (189.1) | 2096 | 39.7% | 53.9% |
| central | all | 0.016 | 20 | 100 | 48 | 16.58 | 75.9% [75.9%–75.9%] | 75.9% | 157.7 [157.7–157.7] (157.7) | 8166 | 90.1% | 91.4% |
| central | all | 0.022 | 5 | 25 | 12 | 4.25 | 33.4% [1.9%–69.2%] | 27.5% | 182.2 [160.6–207.7] (182.5) | 2096 | 39.7% | 53.9% |
| central | all | 0.022 | 5 | 100 | 48 | 16.58 | 79.6% [79.6%–79.6%] | 79.6% | 153.7 [153.7–153.7] (153.7) | 8166 | 90.1% | 91.4% |
| central | all | 0.022 | 10 | 25 | 12 | 4.25 | 35.2% [1.9%–69.8%] | 30.2% | 182.2 [160.6–207.7] (182.5) | 2096 | 39.7% | 53.9% |
| central | all | 0.022 | 10 | 100 | 48 | 16.58 | 79.9% [79.9%–79.9%] | 79.9% | 153.7 [153.7–153.7] (153.7) | 8166 | 90.1% | 91.4% |
| central | all | 0.022 | 20 | 25 | 12 | 4.25 | 38.8% [3.9%–71.3%] | 36.7% | 182.2 [160.6–207.7] (182.5) | 2096 | 39.7% | 53.9% |
| central | all | 0.022 | 20 | 100 | 48 | 16.58 | 80.6% [80.6%–80.6%] | 80.6% | 153.7 [153.7–153.7] (153.7) | 8166 | 90.1% | 91.4% |

### Daily maximum SE4 price (method 7: production central, excl_uncertain_zone, rule 0.011)

| pct | mean of daily max SE4, p50 [p5–p95 per day, averaged] €/MWh | days with p50 below actual | same p50 with beta 0.016 (sensitivity) € | mean actual daily max SE3 € |
|---|---|---|---|---|
| 0 | 301.0 [301.0–301.0] | 0 of 64 | 301.0 | 215.7 |
| 10 | 298.8 [284.1–300.6] | 63 of 64 | 297.8 | 215.7 |
| 25 | 288.8 [274.7–299.4] | 63 of 64 | 283.7 | 215.7 |
| 50 | 276.5 [264.6–292.1] | 63 of 64 | 267.8 | 215.7 |
| 75 | 267.1 [260.6–280.0] | 63 of 64 | 257.0 | 215.7 |
| 100 | 259.6 [259.6–259.6] | 63 of 64 | 249.8 | 215.7 |

The "p5–p95" column is the mean over days of each day's p5 and p95 across draws.

### Step 10: `spread_only` (beta 0.011) vs `se3_moves` (central production; method 8)

| variant | pct | rule | mean SE4 (median over draws) € (vs spread_only) | mean daily max SE4 (p50) € (vs spread_only) | mean SE3 (median) € | mean daily max SE3 (p50) € |
|---|---|---|---|---|---|---|
| all | 25 | spread_only | 195.4 (+0.0%) | 285.0 (+0.0%) | 139.4 | 215.7 |
| all | 25 | se3_moves | 156.7 (-19.8%) | 247.3 (-13.2%) | 100.7 | 176.6 |
| all | 25 | se3_moves_b016 | 174.0 (-11.0%) | 264.5 (-7.2%) | 118.0 | 193.7 |
| all | 25 | se3_after_close | 193.6 (-0.9%) | 284.4 (-0.2%) | 137.5 | 214.4 |
| all | 50 | spread_only | 177.2 (+0.0%) | 264.1 (+0.0%) | 139.4 | 215.7 |
| all | 50 | se3_moves | 115.6 (-34.8%) | 194.9 (-26.2%) | 77.6 | 146.6 |
| all | 50 | se3_moves_b016 | 132.6 (-25.2%) | 218.6 (-17.2%) | 94.7 | 167.9 |
| all | 50 | se3_after_close | 164.2 (-7.3%) | 258.6 (-2.1%) | 126.3 | 208.8 |
| all | 100 | spread_only | 163.2 (+0.0%) | 247.6 (+0.0%) | 139.4 | 215.7 |
| all | 100 | se3_moves | 88.2 (-46.0%) | 161.7 (-34.7%) | 64.3 | 128.9 |
| all | 100 | se3_moves_b016 | 101.1 (-38.1%) | 180.4 (-27.1%) | 77.3 | 146.8 |
| all | 100 | se3_after_close | 125.6 (-23.0%) | 217.1 (-12.3%) | 101.8 | 183.0 |
| excl_uncertain_zone | 25 | spread_only | 198.8 (+0.0%) | 288.8 (+0.0%) | 139.4 | 215.7 |
| excl_uncertain_zone | 25 | se3_moves | 167.4 (-15.8%) | 259.6 (-10.1%) | 108.0 | 184.9 |
| excl_uncertain_zone | 25 | se3_moves_b016 | 182.0 (-8.5%) | 273.1 (-5.4%) | 122.6 | 198.8 |
| excl_uncertain_zone | 25 | se3_after_close | 197.8 (-0.5%) | 288.3 (-0.2%) | 138.3 | 214.7 |
| excl_uncertain_zone | 50 | spread_only | 187.5 (+0.0%) | 276.5 (+0.0%) | 139.4 | 215.7 |
| excl_uncertain_zone | 50 | se3_moves | 136.6 (-27.1%) | 223.1 (-19.3%) | 88.6 | 161.1 |
| excl_uncertain_zone | 50 | se3_moves_b016 | 155.3 (-17.2%) | 244.8 (-11.5%) | 107.3 | 182.4 |
| excl_uncertain_zone | 50 | se3_after_close | 181.9 (-3.0%) | 274.6 (-0.7%) | 133.9 | 213.1 |
| excl_uncertain_zone | 100 | spread_only | 172.5 (+0.0%) | 259.6 (+0.0%) | 139.4 | 215.7 |
| excl_uncertain_zone | 100 | se3_moves | 105.7 (-38.7%) | 186.8 (-28.0%) | 72.6 | 142.4 |
| excl_uncertain_zone | 100 | se3_moves_b016 | 121.7 (-29.4%) | 207.2 (-20.2%) | 88.7 | 161.5 |
| excl_uncertain_zone | 100 | se3_after_close | 152.4 (-11.6%) | 249.2 (-4.0%) | 119.4 | 203.8 |

## Run log

- counted flag source: 61 parks from TOML (arkona, asmoarp-navlinge, aspeland, aurora, baltic-offshore-beta, berg-floxhult, bivatrygg, blekinge-offshore-2016, blekinge-offshore-2024, blotskog, boon-kistiga, bostorp-2017, bostorp-2025, brakne-hoby, byholma, cirrus, ebbegarde, falkenbergsmotet, fallnaveka, grano, grasgarde, grashult, grindtorpet, hanger, herrakra-vraneke, hogehult, holm-tonshult-1-5, hyllstorp, kanna, karnebo, karsamala, kronoback, liasjon, ljunga, mortelek, mortorp, mosjoberg, neptunus, nycklemossen, rosendal-lydinge-benarp, sallebraten, simmarp, sjollen, skackarp, skane-havsvindpark, skarvesjo, skogle, sodra-victoria, stora-middelgrund, stora-moshult, stora-moshult-2015, sydkustens-vind, taggen, tonshult, triton, trolleholm, trollestorp, ulatofta, urasa, valgrundet, vimmelstorp), 0 from INDEX.md
- check ok: BETA_CENTRAL 0.011 = beta_history.csv pooled_2021_2026/lag24_spread_gt30/c13_cons:se4_wind 0.0105 [0.0049, 0.0204] (1-day blocks; 3-day [0.0038, 0.0223]; constrained fit, approximate CI), 9387 QH / 200 days, max actual SE4 wind on the sample 2058 MW; sensitivity BETA_SENSITIVITY 0.016 = pooled_2021_2026/lag24_spread_gt30/c 0.0164 [0.0043, 0.0279], 9536 QH / 202 days
- check ok: refuser variants partition the counted set (municipality_only 31, government_only 7, courts_and_county 10 = 48 parks, 16.58 GW); municipality_only 31, courts_and_county 10, government_only_excl_uncertain_zone 6 partition excl_uncertain_zone (47 parks)
- check ok: pct=0 reproduces actual SE4 prices exactly (min/median/max bit-exact, mean to 1e-9; all cases, variants, betas, binary rules, thresholds)
- check ok: share removed (mean) is non-decreasing in pct for every case/variant/threshold/rule; with nested subsets this holds per draw, not only in expectation
- check ok (central, all): beta ordering holds at every pct; binary(headroom_alt_to_10) vs beta 0.0285 (previous estimate) share removed max |diff| = 0.0002
- check ok (central, excl_uncertain_zone): beta ordering holds at every pct; binary(headroom_alt_to_10) vs beta 0.0285 (previous estimate) share removed max |diff| = 0.0003
- check ok: beta ordering (share removed up, mean price and its median down) at every threshold over 0.005, 0.011, 0.016, 0.022 (+0.0285 where run); capped rules ordered by cap level and never beat the uncapped beta 0.011 (the cap binds in 2472 (group, pct) cells)
- check ok: production-case ordering low <= central <= high at every pct/rule
- check ok: pct=100 has a single subset (p5 == p95)
- check ok: share_qh_total_beyond_observed (actual base wind + added) >= share_qh_beyond_observed (added alone) everywhere
- check ok (central, excl_uncertain_zone, 0.011): daily max at pct=0 equals the actual SE4 daily max bit-exactly (every draw, p5/p50/p95); each draw's daily max is non-increasing from one subset size to the next (nested subsets), so p50 is non-increasing in pct
- note: the real SE4 daily max is below the real SE3 daily max on 2 of 64 days (2026-11-17, 2026-12-09); the bars (p50) are below the SE3 daily max on exactly 2 days (2026-11-17, 2026-12-09), 202 of 6464 (pct, day) cells. The model only closes a positive spread per QH, so it never pushes a day below the SE3 line by itself
- check ok: daily max p50 with the sensitivity beta 0.016 (same draws) is <= the central 0.011 one in every (pct, day), equal to the actual at pct=0 and non-increasing in pct; mean over days at 50 %: 267.8 vs 276.5 €/MWh
- check ok: BETA_SE3_CENTRAL 0.032 = beta_history.csv pooled_2021_2026/lag24_spread_gt30/c/se3 0.0322 [0.0157, 0.0481]
- check ok (se3 rules se3_moves, se3_moves_b016, se3_after_close; central x all, central x excl_uncertain_zone): pct=0 reproduces the actual SE4 price and the SE4/SE3 daily max bit-exactly; SE4_new >= SE3_new (where spread > 0) and SE3_new >= min(SE2, SE3) in every (draw, QH); SE4_new <= spread-only SE4 everywhere (max diff 0.00e+00); per draw the daily max is <= spread-only and non-increasing in subset size; the SE4-SE3 spread equals the spread-only rule's (share removed identical); for se3_moves the SE2 floor binds in 49.4% of (draw, QH) cells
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
  (variant all: 8 offshore parks hold most of the
  16.6 GW), so outcomes at a given pct vary widely between draws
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
