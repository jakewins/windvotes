# data/sim — Monte Carlo: SE4 prices if N% of the refused parks had been built

Step 6 in TASK.md. Made by `tools/simulate-parks-built/simulate_parks_built.py`:

    uv run --package simulate-parks-built simulate-parks-built

It is deterministic (seeded) and rewrites everything in this folder from the inputs below,
including this README. Runtime of the last run: 830 s. Status: Inputs are not flagged provisional.
Reviewed adversarially on 2026-12-14 (research/review-6-sim.md): the numbers reproduce
independently. The lead's decisions on that review (JOURNAL.md 2026-12-14) are applied:
K = 2000, refuser variants and the "built all of X" table, Aurora as the only uncertain-zone
park, the cap-level sensitivity and the median across draws. The daily-max output (method 7,
`daily_max.pqt`, step 7e) was added afterwards and has not been reviewed adversarially yet.

## Inputs (last run; git HEAD 624bf5d (inputs/tool uncommitted or modified))

| file | mtime | sha256[:16] |
|---|---|---|
| `data/market/prices.pqt` | 2026-12-13 22:46 | `d38375080ef4f46d` |
| `data/market/headroom_alt.pqt` | 2026-12-14 08:13 | `cdddc6063c1c0a57` |
| `data/market/headroom.pqt` | 2026-12-13 22:46 | `5180d998b1d0bceb` |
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
   in `summary.*`; **site headlines**: cautious = production low, excl_uncertain_zone, rule 0.020_cap; cautious_uncapped = production low, excl_uncertain_zone, rule 0.020; central = production central, all, rule 0.0285; central_excl = production central, excl_uncertain_zone, rule 0.0285.
4. **Rule (partial decoupling, JOURNAL.md 2026-12-13).** Per draw and QH,
   `added_mw = Σ production_mw` of the drawn parks, `spread = price_se4 − price_se3`,
   `spread_new = max(0, spread − beta·added_mw)` where spread > 0 (QHs with SE4 at or below SE3
   are left unchanged — the rule is about closing a positive spread), and
   `price_se4_new = price_se3 + spread_new`. It is computed as
   `price_se4 − min(spread⁺, beta·added_mw)` so that added = 0 gives back `price_se4` bit for
   bit. beta ∈ {0.020, 0.0285, 0.040} EUR/MWh per MW (step 5 review: 95%
   CI and central).
4b. **Capped cautious rule `0.020_cap`** (site-plan review 7c): beta = 0.02 is applied
   only to the part of the added wind that keeps total SE4 wind inside the observed range:
   `reduction = min(spread⁺, 0.02·min(added_mw, max(0, 2500 − se4_wind_proxy_mw)))`,
   with `se4_wind_proxy_mw` from `data/market/headroom_alt.pqt` (step 5 review: Open-Meteo
   100 m wind at 8 points, generic curve, linear fit to Nord Pool SE4 actuals; mean
   777 MW, max 3159 MW; the proxy is itself above
   2500 MW in 0.9% of QH, where the cap
   gives no reduction). Wind beyond the observed range is credited with **zero** effect, which is
   deliberately pessimistic. **This is the site's cautious ("försiktigt") headline.**
   The cap level is a judgement value: 2500 MW is about the proxy's
   99th percentile (2432 MW); the proxy's maximum is
   3159 MW. Cap-level sensitivity: the same rule with the cap at
   2000 MW (`0.020_cap2000`), 2500 MW (`0.020_cap`), 3160 MW (`0.020_cap3160`),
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
     (`(spread − 10)/β_central`, step 5 review), otherwise unchanged. **This is not an
     independent check**: with β_central = 0.028477 the "stops being expensive" condition is
     the same as for the beta = 0.0285 rule, so its share removed matches that rule up to
     the β rounding. It differs in price (all-or-nothing to SE3), so its mean price is lower.
     It is only reported at the €10 threshold.
   - `binary_step5`: SE4 gets the SE3 price if `headroom_mw > 0` and `added_mw ≥ headroom_mw`
     (step 5 flow-based export room + 300 MW local slack). That headroom was **rejected** as
     the central estimate (JOURNAL.md); shown only as the optimistic structural bound.
7. **Daily maximum SE4 price (step 7e, the page's centrepiece chart; user decision 2026-12-14).**
   One setup only: the site's single ("optimistic") model, headline `central_excl` =
   production central, excl_uncertain_zone, rule 0.0285 (uncapped). Days are
   local calendar days (Europe/Stockholm), 64 days 2026-10-12..2026-12-14
   (63 day(s) with 96 QH, 1 day(s) with 100 QH;
   the run stops on a partial day). **Statistic:** for each
   pct and each of the K draws, take the maximum of that draw's simulated SE4 price over the
   day's QHs; then take p5 / **p50 (median)** / p95 of those K daily maxima. It is **not** the
   daily maximum of the per-QH medians (that would mix different draws' peaks). The actual
   daily max is the max of the real SE4 price; pct = 0 reproduces it bit for bit (checked). With
   nested build orders each draw's daily max is non-increasing in pct, and so is p50 (both
   checked). The real SE3 daily max is exported for context: the model floor is per QH (SE4
   cannot go below SE3 where spread > 0, and a QH with SE4 already below SE3 is unchanged), so
   the SE3 daily max is not a strict floor for the counterfactual daily max (see the run log).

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
  cautious = production low, rule 0.020_cap; central = production central, rule 0.0285.

## Files

| file | content |
|---|---|
| `pct_NNN.pqt` (101 files) | one row per (production_case, variant, QH, beta): `production_case`, `variant`, `ts_utc`, `beta` (rule label, string as in the summary), `price_se4_min/median/mean/max_eur_mwh` across the K draws (rounded to 0.01 €), `share_draws_expensive` (threshold €10), `added_mw_median` (rounded to 1 MW). Float32. Partial rule only, and only for the pairs central × all × 0.0285/0.020_cap, low × excl_uncertain_zone × 0.020/0.020_cap (to keep the folder small). |
| `summary.pqt`, `summary.csv` | one row per (production_case, variant, expensive_threshold_eur_mwh, pct, beta); thresholds other than €10 only for the central case. beta is a string (`"0.020"`, `"0.0285"`, `"0.040"`, the cap rules `0.020_cap2000`, `0.020_cap`, `0.020_cap3160` (all but `0.020_cap` only for the cap-sensitivity pairs), `"binary"`, `"binary_step5"` (central case of the main variants)). Columns: `n_parks` (drawn), `n_counted`, `mean_counted_gw` and `counted_gw_p5/p95` (nameplate of the drawn subsets), `share_expensive_qh_removed` = mean over draws of 1 − expensive_after/expensive_before, with `_median` and `_p5/_p95` across draws; `mean_price_se4` (mean over QH, then over draws) with `_median` (median over draws of each draw's period mean; the page uses this, step 7e review M2) and `_p5/_p95`; `mean_spread`; `mean_added_mw`; `share_qh_beyond_observed` = share of (draw, QH) with added_mw > 2500 MW; `share_qh_total_beyond_observed` = share of (draw, QH) with se4_wind_proxy_mw + added_mw > 2500 MW (the relevant one: beta was fitted on total SE4 wind). |
| `daily_max.pqt` | one row per (pct, local day) for the single daily-max setup (method 7): `production_case`, `variant`, `beta`, `pct`, `day_local` (date, Europe/Stockholm), `n_qh`, `price_se4_actual_max_eur_mwh`, `price_se3_actual_max_eur_mwh`, `price_se4_max_p5/p50/p95_eur_mwh` (quantiles across draws of each draw's daily max). Float64, not rounded. |
| `site.json` | for the website (shape below). |

Parquet files carry key-value metadata `provisional`, `made_by`, `readme`.

### `site.json` shape

All arrays are indexed like `pct` (101 entries, pct = 0..100). Shares are fractions (0..1),
prices EUR/MWh, power MW unless the key says GW. `<rule>` is one of `"0.020"`, `"0.0285"`,
`"0.040"`, `"0.020_cap"` (every case and variant), the other cap levels (cap-sensitivity
pairs only) and `"binary"`, `"binary_step5"` (central case of `all`/`excl_uncertain_zone` only).

```
{
  provisional: bool,                 # inputs flagged provisional
  generated_by, readme: str,
  k_draws: int,                      # K
  expensive_spread_eur_mwh: 10,      # threshold used everywhere except threshold_sensitivity
  observed_se4_wind_max_mw: 2500,
  production_cases: {low|central|high: {onshore: mult, offshore: mult}},
  cap: {rule: "0.020_cap", beta: 0.02, formula: str, cap_mw: 2500},
  cap_levels: {<cap rule>: cap_mw},              # cap-level sensitivity
  cap_sensitivity_for: [{production_case, variant}],  # where all cap levels were run
  headlines: {cautious|cautious_uncapped|central|central_excl: {production_case, variant, rule}},
  baseline: {n_qh, n_expensive, share_expensive, mean_price_se4, mean_price_se3, mean_spread,
             period_start_utc, period_end_utc (exclusive), n_expensive_by_threshold: {"5": n, ...},
             share_qh_proxy_beyond_observed, mean_proxy_mw, max_proxy_mw, p99_proxy_mw},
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
          share_qh_beyond_observed: [float],       # added > 2500 MW
          share_qh_total_beyond_observed: [float], # proxy + added > 2500 MW
          rules: { <rule>: {share_removed, share_removed_median, share_removed_p5, share_removed_p95,
                              mean_price_se4, mean_price_se4_median (median over draws of the
                              draw's period-mean price), mean_price_se4_p5, mean_price_se4_p95: [float]} }
        }
      }
    }
  },
  threshold_sensitivity: {           # central production case, main variants only
    all|excl_uncertain_zone: { "<thr>": {n_expensive_before: int,
                                         "0.020"|"0.0285"|"0.040": [share_removed]} }
  },
  refuser_variants: {<variant>: [decided_by values]},
  built_all_setups: {cautious|central: {production_case, rule}},
  built_all: {                       # pct = 100 of each variant (scalars, not arrays)
    <variant>: {n_parks, total_gw,
                cautious|central: {production_case, rule, share_removed, mean_price_se4,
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

### Site headline: cautious (production low, excl_uncertain_zone, rule 0.020_cap)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] | mean added MW | added > 2.5 GW | proxy + added > 2.5 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| low | excl_uncertain_zone | 0.020_cap | 10 | 10 | 5 | 1.09 | 5.1% [0.3%–16.3%] | 1.1% | 204.7 [192.9–210.8] | 432 | 1% | 10% |
| low | excl_uncertain_zone | 0.020_cap | 10 | 25 | 13 | 2.90 | 12.5% [1.5%–21.1%] | 14.7% | 196.5 [187.8–208.2] | 1149 | 11% | 29% |
| low | excl_uncertain_zone | 0.020_cap | 10 | 50 | 25 | 5.68 | 19.3% [10.9%–22.7%] | 20.4% | 189.4 [185.5–197.3] | 2249 | 40% | 54% |
| low | excl_uncertain_zone | 0.020_cap | 10 | 100 | 50 | 11.51 | 23.6% [23.6%–23.6%] | 23.6% | 184.5 [184.5–184.5] | 4566 | 76% | 81% |

### Site headline: cautious_uncapped (production low, excl_uncertain_zone, rule 0.020)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] | mean added MW | added > 2.5 GW | proxy + added > 2.5 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| low | excl_uncertain_zone | 0.020 | 10 | 10 | 5 | 1.09 | 6.4% [0.3%–21.4%] | 1.2% | 203.9 [189.3–210.8] | 432 | 1% | 10% |
| low | excl_uncertain_zone | 0.020 | 10 | 25 | 13 | 2.90 | 18.8% [1.7%–43.7%] | 18.6% | 192.8 [175.8–208.1] | 1149 | 11% | 29% |
| low | excl_uncertain_zone | 0.020 | 10 | 50 | 25 | 5.68 | 38.0% [13.5%–58.6%] | 39.6% | 179.2 [167.4–196.0] | 2249 | 40% | 54% |
| low | excl_uncertain_zone | 0.020 | 10 | 100 | 50 | 11.51 | 65.0% [65.0%–65.0%] | 65.0% | 163.5 [163.5–163.5] | 4566 | 76% | 81% |

### Site headline: central (production central, all, rule 0.0285)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] | mean added MW | added > 2.5 GW | proxy + added > 2.5 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| central | all | 0.0285 | 10 | 10 | 5 | 1.70 | 17.7% [0.5%–65.2%] | 6.7% | 195.6 [163.9–210.3] | 830 | 9% | 19% |
| central | all | 0.0285 | 10 | 25 | 13 | 4.42 | 42.9% [3.0%–76.1%] | 44.8% | 177.2 [156.6–205.7] | 2161 | 33% | 47% |
| central | all | 0.0285 | 10 | 50 | 26 | 8.76 | 67.9% [39.8%–81.2%] | 72.9% | 161.4 [152.8–177.6] | 4280 | 67% | 74% |
| central | all | 0.0285 | 10 | 100 | 51 | 17.01 | 83.6% [83.6%–83.6%] | 83.6% | 150.7 [150.7–150.7] | 8305 | 88% | 90% |

### Site headline: central_excl (production central, excl_uncertain_zone, rule 0.0285)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] | mean added MW | added > 2.5 GW | proxy + added > 2.5 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| central | excl_uncertain_zone | 0.0285 | 10 | 10 | 5 | 1.09 | 11.3% [0.5%–38.1%] | 2.1% | 200.0 [178.3–210.4] | 501 | 2% | 12% |
| central | excl_uncertain_zone | 0.0285 | 10 | 25 | 13 | 2.90 | 31.0% [2.6%–61.7%] | 31.5% | 184.6 [165.7–206.3] | 1334 | 16% | 33% |
| central | excl_uncertain_zone | 0.0285 | 10 | 50 | 25 | 5.68 | 54.8% [22.5%–71.9%] | 58.4% | 169.4 [159.3–187.8] | 2610 | 48% | 60% |
| central | excl_uncertain_zone | 0.0285 | 10 | 100 | 50 | 11.51 | 76.4% [76.4%–76.4%] | 76.4% | 156.2 [156.2–156.2] | 5299 | 80% | 84% |

### Built all of each group (pct = 100; refuser variants include Aurora)

| variant (refuser) | parks | GW | cautious (low, 0.020_cap): removed / mean SE4 € | central (central, 0.0285): removed / mean SE4 € |
|---|---|---|---|---|
| all | 51 | 17.01 | 24.7% / 183.1 | 83.6% / 150.7 |
| excl_uncertain_zone | 50 | 11.51 | 23.6% / 184.5 | 76.4% / 156.2 |
| municipality_only | 34 | 2.48 | 9.2% / 199.0 | 18.8% / 191.0 |
| government_only | 7 | 14.12 | 24.6% / 183.5 | 82.1% / 152.2 |
| courts_and_county | 10 | 0.42 | 0.9% / 209.2 | 1.7% / 208.0 |
| government_only_excl_uncertain_zone | 6 | 8.62 | 22.7% / 185.5 | 72.1% / 159.2 |

### Cap-level sensitivity (rule 0.020 capped at each level)

| case | variant | pct | 0.020_cap2000 (2000 MW): mean (median) | 0.020_cap (2500 MW): mean (median) | 0.020_cap3160 (3160 MW): mean (median) |
|---|---|---|---|---|---|
| central | all | 10 | 5.7% (2.9%) | 7.9% (3.3%) | 9.8% (3.7%) |
| central | all | 25 | 11.6% (13.1%) | 16.6% (18.6%) | 21.8% (23.9%) |
| central | all | 50 | 15.4% (16.1%) | 22.6% (23.7%) | 31.2% (33.1%) |
| central | all | 100 | 16.6% (16.6%) | 24.8% (24.8%) | 35.1% (35.1%) |
| central | excl_uncertain_zone | 10 | 4.3% (1.0%) | 5.9% (1.3%) | 7.0% (1.4%) |
| central | excl_uncertain_zone | 25 | 9.7% (11.5%) | 13.6% (16.3%) | 17.2% (20.0%) |
| central | excl_uncertain_zone | 50 | 14.0% (14.7%) | 20.2% (21.2%) | 26.9% (28.5%) |
| central | excl_uncertain_zone | 100 | 16.1% (16.1%) | 23.9% (23.9%) | 33.4% (33.4%) |
| low | all | 10 | 5.2% (2.4%) | 7.1% (2.7%) | 8.8% (3.0%) |
| low | all | 25 | 11.1% (12.2%) | 15.7% (17.3%) | 20.4% (21.7%) |
| low | all | 50 | 15.2% (15.9%) | 22.1% (23.4%) | 30.2% (32.3%) |
| low | all | 100 | 16.6% (16.6%) | 24.7% (24.7%) | 34.9% (34.9%) |
| low | excl_uncertain_zone | 10 | 3.8% (0.9%) | 5.1% (1.1%) | 5.9% (1.2%) |
| low | excl_uncertain_zone | 25 | 9.0% (10.6%) | 12.5% (14.7%) | 15.5% (17.4%) |
| low | excl_uncertain_zone | 50 | 13.5% (14.2%) | 19.3% (20.4%) | 25.4% (26.9%) |
| low | excl_uncertain_zone | 100 | 16.0% (16.0%) | 23.6% (23.6%) | 32.8% (32.8%) |

### Central production case, all rules, main variants

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] | mean added MW | added > 2.5 GW | proxy + added > 2.5 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| central | all | 0.020 | 10 | 10 | 5 | 1.70 | 13.1% [0.4%–53.2%] | 3.7% | 199.0 [170.3–210.7] | 830 | 9% | 19% |
| central | all | 0.020 | 10 | 25 | 13 | 4.42 | 33.7% [2.1%–68.4%] | 29.2% | 183.1 [161.7–207.4] | 2161 | 33% | 47% |
| central | all | 0.020 | 10 | 50 | 26 | 8.76 | 58.8% [26.1%–75.4%] | 64.4% | 167.1 [157.1–185.5] | 4280 | 67% | 74% |
| central | all | 0.020 | 10 | 100 | 51 | 17.01 | 78.8% [78.8%–78.8%] | 78.8% | 154.6 [154.6–154.6] | 8305 | 88% | 90% |
| central | all | 0.020_cap | 10 | 10 | 5 | 1.70 | 7.9% [0.4%–22.4%] | 3.3% | 201.8 [186.8–210.7] | 830 | 9% | 19% |
| central | all | 0.020_cap | 10 | 25 | 13 | 4.42 | 16.6% [1.8%–24.3%] | 18.6% | 192.3 [184.3–207.5] | 2161 | 33% | 47% |
| central | all | 0.020_cap | 10 | 50 | 26 | 8.76 | 22.6% [17.7%–24.7%] | 23.7% | 185.8 [183.2–191.3] | 4280 | 67% | 74% |
| central | all | 0.020_cap | 10 | 100 | 51 | 17.01 | 24.8% [24.8%–24.8%] | 24.8% | 182.8 [182.8–182.8] | 8305 | 88% | 90% |
| central | all | 0.020_cap2000 | 10 | 10 | 5 | 1.70 | 5.7% [0.3%–15.2%] | 2.9% | 203.5 [192.6–210.7] | 830 | 9% | 19% |
| central | all | 0.020_cap2000 | 10 | 25 | 13 | 4.42 | 11.6% [1.5%–16.4%] | 13.1% | 196.2 [190.9–207.7] | 2161 | 33% | 47% |
| central | all | 0.020_cap2000 | 10 | 50 | 26 | 8.76 | 15.4% [12.4%–16.6%] | 16.1% | 191.8 [190.2–195.3] | 4280 | 67% | 74% |
| central | all | 0.020_cap2000 | 10 | 100 | 51 | 17.01 | 16.6% [16.6%–16.6%] | 16.6% | 189.9 [189.9–189.9] | 8305 | 88% | 90% |
| central | all | 0.020_cap3160 | 10 | 10 | 5 | 1.70 | 9.8% [0.4%–30.6%] | 3.7% | 200.5 [180.6–210.7] | 830 | 9% | 19% |
| central | all | 0.020_cap3160 | 10 | 25 | 13 | 4.42 | 21.8% [2.1%–34.1%] | 23.9% | 188.5 [177.1–207.4] | 2161 | 33% | 47% |
| central | all | 0.020_cap3160 | 10 | 50 | 26 | 8.76 | 31.2% [22.2%–34.8%] | 33.1% | 179.4 [175.4–187.8] | 4280 | 67% | 74% |
| central | all | 0.020_cap3160 | 10 | 100 | 51 | 17.01 | 35.1% [35.1%–35.1%] | 35.1% | 174.7 [174.7–174.7] | 8305 | 88% | 90% |
| central | all | 0.0285 | 10 | 10 | 5 | 1.70 | 17.7% [0.5%–65.2%] | 6.7% | 195.6 [163.9–210.3] | 830 | 9% | 19% |
| central | all | 0.0285 | 10 | 25 | 13 | 4.42 | 42.9% [3.0%–76.1%] | 44.8% | 177.2 [156.6–205.7] | 2161 | 33% | 47% |
| central | all | 0.0285 | 10 | 50 | 26 | 8.76 | 67.9% [39.8%–81.2%] | 72.9% | 161.4 [152.8–177.6] | 4280 | 67% | 74% |
| central | all | 0.0285 | 10 | 100 | 51 | 17.01 | 83.6% [83.6%–83.6%] | 83.6% | 150.7 [150.7–150.7] | 8305 | 88% | 90% |
| central | all | 0.040 | 10 | 10 | 5 | 1.70 | 23.0% [0.7%–72.6%] | 10.9% | 192.0 [159.1–209.9] | 830 | 9% | 19% |
| central | all | 0.040 | 10 | 25 | 13 | 4.42 | 51.6% [5.1%–81.8%] | 56.4% | 171.8 [152.8–203.4] | 2161 | 33% | 47% |
| central | all | 0.040 | 10 | 50 | 26 | 8.76 | 75.1% [52.8%–85.5%] | 79.3% | 156.8 [149.4–170.6] | 4280 | 67% | 74% |
| central | all | 0.040 | 10 | 100 | 51 | 17.01 | 87.9% [87.9%–87.9%] | 87.9% | 147.6 [147.6–147.6] | 8305 | 88% | 90% |
| central | all | binary | 10 | 10 | 5 | 1.70 | 17.6% [0.5%–65.2%] | 6.7% | 204.4 [176.7–211.4] | 830 | 9% | 19% |
| central | all | binary | 10 | 25 | 13 | 4.42 | 42.9% [3.0%–76.1%] | 44.7% | 191.1 [167.6–211.1] | 2161 | 33% | 47% |
| central | all | binary | 10 | 50 | 26 | 8.76 | 67.9% [39.8%–81.1%] | 72.9% | 174.0 [162.3–195.7] | 4280 | 67% | 74% |
| central | all | binary | 10 | 100 | 51 | 17.01 | 83.6% [83.6%–83.6%] | 83.6% | 159.8 [159.8–159.8] | 8305 | 88% | 90% |
| central | all | binary_step5 | 10 | 10 | 5 | 1.70 | 34.2% [0.0%–86.2%] | 34.4% | 187.7 [151.1–211.5] | 830 | 9% | 19% |
| central | all | binary_step5 | 10 | 25 | 13 | 4.42 | 69.5% [21.1%–93.9%] | 75.2% | 162.6 [145.0–199.2] | 2161 | 33% | 47% |
| central | all | binary_step5 | 10 | 50 | 26 | 8.76 | 89.5% [71.7%–97.0%] | 92.5% | 148.0 [142.2–160.6] | 4280 | 67% | 74% |
| central | all | binary_step5 | 10 | 100 | 51 | 17.01 | 98.1% [98.1%–98.1%] | 98.1% | 141.3 [141.3–141.3] | 8305 | 88% | 90% |
| central | excl_uncertain_zone | 0.020 | 10 | 10 | 5 | 1.09 | 7.7% [0.4%–25.2%] | 1.4% | 202.9 [186.3–210.7] | 501 | 2% | 12% |
| central | excl_uncertain_zone | 0.020 | 10 | 25 | 13 | 2.90 | 22.0% [1.9%–49.5%] | 22.0% | 190.5 [172.5–207.8] | 1334 | 16% | 33% |
| central | excl_uncertain_zone | 0.020 | 10 | 50 | 25 | 5.68 | 43.1% [15.3%–63.2%] | 45.8% | 176.2 [164.7–194.0] | 2610 | 48% | 60% |
| central | excl_uncertain_zone | 0.020 | 10 | 100 | 50 | 11.51 | 69.1% [69.1%–69.1%] | 69.1% | 161.1 [161.1–161.1] | 5299 | 80% | 84% |
| central | excl_uncertain_zone | 0.020_cap | 10 | 10 | 5 | 1.09 | 5.9% [0.4%–17.8%] | 1.3% | 204.0 [191.4–210.7] | 501 | 2% | 12% |
| central | excl_uncertain_zone | 0.020_cap | 10 | 25 | 13 | 2.90 | 13.6% [1.6%–21.8%] | 16.3% | 195.3 [186.9–207.9] | 1334 | 16% | 33% |
| central | excl_uncertain_zone | 0.020_cap | 10 | 50 | 25 | 5.68 | 20.2% [12.0%–23.2%] | 21.2% | 188.4 [185.0–196.0] | 2610 | 48% | 60% |
| central | excl_uncertain_zone | 0.020_cap | 10 | 100 | 50 | 11.51 | 23.9% [23.9%–23.9%] | 23.9% | 184.1 [184.1–184.1] | 5299 | 80% | 84% |
| central | excl_uncertain_zone | 0.020_cap2000 | 10 | 10 | 5 | 1.09 | 4.3% [0.3%–12.5%] | 1.0% | 205.1 [195.5–210.8] | 501 | 2% | 12% |
| central | excl_uncertain_zone | 0.020_cap2000 | 10 | 25 | 13 | 2.90 | 9.7% [1.4%–15.1%] | 11.5% | 198.3 [192.5–208.0] | 1334 | 16% | 33% |
| central | excl_uncertain_zone | 0.020_cap2000 | 10 | 50 | 25 | 5.68 | 14.0% [8.8%–15.8%] | 14.7% | 193.5 [191.4–198.5] | 2610 | 48% | 60% |
| central | excl_uncertain_zone | 0.020_cap2000 | 10 | 100 | 50 | 11.51 | 16.1% [16.1%–16.1%] | 16.1% | 190.8 [190.8–190.8] | 5299 | 80% | 84% |
| central | excl_uncertain_zone | 0.020_cap3160 | 10 | 10 | 5 | 1.09 | 7.0% [0.4%–22.1%] | 1.4% | 203.2 [188.0–210.7] | 501 | 2% | 12% |
| central | excl_uncertain_zone | 0.020_cap3160 | 10 | 25 | 13 | 2.90 | 17.2% [1.9%–29.5%] | 20.0% | 192.8 [181.3–207.8] | 1334 | 16% | 33% |
| central | excl_uncertain_zone | 0.020_cap3160 | 10 | 50 | 25 | 5.68 | 26.9% [14.3%–32.3%] | 28.5% | 183.4 [178.1–194.4] | 2610 | 48% | 60% |
| central | excl_uncertain_zone | 0.020_cap3160 | 10 | 100 | 50 | 11.51 | 33.4% [33.4%–33.4%] | 33.4% | 176.7 [176.7–176.7] | 5299 | 80% | 84% |
| central | excl_uncertain_zone | 0.0285 | 10 | 10 | 5 | 1.09 | 11.3% [0.5%–38.1%] | 2.1% | 200.0 [178.3–210.4] | 501 | 2% | 12% |
| central | excl_uncertain_zone | 0.0285 | 10 | 25 | 13 | 2.90 | 31.0% [2.6%–61.7%] | 31.5% | 184.6 [165.7–206.3] | 1334 | 16% | 33% |
| central | excl_uncertain_zone | 0.0285 | 10 | 50 | 25 | 5.68 | 54.8% [22.5%–71.9%] | 58.4% | 169.4 [159.3–187.8] | 2610 | 48% | 60% |
| central | excl_uncertain_zone | 0.0285 | 10 | 100 | 50 | 11.51 | 76.4% [76.4%–76.4%] | 76.4% | 156.2 [156.2–156.2] | 5299 | 80% | 84% |
| central | excl_uncertain_zone | 0.040 | 10 | 10 | 5 | 1.09 | 16.1% [0.7%–51.5%] | 3.0% | 196.6 [170.8–210.0] | 501 | 2% | 12% |
| central | excl_uncertain_zone | 0.040 | 10 | 25 | 13 | 2.90 | 40.2% [4.2%–70.4%] | 46.4% | 178.9 [160.5–204.2] | 1334 | 16% | 33% |
| central | excl_uncertain_zone | 0.040 | 10 | 50 | 25 | 5.68 | 64.4% [33.6%–78.3%] | 68.3% | 163.7 [154.9–180.6] | 2610 | 48% | 60% |
| central | excl_uncertain_zone | 0.040 | 10 | 100 | 50 | 11.51 | 82.0% [82.0%–82.0%] | 82.0% | 152.1 [152.1–152.1] | 5299 | 80% | 84% |
| central | excl_uncertain_zone | binary | 10 | 10 | 5 | 1.09 | 11.3% [0.5%–38.1%] | 2.1% | 208.0 [197.2–211.4] | 501 | 2% | 12% |
| central | excl_uncertain_zone | binary | 10 | 25 | 13 | 2.90 | 30.9% [2.6%–61.7%] | 31.5% | 199.1 [180.0–211.2] | 1334 | 16% | 33% |
| central | excl_uncertain_zone | binary | 10 | 50 | 25 | 5.68 | 54.7% [22.5%–71.9%] | 58.4% | 184.6 [171.3–205.1] | 2610 | 48% | 60% |
| central | excl_uncertain_zone | binary | 10 | 100 | 50 | 11.51 | 76.4% [76.4%–76.4%] | 76.4% | 167.3 [167.3–167.3] | 5299 | 80% | 84% |
| central | excl_uncertain_zone | binary_step5 | 10 | 10 | 5 | 1.09 | 26.4% [0.0%–71.9%] | 3.3% | 193.1 [160.4–211.5] | 501 | 2% | 12% |
| central | excl_uncertain_zone | binary_step5 | 10 | 25 | 13 | 2.90 | 60.1% [16.5%–86.0%] | 67.0% | 169.3 [151.2–202.0] | 1334 | 16% | 33% |
| central | excl_uncertain_zone | binary_step5 | 10 | 50 | 25 | 5.68 | 81.8% [61.4%–92.5%] | 84.5% | 153.5 [145.7–167.1] | 2610 | 48% | 60% |
| central | excl_uncertain_zone | binary_step5 | 10 | 100 | 50 | 11.51 | 95.5% [95.5%–95.5%] | 95.5% | 143.3 [143.3–143.3] | 5299 | 80% | 84% |

### Production-case sensitivity (variant all, beta 0.0285)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] | mean added MW | added > 2.5 GW | proxy + added > 2.5 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| central | all | 0.0285 | 10 | 10 | 5 | 1.70 | 17.7% [0.5%–65.2%] | 6.7% | 195.6 [163.9–210.3] | 830 | 9% | 19% |
| central | all | 0.0285 | 10 | 25 | 13 | 4.42 | 42.9% [3.0%–76.1%] | 44.8% | 177.2 [156.6–205.7] | 2161 | 33% | 47% |
| central | all | 0.0285 | 10 | 50 | 26 | 8.76 | 67.9% [39.8%–81.2%] | 72.9% | 161.4 [152.8–177.6] | 4280 | 67% | 74% |
| central | all | 0.0285 | 10 | 100 | 51 | 17.01 | 83.6% [83.6%–83.6%] | 83.6% | 150.7 [150.7–150.7] | 8305 | 88% | 90% |
| high | all | 0.0285 | 10 | 10 | 5 | 1.70 | 18.7% [0.6%–66.9%] | 7.5% | 194.8 [162.8–210.2] | 891 | 9% | 20% |
| high | all | 0.0285 | 10 | 25 | 13 | 4.42 | 44.8% [3.6%–77.2%] | 47.4% | 176.0 [155.8–204.9] | 2320 | 35% | 49% |
| high | all | 0.0285 | 10 | 50 | 26 | 8.76 | 69.6% [43.3%–82.2%] | 74.4% | 160.3 [152.0–175.7] | 4594 | 69% | 76% |
| high | all | 0.0285 | 10 | 100 | 51 | 17.01 | 84.5% [84.5%–84.5%] | 84.5% | 150.0 [150.0–150.0] | 8916 | 89% | 90% |
| low | all | 0.0285 | 10 | 10 | 5 | 1.70 | 15.6% [0.5%–60.1%] | 5.1% | 197.0 [166.5–210.4] | 713 | 8% | 17% |
| low | all | 0.0285 | 10 | 25 | 13 | 4.42 | 38.9% [2.7%–72.7%] | 38.3% | 179.7 [158.7–206.2] | 1856 | 27% | 42% |
| low | all | 0.0285 | 10 | 50 | 26 | 8.76 | 64.3% [33.3%–78.9%] | 69.5% | 163.7 [154.5–180.8] | 3675 | 62% | 70% |
| low | all | 0.0285 | 10 | 100 | 51 | 17.01 | 81.6% [81.6%–81.6%] | 81.6% | 152.3 [152.3–152.3] | 7133 | 86% | 88% |

### Expensive-threshold sensitivity (central case, variant all)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | median | mean SE4 €/MWh [p5–p95] | mean added MW | added > 2.5 GW | proxy + added > 2.5 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| central | all | 0.020 | 5 | 25 | 13 | 4.42 | 31.8% [2.1%–67.5%] | 26.6% | 183.1 [161.7–207.4] | 2161 | 33% | 47% |
| central | all | 0.020 | 5 | 100 | 51 | 17.01 | 78.4% [78.4%–78.4%] | 78.4% | 154.6 [154.6–154.6] | 8305 | 88% | 90% |
| central | all | 0.020 | 10 | 25 | 13 | 4.42 | 33.7% [2.1%–68.4%] | 29.2% | 183.1 [161.7–207.4] | 2161 | 33% | 47% |
| central | all | 0.020 | 10 | 100 | 51 | 17.01 | 78.8% [78.8%–78.8%] | 78.8% | 154.6 [154.6–154.6] | 8305 | 88% | 90% |
| central | all | 0.020 | 20 | 25 | 13 | 4.42 | 37.5% [4.4%–69.7%] | 35.9% | 183.1 [161.7–207.4] | 2161 | 33% | 47% |
| central | all | 0.020 | 20 | 100 | 51 | 17.01 | 79.3% [79.3%–79.3%] | 79.3% | 154.6 [154.6–154.6] | 8305 | 88% | 90% |
| central | all | 0.0285 | 5 | 25 | 13 | 4.42 | 41.2% [2.9%–75.3%] | 42.1% | 177.2 [156.6–205.7] | 2161 | 33% | 47% |
| central | all | 0.0285 | 5 | 100 | 51 | 17.01 | 83.3% [83.3%–83.3%] | 83.3% | 150.7 [150.7–150.7] | 8305 | 88% | 90% |
| central | all | 0.0285 | 10 | 25 | 13 | 4.42 | 42.9% [3.0%–76.1%] | 44.8% | 177.2 [156.6–205.7] | 2161 | 33% | 47% |
| central | all | 0.0285 | 10 | 100 | 51 | 17.01 | 83.6% [83.6%–83.6%] | 83.6% | 150.7 [150.7–150.7] | 8305 | 88% | 90% |
| central | all | 0.0285 | 20 | 25 | 13 | 4.42 | 46.4% [6.0%–77.1%] | 48.9% | 177.2 [156.6–205.7] | 2161 | 33% | 47% |
| central | all | 0.0285 | 20 | 100 | 51 | 17.01 | 84.1% [84.1%–84.1%] | 84.1% | 150.7 [150.7–150.7] | 8305 | 88% | 90% |
| central | all | 0.040 | 5 | 25 | 13 | 4.42 | 50.2% [4.0%–81.4%] | 54.6% | 171.8 [152.8–203.4] | 2161 | 33% | 47% |
| central | all | 0.040 | 5 | 100 | 51 | 17.01 | 87.7% [87.7%–87.7%] | 87.7% | 147.6 [147.6–147.6] | 8305 | 88% | 90% |
| central | all | 0.040 | 10 | 25 | 13 | 4.42 | 51.6% [5.1%–81.8%] | 56.4% | 171.8 [152.8–203.4] | 2161 | 33% | 47% |
| central | all | 0.040 | 10 | 100 | 51 | 17.01 | 87.9% [87.9%–87.9%] | 87.9% | 147.6 [147.6–147.6] | 8305 | 88% | 90% |
| central | all | 0.040 | 20 | 25 | 13 | 4.42 | 54.5% [9.1%–82.3%] | 59.9% | 171.8 [152.8–203.4] | 2161 | 33% | 47% |
| central | all | 0.040 | 20 | 100 | 51 | 17.01 | 88.2% [88.2%–88.2%] | 88.2% | 147.6 [147.6–147.6] | 8305 | 88% | 90% |

### Daily maximum SE4 price (method 7: production central, excl_uncertain_zone, rule 0.0285)

| pct | mean of daily max SE4, p50 [p5–p95 per day, averaged] €/MWh | days with p50 below actual | mean actual daily max SE3 € |
|---|---|---|---|
| 0 | 301.0 [301.0–301.0] | 0 of 64 | 215.7 |
| 10 | 296.8 [266.4–299.9] | 63 of 64 | 215.7 |
| 25 | 271.6 [249.9–295.9] | 63 of 64 | 215.7 |
| 50 | 253.2 [242.9–277.8] | 63 of 64 | 215.7 |
| 75 | 243.6 [240.6–254.2] | 63 of 64 | 215.7 |
| 100 | 240.1 [240.1–240.1] | 63 of 64 | 215.7 |

The "p5–p95" column is the mean over days of each day's p5 and p95 across draws.

## Run log

- counted flag source: 61 parks from TOML (arkona, asmoarp-navlinge, aspeland, aurora, baltic-offshore-beta, berg-floxhult, bivatrygg, blekinge-offshore-2016, blekinge-offshore-2024, blotskog, boon-kistiga, bostorp-2017, bostorp-2025, brakne-hoby, byholma, cirrus, ebbegarde, falkenbergsmotet, fallnaveka, grano, grasgarde, grashult, grindtorpet, hanger, herrakra-vraneke, hogehult, holm-tonshult-1-5, hyllstorp, kanna, karnebo, karsamala, kronoback, liasjon, ljunga, mortelek, mortorp, mosjoberg, neptunus, nycklemossen, rosendal-lydinge-benarp, sallebraten, simmarp, sjollen, skackarp, skane-havsvindpark, skarvesjo, skogle, sodra-victoria, stora-middelgrund, stora-moshult, stora-moshult-2015, sydkustens-vind, taggen, tonshult, triton, trolleholm, trollestorp, ulatofta, urasa, valgrundet, vimmelstorp), 0 from INDEX.md
- check ok: refuser variants partition the counted set (municipality_only 34, government_only 7, courts_and_county 10 = 51 parks, 17.01 GW); municipality_only 34, courts_and_county 10, government_only_excl_uncertain_zone 6 partition excl_uncertain_zone (50 parks)
- check ok: pct=0 reproduces actual SE4 prices exactly (min/median/max bit-exact, mean to 1e-9; all cases, variants, betas, binary rules, thresholds)
- check ok: share removed (mean) is non-decreasing in pct for every case/variant/threshold/rule; with nested subsets this holds per draw, not only in expectation
- check ok (central, all): beta ordering holds at every pct; binary(headroom_alt_to_10) vs beta 0.0285 share removed max |diff| = 0.0002
- check ok (central, excl_uncertain_zone): beta ordering holds at every pct; binary(headroom_alt_to_10) vs beta 0.0285 share removed max |diff| = 0.0003
- check ok: beta ordering (share removed up, mean price down) at every threshold; capped rules ordered by cap level and never beat beta 0.020
- check ok: production-case ordering low <= central <= high at every pct/rule
- check ok: pct=100 has a single subset (p5 == p95)
- check ok (central, excl_uncertain_zone, 0.0285): daily max at pct=0 equals the actual SE4 daily max bit-exactly (every draw, p5/p50/p95); each draw's daily max is non-increasing from one subset size to the next (nested subsets), so p50 is non-increasing in pct
- note: the real SE4 daily max is below the real SE3 daily max on 2 of 64 days (2026-11-17, 2026-12-09); the bars (p50) are below the SE3 daily max on exactly 2 days (2026-11-17, 2026-12-09), 202 of 6464 (pct, day) cells. The model only closes a positive spread per QH, so it never pushes a day below the SE3 line by itself

## Assumptions and caveats

- **Extrapolation.** beta was estimated on observed SE4 wind of about 0–2.5
  GW. The column `share_qh_beyond_observed` shows how often the added MW alone goes beyond
  that range; `share_qh_total_beyond_observed` (real SE4 wind proxy + added) is the relevant
  one, because beta was fitted on total SE4 wind, and it is always the larger of the two. It
  grows quickly with pct, driven by the large offshore parks (see the headline tables). A linear spread response far outside the observed range
  is an assumption, not a finding; the true response may saturate (export limits, SE3→SE4
  flow reversal) or steepen.
- **Floor at the SE3 price.** More wind cannot take SE4 below SE3 in this model. In reality
  a large SE4 surplus could push SE4 below SE3 or make SE3 cheaper too; ignored.
- **No second-order effects.** DE/DK2/LT/PL and SE3 prices are held at their actual values;
  flows, flow-based domains, hydro scheduling and grid reinforcements do not respond.
- **Co-movement, not structure.** beta is a regression slope of the spread on SE4 wind with
  controls (research/review-5-market.md), not a market model.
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
- **Cap level.** The `0.020_cap` headline depends on the chosen observed maximum
  (2500 MW, about the proxy's p99); a lower or higher cap moves it
  by several points (see the cap-level sensitivity table).
- **Who refused.** Most of the GW are offshore parks refused by the government (see the
  "built all of each group" table); the municipal vetoes alone are a much smaller effect.
- **Inputs.** Park TOMLs (step 2b) and production (step 4) are final and reviewed.
  Market data has a gap on 2026-10-01..11 (not fetched; see data/market/README.md).
