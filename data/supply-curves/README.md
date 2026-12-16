# data/supply-curves — per-QH supply curves (ask ladders) for SE3 and SE4

Team 15B (TASK.md step 15). Status: **reviewed once** (research/review-15b-supply-curves.md).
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
| `curves.pqt` | **the interface.** `ts_utc, zone ("SE3"/"SE4"), step (int, ascending price within ts/zone), price_eur_mwh, quantity_mw (incremental, > 0.001), tech`. Supply only. |
| `demand.pqt` | `ts_utc, zone, demand_mw` (observed consumption, price-taking), `demand_inflexible_mw` (= demand_mw minus the price-responsive demand accepted at the observed price; use with `demand_steps.pqt`), `cons_outlier` |
| `demand_steps.pqt` | optional price-responsive demand bids, same every QH: `zone, step, price_eur_mwh, quantity_mw` (buy `quantity_mw` if the price is ≤ `price_eur_mwh`), 1 EUR/MWh steps |
| `observed.pqt` | `ts_utc, zone, price_eur_mwh` (Nord Pool DA), `net_position_mw` (DA net position, **export positive**), `np_source`, `da_adjustment_mw` |
| `curves_slope_x0.5.pqt`, `curves_slope_x2.pqt` | sensitivity: same anchor and bounds, flexible slopes (MW per EUR/MWh) halved / doubled |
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
- Steps are offered at the upper end of each 5 EUR (10 EUR above 300, 50 EUR above 800) price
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
   **P_FLOOR = −5 EUR/MWh** at its metered output. Wind and solar: zero marginal cost, no Swedish
   output subsidy for the marginal MWh of new parks. Nuclear: SRMC ≈ 6–8 EUR/MWh (fuel 35 SEK/MWh,
   Energiforsk 2021:714; waste fee 3.1–5.3 öre/kWh 2026, Riksgälden), and output in the period
   follows REMIT availability (corr 0.96 with UMM availability; 6 units, 7 006 MW installed;
   Ringhals 3 out all period; inputs/umm_messages.csv); its response to own-zone wind is
   −0.006 MW/MW (day FE). Observed SE prices never went below −1.97. Nuclear modulation at low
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
     (SE1+SE2 eSett, DK1+DK2 Energinet, DE energy-charts; for SE4 also SE3 eSett wind). German
     load was dropped as an instrument: it co-moves with Nordic heating demand (it gives a
     *positive* demand "slope" of +8.7 MW per EUR/MWh in SE3). First-stage F = 169 (SE3) / 261 (SE4).
   - **Anchor**: the curve passes through the observed (p_t, q_kt).
   - **Bounds**: lo = rolling ±7-day minimum of output (heat-led CHP and minimum hydro flow);
     hi = rolling ±7-day maximum of (output + UMM outage) minus the current UMM outage
     (demonstrated capacity net of what REMIT says is out now). For SE4 thermal the window does
     not cross **2026-11-16** because Karlshamn block 2 (330 MW oil) is in the strategic reserve
     from 2026-11-16 to 2027-03-15 and may not trade in the DA market (SvK news 2026-10-21,
     fleet.csv; SvK Kraftbalansen hösten 2025: "Resurser som kontrakteras som strategisk reserv
     kan inte heller vara aktiva på elmarknaden"). Öresundsverket (448 MW gas) is out all period
     per UMM. SvK's overload-reserve gas turbines (~1.3 GW) and Rya KVV (counter-trade reserve
     to 2027-01-01) are not in the DA market and are not in the curves.
4. **Demand response** (`demand_steps.pqt`): 2SLS of consumption on price (same instruments and
   FE) gives −4.0 MW per EUR/MWh in SE3 (95 % CI −8.7 … +0.2) and −0.64 in SE4 (−1.56 … +0.10).
   It is represented as buy bids of that density spread uniformly over 0 … p99 price (SE3 385,
   SE4 570 EUR/MWh): 1 542 MW and 365 MW of flexible demand in total. It is not significant at
   5 % on its own, but the structural check below fits the observed own-wind price response
   much better with it than without it.

Estimates (`estimates.csv`, MW per EUR/MWh):

| zone | tech | OLS | 2SLS [95 % CI] | λ |
|---|---|---|---|---|
| SE3 | hydro | 1.60 | 3.90 [2.72, 5.92] | 1.70 |
| SE3 | thermal | 0.59 | 1.55 [1.06, 2.18] | 1.69 |
| SE3 | demand | — | −4.01 [−8.66, 0.22] | — |
| SE4 | hydro | 0.21 | 0.17 [0.04, 0.29] | 0.69 |
| SE4 | thermal | 0.67 | 1.09 [0.49, 1.72] | 1.34 |
| SE4 | demand | — | −0.64 [−1.56, 0.10] | — |

## Validation

**In-sample (by construction).** With observed NP, clearing every QH returns the observed price
in 6148/6148 QH per zone, with and without demand response (max abs error 0.0 / < 1e-11 EUR/MWh;
`build_stats.json`). In 61 (SE3) / 66 (SE4) QH the curve is flat in quantity just below the
observed price (`vertical_at_observed`), so the price is any value in an interval that contains
the observed price; a step solver returns the interval's lower end there. This exactness is a
calibration, not evidence.

**Slope: own-wind consistency (the main test; `slope_checks.csv`).** Own-zone metered wind is a
shifter that the curve estimation did not use (for SE3; for SE4 it is a separate instrument
set). With day + hour FE, per MW of own wind:

| | SE3 | SE4 |
|---|---|---|
| observed dp/dW (EUR/MWh per MW) [95 % CI] | −0.024 [−0.030, −0.017] | −0.048 [−0.067, −0.031] |
| observed dNP/dW (more export / less import) | +0.72 | +0.74 |
| implied flexible slope d(flex)/dp (own-wind IV) | 5.45 [3.89, 7.31] | 1.27 [0.56, 2.04] |
| curve mean local supply slope | 5.22 | 1.25 |
| structural dp/dW from the curve given observed dNP/dW, with DR | −0.024 | −0.079 |
| … supply only (no DR) | −0.042 | −0.119 |

With week + hour FE the observed dp/dW is −0.044 (SE3) / −0.103 (SE4); the curve's structural
value is −0.017 / −0.083 with DR, −0.029 / −0.125 without. The supply slope matches the own-wind
IV slope closely in both zones; the price response is matched in SE3 (day FE) and bracketed in SE4.

**At fixed NP the curve slope is 10–50× the regression β, and that is expected.** The curve's
fixed-NP response is −0.11 (SE3) / −0.53 (SE4) EUR/MWh per MW with DR (−0.19 / −0.80 supply
only). The step-14 β is 0.011 EUR/MWh per MW on the **SE4−SE3 spread** and observed own-wind
dp/dW is ~0.05 on the SE4 level. The gap is the network: 72–82 % of an extra MW of own wind
leaves through the net position in the data. The curve is the zone's local supply and is meant
to be cleared with an endogenous NP (15C). It must not be read as a price-response estimate on
its own.

**Out-of-sample curve transfer (`validation.csv`).** 5 folds by calendar week; g, λ and DR are
estimated on the training folds, bounds are computed with the test fold masked. For a test QH t,
the curve anchored at s = t − h is updated with t's observed price-taking supply, demand and NP,
then solved for p_t. Mean absolute error in EUR/MWh (persistence p_t = p_s in brackets):

| zone | mode | 1 h | 4 h | 24 h | 7 d |
|---|---|---|---|---|---|
| SE3 | DA (r from anchor) | 22.7 (14.2) | 39.5 (39.3) | 66.0 (51.2) | 92.7 (67.6) |
| SE3 | oracle quantity | 14.3 (14.2) | 29.2 (39.3) | 35.4 (51.2) | 47.2 (67.6) |
| SE4 | DA | 54.4 (18.3) | 90.2 (52.0) | 124.4 (59.7) | 123.3 (96.2) |
| SE4 | oracle quantity | 22.9 (18.3) | 49.3 (52.0) | 73.0 (59.7) | 84.8 (96.2) |

("Oracle quantity" uses r_t, so the curve maps the metered flexible output at t to a price. It is
a test of the supply relation, not a forecast.) A zone curve at fixed NP is **not** a good price
forecaster: one MW of quantity error is 0.1–0.5 EUR/MWh of price error, and flexible supply also
shifts for non-price reasons (heat load, hydro scheduling). It beats persistence only in SE3 at
4 h–7 d and SE4 at 4 h–7 d in oracle mode. Without DR the errors roughly double. Slope ×2
(flatter in price) does about as well or better in SE4. For that reason both slope variants are
shipped for 15C sensitivity runs.

## Peak QHs (`peak_qh.csv`)

SE4 was 745.8 / 680.4 / 594.9 EUR/MWh at 2026-12-04 16:45, 2026-11-09 17:15 and 2026-11-10
08:30 (local), coupled to DK2/DE within 1–30 EUR/MWh and 260–340 above SE3. SE4 imported
1 990–2 050 MW. Local thermal was 605–818 MW, near its demonstrated maximum: only 73–119 MW is
offered above the observed price. At fixed NP, removing 250 MW of residual demand gives
481 / 446 / 401 EUR/MWh, and removing 500 MW gives 309 / 283 / 251, i.e. at or below SE3 (408 /
434 / 384). Below about −1 000 MW the local flexible range is exhausted and the price falls to the
floor. In a model that keeps NP fixed, a few hundred MW of local supply would decouple SE4 from
the continent at these peaks. Whether NP actually stays fixed (SE4 boxed in by the FB domain)
is 15C's question.

## Weak points (details in research/15b-supply-curves.md)

- Revealed, not cost-based: the curve says how output moved with price in Q4 2026, and it may
  not hold far outside that range. Below `lo` (−1 GW in SE4 at the peaks) the price drops to
  P_FLOOR with no further response. CHP turndown below the 15-day minimum, nuclear modulation and
  extra demand response at very low prices are missing, which overstates price falls at large
  surpluses.
- Short-run (within-day) identification. Hydro with limited storage cannot cut output in every
  hour of a windy week, so the hydro slope probably overstates sustained response; CHP may be the
  opposite. The week-FE checks above bound it.
- The DR estimate is weak (CI includes 0) and its uniform 0…p99 spread is an assumption.
- One aggregate curve per zone; no unit commitment, no blocks, no ramping.
- eSett metered data, not DA schedules per type. December eSett values may still be revised.

## Re-run

```
export UV_CACHE_DIR=$TMPDIR/uv-cache
uv run --package supply-curves supply-curves-inputs     # eSett fetch (CC0) + JAO/Nord Pool caches -> inputs/zone_qh.pqt
uv run --package supply-curves fetch-umm                # Nord Pool UMM (reuses newest snapshot; --refresh to refetch)
uv run --package supply-curves build-curves             # curves*.pqt, demand*.pqt, observed, diagnostics, estimates
uv run --package supply-curves validate-curves          # validation.csv (~5 min)
uv run --package supply-curves analyze-curves           # slope_checks.csv, peak_qh.csv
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
