# Final review 1: theory. Is micro-Euphemia a fair counterfactual?

Reviewer stance: an adversarial Nordic power-market economist. I assume the code does what
README.md, 15b, 15c "Current model", 15d and the JOURNAL sign-offs say it does. The question is
whether the *design* produces a plausible answer to "what would Q4 2026 prices and the November bill
have been if the refused parks had been built". Written 2026-12-17. No code or data changed.

Numbers below that are not quoted from the repo were computed read-only from `data/sim-mm/pct_*.pqt`
(run `central_combined`, the pre-rule-A park set of 146 parks; rule A shrinks SE3 by about 6 %,
which does not change any conclusion), `data/micro-euphemia/prices_allzones.pqt`,
`data/market-history/q4_*.pqt` and `data/vetoed-production*-parks.csv`.

## Verdict

As a **short-run, fixed-system sensitivity** ("drop this much extra wind into the autumn 2026 grid
and market, hold everything else fixed"), the design is careful and better than most published
merit-order exercises. Its strong points: it is anchored to the observed outcome, it uses the
actual flow-based domain, the weather is common to the parks and to the observed neighbour prices,
and it publishes its bands. Up to about 10–25 % built (≤ ~4 GW added mean) I find the result
defensible as "of the order of" the effect, with caveats.

As an answer to **"would electricity have been cheaper if the parks had been built"**, the 50 %
headline (SE4 211 → ~106 €/MWh, bill 5 680 → ~3 580 kr) is not a plausible counterfactual. It
combines assumptions that cannot all hold together:

1. 16 GW of new capacity at 50 % (≈ 80 % of it offshore) is operating in Q4 2026.
2. The grid, the flow-based domain and every other plant are exactly as they were.
3. Investors built the parks anyway, although the model's own prices give them a capture price
   of about 41 (SE3) / 58 (SE4) €/MWh in the most expensive Q4 on record.

If you relax any one of these, the effect shrinks a lot. **The headline should be presented as an
upper-bound, short-run "what if it were dropped in" number, not as "what the bill would have
been".** Two holes are fatal for the ≥ 50 % framing, five are major, and the rest are caveats.

## Fatal (for the ≥ 50 % headline as worded)

### F1. The counterfactual cannot finance itself (cannibalisation): at 50 % the parks would not have been built

- **What.** The parks' capture price is computed from the model's own counterfactual prices.
  Weights are the median added MW per QH, prices are the p50 per QH, and this is an approximation
  of the per-draw value:

  | % built | SE3 capture €/MWh | SE4 capture | SE3 / SE4 QH-draws at the floor |
  |---|---|---|---|
  | 0 (actual prices, same profile) | 123 | 183 | 0 / 0 % |
  | 10 | 102 | 153 | 5 / 2 % |
  | 25 | 69 | 95 | 13 / 13 % |
  | 50 | **41** | **58** | 28 / 30 % |
  | 100 | 18 | 22 | 51 / 57 % |

  At 50 % about 26 of the 32 GW are offshore (Baltic and Kattegat). Offshore LCOE in Swedish
  waters is well above 60 €/MWh even before the 2022–25 cost inflation, and Sweden has no
  offshore support scheme. Hirth (2013, *Energy Economics* 38) finds wind value factors falling to
  ~0.5 at 30 % penetration. The model goes further than that inside two zones.
- **Why it matters even more.** Q4 2026 is the *most expensive* Q4 in the six-year history
  (SE4 Q4 mean 197 €/MWh in `market-history` vs 53–149 in 2021–2025; November SE4 238 vs 73–124).
  In a normal year (Q4 2024/25: SE3 43–56, SE4 53–66) the same fleet would capture close to
  nothing. A developer looking ahead in 2020–2024 would not have built half of this fleet without
  support or grid expansion. And if the support were a CfD, households pay for it outside the spot
  bill.
- **Direction.** It overstates the effect. If you condition on "built because economic", the fleet
  is smaller or comes with grid. Magnitude: at ≥ 50 % the headline is a corner solution that is
  not an equilibrium. I can't size the "economic" fleet without an investment model. My guess is
  that it sits near the 10–25 % range, or that the fleet comes with transmission (F2), and both
  roughly halve the drop.
- **Fair fix.** Show the capture price and the floor share next to the slider. Present ≥ 50 % as
  "a fleet this size would only exist with subsidy or new grid; this is the price if it had
  appeared anyway". Either cap the hero at a level the fleet could finance, or say plainly that the
  bill saving ignores who pays for the parks.

### F2. "All refused parks operating in Q4 2026" is an existence counterfactual, not a refusal counterfactual

- **What.** About 82 % of the counted capacity is offshore: SE4 10 parks / 15.3 GW incl. Aurora,
  9.8 GW without it; SE3 12 parks / 16.0 GW. Most of it was refused in **2023–2026 at application
  stage**: the government's defence refusals of 2024-11-04 (Arkona, Cirrus, Södra Victoria, Dyning,
  Pleione, Baltic Offshore Delta North, Erik Segersäll, …), and 2026-07-16 (Mareld, Olof
  Skötkonung, Västvind). An offshore park approved at application stage needs years of grid
  connection, FID, procurement and construction. *None* of them could be producing in Q4 2026 on
  a "yes". The 2024–2026 onshore refusals are in the same position. The base rate of
  approved-but-unbuilt projects in Sweden is high, especially offshore: very little Swedish
  offshore has been built since Lillgrund (2008), despite several permits. So "not refused" ≠
  "built".
- **The refusal mechanism is mislabeled for most of the MW.** The project's name and framing
  ("windvotes", municipal vetoes) suggest local politics. By MW, the effect is dominated by
  national defence refusals of offshore parks and by offshore economics. The "Vems nej?" table
  shows this split; the hero does not.
- **Direction.** It overstates the effect, because a realistic Q4-2026 fleet from earlier
  refusals is much smaller and mostly onshore (onshore counted: ~2.1 GW SE4, ~3.7 GW SE3).
- **The page has a caveat** ("Alla parker hade inte stått klara i år … Vi räknar som om de
  fanns"). That disclosure is honest. But the slider label "Om så här många vindparker inte
  stoppats" and the hero bill invite the reader to read "not stopped" as "operating".
- **Fair fix.**
  - Relabel the slider as "% of the refused capacity, as if it existed".
  - Add a "could plausibly be operating by autumn 2026" scenario (refused before ~2021, onshore
    plus the few offshore with old decisions) as a reference marker.
  - Lead with onshore/municipal vs offshore/state in the hero, not only in a table.

## Major

### M1. Fixed network and fixed flow-based domain under +16 GW: the result is mainly a congestion result

- **What.** The large drop is not a merit-order effect in an integrated market. Neighbour
  elasticities total about 1 400 MW per €/MWh in the Nordics and 2 800 in all (×4: ~11 000).
  If SE3 and SE4 stayed coupled, 7.7 GW extra mean output would move prices by a few €/MWh.
  The ~100 €/MWh SE4 drop therefore comes from SE3/SE4 **decoupling**:
  - SE3 falls toward SE2. Actual window means: SE2 44.6, SE3 128, NO1 175. Counterfactual SE3
    at 50 % is 65, at 100 % it is 35.
  - SE4 falls far below DK2/DE (~212) because its export rows and links fill, and then to the
    floor.
- **Why the domain would differ.**
  1. *Base case and GSKs.* RAMs and zonal PTDFs come from Svk's/Nordic RCC's common grid model.
     That model would contain these parks at their real nodes: offshore landings on the
     Blekinge/Kalmar/Skåne coast and in Bohuslän. The GSK-weighted zone PTDFs and the F0/FRM per
     CNEC would change, and internal SE4 cuts (Hemsjö-type CNEs) would bind in the *export*
     direction in situations never seen in the data. More of the trapped surplus would then show
     up as new internal CNECs (an even tighter domain) or as Svk countertrading paid through grid
     tariffs.
  2. *Grid would have been built or the connection refused.* Svk does not connect GW-scale
     offshore without reinforcement studies. In August 2023 the government withdrew Svk's
     mandate to build and socialise offshore grid connections. A connection agreement for
     10–20 GW in SE3/SE4 implies either new transmission (more export, smaller price drop) or
     curtailment/limited connections (fewer MWh, smaller drop).
  3. *The 70 % minRAM rule and capacity-calculation practice* respond to flows. Holding RAM at
     the observed values is a modelling choice, not a law of nature.
- **Direction.** Mostly overstatement. Of the two consistent worlds, grid built means a smaller
  local drop, and grid not built means parks not connected or not financed (F1). Only the
  unreinforced, fully connected corner gives the headline. The FB domain itself could also be
  tighter, which would make the *local* price drop bigger but shift cost to tariffs and
  countertrading. Either way the bill number misses a cost.
- **Magnitude.** The decoupling share is the bulk of the effect at ≥ 25 %. 15D: 44 % of the SE4
  drop at 50 % sits in QH-draws at the floor, and 68 % in points outside the validated range.
- **Fair fix.** Say in the method that the result is "today's grid, with this wind trapped
  behind it". Add one sensitivity that relaxes the SE4 and SE3 export limits, e.g. +1–2 GW on the
  SE4/SE3 export rows or links. It shows how much of the drop is congestion. I expect that
  sensitivity to move the 50 % SE4 mean by tens of €/MWh, much more than the ×0.25–×4 band does.

### M2. Static QH clearing vs hydro and thermal re-optimisation (water values, nuclear outages, CHP)

- **What.** The model has three static parts:
  - SE3/SE4 hydro and thermal supply are revealed slopes estimated *within day* (day FE);
  - neighbours answer linearly per QH;
  - water a hydro unit "saves" in a windy QH disappears.

  A persistent +30–60 % energy injection would change *levels*, not just within-day positions:
  - Reservoir hydro in SE3 and in SE2/NO (via the coupled SE2/SE3 prices) would cut output in
    windy periods, then spend the water in calm periods, or carry it into January–March.
  - Water values would fall system-wide.
  - Nuclear owners would schedule maintenance into the cheapest weeks. The window already has
    Ringhals 3 out throughout and Ringhals 4 / Forsmark 1 out until late November. Forsmark has
    modulated for low prices before. Lower expected prices would also have raised the case for
    early closure.
  - CHP would run as heat-only more often.
  - Storage and flexible demand (electric boilers in district heating, batteries) would enter in
    response to 30–50 % floor QHs.
- **Direction.**
  - *Distribution:* the static model overstates floor QHs and understates the reduction in calm,
    expensive QHs.
  - *Mean:* ambiguous for own hydro. It is small in SE4 (~180 MW hydro) and moderate in SE3
    (~1.7 GW).
  - *Mean, other responses:* nuclear maintenance, closures, storage and DR entry all point to a
    smaller effect.
  - Mauritzen (2013, *Energy Journal* 34(1), "Dead battery?") shows Danish wind being absorbed by
    Norwegian hydro holding back water. That is the dynamic absorption a static linear neighbour
    only partly represents.
- **Magnitude.** I estimate this at 10–30 % of the mean effect. The bigger issue is that the
  floor-heavy price distribution at ≥ 50 % is the part least likely to survive.
- **Fair fix.** Disclose it in "Det här räknar modellen inte med". As a cheap check, re-run with
  the 15B turndown block widened and flat demand response near 0 €/MWh (electric boilers). That
  bounds how much of the mean rests on floor QHs.

### M3. Revealed supply curves used far outside their support

- **What.** The slopes are identified from within-day price variation, with day + hour FE, 2SLS
  and outside-zone wind as instruments. The cluster-robust first-stage F is 12 and 20, which is
  moderate. The counterfactual moves prices by 100–200 €/MWh and sends SE4 below its demonstrated
  minimum. Below the anchor there are ~140 MW of SE4 flexibility, then an *assumed* turndown
  block, then the floor. Three more problems:
  1. The exclusion restriction is questionable within day. Calm weather is cold weather, and
     heat-led CHP output is a supply shifter correlated with the instrument.
  2. A fleet with 2–5× the wind would bid differently. Hydro owners in SE3/SE2 are concentrated,
     and strategic water bidding against a large price-taking fleet is not in the curves.
  3. Demand response is a uniform density over 0…p99. There is no extra response near zero, where
     the real flexible demand (electric boilers, P2H) sits, and none at the peaks.
- **Direction.** Below the anchor the price falls to the floor faster than reality, so the effect
  is overstated. At peaks, no DR and an extrapolated top segment understate the effect. Net, the
  mean effect is overstated, because the floor regime carries more weight in the mean.
- **Magnitude.** The 15B own-wind test fits to about a factor of 2 in the observed range. Outside
  that range the size is unknown. That is honestly flagged, but it carries 44–65 % of the
  headline drop.
- **Fair fix.** Report the slope ×0.5/×2 curves (already shipped, `curves_slope_x*.pqt`) as a
  page band next to the neighbour band. Report the mean change with floor-QH prices replaced by
  the same draw's SE2 price, or by a 0–20 €/MWh band. That shows how much of the headline is
  "floor accounting".

### M4. Window selection: the most expensive Q4 on record, with a nuclear shortfall

- **What.** The window has:
  - SE4–SE3 spread 70 €/MWh (prior Q4s: 2–19);
  - SE4 mean ~200 €/MWh;
  - TTF ~85 €/MWh;
  - 3.3–4.5 GW of SE3 nuclear out for most of it.

  The counterfactual SE3 wind at 50 % (5 GW mean) largely *replaces the missing nuclear* and
  relieves an SE2→SE3 bottleneck that is unusually binding this autumn. € and kr effects scale
  with the price level and with the spread. In Q4 2024/25 the maximum possible SE4 drop to the
  floor was ~55–65 €/MWh, so the same fleet could not deliver more than about a third of this
  autumn's kr saving.
- **Is this selection by the authors?** The window is "the most recent data", not cherry-picked.
  But the result does not generalise, and the hero presents one November as "the" bill.
- **Direction.** It overstates the effect relative to a typical year, by a factor of ~2–3 in kr.
- **Fair fix.** State on the page that this is an exceptional autumn (nuclear outages, gas
  prices). Ideally run one prior Q4 (2024 or 2025) for scale. The FB data and the 15B pipeline
  exist for history, at least for the β/history period.

### M5. Who pays: the bill counts the spot gain and drops the offsetting costs

- **What.** The kr saving is spot price × load. In the counterfactual:
  1. *Congestion income* falls. Svk's SE3/SE4 congestion rents are large precisely because of the
     spreads the model closes. In 2022–23 those rents funded household electricity support and
     tariff reductions.
  2. Countertrading/redispatch and reinforcement costs (M1) go into grid tariffs.
  3. If support were needed (F1), it would be paid by taxpayers or bill-payers.
  4. Producer surplus moves from SE4 thermal and imports to the parks. That is fine for
     consumers, but households also own Vattenfall via the state.
- **Direction.** The net household gain is overstated. Magnitude: of the same order as the
  saving at ≥ 50 % if a CfD were needed (strike − capture ≈ 40–60 €/MWh on ~8 GW mean). It is
  small at ≤ 10 %.
- **Fair fix.** Add one sentence: "The bill shows the spot price only. Lower congestion income
  for Svk, grid costs and any support to the parks are not included." Rename the hero to
  "spotpriset i novemberräkningen".

## Caveats (disclose; they do not puncture the result)

- **C1. Realised ±7-day link caps.** These cap exports at what was observed. Baltic Cable export
  p10/p50 is 216/431 MW against a rated 600 MW. DK1–DE p10 is 2 500 vs 3 500. NorNed export cap
  is 0 for 30 % of QH, plus the outage rule. The "gap > 2 € closes the direction" rule doubled the
  SE4 drop at +1 GW vs wedge (15C J3). The direction is overstatement: the observed regime rarely
  exported, so caps from it are tight. The size is modest except for Baltic Cable and NorNed.
  The user declined a rated-capacity check; say so.
- **C2. Neighbour elasticities.** These are assumptions, not identified (15C J2). The ×0.25–×4
  band is reported (±~10–15 €/MWh SE4 at 50 % combined). It is narrower than M1/M3, so readers
  should not take the published band as the model's uncertainty. Say "one of several
  assumptions".
- **C3. Wind correlation and weather.**
  - Using one weather model for all parks is right: same-weather correlation with existing wind
    and with the observed neighbour prices is preserved. That is a real strength of anchoring to
    the actual.
  - Reanalysis or forecast smoothing understates sub-hourly variability and ramps, which is
    neutral to slightly lower for the floor share.
  - Offshore CF × 1.171 and SE3 at the SE4 calibration (−22 %) roughly offset.
  - The −2 €/MWh bid is appropriate for unsubsidised Swedish wind. GO value ≈ 0–1 €/MWh.
    Under a two-sided CfD that does not pay at negative prices, bidding would be similar.
    It is neutral for the mean.
- **C4. Price floor accounting.** At the floor the price is −2 €/MWh, but SE2/SE1 are often near
  zero in the same windy hours anyway (SE2 < 5 €/MWh in 15 % of actual QH), so floor QHs are not
  absurd. Their weight in the mean is the issue (M3).
- **C5. Random nested orders and "% of parks".** Equal weight per park with 32 GW of very unequal
  sizes gives a wide, offshore-driven spread (p5–p95 SE4 at 50 %: 80–139 €/MWh). The median of
  the bill and the median of the mean price come from different draws. "% of parks" is not "% of
  MW", and the relationship of 50 % to MW varies by draw. Show MW on the slider.
- **C6. Cross-effects** (SE3 wind raising SE4 in 0.2–4 % of QH-draws) are FB-legitimate and
  documented. They are fine.
- **C7. Household mapping.** QH-price billing is a minority contract. Monthly-average contracts
  give a similar result, as stated. Fixed-price customers see nothing in the short run. The villa
  profile is reasonable. Fine as disclosed.
- **C8. Anchoring (observed + Δ).** This is good practice. Because the model reproduces the
  observed point exactly, the delta equals the model level. Anchoring guarantees calibration at
  zero but no accuracy at 5–10 GW (15B itself: "calibration, not evidence").

## Literature cross-check (order of magnitude)

- The model at 25 % combined adds ~4.1 GW mean and lowers SE3/SE4 by 31–32 %. At 50 % it adds
  7.7 GW and lowers prices by ~50 %.
- Ketterer (2014, *Energy Economics* 44) finds −1.46 % price per +1 pp wind share in Germany.
  Cludius et al. (2014, *Energy Economics* 44) find roughly −1 €/MWh per GW of wind in Germany at
  ~45 €/MWh price levels.
- Treat SE3+SE4 (~13 GW load) as an **island**: +4.1 GW ≈ +30 pp gives −44 % by Ketterer, close
  to the model. Treat it as **part of the coupled Nordic/continental market** (~45 GW+ Nordic
  winter load): +17 pp gives ≈ −25 %.
- So the model's elasticity is about what you get if SE3+SE4 behave as an island, roughly 2× an
  integrated-market estimate. That is exactly the congestion assumption in M1. It is not wrong
  for this autumn's grid, but it is the assumption doing the work.

## Ranked holes (direction, size)

| # | hole | class | direction | rough size on the 50 % SE4 drop (−105 €/MWh) |
|---|---|---|---|---|
| F1 | parks uneconomic at model's own prices (capture 41/58 €/MWh in a record-price quarter) | fatal for ≥ 50 % | overstates | counterfactual not an equilibrium; economic fleet ≈ 10–25 % or comes with grid → roughly half |
| F2 | most MW is offshore refused 2023–26; could not exist in 2026 | fatal for wording | overstates | plausible 2026 fleet ≈ onshore 5–6 GW → effect near the 10–25 % points (−20…−60) |
| M1 | fixed grid/FB domain; result is a congestion (island) effect | major | overstates (or shifts cost to tariffs) | tens of €/MWh; untested |
| M3 | revealed curves extrapolated; floor/turndown assumptions carry 44–65 % of the drop | major | overstates the mean | 20–45 €/MWh at risk |
| M4 | exceptional window (record prices, nuclear out) | major for generalisation | overstates vs typical year | ×2–3 in kr |
| M2 | static clearing; no hydro, nuclear, storage or DR re-optimisation | major | distribution distorted; mean mostly overstated | 10–30 % |
| M5 | bill ignores congestion income, grid costs, support | major for "cheaper" | overstates the net saving | up to the size of the saving at ≥ 50 % with a CfD |
| C1–C8 | link caps, elasticities, weather, floor, draws, billing, anchoring | caveats | mostly overstate slightly; C3 neutral | ≤ 10–15 €/MWh each |

## What a fair page would say (minimum)

1. The hero describes "the spot price if this wind had been dropped into this autumn's grid and
   market".
2. The slider shows GW and a capture price, and marks where the parks could no longer pay for
   themselves.
3. A short paragraph covers:
   - offshore and state refusals vs municipal ones;
   - that the parks could not have existed in 2026;
   - the exceptional autumn;
   - that the grid and the other plants are held fixed;
   - that congestion income, grid costs and subsidies are not counted.
4. Bands: add the curve-slope ×0.5/×2 band and a "relaxed export limits" run next to the
   neighbour band.

With those changes the page would be a fair, if dramatic, short-run sensitivity. Without them,
the 50 % bill number reads as a forecast that the model's own capture prices contradict.
