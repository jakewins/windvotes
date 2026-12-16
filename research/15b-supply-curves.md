# Step 15B: supply curves for SE3 and SE4

Team 15B, 2026-12-16/17. Data, interface and how to re-run: `data/supply-curves/README.md`.
Adversarial review: `research/review-15b-supply-curves.md`.

## Summary (revised after review, 2026-12-17)

- **No usable real curves.**
  - Per-zone SE3/SE4 aggregated curves are sold only by EPEX (sFTP, paid).
  - Nord Pool's free curves cover the whole Swedish cluster and only today and tomorrow. Their
    history and redistribution are paid.
  - The curves are therefore built from public data.
- **Method: revealed supply, anchored at the observed point.**
  - Price-taking: wind, solar, nuclear and small "other" at metered output, plus a
    DA-vs-metered adjustment, all at −2 EUR/MWh.
  - Flexible hydro and thermal follow supply functions estimated from how their metered
    output moved with the DA price (day and hour FE). Their level is set by 2SLS with
    outside-zone wind as instruments. The cluster-robust first-stage F is 12 (SE3) and 20 (SE4).
  - Bounds: demonstrated capacity net of REMIT outages. Karlshamn B2 is removed from 2026-11-16
    (strategic reserve). An assumed turndown block sits below the recent minimum.
  - Optional price-responsive demand, also estimated by 2SLS.
- **Reproduction:** the curves reproduce every observed price exactly with the observed net
  position, by construction.
- **Slopes:** the 2SLS supply slope (SE3 5.2, SE4 1.4 MW per EUR/MWh) agrees with the slope
  implied by the response to own-zone wind (5.45 [3.9, 7.3] and 1.27 [0.56, 2.04]), which is an
  independent instrument.
  - With the observed net-position response (72–82 % of extra wind leaves through NP), the
    curve with demand response gives an own-wind price response consistent with the data to
    about a factor of 2.
  - SE3 matches with day FE and is 2.6× too small with week FE. SE4 lies between the day-FE and
    week-FE values.
- **β = 0.011:** at fixed NP the curves give −0.11 (SE3) and −0.49 (SE4) EUR/MWh per MW, 10–50×
  β. This is not a contradiction.
  - β is a reduced-form spread response that already includes the network.
  - The network and the DA adjustment explain about ×6.7 of the SE4 gap. The remaining ×1.65 is
    the curve's misfit (review M5).
- **Peaks:**
  - At the three peak QHs SE4 was coupled to DK2/DE at 595–746 EUR/MWh, and local thermal was
    near its demonstrated maximum.
  - At fixed NP, about 80–600 MW of extra local supply would bring SE4 to the SE3 price,
    depending on slope variant and DR. The top of the curve is extrapolated (97 QHs above 500).
  - The data do not say NP was fixed: SE4 = DK2 = DE at 12-04 16:45, and dNP/dW is still
    0.63–0.81 at high prices.
  - That is for 15C. The earlier lines ("a few hundred MW would have broken the peak", "β would
    need ~30 GW") are withdrawn.
- **Below the observed point:** SE4 has only about 140 MW of local flexibility (median) before
  wind curtails. At fixed NP, removing 500 MW sends SE4 to ≤ 0 in 80 % of QHs. This is what a
  fixed-NP SE4 would do, but the price there rests on P_FLOOR and an assumed turndown block.
- **Out of sample:** a single-zone curve at fixed NP is a poor price forecaster. The slope is
  supported to about ×2. Slope ×0.5 and ×2 variants are shipped.

Numbers in sections 2–6 below are from the first build (commit 06d5ccb). Where the revision
changed them, the current values are in `data/supply-curves/README.md` and §7.

## 1. Public curves (researcher report, sources in data/supply-curves/README.md)

| source | per zone SE3/SE4? | period | access | verdict |
|---|---|---|---|---|
| Nord Pool data portal `AggregatedBidCurves` | no, cluster `SE` = SE1+SE2+SE3+SE4 (`clusterName=SE3` returns empty `aggregatedPoints`) | free for today/tomorrow; history from Oct 2021 paid | 401 for older days ("You need to be logged in…"); redistribution "starts at €5500/year" | not usable |
| EPEX sFTP "All-Certified Exchanges' aggregated curves (… SE1-4)" | yes, cross-NEMO, 15/30/60 min | current + historical folders | paid subscription, terms unknown | the only true source; needs purchase |
| ENTSO-E Transparency / JAO / NEMO Committee | no DA curves | — | — | — |
| Academic (Lundin & Tangerås 2020 etc.) | system-level, licensed, not redistributable | pre-2020 | — | — |

The old Nord Pool system-price curves have been Nord Pool-only since the Nordic MNA (3 June
2020), and they are system-wide. Both properties rule them out for a zonal slope.

## 2. Inputs

- **eSett EXP16/EXP15 (CC0)**, SE3 and SE4, Oct–Dec 2026, MWh per QH ×4. Fetched fresh by
  `supply-curves-inputs` into `data/raw/esett/15b/`, so the 2026-12-12/13 zero-days that
  market-history had to null are now complete. Two SE3 consumption QHs (145 GW and 94 GW) and
  one SE4 QH (5.8 GW) are eSett spikes; they are replaced by the 9-QH rolling median.
- **DA net position** = JAO `hub_SE3` / `hub_SE4`. Checks:
  - The mean SE4 value (−1 536 MW) equals Nord Pool's total net import (1 537 MW), so `hub_<zone>`
    is the zone's DA net position. HVDC links are separate virtual hubs.
  - The 32 QHs on 2026-11-06 without JAO data use Nord Pool flows (SE4) or metered production
    minus consumption (SE3).
  - Metered production − consumption − NP has mean +5 / −5 MW in SE3 / SE4.
- **REMIT UMM** (Nord Pool UMM API, latest versions, cancelled messages dropped): 61 active
  messages on 18 of 31 SE3/SE4 units.
  - SE3 nuclear availability vs eSett output: correlation 0.958, mean gap +114 MW.
  - The low SE3 nuclear in Oct–Nov (2.5–3.7 GW of 7.0 GW) is fully explained by the UMMs.
    Ringhals 3 was out the whole period, Ringhals 4 until 2026-11-23, and Forsmark 1 until
    2026-11-26, plus shorter outages.
- **Fleet** (`inputs/fleet.csv`, SvK Kraftbalansen spring 2026 table 3, installed 2026-01-01, MW):

  | | hydro | nuclear | CHP DH | CHP industry | condensing | GT + other | wind | solar |
  |---|---|---|---|---|---|---|---|---|
  | SE3 | 2 627 | 7 012 | 1 977 | 527 | 0 | 888 | 4 555 | 2 578 |
  | SE4 | 347 | 0 | 904 | 412 | 662 | 631 | 2 687 | 2 652 |

  Demonstrated maxima in Q4 2026 (eSett) were lower:
  - SE3 hydro 1 712, below 82 % × 2 627 = 2 154.
  - SE3 thermal 1 408 (CHP heat-led; SvK peak factor 77 %).
  - SE4 thermal 877 before 2026-11-16 (Karlshamn B2 + B3 + CHP) and ≤ 817 after.
  - SE4 hydro 177.

  The GT/other capacity is mostly SvK's overload reserve (≈1.3 GW of oil gas turbines). It is
  outside the DA market, as is Rya KVV (counter-trade reserve to 2027-01-01) and Karlshamn B2
  from 2026-11-16 (strategic reserve). Öresundsverket (448 MW gas) is under UMM until 2027-01-15.
- **Costs** (`inputs/costs.csv`, Q4 2026 to date): EUA 85.5 EUR/t (EEX auctions), TTF ≈ 85.6
  EUR/MWh, Brent 107 USD/bbl.
  - Fuel for power generation is exempt from energy and CO2 tax (Lag 1994:1776, 6 a kap. 1 §
    p. 7). In CHP the heat share pays energy tax.
  - Derived SRMC (EUR/MWh):
    - CCGT ≈ 189 (no CCGT is available in SE3/SE4 in the period).
    - OCGT ≈ 263.
    - Oil condensing ≈ 210. This uses Brent as the fuel price and η = 0.38, both unsourced.
    - Nuclear 6–8.
    - Waste CHP < 0.
    - Wood-chip CHP: positive electricity cost net of the heat credit.

## 3. Method and why

**Why not a cost-based merit order.** In SE3/SE4 the price-setting flexible supply is hydro and
CHP. Hydro bids its water value, which is unobservable (SINTEF: "water value is used as the
marginal cost"). CHP bids depend on heat load and alpha values, and these change by the hour.
A cost stack would put SE3 hydro at "0" and CHP at a few cost points. It would then miss what
the data show plainly: SE3 hydro output rises from ~700 MW at prices near 0 to ~1 550 MW above
200 EUR/MWh, and SE4 thermal from ~100 MW below 100 EUR/MWh to ~600 MW above 300 (medians by
price band, section 4). So the slope is taken from revealed behaviour. Bottom-up information
sets the structure:
- which techs are price-taking;
- the capacity bounds (UMM, strategic reserve, demonstrated maxima);
- a cost cross-check of where thermal capacity sits in price.

**Identification.** Regressing output on price is biased toward zero. A hydro or CHP supply
shock (inflow, heat load) moves output up and price down. The slopes are therefore set by 2SLS,
with day and hour-of-day fixed effects and wind outside the zone as instruments. Wind elsewhere
shifts the price SE3/SE4 face but not their units' costs.
- German load was tried and dropped: it co-moves with Nordic heating demand. With it, the 2SLS
  "demand slope" in SE3 was +8.7 MW per EUR/MWh (demand rising with price), a failed exclusion.
- Wind-only instruments give first-stage F = 169 (SE3) and 261 (SE4).
- Robustness by single instrument (supply slope of hydro + thermal, MW per EUR/MWh):

| instruments | SE3 | SE4 |
|---|---|---|
| SE1+SE2+DK+DE (+SE3 for SE4) wind — **used** | 5.45 | 1.26 |
| + DE load (dropped) | 4.77 | 1.66 |
| DE wind only | 6.22 | 1.21 |
| SE1+SE2 wind only | 4.74 | 5.00 (weak: first-stage R² 0.005) |
| DK wind only | 5.44 | 1.65 |
| own-zone wind (not used in estimation for SE3) | 5.45 | 1.27 |

**Shape.** A monotone piecewise-linear function with knots at price quantiles, fitted by NNLS,
with a light smoothness penalty. Without the penalty the shape is jagged: one 2.5 EUR segment of
SE3 hydro got 26–162 MW per EUR/MWh, which is overfitting. λ then rescales the shape so its mean
local slope equals the 2SLS slope.

Smoothing sensitivity: the mean slope is fixed by λ; the shape is not. Supply slope (MW per
EUR/MWh) at prices > 400 / < 50 EUR/MWh, by SMOOTH value:

| SMOOTH | SE3 > 400 | SE3 < 50 | SE4 > 400 | SE4 < 50 |
|---|---|---|---|---|
| 0 | 0.69 | 13.1 | 0.62 | 0.00 |
| 0.03 | 1.05 | 6.5 | 0.66 | 0.03 |
| **0.1 (used)** | 1.30 | 6.6 | 0.73 | 0.34 |
| 0.3 | 1.93 | 6.6 | 0.85 | 0.70 |
| 1.0 | 3.13 | 6.2 | 1.02 | 0.93 |

The SE4 peak slope moves by −15 % / +40 % across the range. The resulting segment slopes (MW per EUR/MWh) are:
- SE3 hydro: 4.4 at low prices, falling to 0.8 above 290.
- SE3 thermal: 3.0 falling to 0.45.
- SE4 thermal: 0.37 below 42, 1.2–1.5 between 120 and 250, 0.6–0.8 above 300.
- SE4 hydro: ≤ 0.24.

**Cost cross-check (SE4 thermal).** Median SE4 thermal output by price band was:

| price band (EUR/MWh) | < 110 | 110–140 | 140–170 | 170–200 | 200–250 | 250–300 | 300–400 | 400–500 | > 500 |
|---|---|---|---|---|---|---|---|---|---|
| thermal output (MW) | 100–125 | 225 | 240 | 296 | 389 | 528 | 563 | 602 | 625 |

The step of ~300 MW between 170 and 300 EUR/MWh is Karlshamn (one 330 MW oil block,
commercially active). That is where its SRMC sits: ≈ 210 EUR/MWh fuel + CO2, plus start-up and
minimum-run costs. The low part is heat-led biomass/waste CHP, which is consistent with near-zero
or negative electricity cost. The revealed curve and the cost stack agree on order and price
level.

**Demand response.** By 2SLS (same design), consumption falls with price:
- SE3 −4.0 MW per EUR/MWh [−8.7, +0.2];
- SE4 −0.64 [−1.56, +0.10].

It is plausible in sign and size: electric boilers and heat pumps in district heating, and
industry. It is not significant at 5 %. Two things argue for including it as central:
(a) it brings the structural own-wind price response in line with the data (table in §5);
(b) it halves out-of-sample errors. The DR validation is not leak-free, because observed demand
at t contains the response to p_t. The decision is flagged for sign-off.

## 4. Validation

### In-sample

6148/6148 QH per zone reproduce the observed price exactly. This is by construction, through the
anchor and the DA adjustment, and is calibration, not evidence.
- In 61 (SE3) and 66 (SE4) QHs the observed point sits on a flat-in-quantity stretch, where the
  price is not pinned by local supply.
- In 11 SE4 QHs the negative DA adjustment exceeds the price-taking block and is taken from the
  lowest flexible steps.

### Slope: own-wind decomposition (`slope_checks.csv`)

Regressions on own-zone metered wind, per MW of wind (day + hour FE; week + hour FE in brackets):

| | SE3 | SE4 |
|---|---|---|
| price | −0.024 (−0.044) | −0.048 (−0.103) |
| net position | +0.72 (+0.86) | +0.74 (+0.82) |
| hydro | −0.083 (−0.117) | −0.008 (−0.007) |
| thermal | −0.048 (−0.069) | −0.053 (−0.129) |
| nuclear | −0.006 (−0.052) | 0 |
| consumption | +0.064 (−0.042) | +0.064 (+0.011) |
| DA adjustment r | −0.052 (+0.059) | −0.114 (−0.023) |
| implied flexible slope (MW per EUR/MWh) | 5.45 [3.89, 7.31] (4.25) | 1.27 [0.56, 2.04] (1.31) |
| curve's mean local supply slope | 5.22 | 1.25 |
| curve's structural dp/dW given observed dNP, with DR | −0.024 (−0.017) | −0.079 (−0.083) |
| same, supply only | −0.042 (−0.029) | −0.119 (−0.125) |

The supply slope agrees with an independent instrument. In SE3 this is a real test, because
own-zone wind is not among the SE3 instruments. In SE4, SE3 wind is an instrument but SE4 wind is
not. The price response is matched in SE3 (day FE) and bracketed in SE4.

### Comparison with β (step 14)

β = 0.011 EUR/MWh per MW of SE4 wind on the SE4−SE3 spread, pooled Q4 2021–2026, with controls.
The curves' fixed-NP slope is a different object.

| object | EUR/MWh per MW |
|---|---|
| curve, fixed NP, SE4 (with DR / supply only) | −0.53 / −0.80 |
| curve, fixed NP, SE3 | −0.11 / −0.19 |
| observed SE4 price per MW SE4 wind, Q4 2026, day FE, no other controls | −0.048 |
| β step 14, spread | −0.011 |

The factor ~10 between the fixed-NP slope and the observed level response comes from
dNP/dW ≈ 0.74. Only about a quarter of a marginal MW stays in SE4 and has to be absorbed by local
supply and demand, and the curve's own slope accounts for the rest of the gap. The further
factor ~4 between the level response and β is the step-13a finding: SE4 wind also lowers SE3.
Other controls (DK2 and SE3 wind) also absorb part of the raw own-wind correlation. Nothing here
contradicts β. β just averages over QHs where the network absorbs the MW. The disagreement is
large only where the network can't absorb it, and that is 15C's job.

**Comparison with step 5 headroom.** At fixed NP, the MW of extra SE4 supply that bring SE4 down
to the SE3 price (`mw_to_ref_price`) are, in expensive QHs (spread > 10, 5 582 QH):
- with DR: median 131 MW, p10 41, p90 262; supply only: median 81, p10 21, p90 178;
- (SE3 → SE2 price, 5 395 QH with SE3 − SE2 > 10: median 907 MW with DR, 518 supply only);
- for comparison, step 5's assumed `local_slack_mw` = 300, and spread/β = 2.6 GW.

### Out-of-sample curve transfer (`validation.csv`)

Design in the README. MAE in EUR/MWh, central variant with DR; persistence in brackets:

| zone | mode | 1 h | 4 h | 24 h | 7 d |
|---|---|---|---|---|---|
| SE3 | DA | 22.7 (14.2) | 39.5 (39.3) | 66.0 (51.2) | 92.7 (67.6) |
| SE3 | oracle q | 14.3 (14.2) | 29.2 (39.3) | 35.4 (51.2) | 47.2 (67.6) |
| SE4 | DA | 54.4 (18.3) | 90.2 (52.0) | 124.4 (59.7) | 123.3 (96.2) |
| SE4 | oracle q | 22.9 (18.3) | 49.3 (52.0) | 73.0 (59.7) | 84.8 (96.2) |

- Median absolute errors are about half the MAE. Full distributions (p90, by subset
  `p_obs > 300` and `|change| > 50`) are in `validation.csv`.
- Without DR, MAE roughly doubles everywhere.
- Slope ×2 (flatter in price) is better in SE4 DA mode (24 h: 97.8). Slope ×0.5 is worse except
  SE3 oracle 4 h–7 d.
- The regression of the observed on the predicted price change gives b = 0.3–0.7 at 4 h–7 d in
  oracle mode, with correlation 0.44–0.63. So the curves predict too-large changes, or the
  quantity input is noisy, which biases b down.

Interpretation:
- A zone curve at fixed NP inverts quantity into price. Its price errors are its quantity errors
  divided by a small slope (1–10 MW per EUR/MWh).
- Flexible supply also shifts for non-price reasons (heat load, water scheduling, outages).
- In 15C the curves are re-anchored at each QH's observed state. Only the slope and shape near and
  below the observed point carry into the counterfactual, and those are what §4's own-wind test
  checks.
- Still, this test does not support claiming slope precision better than about a factor of 2.
  That is why 15C should run the ×0.5 and ×2 files.

## 5. Peak QHs (`peak_qh.csv`)

| local time | SE4 | SE3 | DK2 | DE | SE4 NP | SE4 thermal (offered above price) | p at −250 MW | p at −500 MW | p at −1 000 MW |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-04 16:45 | 745.8 | 407.5 | 744.7 | 742.0 | −1 987 | 605 (+119) | 481 | 309 | floor |
| 2026-11-09 17:15 | 680.4 | 434.1 | 650.0 | 653.4 | −2 026 | 818 (+73) | 446 | 283 | floor |
| 2026-11-10 08:30 | 594.9 | 384.0 | 568.6 | 497.1 | −2 051 | 807 (+100) | 401 | 251 | floor |

(prices in EUR/MWh, quantities in MW; "p at −X MW" is the price at fixed NP after removing X MW
of residual demand, with DR.)

- SE4 is priced with the continent (DK2/DE within 1–30 EUR/MWh) and is far above SE3.
- Local supply is near the top of its demonstrated range. On 2026-12-04 thermal was only 605 MW
  against 818–877 MW on 11-09/10. Karlshamn B2 had gone into the strategic reserve on 11-16, and
  B3's UMMs show no outage that day.
- The curve is locally steep: 0.73 MW per EUR/MWh including DR. If NP stays where it was, a few
  hundred MW of extra local wind takes SE4 to the SE3 level.
- The SE4 curve in this region is mostly Karlshamn B3 and CHP. Its price levels rest on few
  observations (97 QHs above 500 EUR/MWh in the period), and the top segment's slope is
  extrapolated from the 95–99 % price band.
- Step 5 found the FB domain binding on SE4 internal lines (FL6 Hemsjö) and the sinks shut. If
  15C confirms that SE4's NP is boxed in at these QHs, the curve's slope decides the answer.
  [Revised: the "~30 GW" comparison and the fixed-NP conclusion are withdrawn; see §7.]

## 6. Weak points (for the reviewer and for 15C)

1. **Revealed curves describe Q4 2026 behaviour near observed states.** Far below the observed
   point, the curve hits `lo` (the 15-day minimum output) and then the −5 EUR/MWh floor. That
   step is a cliff, not a measured response. The things that would soften it are missing: CHP
   turndown below its recent minimum, nuclear modulation (SRMC 6–8 EUR/MWh) and extra demand
   response near zero prices. Large counterfactual surpluses at fixed NP therefore overstate the
   price fall. With endogenous NP they are rare, but 15C should report how often the floor is hit.
2. **Within-day identification.** Hydro with a daily or weekly energy budget can't cut output in
   every hour of a windy week, so the within-day hydro slope probably overstates sustained
   response. CHP start-up may understate it. The week-FE estimates give an SE3 slope of 4.25
   instead of 5.45, so the error is about 20 %.
3. **Demand response** is weak statistically, and its uniform spread over 0…p99 is an assumption.
4. **Instrument validity.** Wind elsewhere could correlate with SE3/SE4 heating demand through
   weather. Day FE remove daily temperature, but within-day weather fronts remain. Dropping DE
   load fixed the clearest violation. The per-instrument estimates differ by up to ±25 %.
5. **Aggregation.** There is one curve per tech group per zone, with no unit commitment, blocks or
   ramp limits, and no nodal detail within SE4 (Hemsjö cut).
6. **Bounds are data-driven.** The "demonstrated capacity" `hi` can overstate availability when
   a unit runs at the window maximum but is later out without a UMM. Units under 100 MW publish
   no UMMs.
7. **Data.** eSett metered output is used, not DA schedules per type. December eSett may still be
   revised. The 2026-10-01…11 period is not covered, because the prices.pqt period starts
   2026-10-12.
8. **Out-of-sample price prediction** is poor at fixed NP (§4). The slope is supported to about
   ×2, not better.

## 7. Revision after the adversarial review (2026-12-17)

The review is research/review-15b-supply-curves.md. The changes are:

| finding | change |
|---|---|
| H1: SE4 cliff to −5 | P_FLOOR −5 → **−2**, the observed minimum. Added a **turndown block**: below the ±7-day minimum, flexible output can fall to the ±30-day minimum, offered between P_FLOOR and 20 EUR/MWh. This is an assumption. Floor-hit shares are now reported (`variants.csv`). |
| H2: peak claims | Restated as a range across variants: 84–584 MW to reach the SE3 price at fixed NP. The ~30 GW and "a few hundred MW" lines are withdrawn. The fixed-NP premise is questioned explicitly. |
| M1: iid first-stage F | Cluster-robust (by day) Wald F is reported: 12.4 (SE3), 20.3 (SE4). |
| M2: over-identification rejected in SE4 | SE1+SE2 wind dropped from the SE4 instruments. SE4 thermal 2SLS goes 1.09 → 1.22, hydro 0.17 → 0.16. |
| M3: DR biased toward 0 without temperature controls | Documented: the reviewer's temperature-controlled DR is −4.96 / −1.03. The shipped −4.0 / −0.67 are conservative. Temperature controls are not added in the pipeline, since that needs a new weather fetch. |
| M4–M6: wording | "Matched / bracketed" → "consistent to ~×2". The β-gap decomposition is corrected. The validation's preference for flattening is stated. |
| L1: dust steps | All positive steps are kept. |
| L2: DR inflexible demand | Computed from the bid steps themselves, so it is exact with a step solver. |
| L3: grid | 2 EUR steps to 400, 5 EUR steps to 800. |
| L4: 32 SE3 QHs without JAO NP | Filled from 15A's `se3_flows.pqt` (Nord Pool DA). |
| L6: stale text | Fixed. |
| L7–L9 | Documented. `fuel_prices_daily.csv` is not committed. |

Current key numbers (all in `data/supply-curves/README.md`):
- **Supply slopes (2SLS, MW per EUR/MWh):** SE3 hydro 3.90, SE3 thermal 1.55, SE4 hydro 0.16,
  SE4 thermal 1.22.
- **Demand response:** SE3 −4.01 [−8.66, 0.22], SE4 −0.67 [−1.60, 0.12].
- **Structural own-wind dp/dW, with DR:** SE3 −0.024 (observed −0.024), SE4 −0.073 (observed
  −0.048 with day FE, −0.103 with week FE).
- **Fixed-NP response per MW:** SE3 −0.11, SE4 −0.49.
- **MW to the upstream price at fixed NP, median** (SE4 QHs with SE4 − SE3 > 10, SE3 QHs with
  SE3 − SE2 > 10): SE4 139 with DR / 87 supply only; SE3 976 / 582.
- **Peak QHs, fixed NP, −250 / −500 MW:**
  - SE4: 496 / 332 (12-04), 460 / 303 (11-09), 414 / 269 (11-10) EUR/MWh.
  - SE3: 343 / 296 (12-04).
- **Floor hits at fixed NP (≤ 0 EUR/MWh), removing 250 / 500 MW:** SE4 38 % / 80 %, SE3 7 % / 12 %
  (central, with DR).
