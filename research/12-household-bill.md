# Step 12 — November 2026 electricity bill for a model SE4 heat-pump villa

Author agent, 2026-12-14. **Unreviewed.** Code: `tools/household-bill/`. Data, method and all
sources: `data/household/README.md` (parameters in `data/household/params.toml`).

## Step 12b (2026-12-14): air-to-water heat pump is now central (unreviewed)

> **Review 12b (research/review-12b-air-water.md) changed the central case.** The model villa
> now has the average småhus area (157.3 m²), and the heat demand from the ground-source
> houses (186.5 m²) is scaled by 157.3 / 186.5. Central now: heat 26.6 MWh/yr, 14 194 kWh/yr
> incl. hushållsel, November 2026 1 666 kWh, electricity cost 5 680 → 4 978 kr at 50 %
> (−702 kr, −12.4 %). The numbers below are the author's (186.5 m²); they are the sensitivity
> `house_186m2_step12b` and reproduce exactly.

User correction: the model villa has an **air-to-water heat pump** (luft/vattenvärmepump) with
radiators, not ground source. Sections below "What was built" describe step 12 (ground
source central); where they differ, this section wins. The ground-source house is now the
sensitivity `heat_pump_ground_radiator` and reproduces the step 12 numbers exactly.

**Search for a direct statistic (none usable).**
- Energimyndigheten's småhus tables (PxWeb, all 15 EN0102 tables and EN0112_6) have no
  air-to-water category. Air-to-water and exhaust-air pumps are counted as "Enbart elvärme
  (v)" ("luft/vatten- samt frånluftsvärmepumpar räknas till kategorin vattenburen elvärme",
  Energistatistik för småhus 2016). EN0102_7's per-type rows ("Luft-vatten värmepumpar") are
  blank for every year. EN0112_6 lumps "Luft-vatten/frånluft" and gives only counts.
- "Enbart elvärme (v)" 2024: 4145 GWh incl. hushållsel / 287.1 k houses = 14 437 kWh. It mixes
  air-to-water, exhaust-air and boiler-only houses (50 k of 287 k without heat pump, EN0102_7),
  in smaller houses. Used only as a bracket (`elvarme_v_direct`).

**Calibration route (task option 2).**
1. Heat demand: the model's ground-source pump (Ruhnau GSHP COP, radiators) must use the
   ground-source statistic's 9 109 kWh (14 466 − 5 357 hushållsel) on 2024 temperatures. Its
   SPF is 3.46, so heat = 31 546 kWh/yr (hot water 20 %).
2. Air-to-water: the same heat through the Ruhnau ASHP COP. 2024: SPF **3.01**, heat-pump
   electricity 10 477 kWh (+15 %), total **15 834 kWh/yr** incl. hushållsel (+9.5 %).
3. November 2026: **1 893 kWh** (439 household, 1 454 heat pump, mean space-heat COP 3.12),
   vs 1 510 kWh for the ground-source house (+25 %). November gains more than the year
   because the model's ground source is still warm in autumn (review 12 M4), so the
   ground-source COP is at its best then.
4. Ruhnau's 15 K minimum ΔT is now applied (step 12 had no floor). It changes nothing for
   the ground-source house and little for air.

**Sanity checks.**
- SPF 3.01 vs "normal årsvärmefaktor ca 2-3" in Energimyndigheten's 2006–2011 air-to-water
  tests (VVS Företagen / SBUF fact sheet), and 3.4 for air/water in Fraunhofer ISE's 2025
  German field study (77 systems).
- Ground/air SPF ratio: 1.15 in the model, 1.26 in Fraunhofer's field study (4.3 / 3.4), and
  1.27 from Energimyndigheten's kWh/m² (elvärme (v) 62 vs bergvärme 49, a mixed group). If
  anything, the model's air-to-water penalty is small.
- November 2024 share of the year: 10.2 %, at the top of SCB's SE4 "övrigt" range 8.3–10.2 %.
- Backup heater: none in the central case (COP ≥ 1.9 down to −15 °C, capacity not modelled).
  Sensitivity with an elpatron below −6 °C: 0.4 % of 2024 heat, 0 kWh in November 2026.
- Defrosting: not stated in Ruhnau (manufacturer data, on-off units, ×0.85 field correction).
  No separate term.

**Results (page model, median over 2000 draws; November 2026, 1 893 kWh).**

| built | parks | Nov kWh | electricity cost kr (incl. VAT) | saving | p5–p95 kr | whole bill kr | capped 2.0 GW kr (saving) |
|---|---|---|---|---|---|---|---|
| 0 % (actual) | 0 | 1 893 | 6 444 | — | — | 8 791 | 6 444 |
| 25 % | 13 | 1 893 | 5 965 | −479 (−7.4 %) | 5 599–6 369 | 8 313 | 6 140 (−304) |
| 50 % | 25 | 1 893 | 5 645 | −798 (−12.4 %) | 5 437–6 067 | 7 993 | 6 058 (−386) |
| 100 % | 50 | 1 893 | 5 370 | −1 074 (−16.7 %) | — | 7 717 | 6 004 (−440) |

- The page shows kr rounded to 10: 6 440 → 5 650 kr at 50 % (790 kr less). Whole bill
  8 790 → 7 990 kr.
- The fixed parts (energy tax, grid fee, supplier fee) are 2 348 kr instead of 2 051, because
  the kWh are higher.
- Contract type: own-load-weighted 238.9 vs plain 238.2 €/MWh. The saving at 50 % is 773–798 kr
  across contract types.
- Markup 2.55 / 12.5 öre: 6 338 / 6 574 kr at 0 %, saving 798 kr either way.

**Load sensitivities (page model).**

| variant | heat kWh/yr | el kWh/yr | Nov kWh | cost 0 % | cost 50 % | 50 % vs 0 % |
|---|---|---|---|---|---|---|
| central (air-to-water, radiators) | 31 546 | 15 834 | 1 893 | 6 444 | 5 645 | −12.4 % |
| ground source, radiators (step 12 central) | 31 546 | 14 466 | 1 510 | 5 150 | 4 513 | −12.4 % |
| air-to-water, floor heating | 31 546 | 14 843 | 1 735 | 5 914 | 5 185 | −12.3 % |
| air-to-water + elpatron below −6 °C | 31 546 | 15 908 | 1 893 | 6 444 | 5 645 | −12.4 % |
| direct calibration to "Enbart elvärme (v)" | 27 474 | 14 437 | 1 702 | 5 801 | 5 084 | −12.4 % |
| calibration total 12 000 (milder SE4, assumption) | 23 005 | 12 998 | 1 500 | 5 123 | 4 491 | −12.3 % |
| calibration total 15 587 (GSHP in combination) | 35 428 | 17 124 | 2 072 | 7 044 | 6 170 | −12.4 % |
| balance 13 / 17 °C | 30 918 / 32 133 | 15 802 / 15 871 | 1 951 / 1 838 | 6 628 / 6 262 | 5 801 / 5 490 | −12.5 / −12.3 % |
| hot water 15 / 30 % | 32 108 / 30 478 | 15 961 / 15 594 | 1 947 / 1 792 | 6 621 / 6 108 | 5 799 / 5 354 | −12.4 / −12.3 % |
| hushållsel 5 654 | 30 517 | 15 790 | 1 870 | 6 371 | 5 583 | −12.4 % |
| flat household shape | 31 546 | 15 834 | 1 893 | 6 369 | 5 573 | −12.5 % |
| heat from daily-mean temperature | 31 531 | 15 808 | 1 928 | 6 585 | 5 774 | −12.3 % |

The relative effect still hardly moves (−12.3 to −12.5 % at 50 %). The level moves about
−21 % to +9 % around the central case.

**Weak points for the reviewer (12b).**
1. The heat demand (31.5 MWh/yr) rests on the model's ground-source SPF 3.46. It is high next
   to VVS Företagen's "genomsnittshuset" (18 000 kWh heat and hot water) and next to
   district-heated houses' 119 kWh/m² × the derived 186 m² (22 MWh). The air-to-water
   electricity scales with the ratio of the two model SPFs, so a bias in the ground-source
   COP alone (M4, warm autumn soil) passes straight into the air-to-water kWh. A lower GSHP
   SPF would give less heat and *fewer* air-to-water kWh.
2. The ground/air ratio (1.15) is below the field and statistical hints (~1.26). That pulls
   the other way from point 1.
3. There is no direct air-to-water statistic. The elvärme (v) bracket gives 10 % less in
   November.
4. The backup heater and defrost are not in the central case. The elpatron sensitivity is
   zero in November 2026, but its sizing is an assumption.
5. National vs SE4 scaling (review 12 M3) is still pending with the user. It is unchanged here.

## What was built

- **Load model.**
  - Per QH: household electricity (annual × assumed hour-of-day shape) plus ground-source
    heat-pump electricity.
  - The heat pump's electricity is (space heat ∝ degree-hours below 15 °C, plus 20 % hot
    water) ÷ the Ruhnau et al. (2019) COP. That COP falls with outdoor temperature through
    the radiator sink temperature (40 − T); the source is ERA5 soil temperature − 5 K.
  - Temperature is population-weighted ERA5 at 8 SE4 towns.
  - Calibrated on 2024 temperatures to Energimyndigheten's 2024 figure for småhus heated
    only by bergvärme: 14 466 kWh/yr, of which 5 357 kWh is hushållsel.
- **Bill.**
  - Headline: Σ_QH load × (SE4 spot × EUR/SEK + 7.0 öre markup) × 1.25. EUR/SEK is the
    Riksbank November 2026 average, 11.10174 (checked against the API at run time).
  - Whole bill adds:
    - energy tax 36.0 öre/kWh;
    - E.ON Syd 20 A grid fee (668 kr/month + 25.84 öre/kWh, excl. VAT);
    - supplier fee 39.2 kr/month;
    - VAT on all of it.
- **Counterfactual.**
  - The page model (central production, without Aurora, β 0.016, uncapped), re-drawn with
    `simulate_parks_built`'s own functions, seed and build orders (K = 2000).
  - Checked: the re-drawn period-mean price equals `data/sim/summary.pqt` for all 101 pct
    (difference 0), for both the uncapped and the capped rule.
  - The bill is computed per draw, and the median is taken across draws.
  - pct 0 reproduces the actual bill exactly in every draw (Σ w·price_new is computed as
    Σ w·SE4 − Σ w·reduction).
  - Each draw's bill is non-increasing in pct.
- **Site.**
  - `site/data/household.json`, with kr rounded to 10 and kWh to 10.
  - One line under the slider: "Novemberräkningen för en villa med värmepump: X kr i
    verkligheten, **Y kr** om parkerna hade byggts (Z kr mindre). Det är elkostnaden med
    moms, för den som har kvartspris." It follows the slider, and the no-JS fallback shows
    50 %.
  - A method paragraph covers the house, what is included, fixed price and månadspris, and
    the whole-bill line.
  - New strings are in `_todo_proofread` (`hero_bill`; `method` was already there).
- **Guardrail change.**
  - check-numbers banned "kr" entirely (an earlier guardrail: no SEK figures). Step 12
    needs kr on the page.
  - "kr" is now allowed only right after a `household#…_kr` or `household#eur_sek` number
    span. "SEK" and "kronor" stay banned.
  - Verified: a stray "kr" elsewhere still fails.

## Step 12 results (ground source; superseded by 12b, now the ground_radiator sensitivity)

| built | parks | Nov kWh | electricity cost, kr (incl. VAT) | change | p5–p95 kr | whole bill, kr |
|---|---|---|---|---|---|---|
| 0 % (actual) | 0 | 1 510 | 5 150 | — | — | 7 200 |
| 25 % | 13 | 1 510 | 4 770 | −380 (−7.4 %) | 4 480–5 090 | 6 820 |
| 50 % | 25 | 1 510 | 4 510 | −640 (−12.4 %) | 4 350–4 850 | 6 560 |
| 100 % | 50 | 1 510 | 4 290 | −860 (−16.6 %) | — | 6 340 |

- **November kWh.** 1 510 kWh: 439 kWh household and 1 070 kWh heat pump. The mean outdoor
  temperature was 3.5 °C and the mean space-heat COP 4.4.
- **The whole bill.** The parts the counterfactual does not change add 2 050 kr:
  - energy tax 680 kr;
  - grid fee 835 + 490 kr;
  - supplier fee 49 kr.
- **Capped (2.0 GW) comparison.** This is not on the page. The electricity cost is 5 150 →
  4 910 (25 %), 4 840 (50 %) and 4 800 kr (100 %). At 50 % the saving is 310 kr instead
  of 640 kr; at 100 % it is 350 kr instead of 860 kr. As for the prices, about half or
  more of the uncapped saving rests on extrapolating β beyond the observed 2 GW of SE4
  wind.

## Step 12: load-weighted vs plain average price (ground-source house; contract types)

| contract (price basis) | price at 0 % €/MWh | cost 0 % kr | cost 50 % kr | saving at 50 % | cost 100 % kr |
|---|---|---|---|---|---|
| per QH (kvartspris, own load), the headline | 239.5 | 5 150 | 4 513 | 637 | 4 294 |
| monthly plain average (e.g. Vattenfall månadspris) | 238.2 | 5 121 | 4 505 | 616 | 4 287 |
| monthly, SE4-consumption-weighted (eSett) | 242.0 | 5 202 | 4 575 | 626 | 4 355 |

- **Price weighting barely matters in November 2026.** The villa's load-weighted price is
  only 1.3 €/MWh (0.6 %) above the plain mean: the heat-pump load is fairly flat, and the
  price spikes are not concentrated in the cold hours.
- **The saving is within about 20 kr across contract types.** So "månadspris gives about
  the same difference" holds.
- **Fixed-price contracts are unaffected in the short run.**

## Step 12: sensitivities (ground-source house; superseded by the 12b table above)

| variant | Nov kWh | cost 0 % kr | cost 50 % kr | 50 % vs 0 % | 100 % vs 0 % |
|---|---|---|---|---|---|
| central (GSHP, radiators, 15 °C, 20 % DHW) | 1 510 | 5 150 | 4 513 | −12.4 % | −16.6 % |
| balance 13 °C / 17 °C | 1 551 / 1 470 | 5 281 / 5 021 | 4 624 / 4 403 | −12.4 / −12.3 % | −16.7 / −16.6 % |
| DHW 15 % / 30 % | 1 541 / 1 450 | 5 253 / 4 954 | 4 602 / 4 344 | −12.4 / −12.3 % | |
| air-to-water heat pump | 1 704 | 5 808 | 5 090 | −12.4 % | −16.6 % |
| GSHP, floor heating | 1 492 | 5 096 | 4 469 | −12.3 % | −16.6 % |
| annual 12 000 kWh (milder SE4, assumption) | 1 220 | 4 179 | 3 666 | −12.3 % | −16.5 % |
| annual 15 587 kWh (GSHP in combination; review 12: was 15 770 from the 2023 house count) | 1 641 | 5 591 | 4 898 | −12.4 % | −16.6 % |
| hushållsel 5 654 kWh | 1 499 | 5 120 | 4 488 | −12.3 % | −16.6 % |
| flat household shape | 1 510 | 5 075 | 4 441 | −12.5 % | −16.8 % |
| heat from daily-mean temperature | 1 535 | 5 252 | 4 605 | −12.3 % | −16.5 % |
| markup 2.55 / 12.5 öre (central 7.0) | 1 510 | 5 066 / 5 254 | 4 429 / 4 617 | saving 637 kr either way | |

**Reading.**
- The level of the bill moves with the house: about −19 % to +13 %, mostly through the
  annual kWh and the heat-pump type.
- The relative effect hardly moves (−12.3 to −12.5 % at 50 %). The model's uncertainty
  (β, the extrapolation beyond 2 GW, the capped comparison) dominates the bill's
  uncertainty, not the house.

**Monthly sanity check.**
- The model gives November 2024 = 9.0 % of the year.
- SCB's SE4 "övrigt (bostäder, service m.m.)" monthly use gives November at 8.3–10.2 % of
  the year in 2021–2025.
- The model's winter/summer contrast is steeper (January 16.3 %, July 4.5 %), as expected
  for a heat-pump house compared with a category that includes services.
- No villa-specific monthly profile was found.

## Step 12: open issues / weak points (for the reviewer)

1. **The annual figure is national, not SE4.** No table splits by region and heating system.
   SE4 is milder, so the kWh (and the kr level) are probably high; the % change is
   insensitive to this. The 2024 values are model estimates carried forward from the 2022
   survey.
2. **"Villa med värmepump" = bergvärme here.** This was chosen because it is the only
   heat-pump category with its own statistic. Air-to-water houses (statistically inside
   "elvärme (v)"?) would use about 13 % more in November.
3. **The household hour shape is an assumption.** No numeric Swedish hourly profile was
   found. It matters little (flat shape: −75 kr level, −0.1 pp effect).
4. **The hot-water share (20 %) and the balance temperature (15 °C) come from German field
   data / Ruhnau.** Sensitivities show they barely matter.
5. **E.ON grid prices come from secondary sites** (eon.se refused automated access). They
   need a human browser check. Elnatskollen shows an earlier 2026 level (9 229 kr/yr,
   30.7 öre). This only affects the whole-bill line.
6. **The markup is one supplier's list price** (Vattenfall 7.0 öre, for its månadspris
   product). No neutral Ei average was readable. It doesn't change the kr saving.
7. **No thermal inertia.** Heat follows the hourly temperature. The daily-mean variant shows
   little effect.
8. **The "kr" guardrail was relaxed** for household spans. The lead should confirm that
   this matches the user's step 12 decision.
9. **ERA5 lags by about five days.** `load.pqt` ends around 2026-12-08; the bill only needs
   November.
10. **The bill inherits all the page model's caveats.** These include SE3 held fixed and
    extrapolation beyond 2 GW. The capped comparison halves the saving.
