# Review of step 5 (market data + headroom)

Reviewer: agent 5-review, 2026-12-13. Scope: `tools/fetch-market/`, `data/market/{prices,se4_flows,headroom}.pqt`
and `data/market/README.md`. I tried to find errors, not to approve.

## Verdict

**The data plumbing is trustworthy. `headroom_mw` should not be used as the central estimate.**

- Prices, flows, timestamps, sign conventions, the class counts and the FB LP all check out. I
  reproduced every one of them independently (Part A).
- `headroom_mw` is too small by roughly a factor of 3 to 9 in the typical expensive QH. That
  makes the counterfactual ("N% of the parks would have removed Y% of the expensive QHs") too
  optimistic. The step 5 agent's guess, `local_slack_mw` = 300, sets the headroom by itself in
  57% of expensive QHs. Measured SE4 wind data contradicts it (Part B). In addition, the stepwise
  model's picture of an "island" SE4 does not match the binding constraints in the FB domain.
- I propose a data-calibrated alternative, `data/market/headroom_alt.pqt`, and I recommend a
  change to how step 6 uses it.

## Errors and issues found

| # | severity | finding |
|---|---|---|
| 1 | **high** | `local_slack_mw = 300` is contradicted by data. Real SE4 wind moves the SE4−SE3 spread by only about €0.0285/MWh per MW. The median expensive QH (spread €75) therefore needs about 2.6 GW (95% CI 1.9–3.8 GW) to reach the SE3 price, not 300 MW. In 168 cases where SE4 wind rose by at least `headroom_mw` within 4 h, SE4 coupled to SE3 **0** times (B1–B3). |
| 2 | **high** | The model's mechanism is mis-specified. In "intermediate" QHs, the SE3→SE4 cut (`SVK_SNITT_4`) never binds. The price separation comes from SE3-internal and Småland constraints (`SVK_SNITT_3 (ÖST>VÄST)`, `FL8_S2-4 Hall`, `FL1_S5 Hageskruv`, `CL3_S7 Åker`), whose SE4−SE3 PTDF difference is only −0.1 to −0.4. SE4 local thermal output does not respond to SE4 wind (+0.04 MW per MW over 8 days of actuals). So no ~300 MW block of "local slack" exists to be displaced (B4). |
| 3 | medium | The PTDF threshold drives the export term. The README justifies 0.05 as a way to remove rounding-level (~1e-5) sensitivities, but the mean gated export headroom in expensive QH goes from **79 MW at threshold 0** to 177 (0.001), 350 (0.01) and 529 (0.05). A threshold of 1e-3 already removes rounding noise, so most of the 529 MW comes from dropping real 0.1–5% loadings on binding CNECs. The README sensitivity table shows only 0.02 and 0.10, which hides this. Using the threshold as a stand-in for re-dispatch is defensible, but it is a modelling choice and should be stated as one. |
| 4 | medium | The sink gate is more permissive than the README says. The code uses `abs(SE4 − X) ≤ 5`, so a cheaper neighbour also opens its sink, while the README says "if the neighbour is cheaper, it does not pull more SE4 power". Among expensive QHs where BC is open, DE is cheaper than SE4 by more than €1 in 531 of 1507. A gap of €1–5 with an under-used link is evidence of a binding constraint somewhere. At the reference QH (12-12 09:00 CET), SE4 is €0.39 below DE, yet Baltic Cable carries 0 MW and the LP gives it 615 MW. The gate leans toward too much headroom. |
| 5 | low | Wording. "In 4229 of the 5582 expensive QHs (76%) … the export headroom is mostly 0" mixes two counts. The export headroom is exactly 0 in 3176/5582 (57%). Only in those QH does `headroom_mw` equal exactly 300. |
| 6 | low | Oct 1–11 is recoverable. energy-charts (`api.energy-charts.info/price?bzn=SE4…`) was blocked only by the sandbox allowlist. It is reachable once the domain is allowed, and it matches Nord Pool exactly (checked on 2026-10-12 00:00–01:15 UTC: 118.82, 111.25, 103.18, 83.10, 112.59, 107.23). I cached SE4/SE3/DK2/DE-LU for Oct 1–11 in `data/raw/energy-charts/` (LT/PL returned 429 and need a retry). JAO `netPos` covers HVDC flows and the SE4 net position for those days. |
| 7 | low | Inconsistencies. `coupled_to_continent` leaves out PL, but the sink gates include PL. The sink set leaves out `DK2_SB` (Great Belt to DK1), which biases the export term slightly low. |
| 8 | low (for step 6) | The site metric is "expensive QH removed", which needs spread ≤ €10, not spread = 0. Using SE3 coupling as the threshold overstates the headroom by €10/β (about 350 MW under the alt method). |
| 9 | info | The planned ×0.7/×1.0/×1.3 headroom scaling, and the README's slack sweep of 0–1000 MW, are much narrower than the real uncertainty. Calling the ×1.3 result "a floor" (TASK.md step 6, 7b) is not supported. |

## Part A — correctness checks (all passed unless noted)

- **Timestamps.** All three files have 6148 rows, `ts_utc` is `Datetime(us, UTC)`, it is the QH
  start, every step is 900 s, and there are no duplicates or nulls. Every CET day has 96 QH,
  except 2026-10-25, which has 100. That is correct for the 25-hour DST day, and there are no
  gaps. The span runs from `2026-10-11T22:00Z` (= 10-12 00:00 CET) to `2026-12-14T22:45Z`.
  All Nord Pool files are `Final`.
- **Prices and flows against the raw JSON.** I compared every cell, not a sample: 49 184 price
  cells and 36 888 flow cells, with 0 mismatches. For each connection, `netPosition` equals
  `import − export`, and the per-connection sum equals `totalNetPosition` within 0.2 MW.
- **Reference QH 2026-12-12 08:00 UTC.** SE3 142.62, SE4 219.61, DK2 220.0, DE 220.0, LT 220.0
  (PL 178.99). Flows: SE3 +3184.0, DK2 −1180.0, LT −251.9, PL +29.4, DE 0, total +1781.5. All match.
- **Sign conventions.** JAO `hub_SE4` equals −`net_import_total_mw` (max |diff| 0.2 MW). JAO
  `hub_SE4_BC/NB/SP` equals Nord Pool `net_import_de_lu/lt/pl` (max |diff| 0.05). Positive
  means into SE4 in Nord Pool terms, which is injection into the Nordic grid in JAO terms. This
  is consistent with the README. SWL is non-zero in 1717 QH, and JAO agrees.
- **FB LP, independent re-derivation.** I wrote my own formulation: variables ΔNP for all 31
  hubs, with Σ = 0, non-SE4/non-sink hubs fixed, sinks ≤ 0, and maximise ΔNP_SE4. Results with
  threshold 0.05:

  | QH (UTC) | open sinks | step 5 | mine (0.05) | mine (0) |
  |---|---|---|---|---|
  | 12-12 08:00 | BC, NB, KO | 1063 (bind DK2_SV_IMP) | 1063 (BC 615, NB 448, KO 0) | 687 |
  | 11-03 17:15 | SP | 153 (FL1_S5 Hageskruv) | 153 | 0 |
  | 10-20 06:45 | none | 0 | 0 | 0 |
  | 11-24 12:30 | NB, SP | 1392 (AC_Min_SE4_NB) | 1392 (NB 376, SP 1015) | 0 |

  SP at 1015 MW is legitimate: it reverses a 415 MW import to the 600 MW export limit. The code
  is correct, and the threshold decides the answer (issue 3).
- **Base point.** Every QH's market point is feasible (min margin −3e-5).
- **Limiting CNECs.** The CNECs limiting expensive QHs with export > 0 are DK2_SV_IMP (899),
  AC_Minimum_SE4_NB (823), DK2_VE_EXP (278), FL1_S5 Hageskruv (171), AC_Minimum_SE4_SP (88) and
  FL6 Nybro (24). Physically these are Øresund, NordBalt, Kontek and the SE4 internal lines,
  which is plausible.
- **Fixing all other zones' NPs.** This holds the rest of the system at its cleared point. With
  no threshold, almost any 0-margin CNEC with a tiny loading blocks export (79 MW mean). The
  threshold is in effect a re-dispatch allowance, so it should be presented that way and swept.
- **Using only continental HVDC hubs as sinks.** This is right for the "export step" story. It
  leaves out DK2_SB and the SE3 direction. The SE3 direction is where the real absorption
  happens, through lower SE4 net import (B2).
- **Classes, reproduced.** Expensive 5582 (90.8%), coupled_to_continent 1692 (27.5%),
  coupled_to_se3 214 (3.5%), expensive & continent 1353, methods 5790/326/32. All match. Note
  that 178 of the 214 SE3-coupled QH are also coupled to the continent: SE4 = SE3 happens
  almost only when the whole region is cheap.

## Part B — the local slack and the thesis test

### Data found
- **Nord Pool data portal, `GET /api/ProductionData?date=D&deliveryArea=SE4`.** This gives
  actual production per type per QH (WindOnshore, Solar, Hydro, FossilGas, Other). Also
  `GET /api/Consumption?date=D&deliveryAreas=SE4`. Both are free only for about the last 8
  days (HTTP 401 before that). I cached 2026-12-06 … 12-13 (768 QH) to
  `data/raw/nordpool/{production,consumption}_SE4_*.json`. **This is a rolling window, so back
  it up.**
- **Svenska kraftnät Mimer.** The SN4 per-type CSV download works, but the data stops at about
  2025-10-01. There is nothing for Q4 2026.
- **energy-charts.** National SE/DE wind and load, 15-min, used as controls. It has no SE4
  production.
- **Open-Meteo historical-forecast.** 100 m wind at 8 points across the SE4 fleet, through a
  generic power curve, linearly fitted to the Nord Pool SE4 wind actuals. Fit: r = 0.90, RMSE
  189 MW, best at lag 0, over 768 QH. National SE wind is a poor proxy for SE4 wind (r = 0.46).
  This gives a 63-day SE4 wind series (`se4_wind_proxy_mw`).

### B1. Binned: class vs SE4 wind proxy (6148 QH)

| SE4 wind proxy (MW) | QH | SE4≈SE3 | intermediate | SE4≈continent | expensive | median spread | DE wind (MW) |
|---|---|---|---|---|---|---|---|
| <500 | 2350 | 1.7% | 77% | 21% | 93% | 91 | 10 371 |
| 500–750 | 1518 | 1.8% | 67% | 31% | 93% | 69 | 15 382 |
| 750–1000 | 819 | 0.1% | 78% | 22% | 98% | 64 | 15 515 |
| 1000–1250 | 596 | 0.8% | 69% | 30% | 90% | 67 | 17 573 |
| 1250–1500 | 313 | 3.2% | 72% | 25% | 91% | 53 | 21 831 |
| 1500–1750 | 241 | 9.5% | 50% | 41% | 85% | 35 | 23 210 |
| 1750–2000 | 94 | 23% | 66% | 11% | 71% | 39 | 24 931 |
| 2000–2250 | 99 | 20% | 75% | 5% | 62% | 21 | 29 988 |
| ≥2250 | 118 | 55% | 45% | 0% | 36% | 0.6 | 37 993 |

SE4 couples to SE3 only when SE4 wind is near the fleet maximum **and** German wind is very
high, so the whole region is cheap. The 8 days of actual SE4 wind show the same picture: across
0–1500 MW of actual SE4 wind, SE4 coupled to SE3 in 1 of 768 QH, and the "intermediate" share
did not trend with wind.

### B2. Regression with controls (63 days, 6038 QH; day-block bootstrap 95% CI)
Controls: rest-of-Sweden wind, DE wind, DE load, SE load and hour of day. Effect per MW of SE4 wind:

| outcome | slope per MW | 95% CI |
|---|---|---|
| SE4 − SE3 spread (€/MWh) | **−0.0285** | [−0.040, −0.020] |
| SE4 price | −0.064 | [−0.093, −0.047] |
| SE3 price | −0.035 | [−0.057, −0.022] |
| SE4 net import (MW) | −0.70 | [−0.89, −0.57] |

The response is close to linear. The binned spread effect relative to the <500 MW bin is
−17 / −29 / −35 / −51 €/MWh at mean proxy 0.7 / 1.2 / 1.7 / 2.4 GW. There is no threshold near
a few hundred MW. The slope is similar for QHs coupled to the continent (−0.023) and not
coupled (−0.026), and for Oct and Nov (−0.026 each). Dec is noisier (−0.012, CI includes 0).
About 70% of extra SE4 wind leaves SE4 as lower net import, and both SE4 and SE3 prices fall.
The spread falls more slowly.

### B3. Event test (falsification of the 300 MW slack)
For each expensive QH, I checked whether SE4 wind rose by at least that QH's `headroom_mw`
within 1/2/4 h:
- **Proxy, 63 days.** There were 10/67/168 such events. SE4 coupled to SE3 afterwards in **0**
  of them, and only 0/1/6 left the expensive class. The median change in spread was +2.7/+4.2/+1.1 €/MWh.
- **Actual Nord Pool SE4 wind, 8 days.** There were 0/1/37 events, and 0 coupled.

This test is confounded, because demand and continental prices also move. Even so, if 300 MW
usually sufficed, some coupling would show up. None does.

### B4. What extra SE4 injection does in FB terms
- **SE3→SE4 cut.** In the 4395 intermediate QHs with JAO data, the CNECs at 0 margin that
  separate SE4 from SE3 (|PTDF_SE4 − PTDF_SE3| ≥ 0.05) are SVK_SNITT_3 ÖST>VÄST (1131 QH,
  sensitivity −0.4), FL8 Hall (1067, −0.2), FL1 Hageskruv (1358, −0.1/−0.2), CL3 Åker (826,
  −0.1) and SVK_SNITT_3 (SE3) (687, −0.4). `SVK_SNITT_4` does not appear. So SE4 is not "an
  island with the SE3 import at its limit". It sits downstream of SE3-internal congestion.
- **Price relation.** In FB, p_SE4 − p_SE3 = Σ_k μ_k (PTDF_SE3,k − PTDF_SE4,k). For the
  spread to vanish, these constraints must unbind. Extra SE4 injection relieves each of them
  by only 10–40% of the injection, and the market refills the freed margin with more
  north-to-south flow, because cheap hydro in the north and expensive continental demand both
  remain. The injection therefore has to cover the whole southern pull at the SE3 price:
  SE4's own residual import, plus whatever the SE4/DK2 export links can carry at the higher
  continental price. In expensive QHs that pull is SE4 net import (median about 1.5 GW) plus
  the open export room (median 0, p75 about 1.0 GW).
- **Plausible range for intermediate QHs.** This argument gives about 1–4 GW, consistent with
  the regression (1.9–3.8 GW at the median spread). It is not "300 MW of local units".
  Measured SE4 thermal output ("Other" + gas, 300–660 MW) does not fall with SE4 wind
  (+0.04 MW per MW). It tracks heat and price (r = 0.69 with SE4 price). So even the local
  block that 300 MW was meant to represent is not displaced in practice.
- **Could headroom be smaller than this?** Only in QHs where the SE4/SE3 separation is a
  single weak constraint with a small shadow price. The event test and the binned table show
  that this is rare.

### Caveats on my estimate
- **Proxy calibration.** The SE4 wind proxy is calibrated on 8 December days. The regression
  is on a fitted proxy, which is close to a Berkson error, so there is little attenuation, but
  the calibration could drift in Oct/Nov.
- **Confounding.** DK2 wind is not controlled, and it is correlated with SE4 wind and lowers
  SE4 via Øresund. That makes |β| too large and the headroom too small. South-SE3 wind is
  controlled only through national wind. It widens the spread (the rest-of-Sweden coefficient
  is +0.0055), which makes |β| too small and the headroom too large. The net bias is unknown,
  and the CI does not include it.
- **Extrapolation.** The relation is observed over about 0–2.5 GW. Adding several GW (Triton
  alone is 1.4 GW) goes beyond what the data covers.
- **Correlation vs cause.** This is historical co-movement, not a structural market model.
  Even so, it uses the actual price response, which the stepwise model cannot.

## Proposed method change (`data/market/headroom_alt.pqt`, `tools/calibrate-headroom/`)
`headroom_alt_mw = spread / β`, with β = 0.0285 €/MWh per MW (low/high: β = 0.040 / 0.020).
`headroom_alt_to_10_mw = (spread − 10) / β` for the "no longer expensive" metric.

| expensive QH | mean | p10 | p25 | p50 | p75 | p90 |
|---|---|---|---|---|---|---|
| `headroom_mw` (step 5) | 829 | 300 | 300 | 300 | 1280 | 2097 |
| `headroom_alt_low_mw` (β 0.040) | 1985 | 664 | 1062 | 1871 | 2619 | 3368 |
| `headroom_alt_mw` (β 0.0285) | 2782 | 931 | 1489 | 2623 | 3671 | 4722 |
| `headroom_alt_high_mw` (β 0.020) | 3978 | 1331 | 2128 | 3750 | 5248 | 6750 |
| `headroom_alt_to_10_mw` | 2431 | 580 | 1138 | 2272 | 3320 | 4371 |

**Recommendation for step 6.**
1. Switch to a partial-decoupling rule, which the data says is the correct shape:
   `spread_new = max(0, spread − β·added_MW)`, where a QH stays expensive if `spread_new > 10`.
   Sweep β ∈ {0.020, 0.0285, 0.040}. With this rule, "expensive QH removed" and the mean
   price both come out directly.
2. If the binary threshold rule is kept, use `headroom_alt_to_10_mw` (and its β bounds) as
   the sweep, not ×0.7–1.3 of `headroom_mw`.
3. If the step 5 structure is kept, `local_slack_mw` must be swept over about 300–3000 MW, with
   about 2000 MW as the central value, not 0–1000.
4. The site should not call any of these a "floor". The β CI is the honest range, and the
   confounding caveats above apply on top of it.
5. Keep `headroom_mw` and the FB LP as a diagnostic of export capacity. Report the PTDF
   threshold as a re-dispatch allowance and sweep {0.001, 0.01, 0.05}.

Rerun with `uv run --package calibrate-headroom calibrate-headroom` (add `--no-fetch` to use
the cache only).
