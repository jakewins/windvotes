# data/supply-curves — per-QH supply curves (ask ladders) for SE3 and SE4

Team 15B (TASK.md step 15). Status: **reviewed** (research/review-15b-supply-curves.md, fixes applied 2026-12-17; see the review's resolution section).
Findings and numbers: research/15b-supply-curves.md.

Period: the `data/market/prices.pqt` period, **2026-10-11T22:00Z … 2026-12-14T22:45Z**
(6148 QH per zone, CET days 2026-10-12 … 2026-12-14). Units: MW, EUR/MWh, `ts_utc` = QH start.

## Do real aggregated curves exist? No usable ones.

- **Nord Pool** publishes free 15-min *cross-NEMO* aggregated curves only for the whole Swedish
  cluster (SE1+SE2+SE3+SE4) and only for today/tomorrow (`dataportal-api.nordpoolgroup.com/api/
  AggregatedBidCurves?...&clusterName=SE`; `clusterName=SE3|SE4` returns empty points; older days
  return HTTP 401). History is a paid subscription; redistribution needs a licence ("Redistribution
  licenses start at €5500/year", nordpoolgroup.com aggregated bidding curves product page,
  accessed 2026-12-16). Two free samples (2026-12-16/17) are cached in `data/raw/nordpool-abc/`
  for reference only; they are not used (whole-Sweden, wrong days, licence).
- **EPEX SPOT** sells per-zone SE1–SE4 "All-Certified Exchanges' aggregated curves" over sFTP
  (EPEX sFTP file specifications, March 2026, p. 20). Paid; price and derived-data terms unknown.
- **ENTSO-E Transparency, JAO, NEMO Committee**: no day-ahead curves. No open academic dataset.

So the curves are built bottom-up from public data. Buying EPEX SE3/SE4 curves for Q4 2026
would let us test them directly (NEEDS SIGN-OFF, see JOURNAL).

## Files

| file | content |
|---|---|
| `curves.pqt` | **the interface.** `ts_utc, zone ("SE3"/"SE4"), step (int, ascending price within ts/zone), price_eur_mwh, quantity_mw (incremental, > 0), tech`. Supply only. |
| `demand.pqt` | `ts_utc, zone, demand_mw` (observed consumption, price-taking), `demand_inflexible_mw` (= demand_mw minus the price-responsive demand accepted at the observed price; use with `demand_steps.pqt`), `cons_outlier` |
| `demand_steps.pqt` | optional price-responsive demand bids, same every QH: `zone, step, price_eur_mwh, quantity_mw` (buy `quantity_mw` if the price is ≤ `price_eur_mwh`), 1 EUR/MWh steps |
| `observed.pqt` | `ts_utc, zone, price_eur_mwh` (Nord Pool DA), `net_position_mw` (DA net position, **export positive**), `np_source`, `da_adjustment_mw` |
| `curves_slope_x0.5.pqt`, `curves_slope_x2.pqt` | sensitivity: same anchor and bounds, flexible slopes (MW per EUR/MWh) halved / doubled |
| `variants.csv` | per curve file and DR on/off: share of QH sent to the floor by −250/−500 MW at fixed NP, and MW to reach SE3 at the peak QHs |
| `diagnostics.pqt` | per QH and zone: local slope, price after removing 250/500/1000/2000 MW at fixed NP, MW needed (at fixed NP) to reach the upstream neighbour's price (`mw_to_ref_price`: SE4→SE3, SE3→SE2), clearing interval, `vertical_at_observed`; columns without suffix include demand response, `_supply_only` without |
| `estimates.csv` | the revealed-supply and demand-response estimates (OLS, 2SLS, CI, λ, knots, segment slopes) |
| `slope_checks.csv` | own-wind decomposition and structural consistency checks (below) |
| `validation.csv`, `validation_qh.pqt` | out-of-sample curve-transfer test (below) |
| `peak_qh.csv` | the three peak QHs (below) |
| `build_stats.json` | in-sample reproduction checks |
| `inputs/zone_qh.pqt` | per QH and zone: price, JAO net position, eSett production by type and consumption (MW) |
| `inputs/umm_units.pqt`, `inputs/umm_messages.csv` | REMIT UMM availability per unit and QH (Nord Pool UMM API) |
| `inputs/fleet.csv` | sourced SE3/SE4 dispatchable fleet (capacity, role, DA eligibility), 93 rows |
| `inputs/costs.csv` | sourced fuel, CO2, efficiency, tax and nuclear cost inputs, 42 rows |

`inputs/fuel_prices_daily.csv` (EEX/THE/EIA daily series) is built locally by
`tools/supply-curves/build_fuel_prices.py` and is **not committed** (redistribution terms of the
EEX/THE files not checked). It is used only for the cost cross-check.

## How to clear (for 15C)

Supply in zone z at price p: `S(p) = Σ quantity_mw over steps with price_eur_mwh ≤ p`.

- **Price-taking demand (the brief):** clear `S(p) = demand_mw + NP`. With the observed NP this
  returns the observed price in every QH (see validation). 
- **With price-responsive demand (recommended central, see "Demand response"):** clear
  `S(p) = demand_inflexible_mw + D_flex(p) + NP`, `D_flex(p) = Σ demand_steps.quantity_mw with
  price_eur_mwh ≥ p`. Also exact at the observed point (to the 1 EUR/MWh bid granularity).
- Steps are offered at the upper end of each 2 EUR (5 EUR above 400, 50 EUR above 800) price
  interval, plus a breakpoint at the observed price; between steps treat the curve as
  piecewise-linear if your solver allows it, otherwise prices are rounded up to the grid.
- Supply ends at the top of the demonstrated flexible range (no scarcity step; see "Above the
  curve"). If `demand + NP` exceeds `max S`, the zone needs imports.

## Method

Per zone z and QH t (`tools/supply-curves/curves_lib.py`):

```
S_t(p) = F_t + N_t + Σ_k S_kt(p)                                   k ∈ {hydro, thermal}
F_t    = wind + solar + other(+storage)  [eSett, observed]  + max(r_t, 0)     at P_FLOOR
N_t    = nuclear [eSett, observed]                                              at P_FLOOR
S_kt(p)= clip( q_kt + λ_k·(g_k(p) − g_k(p_t)),  lo_kt, hi_kt )
r_t    = D_t + NP_t − metered production_t      ("da_adjustment")
```

1. **Price-taking supply** (wind, solar, small "other" and storage, nuclear) is offered at
   **P_FLOOR = −2 EUR/MWh** (the observed SE3/SE4 minimum is −1.97) at its metered output. In a
   counterfactual surplus the price therefore ends at the level where wind curtails. Wind and solar: zero marginal cost, no Swedish
   output subsidy for the marginal MWh of new parks. Nuclear: SRMC ≈ 6–8 EUR/MWh (fuel 35 SEK/MWh,
   Energiforsk 2021:714; waste fee 3.1–5.3 öre/kWh 2026, Riksgälden), and output in the period
   follows REMIT availability (corr 0.96 with UMM availability; 6 units, 7 006 MW installed;
   Ringhals 3 out all period; inputs/umm_messages.csv); its response to own-zone wind is
   −0.006 MW/MW (day FE). Nuclear modulation at low
   prices (Forsmark 2 went offline for low prices on 2024-10-22, costs.csv) is not modelled.
2. **DA adjustment.** The DA market clears on forecasts; metered production + DA net position ≠
   metered consumption by r_t (|r| median 155 / 86 MW, p90 484 / 225 MW in SE3 / SE4). Most of
   it is wind and load forecast error, so it is a price-taking block (`tech = "da_adjustment"`)
   if positive, and removed from the cheapest supply first if negative. This makes
   `S_t(p_t) = D_t + NP_t` exact.
3. **Flexible supply (hydro, thermal = CHP + condensing + other thermal)** is a *revealed*
   supply function:
   - **Shape g_k**: NNLS regression of output on a piecewise-linear ramp basis in price (knots
     at the 1/5/15/30/50/70/85/95/99 % price quantiles; the top segment continues above the
     last knot), with **day and hour-of-day fixed effects**, and a smoothness penalty on adjacent
     segment slopes (SMOOTH = 0.1). Monotone by construction (slopes ≥ 0).
   - **Level λ_k (2SLS)**: OLS is attenuated (supply shocks move price and output in opposite
     directions). λ rescales g so that its mean local slope over the observed prices equals the
     **2SLS slope** of output on price, day + hour FE, instruments = wind outside the zone
     (SE3: SE1+SE2 eSett, DK1+DK2 Energinet, DE energy-charts; SE4: DK, DE and SE3 eSett wind;
     SE1+SE2 wind is dropped for SE4 because it is weak there and the over-identification test
     rejected it, review M2). German load was dropped as an instrument: it co-moves with Nordic
     heating demand (it gives a *positive* demand "slope" of +8.7 MW per EUR/MWh in SE3).
     First-stage F, cluster-robust by day: 12.4 (SE3) / 20.3 (SE4). The instruments are
     moderately strong, not strong (the iid F was 169 / 261).
   - **Anchor**: the curve passes through the observed (p_t, q_kt).
   - **Bounds**: lo = rolling ±7-day minimum of output (heat-led CHP and minimum hydro flow).
     Below lo, a **turndown block** down to the rolling ±30-day minimum is offered between
     P_FLOOR and 20 EUR/MWh (CHP turbine bypass / heat-only operation, hydro to minimum flow).
     This block is an ASSUMPTION (review H1), not an estimate;
     hi = rolling ±7-day maximum of (output + UMM outage) minus the current UMM outage
     (demonstrated capacity net of what REMIT says is out now). For SE4 thermal the window does
     not cross **2026-11-16** because Karlshamn block 2 (330 MW oil) is in the strategic reserve
     from 2026-11-16 to 2027-03-15 and may not trade in the DA market (SvK news 2026-10-21,
     fleet.csv; SvK Kraftbalansen hösten 2025: "Resurser som kontrakteras som strategisk reserv
     kan inte heller vara aktiva på elmarknaden"). Öresundsverket (448 MW gas) is out all period
     per UMM. SvK's overload-reserve gas turbines (~1.3 GW) and Rya KVV (counter-trade reserve
     to 2027-01-01) are not in the DA market and are not in the curves.
4. **Demand response** (`demand_steps.pqt`): 2SLS of consumption on price (same instruments and
   FE) gives −4.0 MW per EUR/MWh in SE3 (95 % CI −8.7 … +0.2) and −0.67 in SE4 (−1.60 … +0.12).
   It is represented as buy bids of that density spread uniformly over 0 … p99 price (SE3 385,
   SE4 570 EUR/MWh): 1 542 MW and 382 MW of flexible demand in total. It is not significant at
   5 %. With temperature controls the reviewer got −4.96 (SE3) and −1.03 (SE4), so the shipped
   values are, if anything, conservative. The uniform spread is an assumption: there is no DR
   above p99, so none at the SE4 peaks.

Estimates (`estimates.csv`, MW per EUR/MWh):

| zone | tech | OLS | 2SLS [95 % CI] | λ |
|---|---|---|---|---|
| SE3 | hydro | 1.60 | 3.90 [2.72, 5.92] | 1.70 |
| SE3 | thermal | 0.59 | 1.55 [1.06, 2.18] | 1.69 |
| SE3 | demand | — | −4.01 [−8.66, 0.22] | — |
| SE4 | hydro | 0.21 | 0.16 [0.03, 0.28] | 0.67 |
| SE4 | thermal | 0.67 | 1.22 [0.58, 1.88] | 1.51 |
| SE4 | demand | — | −0.67 [−1.60, 0.12] | — |

## Validation

**In-sample (by construction).** With observed NP, clearing every QH returns the observed price
in 6148/6148 QH per zone, with and without demand response (max abs error 0.0 / < 1e-11 EUR/MWh;
`build_stats.json`). In 61 (SE3) / 66 (SE4) QH the curve is flat in quantity just below the
observed price (`vertical_at_observed`), so the price is any value in an interval that contains
the observed price; a step solver returns the interval's lower end there. This exactness is a
calibration, not evidence.

**Slope: own-wind consistency (the main test; `slope_checks.csv`).** Own-zone metered wind is a
shifter that the curve estimation did not use in either zone. The reviewer checked it with own
wind orthogonalised to the instruments and got 5.31 / 1.30. The curve's mean slope equals its
2SLS slope by construction, so this compares two instruments, not data with a model. With
day + hour FE, per MW of own wind:

| | SE3 | SE4 |
|---|---|---|
| observed dp/dW (EUR/MWh per MW) [95 % CI] | −0.024 [−0.030, −0.017] | −0.048 [−0.067, −0.031] |
| observed dNP/dW (more export / less import) | +0.72 | +0.74 |
| implied flexible slope d(flex)/dp (own-wind IV) | 5.45 [3.89, 7.31] | 1.27 [0.56, 2.04] |
| curve mean local supply slope (= its 2SLS slope) | 5.23 | 1.38 |
| structural dp/dW from the curve given observed dNP/dW, with DR | −0.024 | −0.073 |
| … supply only (no DR) | −0.042 | −0.108 |

With week + hour FE the observed dp/dW is −0.044 (SE3) / −0.103 (SE4); the curve's structural
value is −0.017 / −0.077 with DR, −0.029 / −0.114 without. The two instruments agree on the
supply slope. The price response depends on the FE choice: the curve matches SE3 with day FE
and is 2.6× too small with week FE. SE4 lies between the day-FE and week-FE observations but
outside the day-FE CI (−0.067 … −0.031). It is consistent to about a factor of 2, not "matched".

**At fixed NP the curve slope is 10–50× the regression β, and that is expected.** The curve's
fixed-NP response is −0.11 (SE3) / −0.49 (SE4) EUR/MWh per MW with DR (−0.19 / −0.73 supply
only). The step-14 β is 0.011 EUR/MWh per MW on the **SE4−SE3 spread** and observed own-wind
dp/dW is ~0.05 on the SE4 level. The gap is the network: 72–82 % of an extra MW of own wind
leaves through the net position in the data. The curve is the zone's local supply and is meant
to be cleared with an endogenous NP (15C). It must not be read as a price-response estimate on
its own.

**Out-of-sample curve transfer (`validation.csv`).** 5 folds by week, counted in 7-day blocks from the
first day of the period (2026-10-12, a Monday; fold = block mod 5); g, λ and DR are
estimated on the training folds, bounds are computed with the test fold masked. For a test QH t,
the curve anchored at s = t − h is updated with t's observed price-taking supply, demand and NP,
then solved for p_t. Mean absolute error in EUR/MWh (persistence p_t = p_s in brackets):

| zone | mode | 1 h | 4 h | 24 h | 7 d |
|---|---|---|---|---|---|
| SE3 | DA (r from anchor) | 22.5 (14.2) | 39.3 (39.3) | 65.6 (51.2) | 92.3 (67.6) |
| SE3 | oracle quantity | 14.3 (14.2) | 29.1 (39.3) | 35.4 (51.2) | 47.2 (67.6) |
| SE4 | DA | 52.0 (18.3) | 86.3 (52.0) | 117.7 (59.7) | 117.6 (96.2) |
| SE4 | oracle quantity | 22.3 (18.3) | 47.7 (52.0) | 69.1 (59.7) | 81.5 (96.2) |

Median absolute errors are about 60 % of the MAE. In SE4 QHs above 300 EUR/MWh the test does
worse than persistence: MAE 114–163 in DA mode against 87–124.

"Oracle quantity" uses r_t, so the curve maps the metered flexible output at t to a price. It
tests the supply relation and is not a forecast.

A zone curve at fixed NP is **not** a good price forecaster. One MW of quantity error becomes
0.1–0.7 EUR/MWh of price error, and flexible supply also shifts for non-price reasons (heat load,
hydro scheduling). In oracle mode it beats persistence only at 4 h–7 d.

The test rewards any flattening of the price response (review M6):
- b < 1 in every variant.
- Slope ×2 beats the central curve in SE4 (MAE 41.7 / 73.5 / 94.4 / 99.0 in DA mode).
- Adding DR halves the errors, but that is not evidence for DR in particular. DR is also not
  leak-free: observed demand at t already contains the response to p_t.

For all these reasons the test supports the slope only to about a factor of 2, and both slope
variants are shipped for 15C's sensitivity runs.

## Peak QHs (`peak_qh.csv`, `variants.csv`)

SE4 was 745.8 / 680.4 / 594.9 EUR/MWh at 2026-12-04 16:45, 2026-11-09 17:15 and 2026-11-10
08:30 (local). It was coupled to DK2/DE within 1–30 EUR/MWh and 260–340 above SE3, and imported
1 990–2 050 MW. Local thermal was 605–818 MW, near its demonstrated maximum, so only 73–119 MW is
offered above the observed price.

At fixed NP, the MW of extra price-taking supply that would bring SE4 down to the SE3 price at
the three QHs (12-04 / 11-09 / 11-10) are:

| curve | with DR | supply only |
|---|---|---|
| central | 380 / 289 / 294 | 271 / 197 / 169 |
| slope ×0.5 | 245 / 190 / 210 | 135 / 99 / 84 |
| slope ×2 | 584 / 486 / 463 | 475 / 394 / 338 |

So the range is **~80–600 MW**. The top of the curve is extrapolated: only 97 QHs above
500 EUR/MWh, on 4 days. Across smoothing and knot choices the top slope runs from 0.3 to 1.3
MW per EUR/MWh. This figure is **conditional on NP staying fixed**, and the data argue
against that:
- At 12-04 16:45 SE4 equals DK2 and DE, so an extra MW would most plausibly flow south.
- In high-price QHs the observed dNP/dW is still 0.63–0.81 (review H2).
- The out-of-sample test does worse than persistence in SE4 above 300 EUR/MWh.

Whether SE4 was really boxed in is for 15C to decide.

## Below the observed point (review H1)

SE4's local dispatchable supply is small: median hydro + thermal is 404 MW, and the room between
the observed point and the floor has a median of about 140 MW. At fixed NP, removing 250 MW of
residual demand takes SE4 to the floor (≤ 0 EUR/MWh) in 38 % of QHs, and removing 500 MW does
so in 80 % (central curve, with DR; without DR 69 % / 98 %). In SE3 the shares are 7 % / 12 %.

At the floor, the price is set by wind curtailing (and, in a counterfactual, by the added wind
itself). That is what a fixed-NP SE4 would really do. The extra room the turndown block adds
(±30-day minimum between P_FLOOR and 20 EUR/MWh) is an assumption. 15C should report how often
the zone clears at or below 0, since those prices rest on P_FLOOR and the turndown block, not
on data.

## Re-run

```
export UV_CACHE_DIR=$TMPDIR/uv-cache
uv run --package supply-curves supply-curves-inputs     # eSett fetch (CC0) + JAO/Nord Pool caches -> inputs/zone_qh.pqt
uv run --package supply-curves fetch-umm                # Nord Pool UMM (reuses newest snapshot; --refresh to refetch)
uv run --package supply-curves build-curves             # curves*.pqt, demand*.pqt, observed, diagnostics, estimates
uv run --package supply-curves validate-curves          # validation.csv (~5 min)
uv run --package supply-curves analyze-curves           # slope_checks.csv, peak_qh.csv
uv run --package supply-curves analyze-variants         # variants.csv (~3 min)
```
All steps are idempotent (`--no-fetch` on the first to use caches only).

## Sources (accessed 2026-12-16)

| what | source | licence |
|---|---|---|
| production per type, consumption, SE3/SE4 | eSett Open Data EXP16/EXP15 (`api.opendata.esett.com`), cache `data/raw/esett/15b/` | CC0 ("All data is provided in accordance with the Creative Commons CC Zero License") |
| DA net positions | JAO Nordic `netPos` (cache by tools/fetch-market, `data/raw/jao/`) | JAO publication tool |
| DA prices | Nord Pool data portal (`data/market/prices.pqt`) | see data/market/README.md (open question M8) |
| REMIT unavailability | Nord Pool UMM API `ummapi.nordpoolgroup.com/messages` (snapshot `data/raw/nordpool-umm/`) | public REMIT disclosure |
| instruments | eSett SE1/SE2/SE3 wind (data/market-history), Energinet DK wind (data/market/dk.pqt), energy-charts DE wind (CC BY 4.0) | |
| fleet, reserves | SvK Kraftbalansen 2025/2026, SvK news 2026-10-21, owners' pages, UMM: `inputs/fleet.csv` (row-level URL, quote) | |
| costs | EEX EUA auctions, EEX TTF NGP, THE, EIA Brent, Naturvårdsverket emission factors, Lag 1994:1776, Energiforsk 2021:714, DEA technology data, Riksgälden: `inputs/costs.csv` (row-level URL, quote) | |
