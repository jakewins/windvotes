# windvotes — task

## Goal

A public, interactive one-page website for people who are upset about electricity
prices in southern Sweden (SE4). It should let a reader see, with real data:

1. **Coupling.** When SE4 has enough production to fill the export links to the
   continent, SE4 stops tracking the continental (gas-set) price and mostly gets the
   same price as SE3.
2. **Rejections.** Municipalities (kommunalt veto) and the state (regeringen, on
   defence grounds) have turned down X GW / N turbines of wind power that would have
   connected to SE4.
3. **Counterfactual.** If N% of those projects had been approved (and built), Y% of
   the expensive quarter-hours would not have happened.

The reader should leave believing one simple claim: **one way to have had lower
prices in SE4 was to build more wind.** Every number on the page must trace back to
a source in this repo.

## Definitions (agreed up front; change only via a JOURNAL.md entry)

- **Study period:** Q4 2026, `2026-10-01T00:00` to `2027-01-01T00:00` CET, in
  quarter-hours (QH). Data only exists up to the latest published day-ahead
  auction. Build pipelines so they can be re-run to extend the period.
- **Time:** all timestamps are stored as UTC in a column named `ts_utc`, which is the
  start of the delivery QH.
- **Expensive QH:** a QH where `price_se4 - price_se3 > 10 EUR/MWh`. This is a
  starting value. Its sensitivity must be shown.
- **In scope parks:** wind projects that would have connected to SE4 and were
  refused since 2014-01-01. Refused means a municipal veto (at any stage), a refused
  permit (county board / MPD, court), or a government refusal (for example offshore
  in the economic zone). Projects withdrawn because of an *expected* veto are
  recorded only if a source says so, with `rejection.stage = "withdrawn"`.
- **Prices:** Nord Pool day-ahead, EUR/MWh.

## Conventions

- uv workspace at repo root. Python ≥ 3.12. Use polars + pyarrow for parquet.
- Columns are snake_case and carry units in their names: `wind_speed_m_s`,
  `production_mw`, `price_eur_mwh`.
- KISS / YAGNI. One script per pipeline step, re-runnable, idempotent.
- Raw downloads go in `data/raw/<source>/` (gitignored if larger than ~5 MB).
  Derived data that's committed goes in `data/`.
- Every derived dataset has a `README.md` next to it saying how it was made, from
  what sources, and with what assumptions.
- **Review protocol:** every data product and every model is produced by one agent
  and then reviewed adversarially by a different agent. The reviewer's job is to
  find errors, not to approve. Findings and their resolution go in JOURNAL.md.
  Nothing is merged into `data/` as trusted until it has been reviewed.
- Commit after each completed, reviewed step.

## Breakdown

### 1. Scope — Q4 2026
Fixed above. Done.

### 2. Rejected wind parks → `data/wind-parks/<slug>.toml`

2a. **Index.** One agent builds a candidate list `data/wind-parks/INDEX.md`. It
   covers every refused project that would have connected to SE4, with a one-line
   source for each. Starting points:
   - Länsstyrelsen's Vindbrukskollen database (has status, coordinates and kommun)
   - Westander / Green Power Sweden veto reports
   - Government decisions (regeringen.se), especially Nov 2024
   - Developer pages

   A second agent reviews the list for both missing and wrongly included projects.
   The SE4 border runs through Halland, Kronoberg and Kalmar, so check each one.

2b. **One TOML per park.** For each park, one agent fills in the file and another
   reviews it critically. The schema is below. Unknowns are left out (not guessed),
   and estimates are marked as estimates.

```toml
schema_version = 1
# in_scope = false                  # optional, lead only: excluded from totals/sim (needs lead_decision)
# lead_decision = "..."            # optional, lead only: dated note on a decision overriding INDEX/reviewer
slug = "triton"                      # filename stem, kebab-case
name = "Triton"
kind = "offshore"                    # "onshore" | "offshore"
developer = "OX2, Ingka Investments"
bidding_zone = "SE4"                 # zone it would have connected to
bidding_zone_basis = "..."           # why we think so (location, stated grid connection)
county = "Skåne"                     # län (nearest coastal län for offshore)
municipality = "Ystad"               # host kommun (nearest coastal kommun for offshore)

[location]
lat = 55.15                          # WGS84, approximate centroid of the park
lon = 13.80
precision_km = 10                    # rough radius of uncertainty
basis = "..."                        # where the coordinates come from

[capacity]
turbine_count = 129                  # as applied for (max), if known
nameplate_mw = 1400                  # our estimate of what would have been built
turbine_mw = 10.9                    # per-turbine rating used, if relevant
hub_height_m = 150                   # if known, else leave out (sim uses default)
basis = "developer stated 1.4 GW"    # or "estimate: 12 turbines x 6 MW (typical 2024 onshore)"
is_estimate = false

[rejection]
decided_by = "government"            # "municipality" | "county_board" | "court" | "government"
decision_body = "Regeringen (Kristersson), Klimat- och näringslivsdepartementet"
decision_date = 2024-11-04
stage = "application"                # "early_dialogue" | "consultation" | "application" | "appeal" | "withdrawn"
grounds = "defence"                  # short: "municipal_veto" | "defence" | "nature" | "aviation" | "other"
appealed = true
final = true                         # is the refusal final as of the access date?
notes = "..."

[overlap]                            # only if the project competes for the same site as others
site_group = "south-skane-offshore"  # shared by all projects on (largely) the same site
counted = true                       # exactly one project per site_group is counted (true)
reason = "..."                       # why this one is (not) the counted representative

[[sources]]
url = "https://..."
title = "..."
publisher = "..."
accessed = 2026-12-13
supports = ["capacity.nameplate_mw", "rejection.decision_date"]  # which fields it backs
quote = "short verbatim quote (original language ok)"

[review]
reviewed_by = "agent: <id/description>"
reviewed_on = 2026-12-13
verdict = "ok"                       # "ok" | "ok_with_caveats" | "disputed"
notes = "..."
```

   **Overlap rule:** when several refused projects competed for the same site, count
   one per `site_group`. By default it's the one that got furthest in permitting; on
   a tie, the smallest nameplate (conservative). The others keep their TOML for the
   "who refused what" list but have `counted = false`. Re-applications of the same
   project share a site_group too.

   A small validator script (`tools/validate-parks`) checks the schema and that every
   numeric claim has at least one source.

### 3. Weather → `data/weather/<slug>.pqt`
   One file per park. Duplicating rows is fine at this size, and it keeps the joins
   trivial. One row per QH over the study period, with wind at or near hub height.
   An agent designs the schema and source (for example Open-Meteo historical
   forecast or ERA5, interpolated to 15 min), and a second agent reviews it. Keep it
   minimal, for example `ts_utc, wind_speed_100m_m_s, wind_direction_100m_deg,
   source_model`.

### 4. Counterfactual production → `data/vetoed-production.pqt`
   One row per (park, QH): `ts_utc, slug, production_mw`. Uses hub-height shear and
   a documented power curve (onshore vs. offshore) and loss factor. Reviewed by a
   second agent, which should sanity-check the capacity factors against real SE4
   wind.

### 5. Market data → `data/market/*.pqt`
   One row per QH: SE3/SE4/DK2/DE/LT/PL day-ahead prices, SE4 commercial flows per
   border (Nord Pool), plus whatever capacity / flow-based domain data we can get
   (JAO Nordic FB publication). The goal is to estimate, for each QH, the
   **additional SE4 injection needed to bring SE4 down to the SE3 price**
   (`headroom_mw`). This is the weakest modelling link: document the method and its
   failure modes, and have it reviewed hard.

### 6. Monte Carlo → `tools/simulate-parks-built/` → `data/sim/pct_<NNN>.pqt`
   For pct in 0..100: draw K (300–1000) random subsets of the in-scope parks, each
   holding pct% of the counted parks (by count; also report the GW). For each subset
   and QH, add the parks' production to SE4 and apply the **partial-decoupling
   rule** (decided 2026-12-13 after research/review-5-market.md):
   `spread_new = max(0, spread - beta * added_mw)`, `price_se4_new = price_se3 + spread_new`,
   with `beta` (EUR/MWh per MW) ∈ {0.005, 0.011, 0.022}, central 0.011 (user
   decision 2026-12-16 after review-13a H1; step 14), plus 0.016 as a named sensitivity
   (was central 0.016 on 2026-12-14, step 11; before that {0.020, 0.0285, 0.040}).
   0.011 is the SE3-controlled estimate with physical constraints (β_SE4 ≥ β_DK2 ≥ 0,
   β_SE3 ≤ 0), 0.0105 [0.0049, 0.0204] (row `pooled_2021_2026 / lag24_spread_gt30 /
   c13_cons:se4_wind` of `data/market/beta_history.csv`: c13 regressors, eSett actual wind, QHs
   whose spread 24 h earlier was > €30, pooled Q4 2021–2026 with year FE; approximate
   bootstrap CI). 0.005 ≈ its CI low end, 0.022 ≈ its 3-day CI high end. The sensitivity 0.016
   is the step-11 central, spec (c) (rest of Sweden pooled, + DK1/DK2 wind; row
   `.../c`). Output: one row per QH per pct per beta with
   `price_se4_min/median/mean/max` across draws, and `share_draws_expensive`. Also
   write a summary table: pct × beta → share of expensive QHs removed, mean SE4
   price, and mean added MW. The site shows one model (central beta, uncapped,
   step 7e). The binary rule using `headroom_alt_to_10_mw` (from
   tools/calibrate-headroom) is reported but is not an independent check: it equals the
   0.0285 rule. Flag any QH where
   actual SE4 wind plus added MW goes beyond the observed range (2.0 GW; the capped
   comparison uses 2.0 GW, sensitivity 2.15 GW).

### 7. Website
- 7a. Research successful explainer one-pagers on complex topics (what makes them
  work).
- 7b. The minimal argument path: the fewest steps a reader must accept, in order,
  for the MVP story.
- 7c. Plan the site scaffolding, then review the plan.
- 7d. Pick a simple static framework and build it from the plan and the data. The
  % slider is the centrepiece.

## Known caveats to surface on the site
- The counterfactual ignores second-order effects. More SE4 wind would slightly lower
  DE/DK2 prices too, flows would re-route under flow-based coupling, and grid
  reinforcements could change.
- Refused parks would not all have been built by 2026 even if approved. The site
  shows "as if built", using Q4 2026 weather and market conditions.
- Weather is model data, not turbine measurements.

### 12. Household bill → `data/household/`, `tools/household-bill/`
Turn the price change into a November electricity bill for a typical SE4 detached house
(villa) with a heat pump, normal southern-Swedish insulation and no EV (user decision
2026-12-14).
- **Load:** per QH, a fixed household load (with a daily shape) plus heat-pump electricity
  driven by outdoor temperature (heating degree demand ÷ a COP that falls in the cold).
  Temperature is hourly reanalysis/model data for a few population-weighted SE4 points,
  interpolated to QH. Scale the load so its annual total matches a sourced official
  figure for heat-pump-heated detached houses in southern Sweden (Energimyndigheten /
  SCB or similar). Report the November kWh and sanity-check it against sourced monthly
  profiles.
- **Bill:** the **headline is the electricity cost** (user decision): Σ load × (spot +
  supplier markup) + 25% VAT, for a variable contract priced per QH. Energy tax and grid
  fees are shown only on a secondary "whole bill" line, all sourced and dated for 2026.
  Fixed-price contracts are unaffected (note on the page). Monthly-average contracts:
  report the difference as a sensitivity, not on the page.
- **Period:** November 2026 (the only full month in the study period). EUR→SEK at the
  Riksbank November 2026 average, sourced.
- **Statistic:** same as the chart: page model (central production, excl Aurora, β 0.011
  since step 14, 0.016 before, uncapped); the bill is computed per draw and the median across draws is shown, per %.
- **Site:** one line under the slider, "Novemberräkningen … X kr → Y kr", updating with
  the slider; method text for the house model. Numbers via tokens, tests pass.

### 13. SE3 scoping: does refused SE3 wind matter? → `research/13-se3-scoping.md`
Cheap check before any SE3 park inventory (user decision 2026-12-16).
- **13a. β for SE3–SE2:** estimate the SE3–SE2 spread response per MW of SE3 wind, using eSett
  actual SE3 wind as its own regressor (alongside SE4, rest-of-SE, DK1/DK2, DE wind, loads,
  hour FE, year FE, pooled Q4 2021–2026, high-spread conditioning analogous to step 6, day-block
  bootstrap). Re-estimate β_SE3 for SE4 wind with SE3 wind controlled (fixes review-10 H1).
  Sanity: SE3 wind should move the SE3 price at least as much per MW as SE4 wind does.
- **13b. Rough size:** a sourced rough total of refused SE3 wind (MW, onshore/offshore), from
  veto reports (Westander / Svensk Vindenergi), Vindbrukskollen and government decisions. No
  TOMLs. Apply the 13a β with a simple production proxy to get the order of magnitude for SE3
  and SE4 prices at 50 % / 100 % built.
- **Decision rule:** if the effect on SE4 (the page's area) and on SE3 is small (about 1–2 %),
  stop and add at most one caveat sentence. If it is large, propose a full SE3 inventory and a
  two-area slider to the user.

### 14. Page β 0.011 → re-run sim, household bill, site
User decision 2026-12-16 (review-13a H1). Add the constrained spec as a reproducible row in
`data/market/beta_history.csv` (via history_beta.py). Sim β set {0.005, 0.011, 0.016,
0.022}, page model central 0.011. Re-run the household bill, the export and the site copy
(method text: why 0.011, what 0.016 was), and update the tests. Then an adversarial review.

### 15. Alternative structural model ("micro-Euphemia") for SE3 + SE4 — research track
User request 2026-12-16 (overnight). Build a second, independent counterfactual model that
clears SE3 and SE4 from supply curves under the Nordic flow-based domain, and compare it
with the regression (β) model. **It does not change the page or `data/sim/`.**

- **15A. SE3 park dataset** (lieutenant + authors + adversarial reviewers). Steps 2–4 for SE3:
  - `data/wind-parks-se3/INDEX.md` and one TOML per park (same schema, `bidding_zone = "SE3"`,
    same in-scope definition and overlap rule, reviewed).
  - Weather in `data/weather/<slug>.pqt` (slugs unique across zones).
  - Counterfactual production in `data/vetoed-production-se3.pqt` (`ts_utc, slug,
    production_mw`), with the same power-curve and loss method as SE4.

  Starting point: research/13b-se3-refused-capacity.md and data/se3-refused-rough.csv.
  Market inputs for SE3 must also be complete for the study period: prices, SE3 production
  by type, consumption, and flows on the SE3 borders.
- **15B. Supply curves (ask ladders) for SE3 and SE4** (lieutenant + researchers +
  reviewers). Output in `data/supply-curves/`: per QH and zone, a price-quantity supply
  curve, plus inflexible demand = observed consumption. Use public aggregated curves if any
  exist (Nord Pool / SDAC / EPEX). Otherwise build defensible merit-order curves from
  production by type, availability (UMM/REMIT, nuclear) and costs.
  - **Validation:** with the observed net position, the curve must reproduce the observed
    price. Report the error distribution.
- **15C. Market-clearing model** `tools/micro-euphemia/` (lieutenant + builders + hard
  flow-based review iterations):
  - **Free zones:** SE3 and SE4 clear on their supply curves and demand.
  - **Neighbours:** fixed prices and positions, with explicit handling of spare
    export/import room.
  - **Network:** the JAO Nordic flow-based domain (PTDFs and RAMs per MTU, `data/raw/jao/`)
    constrains the net positions.
  - **Validation:** with zero added wind it must reproduce the actual SE3/SE4 prices and
    flows. Report the error distribution.
- **15D. Assembly** (after A–C): add SE3 and SE4 parks together, by one % built across the
  combined set, with nested random build orders. For each QH, shift the supply curves and
  clear. Write `data/sim-mm/` comparable to `data/sim/`, and a comparison report against the
  β model.

Conventions as above: units in names, READMEs, adversarial review, commit only your own
paths, JOURNAL via `cat >>`. Don't touch `site/` or `data/sim/`.
