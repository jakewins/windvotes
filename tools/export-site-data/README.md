# tools/export-site-data

Step 7d. Writes `site/data/`, the website's only data source (plan:
`research/7c-site-plan.md` section 2).

    export UV_CACHE_DIR=$TMPDIR/uv-cache
    uv run --package export-site-data export-site-data          # provisional inputs allowed
    uv run --package export-site-data export-site-data --final  # release: refuse if provisional

## Inputs → outputs

| output | from | notes |
|---|---|---|
| `sim.json` | `data/sim/site.json` (step 6) | Site-facing shape, built key by key. Every step 6 key goes through `req()`, which stops the export with the missing key's path. Adds a `cases` level (production low/central/high, lead decision 2026-12-13) that the plan's §2.1 did not have. Both binary rules are dropped (lead 2026-12-14: `binary` is algebraically the β 0.0285 rule, so it is no check). Each rule carries `share_removed_median` next to the mean, and every case carries `share_qh_total_beyond_observed` (required; the page's extrapolation statistic). `headline.cap_rule` is set when step 6's cautious headline is a `*_cap` rule, else null. `hero_central` is step 6's `headlines.central_excl` (the hero's "om sambandet håller" figure). `threshold_table` comes from step 6 `threshold_sensitivity` (central production case only, so the page says so). `cap_table` is the cap-level sensitivity of the cautious setup (step 6 `cap_levels`, pct 25/50/100). `by_refuser` is step 6 `built_all` for the refuser variants (municipality_only, courts_and_county, government_only, plus `all`) under the cautious and central setups, with `n_defence` from the variant's `grounds`; the export stops if step 6's `built_all_setups` differ from the page's headline setups or the groups do not add up to `all`. |
| `market.json` | `data/market/headroom.pqt`, `prices.pqt` | Coupling classes (sum to 1), share expensive, days without an expensive QH (Europe/Stockholm days). The heatmap (`heat`) is 7d-2. |
| `wind-spread.json` | `data/market/headroom_alt.pqt` | β and its 95 % CI (constant columns; the export checks they are constant). The bins are 7d-2. |
| `parks.json` | `data/wind-parks/*.toml`, `INDEX.md`, `data/vetoed-production-parks.csv` | One row per slug in INDEX ∪ TOMLs. A TOML wins over its INDEX row; a TOML that does not parse falls back to INDEX with a warning. `mw_sim` is the nameplate the production run used (so GW matches the simulation); `mw` is the TOML/INDEX figure. `in_sim` mirrors step 6 (counted, has production, zone SE4). `provisional` per park = no TOML, or no `[review]`, or verdict disputed. No map coordinates (`x`, `y`) yet: the map is 7d-2. |
| `downloads/parks.csv`, `downloads/sim-summary.csv` | the above | derived data only |
| `manifest.json` | all inputs | sha256 per input, whether it is committed unchanged, git HEAD, provisional flags, warnings |

Uncertain-zone parks are imported from `simulate_parks_built.UNCERTAIN_ZONE` (one source of
truth).

## Checks and warnings

- Hard stop: a missing step 6 key, a wrong array length, a pct axis other than 0..100,
  market classes not summing to 1, `expensive` disagreeing with spread > 10, a non-constant β.
- Warning (printed and kept in `manifest.json`): TOML nameplate ≠ production nameplate
  (step 4 needs a re-run), parks ↔ sim count or GW mismatch, market ↔ sim baseline mismatch.

## Deviation from the plan

The plan's export refused provisional inputs unless `--allow-provisional` was given. The
7d-1 brief asked for one command that always regenerates the page while inputs are still
changing, so the default now exports provisional data (and the page shows a "Preliminära
siffror" banner), and `--final` is the release guard.

Not done here (7d-2): `strip.json`, `example-day.json`, the heatmap, the wind bins, the
basemap (`--basemap`, Lantmäteriet CC0 kommun union or the Natural Earth fallback).
