# data/sim — Monte Carlo: SE4 prices if N% of the refused parks had been built

Step 6 in TASK.md. Made by `tools/simulate-parks-built/simulate_parks_built.py`:

    uv run --package simulate-parks-built simulate-parks-built

It is deterministic (seeded) and rewrites everything in this folder from the inputs below,
including this README. Runtime of the last run: 170 s. Status: Inputs are not flagged provisional.
Reviewed adversarially on 2026-12-14 (research/review-6-sim.md): the numbers reproduce
independently; see that file for the open presentation issues.

## Inputs (last run; git HEAD 38e7f7a (inputs/tool uncommitted or modified))

| file | mtime | sha256[:16] |
|---|---|---|
| `data/market/prices.pqt` | 2026-12-13 22:46 | `d38375080ef4f46d` |
| `data/market/headroom_alt.pqt` | 2026-12-13 23:04 | `cdddc6063c1c0a57` |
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
3. **Draws.** For pct = 0..100 and each variant: m = round-half-up(pct/100 · n) parks;
   K = 500 draws. Each draw is a random permutation ("build order") of the n parks
   (`numpy.random.default_rng([20261213, variant_no])`), and the subset at pct is its first m
   parks. So at every pct the K subsets are uniform random m-subsets, and across pct they are
   nested (common random numbers): results are monotone in pct per draw and the slider has no
   sampling jitter. Draws at different pct are therefore not independent. The same subsets
   are used for every beta and for the binary rules, so they are directly comparable. Subsets are by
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
   in `summary.*`; **site headlines**: cautious = production low, excl_uncertain_zone, rule 0.020_cap; cautious_uncapped = production low, excl_uncertain_zone, rule 0.020; central = production central, all, rule 0.0285.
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
5. **Expensive QH:** `spread > 10` EUR/MWh (strict). Baseline:
   **5582 of 6148 QH (90.8%)**.
   Mean SE4 211.50, mean SE3 139.44, mean
   spread 72.06 EUR/MWh. The rule can only shrink a spread, so no QH
   becomes expensive. Because 91% of QHs exceed €10, the summary
   also has the threshold sensitivity €5, €10, €20 (`--thresholds`) for the
   central production case (`expensive_threshold_eur_mwh`, `n_expensive_before`; expensive QH
   before: €5: 5691, €10: 5582, €20: 5320).
6. **Cross-checks (summary only, `beta` column):**
   - `binary`: in an expensive QH, SE4 gets the SE3 price if `added_mw ≥ headroom_alt_to_10_mw`
     (`(spread − 10)/β_central`, step 5 review), otherwise unchanged. **This is not an
     independent check**: with β_central = 0.028477 the "stops being expensive" condition is
     the same as for the beta = 0.0285 rule, so its share removed matches that rule up to
     the β rounding. It differs in price (all-or-nothing to SE3), so its mean price is lower.
     It is only reported at the €10 threshold.
   - `binary_step5`: SE4 gets the SE3 price if `headroom_mw > 0` and `added_mw ≥ headroom_mw`
     (step 5 flow-based export room + 300 MW local slack). That headroom was **rejected** as
     the central estimate (JOURNAL.md); shown only as the optimistic structural bound.

Variants:
- **all**: 51 parks (9 offshore), 17.01 GW nameplate.
- **excl_uncertain_zone**: 49 parks (7 offshore), 10.66 GW nameplate.
- `excl_uncertain_zone` drops aurora, stora-middelgrund (explicit list in the script,
  `UNCERTAIN_ZONE`): the two counted offshore parks rated only "medium" SE4 confidence in
  INDEX.md after the 2a review. Aurora: the TOML settles on an SE4 point (Vackamo, between
  Emmaboda and Nybro) but notes that stages could have gone to Ekhyddan or Gotland (SE3).
  Stora Middelgrund: the TOML (step 2b) cites a 2023 Svenska kraftnät connection decision at
  Kårarp (Laholm, SE4), so its SE4 confidence is arguably high now; it is kept in the list as
  a conservative choice (review 6; including it changes the cautious result by < 1 point).
  `bidding_zone_basis` is free text, so it is not parsed.

## Files

| file | content |
|---|---|
| `pct_NNN.pqt` (101 files) | one row per (production_case, variant, QH, beta): `production_case`, `variant`, `ts_utc`, `beta` (rule label, string as in the summary), `price_se4_min/median/mean/max_eur_mwh` across the K draws (rounded to 0.01 €), `share_draws_expensive` (threshold €10), `added_mw_median` (rounded to 1 MW). Float32. Partial rule only, and only for the pairs central × all × 0.020/0.0285/0.040/0.020_cap, low × excl_uncertain_zone × 0.020/0.020_cap, high × all × 0.040 (to keep the folder small). |
| `summary.pqt`, `summary.csv` | one row per (production_case, variant, expensive_threshold_eur_mwh, pct, beta); thresholds other than €10 only for the central case. beta is a string (`"0.020"`, `"0.0285"`, `"0.040"`, `"binary"`, `"binary_step5"`). Columns: `n_parks` (drawn), `n_counted`, `mean_counted_gw` and `counted_gw_p5/p95` (nameplate of the drawn subsets), `share_expensive_qh_removed` = mean over draws of 1 − expensive_after/expensive_before, with `_p5/_p95` across draws; `mean_price_se4` (mean over QH, then over draws) with `_p5/_p95`; `mean_spread`; `mean_added_mw`; `share_qh_beyond_observed` = share of (draw, QH) with added_mw > 2500 MW; `share_qh_total_beyond_observed` = share of (draw, QH) with se4_wind_proxy_mw + added_mw > 2500 MW (the relevant one: beta was fitted on total SE4 wind). |
| `site.json` | for the website (shape below): `headlines` (which case/variant/beta is cautious/central), `production_cases`, `baseline`, `pct` axis; per variant `n_parks_at_pct`, `mean_gw`, and per production case `mean_added_mw`, `share_qh_beyond_observed` and per rule arrays `share_removed` (+`_p5/_p95`) and `mean_price_se4` (+`_p5/_p95`) (binary rules only for central); `threshold_sensitivity[variant][thr][beta]` = share removed (central case). |

Parquet files carry key-value metadata `provisional`, `made_by`, `readme`.

### `site.json` shape

All arrays are indexed like `pct` (101 entries, pct = 0..100). Shares are fractions (0..1),
prices EUR/MWh, power MW unless the key says GW. `<rule>` is one of `"0.020"`, `"0.0285"`,
`"0.040"`, `"0.020_cap"` (all cases) and `"binary"`, `"binary_step5"` (central case only).

```
{
  provisional: bool,                 # inputs flagged provisional
  generated_by, readme: str,
  k_draws: int,                      # K
  expensive_spread_eur_mwh: 10,      # threshold used everywhere except threshold_sensitivity
  observed_se4_wind_max_mw: 2500,
  production_cases: {low|central|high: {onshore: mult, offshore: mult}},
  cap: {rule: "0.020_cap", beta: 0.02, formula: str},
  headlines: {cautious|cautious_uncapped|central: {production_case, variant, rule}},
  baseline: {n_qh, n_expensive, share_expensive, mean_price_se4, mean_price_se3, mean_spread,
             period_start_utc, period_end_utc (exclusive), n_expensive_by_threshold: {"5": n, ...},
             share_qh_proxy_beyond_observed, mean_proxy_mw, max_proxy_mw},
  pct: [0..100],
  variants: {
    all|excl_uncertain_zone: {
      n_parks: int, total_gw: float,             # counted parks in this variant
      n_parks_at_pct: [int],                     # parks drawn at each pct
      mean_gw: [float],                          # mean nameplate GW of the drawn subsets
      cases: {
        low|central|high: {
          mean_added_mw: [float],
          share_qh_beyond_observed: [float],       # added > 2500 MW
          share_qh_total_beyond_observed: [float], # proxy + added > 2500 MW
          rules: { <rule>: {share_removed, share_removed_p5, share_removed_p95,
                              mean_price_se4, mean_price_se4_p5, mean_price_se4_p95: [float]} }
        }
      }
    }
  },
  threshold_sensitivity: {           # central production case
    all|excl_uncertain_zone: { "<thr>": {n_expensive_before: int,
                                         "0.020"|"0.0285"|"0.040": [share_removed]} }
  }
}
```

## Headline tables (expensive threshold €10 unless stated)

### Site headline: cautious (production low, excl_uncertain_zone, rule 0.020_cap)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | mean SE4 €/MWh [p5–p95] | mean added MW | added > 2.5 GW | proxy + added > 2.5 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|
| low | excl_uncertain_zone | 0.020_cap | 10 | 10 | 5 | 1.11 | 5.2% [0.3%–16.8%] | 204.7 [192.1–210.8] | 438 | 1% | 10% |
| low | excl_uncertain_zone | 0.020_cap | 10 | 25 | 12 | 2.60 | 11.1% [1.2%–21.1%] | 198.0 [187.8–208.9] | 1029 | 10% | 26% |
| low | excl_uncertain_zone | 0.020_cap | 10 | 50 | 25 | 5.38 | 18.6% [6.0%–22.7%] | 190.1 [185.6–202.4] | 2129 | 37% | 52% |
| low | excl_uncertain_zone | 0.020_cap | 10 | 100 | 49 | 10.66 | 23.3% [23.3%–23.3%] | 184.9 [184.9–184.9] | 4224 | 74% | 79% |

### Site headline: cautious_uncapped (production low, excl_uncertain_zone, rule 0.020)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | mean SE4 €/MWh [p5–p95] | mean added MW | added > 2.5 GW | proxy + added > 2.5 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|
| low | excl_uncertain_zone | 0.020 | 10 | 10 | 5 | 1.11 | 6.6% [0.3%–23.7%] | 203.9 [187.5–210.8] | 438 | 1% | 10% |
| low | excl_uncertain_zone | 0.020 | 10 | 25 | 12 | 2.60 | 16.7% [1.3%–44.3%] | 194.8 [175.4–208.9] | 1029 | 10% | 26% |
| low | excl_uncertain_zone | 0.020 | 10 | 50 | 25 | 5.38 | 36.3% [6.9%–58.1%] | 180.6 [167.8–202.0] | 2129 | 37% | 52% |
| low | excl_uncertain_zone | 0.020 | 10 | 100 | 49 | 10.66 | 62.8% [62.8%–62.8%] | 164.9 [164.9–164.9] | 4224 | 74% | 79% |

### Site headline: central (production central, all, rule 0.0285)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | mean SE4 €/MWh [p5–p95] | mean added MW | added > 2.5 GW | proxy + added > 2.5 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|
| central | all | 0.0285 | 10 | 10 | 5 | 1.56 | 16.0% [0.5%–65.3%] | 196.8 [163.8–210.3] | 757 | 8% | 17% |
| central | all | 0.0285 | 10 | 25 | 13 | 4.31 | 42.1% [2.9%–75.7%] | 177.7 [156.7–205.7] | 2099 | 31% | 46% |
| central | all | 0.0285 | 10 | 50 | 26 | 8.55 | 67.1% [39.8%–81.0%] | 161.9 [152.8–178.0] | 4166 | 66% | 73% |
| central | all | 0.0285 | 10 | 100 | 51 | 17.01 | 83.6% [83.6%–83.6%] | 150.7 [150.7–150.7] | 8305 | 88% | 90% |

### Central production case, all rules, both variants

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | mean SE4 €/MWh [p5–p95] | mean added MW | added > 2.5 GW | proxy + added > 2.5 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|
| central | all | 0.020 | 10 | 10 | 5 | 1.56 | 11.9% [0.4%–53.3%] | 200.0 [170.3–210.7] | 757 | 8% | 17% |
| central | all | 0.020 | 10 | 25 | 13 | 4.31 | 32.8% [2.0%–68.2%] | 183.6 [161.7–207.4] | 2099 | 31% | 46% |
| central | all | 0.020 | 10 | 50 | 26 | 8.55 | 57.8% [26.1%–75.3%] | 167.7 [157.2–185.6] | 4166 | 66% | 73% |
| central | all | 0.020 | 10 | 100 | 51 | 17.01 | 78.8% [78.8%–78.8%] | 154.6 [154.6–154.6] | 8305 | 88% | 90% |
| central | all | 0.020_cap | 10 | 10 | 5 | 1.56 | 7.2% [0.4%–22.4%] | 202.6 [186.8–210.7] | 757 | 8% | 17% |
| central | all | 0.020_cap | 10 | 25 | 13 | 4.31 | 16.4% [1.8%–24.3%] | 192.5 [184.3–207.5] | 2099 | 31% | 46% |
| central | all | 0.020_cap | 10 | 50 | 26 | 8.55 | 22.5% [17.6%–24.7%] | 185.9 [183.2–191.6] | 4166 | 66% | 73% |
| central | all | 0.020_cap | 10 | 100 | 51 | 17.01 | 24.8% [24.8%–24.8%] | 182.8 [182.8–182.8] | 8305 | 88% | 90% |
| central | all | 0.0285 | 10 | 10 | 5 | 1.56 | 16.0% [0.5%–65.3%] | 196.8 [163.8–210.3] | 757 | 8% | 17% |
| central | all | 0.0285 | 10 | 25 | 13 | 4.31 | 42.1% [2.9%–75.7%] | 177.7 [156.7–205.7] | 2099 | 31% | 46% |
| central | all | 0.0285 | 10 | 50 | 26 | 8.55 | 67.1% [39.8%–81.0%] | 161.9 [152.8–178.0] | 4166 | 66% | 73% |
| central | all | 0.0285 | 10 | 100 | 51 | 17.01 | 83.6% [83.6%–83.6%] | 150.7 [150.7–150.7] | 8305 | 88% | 90% |
| central | all | 0.040 | 10 | 10 | 5 | 1.56 | 20.9% [0.7%–72.6%] | 193.5 [159.1–209.9] | 757 | 8% | 17% |
| central | all | 0.040 | 10 | 25 | 13 | 4.31 | 50.8% [4.9%–81.8%] | 172.3 [152.8–203.5] | 2099 | 31% | 46% |
| central | all | 0.040 | 10 | 50 | 26 | 8.55 | 74.5% [52.7%–85.5%] | 157.2 [149.4–171.0] | 4166 | 66% | 73% |
| central | all | 0.040 | 10 | 100 | 51 | 17.01 | 87.9% [87.9%–87.9%] | 147.6 [147.6–147.6] | 8305 | 88% | 90% |
| central | all | binary | 10 | 10 | 5 | 1.56 | 16.0% [0.5%–65.3%] | 205.1 [176.7–211.4] | 757 | 8% | 17% |
| central | all | binary | 10 | 25 | 13 | 4.31 | 42.0% [2.9%–75.7%] | 191.7 [167.7–211.1] | 2099 | 31% | 46% |
| central | all | binary | 10 | 50 | 26 | 8.55 | 67.0% [39.8%–81.0%] | 174.7 [162.6–195.9] | 4166 | 66% | 73% |
| central | all | binary | 10 | 100 | 51 | 17.01 | 83.6% [83.6%–83.6%] | 159.8 [159.8–159.8] | 8305 | 88% | 90% |
| central | all | binary_step5 | 10 | 10 | 5 | 1.56 | 31.4% [0.0%–86.4%] | 189.7 [151.1–211.5] | 757 | 8% | 17% |
| central | all | binary_step5 | 10 | 25 | 13 | 4.31 | 68.8% [20.7%–93.9%] | 163.1 [145.0–199.7] | 2099 | 31% | 46% |
| central | all | binary_step5 | 10 | 50 | 26 | 8.55 | 89.1% [70.8%–97.1%] | 148.3 [142.3–161.0] | 4166 | 66% | 73% |
| central | all | binary_step5 | 10 | 100 | 51 | 17.01 | 98.1% [98.1%–98.1%] | 141.3 [141.3–141.3] | 8305 | 88% | 90% |
| central | excl_uncertain_zone | 0.020 | 10 | 10 | 5 | 1.11 | 7.9% [0.4%–27.7%] | 202.8 [184.3–210.7] | 509 | 2% | 13% |
| central | excl_uncertain_zone | 0.020 | 10 | 25 | 12 | 2.60 | 19.6% [1.5%–50.1%] | 192.7 [172.1–208.6] | 1193 | 14% | 30% |
| central | excl_uncertain_zone | 0.020 | 10 | 50 | 25 | 5.38 | 41.2% [7.7%–62.8%] | 177.7 [165.1–201.0] | 2469 | 45% | 57% |
| central | excl_uncertain_zone | 0.020 | 10 | 100 | 49 | 10.66 | 66.8% [66.8%–66.8%] | 162.6 [162.6–162.6] | 4899 | 78% | 82% |
| central | excl_uncertain_zone | 0.020_cap | 10 | 10 | 5 | 1.11 | 5.9% [0.4%–18.3%] | 204.0 [190.9–210.7] | 509 | 2% | 13% |
| central | excl_uncertain_zone | 0.020_cap | 10 | 25 | 12 | 2.60 | 12.1% [1.3%–21.8%] | 197.0 [186.9–208.7] | 1193 | 14% | 30% |
| central | excl_uncertain_zone | 0.020_cap | 10 | 50 | 25 | 5.38 | 19.5% [6.7%–23.2%] | 189.2 [185.0–201.5] | 2469 | 45% | 57% |
| central | excl_uncertain_zone | 0.020_cap | 10 | 100 | 49 | 10.66 | 23.7% [23.7%–23.7%] | 184.4 [184.4–184.4] | 4899 | 78% | 82% |
| central | excl_uncertain_zone | 0.0285 | 10 | 10 | 5 | 1.11 | 11.5% [0.5%–43.3%] | 199.9 [176.2–210.4] | 509 | 2% | 13% |
| central | excl_uncertain_zone | 0.0285 | 10 | 25 | 12 | 2.60 | 27.4% [2.0%–62.3%] | 187.5 [165.5–207.4] | 1193 | 14% | 30% |
| central | excl_uncertain_zone | 0.0285 | 10 | 50 | 25 | 5.38 | 52.4% [12.7%–71.5%] | 171.1 [159.6–196.9] | 2469 | 45% | 57% |
| central | excl_uncertain_zone | 0.0285 | 10 | 100 | 49 | 10.66 | 75.2% [75.2%–75.2%] | 157.4 [157.4–157.4] | 4899 | 78% | 82% |
| central | excl_uncertain_zone | 0.040 | 10 | 10 | 5 | 1.11 | 16.4% [0.6%–54.6%] | 196.6 [169.4–210.0] | 509 | 2% | 13% |
| central | excl_uncertain_zone | 0.040 | 10 | 25 | 12 | 2.60 | 35.7% [2.9%–70.8%] | 182.3 [160.4–205.9] | 1193 | 14% | 30% |
| central | excl_uncertain_zone | 0.040 | 10 | 50 | 25 | 5.38 | 61.9% [17.6%–78.0%] | 165.4 [155.3–191.8] | 2469 | 45% | 57% |
| central | excl_uncertain_zone | 0.040 | 10 | 100 | 49 | 10.66 | 80.2% [80.2%–80.2%] | 153.3 [153.3–153.3] | 4899 | 78% | 82% |
| central | excl_uncertain_zone | binary | 10 | 10 | 5 | 1.11 | 11.5% [0.5%–43.3%] | 207.8 [194.0–211.4] | 509 | 2% | 13% |
| central | excl_uncertain_zone | binary | 10 | 25 | 12 | 2.60 | 27.3% [2.0%–62.3%] | 200.6 [179.5–211.2] | 1193 | 14% | 30% |
| central | excl_uncertain_zone | binary | 10 | 50 | 25 | 5.38 | 52.4% [12.7%–71.5%] | 186.0 [171.6–208.7] | 2469 | 45% | 57% |
| central | excl_uncertain_zone | binary | 10 | 100 | 49 | 10.66 | 75.1% [75.1%–75.1%] | 168.6 [168.6–168.6] | 4899 | 78% | 82% |
| central | excl_uncertain_zone | binary_step5 | 10 | 10 | 5 | 1.11 | 26.0% [0.0%–73.8%] | 193.5 [159.2–211.5] | 509 | 2% | 13% |
| central | excl_uncertain_zone | binary_step5 | 10 | 25 | 12 | 2.60 | 54.0% [2.8%–86.0%] | 173.9 [150.9–210.0] | 1193 | 14% | 30% |
| central | excl_uncertain_zone | binary_step5 | 10 | 50 | 25 | 5.38 | 79.5% [47.8%–91.7%] | 155.4 [146.8–177.8] | 2469 | 45% | 57% |
| central | excl_uncertain_zone | binary_step5 | 10 | 100 | 49 | 10.66 | 94.6% [94.6%–94.6%] | 144.1 [144.1–144.1] | 4899 | 78% | 82% |

### Production-case sensitivity (variant all, beta 0.0285)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | mean SE4 €/MWh [p5–p95] | mean added MW | added > 2.5 GW | proxy + added > 2.5 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|
| central | all | 0.0285 | 10 | 10 | 5 | 1.56 | 16.0% [0.5%–65.3%] | 196.8 [163.8–210.3] | 757 | 8% | 17% |
| central | all | 0.0285 | 10 | 25 | 13 | 4.31 | 42.1% [2.9%–75.7%] | 177.7 [156.7–205.7] | 2099 | 31% | 46% |
| central | all | 0.0285 | 10 | 50 | 26 | 8.55 | 67.1% [39.8%–81.0%] | 161.9 [152.8–178.0] | 4166 | 66% | 73% |
| central | all | 0.0285 | 10 | 100 | 51 | 17.01 | 83.6% [83.6%–83.6%] | 150.7 [150.7–150.7] | 8305 | 88% | 90% |
| high | all | 0.0285 | 10 | 10 | 5 | 1.56 | 17.0% [0.6%–66.9%] | 196.1 [162.8–210.2] | 813 | 9% | 18% |
| high | all | 0.0285 | 10 | 25 | 13 | 4.31 | 44.0% [3.5%–77.0%] | 176.5 [155.8–205.0] | 2253 | 34% | 48% |
| high | all | 0.0285 | 10 | 50 | 26 | 8.55 | 68.8% [43.2%–82.1%] | 160.8 [152.1–176.2] | 4473 | 68% | 75% |
| high | all | 0.0285 | 10 | 100 | 51 | 17.01 | 84.5% [84.5%–84.5%] | 150.0 [150.0–150.0] | 8916 | 89% | 90% |
| low | all | 0.0285 | 10 | 10 | 5 | 1.56 | 14.2% [0.5%–60.1%] | 198.2 [166.5–210.4] | 650 | 7% | 15% |
| low | all | 0.0285 | 10 | 25 | 13 | 4.31 | 38.1% [2.6%–72.6%] | 180.2 [158.7–206.3] | 1803 | 26% | 42% |
| low | all | 0.0285 | 10 | 50 | 26 | 8.55 | 63.4% [33.5%–78.8%] | 164.2 [154.6–181.1] | 3578 | 60% | 69% |
| low | all | 0.0285 | 10 | 100 | 51 | 17.01 | 81.6% [81.6%–81.6%] | 152.3 [152.3–152.3] | 7133 | 86% | 88% |

### Expensive-threshold sensitivity (central case, variant all)

| case | variant | rule (beta) | thr € | pct | parks | mean GW | expensive QH removed: mean [p5–p95] | mean SE4 €/MWh [p5–p95] | mean added MW | added > 2.5 GW | proxy + added > 2.5 GW |
|---|---|---|---|---|---|---|---|---|---|---|---|
| central | all | 0.020 | 5 | 25 | 13 | 4.31 | 30.9% [1.9%–67.4%] | 183.6 [161.7–207.4] | 2099 | 31% | 46% |
| central | all | 0.020 | 5 | 100 | 51 | 17.01 | 78.4% [78.4%–78.4%] | 154.6 [154.6–154.6] | 8305 | 88% | 90% |
| central | all | 0.020 | 10 | 25 | 13 | 4.31 | 32.8% [2.0%–68.2%] | 183.6 [161.7–207.4] | 2099 | 31% | 46% |
| central | all | 0.020 | 10 | 100 | 51 | 17.01 | 78.8% [78.8%–78.8%] | 154.6 [154.6–154.6] | 8305 | 88% | 90% |
| central | all | 0.020 | 20 | 25 | 13 | 4.31 | 36.6% [4.2%–69.6%] | 183.6 [161.7–207.4] | 2099 | 31% | 46% |
| central | all | 0.020 | 20 | 100 | 51 | 17.01 | 79.3% [79.3%–79.3%] | 154.6 [154.6–154.6] | 8305 | 88% | 90% |
| central | all | 0.0285 | 5 | 25 | 13 | 4.31 | 40.3% [2.8%–75.1%] | 177.7 [156.7–205.7] | 2099 | 31% | 46% |
| central | all | 0.0285 | 5 | 100 | 51 | 17.01 | 83.3% [83.3%–83.3%] | 150.7 [150.7–150.7] | 8305 | 88% | 90% |
| central | all | 0.0285 | 10 | 25 | 13 | 4.31 | 42.1% [2.9%–75.7%] | 177.7 [156.7–205.7] | 2099 | 31% | 46% |
| central | all | 0.0285 | 10 | 100 | 51 | 17.01 | 83.6% [83.6%–83.6%] | 150.7 [150.7–150.7] | 8305 | 88% | 90% |
| central | all | 0.0285 | 20 | 25 | 13 | 4.31 | 45.6% [5.9%–76.8%] | 177.7 [156.7–205.7] | 2099 | 31% | 46% |
| central | all | 0.0285 | 20 | 100 | 51 | 17.01 | 84.1% [84.1%–84.1%] | 150.7 [150.7–150.7] | 8305 | 88% | 90% |
| central | all | 0.040 | 5 | 25 | 13 | 4.31 | 49.4% [3.8%–81.3%] | 172.3 [152.8–203.5] | 2099 | 31% | 46% |
| central | all | 0.040 | 5 | 100 | 51 | 17.01 | 87.7% [87.7%–87.7%] | 147.6 [147.6–147.6] | 8305 | 88% | 90% |
| central | all | 0.040 | 10 | 25 | 13 | 4.31 | 50.8% [4.9%–81.8%] | 172.3 [152.8–203.5] | 2099 | 31% | 46% |
| central | all | 0.040 | 10 | 100 | 51 | 17.01 | 87.9% [87.9%–87.9%] | 147.6 [147.6–147.6] | 8305 | 88% | 90% |
| central | all | 0.040 | 20 | 25 | 13 | 4.31 | 53.8% [9.1%–82.3%] | 172.3 [152.8–203.5] | 2099 | 31% | 46% |
| central | all | 0.040 | 20 | 100 | 51 | 17.01 | 88.2% [88.2%–88.2%] | 147.6 [147.6–147.6] | 8305 | 88% | 90% |

## Run log

- counted flag source: 61 parks from TOML (arkona, asmoarp-navlinge, aspeland, aurora, baltic-offshore-beta, berg-floxhult, bivatrygg, blekinge-offshore-2016, blekinge-offshore-2024, blotskog, boon-kistiga, bostorp-2017, bostorp-2025, brakne-hoby, byholma, cirrus, ebbegarde, falkenbergsmotet, fallnaveka, grano, grasgarde, grashult, grindtorpet, hanger, herrakra-vraneke, hogehult, holm-tonshult-1-5, hyllstorp, kanna, karnebo, karsamala, kronoback, liasjon, ljunga, mortelek, mortorp, mosjoberg, neptunus, nycklemossen, rosendal-lydinge-benarp, sallebraten, simmarp, sjollen, skackarp, skane-havsvindpark, skarvesjo, skogle, sodra-victoria, stora-middelgrund, stora-moshult, stora-moshult-2015, sydkustens-vind, taggen, tonshult, triton, trolleholm, trollestorp, ulatofta, urasa, valgrundet, vimmelstorp), 0 from INDEX.md
- check ok: pct=0 reproduces actual SE4 prices exactly (min/median/max bit-exact, mean to 1e-9; all cases, variants, betas, binary rules, thresholds)
- check ok: share removed (mean) is non-decreasing in pct for every case/variant/threshold/rule; with nested subsets this holds per draw, not only in expectation
- check ok (central, excl_uncertain_zone): beta ordering holds at every pct; binary(headroom_alt_to_10) vs beta 0.0285 share removed max |diff| = 0.0004
- check ok (high, all): beta ordering holds at every pct; binary(headroom_alt_to_10) vs beta 0.0285 share removed max |diff| = 0.0005
- check ok (central, all): beta ordering holds at every pct; binary(headroom_alt_to_10) vs beta 0.0285 share removed max |diff| = 0.0002
- check ok (low, excl_uncertain_zone): beta ordering holds at every pct; binary(headroom_alt_to_10) vs beta 0.0285 share removed max |diff| = 0.0003
- check ok (low, all): beta ordering holds at every pct; binary(headroom_alt_to_10) vs beta 0.0285 share removed max |diff| = 0.0002
- check ok (high, excl_uncertain_zone): beta ordering holds at every pct; binary(headroom_alt_to_10) vs beta 0.0285 share removed max |diff| = 0.0003
- check ok: beta ordering (share removed up, mean price down) at every threshold; capped rule never beats beta 0.020
- check ok: production-case ordering low <= central <= high at every pct/rule
- check ok: pct=100 has a single subset (p5 == p95)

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
  include beta, production or model uncertainty. With K = 500 the mean share removed has a
  Monte Carlo error of about ±1–2 percentage points and p5/p95 of several points (review 6).
- **Cap level.** The `0.020_cap` headline depends on the chosen observed maximum
  (2500 MW, about the proxy's p99); a lower or higher cap moves it
  by several points (research/review-6-sim.md).
- **Inputs.** Park TOMLs (step 2b) and production (step 4) are final and reviewed.
  Market data has a gap on 2026-10-01..11 (not fetched; see data/market/README.md).
