# data/household — November 2026 bill for a model SE4 villa with an air-to-water heat pump

Step 12 in TASK.md (user decision 2026-12-14). Made by `tools/household-bill/household_bill.py`:

    uv run --package household-bill household-bill [--no-fetch]

Deterministic. It rewrites every file here except `params.toml` (the inputs and their sources) and
the hand-written part of this README; the block between the `results` markers is rewritten.
Status: step 12 reviewed (research/review-12-household-bill.md); the step 12b switch to an
air-to-water heat pump reviewed in research/review-12b-air-water.md (the review added the
floor-area scaling to an average-sized villa).

## Files

| file | content |
|---|---|
| `params.toml` | every model and bill parameter, with source ids (below) or marked ASSUMPTION |
| `load.pqt` | per QH on the simulation grid where ERA5 exists (2026-10-12 to about 2026-12-08): `ts_utc, temp_c, soil_temp_c` (population-weighted ERA5), `household_kwh, heat_pump_kwh, load_kwh`, `cop_space_heat` (central model) |
| `bill.csv` | per setup (`page` = rule 0.011, uncapped, the page model from step 14 to step 15E; the name is kept; `capped` = rule 0.011_cap2000; `beta_0.016` = the named sensitivity β 0.016, the step-11 page model) and pct 0..100: November kWh, median load-weighted SE4 price, electricity cost p50/p5/p95/mean over draws, whole bill (p50) |
| `bill_draws.pqt` | per setup (`page`, `capped`, `beta_0.016`), pct and draw (K = 2000): Σ load × price (EUR/MWh·kWh) and the electricity cost, SEK |
| `sensitivity.csv` | load-model variants, contract types (per-QH / plain monthly average / SE4-consumption-weighted average) and markups |
| `site.json` | input to tools/export-site-data → site/data/household.json |

## Method

**House.** A detached house (villa) in SE4 heated by an **air-to-water heat pump**
(luft/vattenvärmepump) with radiators, normal insulation, no EV (user correction 2026-12-14,
step 12b; step 12 used a ground-source pump). Ground source with radiators and air-to-water
with floor heating are sensitivities.

**Why the calibration goes through heat.** Energimyndigheten's småhus statistics have no
category for air-to-water houses. Air-to-water and exhaust-air heat pumps are counted as
waterborne electric heating, "Enbart elvärme (v)": "luft/vatten- samt frånluftsvärmepumpar
räknas till kategorin vattenburen elvärme" and they "klassas som vattenburen elvärme då de över
tid inte kan anses ensamma klara husets uppvärmning" [EM-2016]. That category also holds
houses with an electric boiler and no heat pump (2024: of 287 thousand "El (v)" houses, 227
thousand with a heat pump, 50 thousand without heat pump and wood stove [EM-7]), and the heat
pump types are not split out in any table (EN0102_7 heat-pump rows are blank for 2009–2024;
EN0112_6 lumps "Luft-vatten/frånluft"). So no direct statistic exists. Instead:

1. **Heat demand from the ground-source statistic.** For houses heated *only* by a
   ground/rock/lake heat pump, 2024: 3521 GWh electricity including household electricity,
   2217 GWh excluding it, 243.4 thousand houses [EM-13, EM-6]. Per house: **14 466 kWh/year**,
   of which **5 357 kWh household electricity** and 9 109 kWh heat pump (our division). The two
   heat coefficients are solved so that the model's *ground-source* pump (Ruhnau GSHP COP,
   radiators) in this house uses exactly 9 109 kWh over the 2024 reference year (2024 ERA5
   temperatures, local calendar year), with hot water 20 % of heat. Its SPF is 3.46, so the
   statistic's house needs about 31.5 MWh of heat a year, 169 kWh/m².
2. **Scaled to an average-sized villa (review 12b).** The ground-source houses are larger
   than the average småhus: 45.4 million m² heated area incl. biarea / 243.4 thousand houses
   = **186.5 m²**, against 321.0 / 2040.8 = **157.3 m²** for all småhus [EM-12, EM-6]. The
   page says "en villa", so the model villa has the average area and the heat demand is
   scaled by 157.3 / 186.5 (heat per m² from the ground-source houses): **26.6 MWh/yr**.
3. **Air-to-water electricity from that heat.** The same heat demand, hour by hour, is divided
   by the Ruhnau **air-source** COP. On 2024 temperatures this gives SPF 3.01 and 8 837 kWh
   heat-pump electricity, **14 194 kWh/year** in total with household electricity (results
   block). Every sensitivity that swaps the pump keeps the heat demand fixed. Step 12's
   air-to-water sensitivity instead held the *electricity* total at 14 466 kWh. The
   unreviewed step 12b central (no area scaling, 186.5 m², 15 834 kWh/yr) is the sensitivity
   `house_186m2_step12b`; step 12 (ground source, 186.5 m²) is
   `ground_source_186m2_step12`. The first reproduces the 12b numbers exactly; the second
   reproduces step 12 to 0.003 kWh and 0.01 kr in November (the 15 K floor, below).
   Cross-check: the direct "Enbart elvärme (v)" statistic, whose houses (148.7 m²) include
   air-to-water houses, gives 14 437 kWh/yr and 1 702 kWh in November, against 14 194 and
   1 666 here.

The annual figure is national; no table splits heating systems by region [EM-14], so for milder
SE4 it is probably somewhat high (review 12 M3: Skåne −6 % vs Riket in heat per house; the
scaling question is pending with the user and is not changed here). The 2024 values are model
estimates carried forward from the 2022 survey [EM-5 note].
Review 12 cross-check (EM-14 with EN0102_11 house counts, all heating systems, excl.
hushållsel): Skåne 13.3 MWh per house vs 14.2 for Riket (−6 %), Blekinge 9.9, Halland 11.5,
Kronoberg 14.8, Kalmar 15.7. EN0102_13 has no year variable in the API; its release
(2025-06-10) is the 2024 one, consistent with EN0102_6.

**Sanity checks of the air-to-water figures.**
- SPF 3.01. VVS Företagen's Energisparfaktablad (via SBUF): "Enligt Energimyndighetens tester
  av luft-vattenvärmepumpar (utförda 2006-2011) är en normal årsvärmefaktor ca 2-3, beroende på
  modell och driftsfall" [SBUF-LV]; its worked example uses 3.0. Fraunhofer ISE's 2025 German
  field study of 77 heat pumps in existing homes: "Air/water heat pumps achieve an average
  seasonal performance factor (SPF) of 3.4", ground-coupled "an average APF of 4.3" [ISE-2025].
  The model's 3.01 sits at the top of the older Swedish test range and below the newer German
  field average; plausible for radiators in SE4.
- Ground-to-air ratio. Model: 3.46 / 3.01 = 1.15. Fraunhofer field: 4.3 / 3.4 = 1.26.
  Energimyndigheten 2024, electricity excl. hushållsel per m²: "Enbart elvärme (v)" 62,
  "Enbart Berg/jord/sjöv.pump" 49 kWh/m² [EM-9], ratio 1.27. Review 12b: this ratio is not
  evidence on the pumps. The (v) group includes about 17 % electric-boiler houses (SPF 1); if
  its houses needed the same heat per m² as the ground-source houses, its heat pumps would
  need an SPF above 4 to average 62 kWh/m², so the (v) houses (often newer, exhaust-air)
  simply need less heat per m². VVS Företagen's two sheets imply a system ratio near 1 (air
  3.0 in the air-to-water example, 20 000 / 7 000 = 2.9 in the ground-source example, both
  with backup heat) [SBUF-LV, SBUF-BV]. Fraunhofer's 1.26 is the one clean field ratio; at
  1.26 instead of 1.15 the air-to-water heat-pump electricity would be about 10 % higher
  (roughly +100 kWh in November, not computed by the tool).
- Direct bracket: calibrating the air-to-water house straight to "Enbart elvärme (v)" (14 437
  kWh incl. hushållsel, 5 312 kWh hushållsel [EM-13, EM-6]) gives 1 702 kWh in November instead
  of 1 666 (sensitivity `elvarme_v_direct`). Those houses are 148.7 m² [EM-12, EM-6]; the
  category also holds about 50 k electric-boiler houses (SPF 1), which push its kWh up.
- The heat demand itself (26.6 MWh at 157.3 m², 169 kWh/m²; 31.5 MWh before the area
  scaling) is still high: VVS Företagen's "svenska genomsnittshuset" needs
  "18 000 kilowattimmar per år för uppvärmning och varmvatten" [SBUF-LV], its ground-source
  sheet's worked example is a 150 m² villa with 20 000 kWh heat and hot water, met by
  5 500 kWh heat pump + 1 500 kWh "spetsvärmen" (system SPF 2.9) [SBUF-BV], and
  district-heated houses get 3887 GWh / 233.0 thousand = 16.7 MWh, 114 kWh/m² [EM-13, EM-12]. Either the
  ground-source houses' real SPF is lower than the model's 3.46 or they need more heat. The
  air-to-water electricity scales with the *ratio* of the two model SPFs (9 109 × 3.46 / 3.01),
  so a uniform error in both COPs cancels; an error in only the ground-source COP does not
  (review 12 M4: ERA5 shallow soil makes the autumn GSHP COP optimistic, which raises the
  calibrated heat and hence the air-to-water electricity).

**Temperature.** Hourly ERA5 2 m air temperature and soil temperature (100–255 cm) from the
Open-Meteo archive API (`models=era5`) at eight SE4 towns, weighted by kommun population (SCB
Folkmängd 2024 [SCB-POP]). Malmö, Helsingborg, Lund, Kristianstad and Karlskrona are in Skåne
and Blekinge; Växjö, Halmstad and Kalmar kommuner are SE4 in every Vindbrukskollen project
area (ELID in `data/raw/vindbrukskollen`). Hourly instantaneous values are linearly
interpolated to the QH midpoint. Raw responses: `data/raw/open-meteo/household-temp/`
(gitignored, re-fetchable).

**Load per QH.**
- Household electricity = annual figure × an hour-of-day shape (local time; normalised).
  The shape is an **ASSUMPTION** (night low, morning and evening peaks): the only Swedish
  measured profile [ENERTECH] gives hourly values only as charts. A flat shape is a
  sensitivity. No seasonal variation (lighting) is modelled.
- Heat-pump electricity = space heat / COP_sh + hot water / COP_dhw.
  - Space heat ∝ degree-hours below the balance temperature **15 °C** (Ruhnau et al.'s
    "average heating threshold of approximately 15 °C" [RUHNAU]; SMHI degree days use +17 °C
    [SMHI-GD]; 13 and 17 °C are sensitivities).
  - Hot water: flat, **20 %** of annual heat (the only figure found is German field data in
    [RUHNAU]; 15 and 30 % are sensitivities).
  - COP from Ruhnau et al. (2019) [RUHNAU]: ASHP (central) COP = 0.85 × (6.08 − 0.09 ΔT +
    0.0005 ΔT²) with the outdoor air as source; GSHP (calibration and sensitivity) 0.85 ×
    (10.29 − 0.21 ΔT + 0.0012 ΔT²) with source = ERA5 soil 100–255 cm − 5 K. ΔT = sink −
    source, floored at 15 K as in the paper ("a minimum temperature difference of 15 K is
    introduced"; the authors' when2heat code does the same, `delta_t.clip(lower=15)` before
    the polynomial, review 12b; step 12 had no floor. For ground source the floor moves the
    November load by 0.003 kWh, in warm hours when the soil is warm; little for air). Radiator sink 40 − 1.0 × T_out °C, hot-water sink 50 °C, floor-heating sink
    30 − 0.5 × T_out. The COP falls with outdoor temperature through the sink temperature and,
    for air, the source.
  - **Defrosting.** Ruhnau's air-source regression is fitted to manufacturer data for on-off
    units; the paper does not say whether defrost losses are in it. Its 0.85 correction
    factor ("corresponding to field measurements from Günther et al.") covers real-world
    losses in general. No separate defrost term is modelled.
  - **Backup heater (elpatron) and capacity.** Central: none. The pump's capacity is not
    modelled and the air COP stays above 1 at every temperature in the data (by the formula,
    1.9 for space heat at −15 °C); the tool stops if any COP falls below 1. Energimyndigheten
    assumes air-to-water pumps cannot heat a house alone over time [EM-2016], and a typical
    sizing covers "80 % av husets effektbehov, vilket betyder, att den täcker 95 % av det
    årliga energibehovet. Resten ... täcks av en inbyggd elpatron" [SBUF-LV]. The sensitivity
    `air_water_radiator_backup` caps the pump's space heat at its output at −6 °C (80 % of
    the load at an assumed −12 °C design temperature) with the rest by elpatron at COP 1. On
    2024 temperatures that is 0.4 % of the heat (+62 kWh a year), and **zero in November 2026**
    (coldest QH above −6 °C), so the bill is unchanged. Fraunhofer's field study found backup
    heaters "accounted for only 1.3 percent of the electrical work in air/water heat pumps"
    [ISE-2025].
- **Calibration.** See "Why the calibration goes through heat" above: the heat coefficients
  are solved with the ground-source pump against the ground-source statistic (the tool checks
  that this reproduces 14 466 kWh exactly), scaled from the statistic's 186.5 m² to the
  model villa's 157.3 m², then the same coefficients are run with the
  air-to-water pump on 2024 (reported) and on the actual November 2026 temperatures. Each
  load sensitivity re-calibrates the heat the same way; pump swaps keep it.

**Monthly sanity check.** No published monthly profile for heat-pump villas was found. The
closest is SCB's monthly electricity use in SE4, category "övrigt (bostäder, service m.m.)"
(table ElEO [SCB-ELEO]; shares are our computation): November was 8.3–10.2 % of the year in
2021–2025, January 10.3–12.5 %, July about 6 %. That category includes services and
non-electrically heated homes, so it is flatter than a heat-pump villa. The air-to-water
model gives November 2024 = 10.2 % (at the top of the range; the ground-source model gave 9.0 %)
and a steeper winter/summer contrast (January 16.7 %, July 4.2 %) as expected; see the
reference-year table below.

**Bill.** Headline (user decision): the **electricity cost** for a variable contract priced
per QH (kvartspris; the Nordic day-ahead moved to 15-minute prices on 1 Oct 2025 [VF-KVART],
and Ei describes "kvartsprisavtal som ändras var 15:e minut" [EI-KVART]):

    cost = Σ_QH load_kWh × (price_SE4_EUR/MWh / 1000 × EUR/SEK + markup_SEK/kWh) × 1.25

- EUR/SEK **11.10174**, the Riksbank monthly average of SEKEURPMI for November 2026 (21
  banking days) [RB-FX]; the tool re-fetches it and stops if params differ.
- Markup **7.0 öre/kWh** excl. VAT (Vattenfall's "fast spotpåslag 7,00 öre/kWh" from 15 Jun
  2026 [VF-MARKUP]; no neutral average was found, Elpriskollen is an app). Sensitivities:
  2.55 öre (Öresundskraft [OK-MARKUP]) and 12.5 öre (Tibber SE4: 7.5 öre markup + 5.0 öre
  variable fees in November [BOIO-TIBBER], secondary source). The markup adds the same kr to
  both bills, so the saving in kr does not depend on it.
  - Review 12: Vattenfall's 7.00 öre is for its *månadspris* product, and Vattenfall adds a
    profile cost, an elcertifikat fee and a fixed annual fee on top, so its all-in markup is
    higher; the 12.5 öre sensitivity covers this. The supplier fee (49 kr, Tibber) and the
    markup (Vattenfall) come from different suppliers.
- VAT 25 % [SKV-MOMS].
- **Whole bill** (secondary line; does not change with the counterfactual): energy tax
  **36.0 öre/kWh** excl. VAT from 1 Jan 2026 [SKV-EL2026] (no northern reduction in SE4); E.ON
  Energidistribution Syd, 20 A fuse, from 1 Oct 2026: **835 kr/month + 32.30 öre/kWh incl.
  VAT** [ELPRIS24, HURBRA] (= 668 kr and 25.84 öre excl. VAT), no household effektavgift in
  2026 [ELNATSKOLLEN]; supplier fixed fee 49 kr/month incl. VAT (Tibber [BOIO-TIBBER]). VAT
  applies to all of it, energy tax included. The 20 A fuse is an **ASSUMPTION** (Ei's typkund
  "villa med elvärme" is 20 A, 20 000 kWh [SCB-TYPKUND]). **Needs a human browser check:**
  eon.se refused automated access, so the E.ON price is from two secondary sites that say they
  checked E.ON's pages; elnatskollen shows an earlier 2026 level (9 229 kr/year, 30.7 öre).
- **Fixed-price contracts** are unaffected in the short run (the price is set in advance).
- **Monthly-average contracts** ("rörligt månadspris"): sensitivity only (not on the page).
  Vattenfall's månadspris spot component is "ett genomsnitt av månadens alla kvartspriser
  utan hänsyn till när förbrukningen har skett" [VF-MARKUP] (= `flat` below); other suppliers
  weight by the area's consumption profile (`area_profile`, proxied by eSett SE4
  consumption from data/market-history).

**Page bill since step 15E (2026-12-17).** The page no longer shows this tool's counterfactual
bill. It shows the micro-Euphemia bill from `data/sim-mm-site/site.json` (`central_combined`:
126 parks, 47 SE4 + 79 SE3, K = 100; November bill 5 680 kr actual, median 4 557 / 3 536 /
2 448 kr at 25 / 50 / 100 % built; with Barsebäck 5 309 / 3 997 / 2 955 / 1 909 kr at
0 / 25 / 50 / 100 %; `data/sim-mm/summary.csv`), computed with this folder's `load.pqt` and
`params.toml` `[bill]` through `electricity_cost_sek`. The house, its load and the other costs on
the page still come from here (`site.json`). The β counterfactual below is kept as a comparison.

**Counterfactual (β model; the page model until step 15E).** `data/sim` headline `central_excl` (central production,
without Aurora, β 0.011 since step 14 (0.016 before), uncapped), K = 2000 nested draws with the simulation's seed and build
orders. The tool imports `simulate_parks_built` (read_parks, build_orders, subset_matrix,
reduction, load_base_wind, the constants) and rebuilds its QH grid the same way; it then checks
that its re-drawn period-mean SE4 price equals data/sim/summary.pqt for every pct (mean and
median over draws; difference 0). Per draw, the November cost is Σ load × the draw's price;
the reported statistic is the **median across draws** of those costs, per pct. Because
Σ w·price_new is computed as Σ w·price_SE4 − Σ w·reduction, pct 0 reproduces the actual-price
bill exactly (checked, every draw). The capped rule (β applies only up to 2000 MW total SE4
wind, `0.011_cap2000`) is a sensitivity: the extrapolation beyond the observed range is the
model's known weak point (data/sim/README.md method 4b). Step 14: the named sensitivity β 0.016
(the step-11 central, "SE3 pooled with the rest of Sweden"; data/sim/README.md method 4) is
re-drawn the same way (setup `beta_0.016`, checked against data/sim/summary.pqt) and must give a
bill no higher than the page model's in every draw (checked).

## Sources (accessed 2026-12-14)

| id | publisher | url | quote / value |
|---|---|---|---|
| EM-13 | Energimyndigheten (statistikdatabas, PxWeb) | https://pxexternal.energimyndigheten.se/pxweb/sv/Energimyndighetens_statistikdatabas/Energimyndighetens_statistikdatabas__Officiell_energistatistik__Bostader_och_lokaler__Smahus/EN0102_13.px | "Småhus: Total energianvändning för värme och varmvatten uppdelat på uppvärmningssätt och energimängd", 2024, GWh: "Enbart Berg/jord/sjöv.pump" El (inkl. hushållsel) 3521, El (exkl. hushållsel) 2217; "Berg/jord/sjöv.pump i kombination" 3705 / 2446 |
| EM-6 | Energimyndigheten | same database, table EN0102_6 | "Uppvärmningssätt antal och andel (%) 2014-", 2024, tusental: "Enbart Berg/jord/sjöv.pump" 243.4; "Berg/jord/sjöv.pump i kombination" 237.7 (2023: 234.9) |
| EM-5 | Energimyndigheten | same database, table EN0102_5 | "Småhus: Användning av hushållsel 1970-", 2024: 5654 kWh/hus; note: "Inga undersökningar har genomförts avseende år 2015, 2017, 2019, 2020,2021,2023 och 2024 istället har energianvändningen modellskattats utifrån föregående års resultat." |
| EM-7 | Energimyndigheten | same database, table EN0102_7 | "Antal hus med olika värmesystem 2009-", 2024, använt, tusental: "El (v) totalt" 287, "El (v) utan värmepump och trivseleldning" 50, "El (v) med värmepump" 227; the rows per heat-pump type ("Luft-vatten värmepumpar" etc.) are "_" (no value) for every year |
| EM-9 | Energimyndigheten | same database, table EN0102_9 | "Energianvändning för uppvärmning och varmvatten per kvm uppdelat på uppvärmningssätt", 2024, faktisk, kWh/m²: "Enbart elvärme (v)" 62, "Enbart Berg/jord/sjöv.pump" 49, "Enbart fjärrvärme" 119, "Alla bränslen" 90 |
| EM-13v | Energimyndigheten | table EN0102_13 and EN0102_6 | "Enbart elvärme (v)" 2024: El (inkl. hushållsel) 4145 GWh, El (exkl. hushållsel) 2620 GWh; 287.1 thousand houses |
| EM-2016 | Energimyndigheten, Energistatistik för småhus 2016 | https://www.energimyndigheten.se/globalassets/statistik/bostader/energistatistik-for-smahus-2016.pdf | "Luft/luftvärmepumpar räknas till kategorin direktverkande elvärme, och luft/vatten- samt frånluftsvärmepumpar räknas till kategorin vattenburen elvärme."; definitions: "Luft/vatten/frånluftsvärmepumpar klassas som vattenburen elvärme då de över tid inte kan anses ensamma klara husets uppvärmning." (the 2024 PxWeb tables use the same category names; not re-confirmed in a newer report) |
| SBUF-LV | VVS Företagen, Energisparfaktablad "Konvertering till luft-vattenvärmepump" (from Energihandboken, Svensk Innemiljö 2009; price level 2011), hosted by SBUF | https://vpp.sbuf.se/Public/Documents/ProjectDocuments/3d7af8c3-7ff7-41cc-9205-c4d4c2d5270b/WebPublishings/Konvertering%20till%20luft-vattenv%C3%A4rmepump.pdf | "Enligt Energimyndighetens tester av luft-vattenvärmepumpar (utförda 2006-2011) är en normal årsvärmefaktor ca 2-3, beroende på modell och driftsfall."; "Värmepumpen dimensioneras för att täcka 80 % av husets effektbehov, vilket betyder, att den täcker 95 % av det årliga energibehovet. Resten av effekt- och energibehovet täcks av en inbyggd elpatron."; "Det svenska genomsnittshuset, som behöver 18 000 kilowattimmar per år för uppvärmning och varmvatten" |
| ISE-2025 | Fraunhofer ISE press release, 3 Nov 2025 | https://www.ise.fraunhofer.de/en/press-media/press-releases/2025/fraunhofer-ise-research-project-completed-heat-pumps-provide-climate-friendly-heating-in-existing-buildings.html | "Air/water heat pumps achieve an average seasonal performance factor (SPF) of 3.4"; "The more efficient ground-coupled systems exhibit an average APF of 4.3"; backup heaters "accounted for only 1.3 percent of the electrical work in air/water heat pumps" (77 systems, Germany) |
| EM-12 | Energimyndigheten | same database, table EN0102_12 | "Småhus: Area uppdelat på byggår", Alla byggnadsår, "Uppvärmd area inkl biarea" (million m², no year variable; release 2025-06-10 = 2024): Samtliga 321.0, Enbart elvärme (v) 42.7, Enbart Berg/jord/sjöv.pump 45.4, Berg/jord/sjöv.pump i kombination 45.8, Enbart fjärrvärme 34.0. With EN0102_6 2024 houses (Alla 2040.8, el (v) 287.1, berg 243.4, berg i komb. 237.7, fjv 233.0 thousand): 157.3, 148.7, 186.5, 192.7, 145.9 m²/house. Read by review 12b (PxWeb API, GlobalSign intermediate CA added, verification on) |
| SBUF-BV | VVS Företagen, Energisparfaktablad "Konvertering till berg- eller jordvärmepump" (same series as SBUF-LV; price level 2011) | https://www.in.se/globalassets/dokument/installationsteknik/publik/energi-och-miljo/konv-t-berg-eller-jordvarme-orig.pdf | "Kalkylen avser en villa på 150 kvm med vattenburen elvärme ... 20 000 kWh som går till husets uppvärmning och varmvatten"; "Elanvändningen till värme och varmvatten är 5 500 kWh till värmepumpen och 1 500 kWh till ”spetsvärmen”"; bergvärme tests: "Resultaten varierar från 2,1 till 3,9 för de testade modellerna" |
| EM-14 | Energimyndigheten | same database, table EN0102_14 | electricity by län (Skåne 3009 GWh incl. hushållsel, 2024), no split by heating system |
| RUHNAU | Ruhnau, Hirth, Praktiknjo, Sci Data 6:189 (2019), doi 10.1038/s41597-019-0199-y (open access, read via Europe PMC PMC6773861; review 12 re-read it at https://pmc.ncbi.nlm.nih.gov/articles/PMC6773861/, Europe PMC returns 403 to fetch tools) | https://europepmc.org/article/PMC/PMC6773861 | ASHP "6.08 − 0.09ΔT + 0.0005ΔT²", GSHP "10.29 − 0.21ΔT + 0.0012ΔT²"; radiators "40 °C − 1.0·T"; floor "30 °C − 0.5·T"; "a constant heat sink temperature of 50 °C is assumed"; "a temperature difference of 5 K is subtracted from the ERA-Interim ground temperature"; "The magnitude of the correction factor is set to 0.85"; "the average heating threshold of approximately 15 °C"; "a portfolio of around 20% water heating and 80% space heating"; step 12b: "a minimum temperature difference of 15 K is introduced"; "The magnitude of the correction factor is set to 0.85, corresponding to field measurements from Günther et al."; the regression is fitted to "manufacturer data"; "only on-off modulating heat pumps are included"; defrosting is not mentioned |
| SMHI-GD | SMHI | https://www.smhi.se/professionella-tjanster/hallbara-stader/smhi-energi-index-och-graddagar---normalarskorrigering-varme | "Graddagar – Balanstemperatur +17°C" |
| ENERTECH | Zimmermann (Enertech) for Energimyndigheten, 2009 | https://www.energimyndigheten.se/globalassets/statistik/festis/elmatning-i-bostader/final_report.pdf | "The 10 minute values are merged per hour in order to obtain 24 values (one per hour) given in Watt." (charts only; not used numerically) |
| SCB-ELEO | SCB, Månatlig elstatistik, ElEO | https://api.scb.se/OV0104/v1/doris/sv/ssd/EN/EN0108/EN0108A/ElEO | SE4 "övrigt (bostäder, service m.m.)" GWh per month; November share 2021–2025: 8.9, 8.3, 10.2, 9.3, 9.8 % (our computation) |
| SCB-POP | SCB, BE0101N1 Folkmängd | https://api.scb.se/OV0104/v1/doris/sv/ssd/BE/BE0101/BE0101A/BefolkningNy | per kommun 2024 (fetched by the tool; values in the results block) |
| SCB-TYPKUND | SCB | https://www.scb.se/hitta-statistik/redaktionellt/sommarens-elpriser-varierar-rejalt/ | "villa med elvärme med förbrukning på 20 000 kWh per år" |
| RB-FX | Sveriges Riksbank (SWEA API) | https://api.riksbank.se/swea/v1/ObservationAggregates/SEKEURPMI/M/2026-11-01/2026-11-30 | `"average":11.10174, ... "observationCount":21` (fetched by the tool) |
| SKV-EL2026 | Skatteverket, 2025-12-11 | https://www.skatteverket.se/foretag/skatterochavdrag/punktskatter/nyheterinompunktskatter/2025/nyheterinompunktskatter/sanktskattpael1januari2026.5.1522bf3f19aea8075ba96f.html | "Från den 1 januari 2026 sänks skatten på el från 43,9 öre per kilowattimme till 36,0 öre per kilowattimme." |
| SKV-MOMS | Skatteverket | https://skatteverket.se/foretag/moms/saljavarorochtjanster/momssatserochundantagfranmoms | "Det är 25 procent moms på nästan alla varor och tjänster" (el is not on the reduced-rate lists) |
| ELPRIS24 | elpris24.se (2026-09-24, upd. 2026-12-10) | https://elpris24.se/kunskap/elnatsavgift/ | E.ON "835 kr/mån", "32,30 öre/kWh", "Priser 2026 inklusive moms, utan energiskatt", "E.ON:s från den 1 oktober 2026" |
| HURBRA | hurbra.se (2026-12-13) | https://hurbra.se/eon-elnatsavgifter-syd-stockholm-nord/ | same 835 kr/month and 32.30 öre for Syd from 1 Oct 2026; "Samtliga priser inkluderar moms" |
| ELNATSKOLLEN | elnatskollen.se | https://elnatskollen.se/natbolag/e-on-energidistribution-ab/ | "Pausat – ingen effektavgift för hushåll just nu"; earlier 2026 level 20 A 9 229 kr/år, 30.7 öre/kWh incl. VAT |
| VF-MARKUP | Vattenfall | https://www.vattenfall.se/elavtal/elpriser/rorligt-elpris/ | "fast spotpåslag 7,00 öre/kWh" (excl. VAT, from 15 Jun 2026); "ta ett genomsnitt av månadens alla kvartspriser utan hänsyn till när förbrukningen har skett" |
| VF-KVART | Vattenfall | https://www.vattenfall.se/elavtal/elpriser/kvartspris/ | "Den 1 oktober 2025 övergick elmarknaden från timpris till kvartspris." |
| EI-KVART | Energimarknadsinspektionen | https://ei.se/konsument/anvand-el-smartare/elhandelsavtal-med-kvartspris | "kvartsprisavtal som ändras var 15:e minut" |
| OK-MARKUP | Öresundskraft | https://oresundskraft.se/privat/el/manadspris | "Lågt påslag på 2,55 öre/kWh exkl. moms" |
| BOIO-TIBBER | boio.se (cites Ei, upd. 2026-11-15) | https://boio.se/el/elbolag/tibber?geo=SE4 | "49 kr i månaden med moms", "7,5 öre/kWh i påslag", "5,0 öre/kWh i rörliga avgifter i november" |

Step 12b (2026-12-14): EM-7, EM-9, EM-13v and EM-2016 were read directly (PxWeb API with
GlobalSign's intermediate CA added to the trust store, not with verification disabled; the
2016 report as PDF); SBUF-LV as PDF; ISE-2025 and the 15 K / defrost reading of RUHNAU through a
fetch tool.
Quotes for EM-*, RUHNAU, SMHI-GD, SCB-ELEO, ELPRIS24, HURBRA, ELNATSKOLLEN, VF-*, OK-MARKUP,
BOIO-TIBBER and SKV-* were read by a research agent through a fetch tool (near-verbatim
extraction); RB-FX, SCB-POP and the ERA5 data are fetched by the tool itself.

## Results

<!-- results:start (written by tools/household-bill) -->

Last run: 2026-12-17 (32 s). Population weights (SCB 2024):
Malmo 365 644, Helsingborg 152 091, Lund 131 590, Kristianstad 86 379, Karlskrona 66 301, Vaxjo 98 334, Halmstad 106 084, Kalmar 72 704.

### November 2026 bill (page model: central production, without Aurora, β 0.011, uncapped; median over 2000 draws)

| built | parks | Nov kWh | load-weighted SE4 €/MWh (p50) | electricity cost kr (p50) | vs actual | p5–p95 kr | whole bill kr (p50) | capped 2.0 GW: electricity kr (p50) | β 0.016 (sensitivity): electricity kr (p50) |
|---|---|---|---|---|---|---|---|---|---|
| 0 % | 0 | 1666 | 239.4 | 5 680 | +0.0 % | 5 680–5 680 | 7 852 | 5 680 | 5 680 |
| 25 % | 12 | 1666 | 227.0 | 5 393 | -5.0 % | 5 105–5 644 | 7 565 | 5 497 | 5 272 |
| 50 % | 24 | 1666 | 215.9 | 5 137 | -9.6 % | 4 921–5 468 | 7 308 | 5 443 | 4 973 |
| 75 % | 35 | 1666 | 208.4 | 4 964 | -12.6 % | 4 860–5 193 | 7 135 | 5 421 | 4 821 |
| 100 % | 47 | 1666 | 203.4 | 4 848 | -14.6 % | 4 848–4 848 | 7 020 | 5 411 | 4 741 |

- November: 1666 kWh (439 household, 1227 heat pump; mean space-heat COP 3.12).
- Actual SE4 November: plain mean 238.2 €/MWh, load-weighted
  239.4 €/MWh.
- Electricity cost = Σ load × (spot × 11.10174 SEK/EUR + 7.0 öre/kWh) × 1.25.
- Whole bill = electricity cost + the parts below (they do not change with the counterfactual):

| part (incl. VAT) | kr |
|---|---|
| energy tax | 750 |
| grid fee, fixed part | 835 |
| grid fee, per kWh | 538 |
| supplier fixed fee | 49 |
| sum | 2 172 |

### Reference year 2024: calibration and monthly shares of the central (air-to-water) house

| month | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| share of the reference-year total | 16.2 % | 11.3 % | 11.2 % | 9.0 % | 5.3 % | 4.7 % | 4.4 % | 4.4 % | 5.1 % | 6.9 % | 10.0 % | 11.4 % |

Calibration: a ground_radiator heat pump in the statistic's house uses 14466 kWh
(Energimyndigheten EN0102_13 2024, Enbart Berg/jord/sjöv.pump), of which 9109 kWh heat pump and
5357 kWh hushållsel; its seasonal performance factor is 3.46.
That gives the statistic's house (186.5 m²) a heat demand of 31546 kWh
(169 kWh/m²). The model villa has 157.3 m² (× 0.8434):
space heat coefficient 0.3857 kWh heat per K·h,
hot water 5321 kWh heat per year, total heat 26607 kWh.

The same heat with the air_water_radiator pump (central): heat-pump electricity 8837 kWh,
seasonal performance factor (heat / heat-pump electricity) **3.01**, annual total
**14194 kWh** incl. hushållsel (-1.9 % vs the
ground-source statistic's house).

### Sensitivity: load model (page model; heat demand re-calibrated per variant; pump swaps keep the heat demand)

| load model | heat pump | heat calibrated from | house m² | heat 2024 kWh | el 2024 kWh | Nov share of 2024 | SPF (heat/el) | Nov 2026 kWh | cost 0 % kr | cost 50 % kr | 50 % vs 0 % | 100 % vs 0 % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| central | air_water_radiator | ground_radiator 14466 kWh 186.5 m2 | 157.3 | 26607 | 14194 | 10.0 % | 3.01 | 1666 | 5 680 | 5 137 | -9.6 % | -14.6 % |
| balance_temp_13C | air_water_radiator | ground_radiator 14466 kWh 186.5 m2 | 157.3 | 26078 | 14167 | 10.1 % | 2.96 | 1714 | 5 835 | 5 274 | -9.6 % | -14.7 % |
| balance_temp_17C | air_water_radiator | ground_radiator 14466 kWh 186.5 m2 | 157.3 | 27102 | 14225 | 9.9 % | 3.06 | 1619 | 5 526 | 5 001 | -9.5 % | -14.6 % |
| dhw_share_0.15 | air_water_radiator | ground_radiator 14466 kWh 186.5 m2 | 157.3 | 27081 | 14301 | 10.2 % | 3.03 | 1711 | 5 829 | 5 271 | -9.6 % | -14.7 % |
| dhw_share_0.3 | air_water_radiator | ground_radiator 14466 kWh 186.5 m2 | 157.3 | 25706 | 13991 | 9.8 % | 2.98 | 1580 | 5 396 | 4 883 | -9.5 % | -14.6 % |
| heat_pump_ground_radiator | ground_radiator | ground_radiator 14466 kWh 186.5 m2 | 157.3 | 26607 | 13040 | 9.0 % | 3.46 | 1342 | 4 589 | 4 151 | -9.5 % | -14.6 % |
| heat_pump_air_water_floor | air_water_floor | ground_radiator 14466 kWh 186.5 m2 | 157.3 | 26607 | 13358 | 9.9 % | 3.33 | 1532 | 5 233 | 4 735 | -9.5 % | -14.6 % |
| heat_pump_air_water_radiator_backup | air_water_radiator_backup | ground_radiator 14466 kWh 186.5 m2 | 157.3 | 26607 | 14256 | 10.0 % | 2.99 | 1666 | 5 680 | 5 137 | -9.6 % | -14.6 % |
| calibration_total_12000_kwh | air_water_radiator | ground_radiator 12000 kWh 186.5 m2 | 157.3 | 19404 | 11802 | 9.8 % | 3.01 | 1334 | 4 566 | 4 132 | -9.5 % | -14.6 % |
| household_5654_kwh | air_water_radiator | ground_radiator 14466 kWh 186.5 m2 | 157.3 | 25739 | 14203 | 10.0 % | 3.01 | 1650 | 5 632 | 5 095 | -9.5 % | -14.6 % |
| elvarme_v_direct | air_water_radiator | air_water_radiator 14437 kWh 148.7 m2 | 148.7 | 27474 | 14437 | 10.1 % | 3.01 | 1702 | 5 801 | 5 246 | -9.6 % | -14.7 % |
| ground_source_in_combination | air_water_radiator | ground_radiator 15587 kWh 192.7 m2 | 157.3 | 28919 | 14962 | 10.1 % | 3.01 | 1772 | 6 038 | 5 459 | -9.6 % | -14.7 % |
| house_186m2_step12b | air_water_radiator | ground_radiator 14466 kWh 186.5 m2 | 186.5 | 31546 | 15834 | 10.2 % | 3.01 | 1893 | 6 444 | 5 826 | -9.6 % | -14.7 % |
| ground_source_186m2_step12 | ground_radiator | ground_radiator 14466 kWh 186.5 m2 | 186.5 | 31546 | 14466 | 9.0 % | 3.46 | 1510 | 5 150 | 4 657 | -9.6 % | -14.6 % |
| flat_household_shape | air_water_radiator | ground_radiator 14466 kWh 186.5 m2 | 157.3 | 26607 | 14194 | 10.0 % | 3.01 | 1666 | 5 605 | 5 063 | -9.7 % | -14.8 % |
| daily_mean_temperature | air_water_radiator | ground_radiator 14466 kWh 186.5 m2 | 157.3 | 26594 | 14171 | 10.2 % | 3.02 | 1695 | 5 799 | 5 247 | -9.5 % | -14.6 % |

### Sensitivity: contract type (median over draws; price and electricity cost for the central load)

`load` = per-QH variable price (the headline); `flat` = plain November average price;
`area_profile` = average weighted by SE4 consumption (eSett), the usual basis of a
"månadspris" contract.

| setup | price weighting | 0 % (€/MWh / kr) | 25 % | 50 % | 100 % |
|---|---|---|---|---|---|
| page | load | 239.4 / 5 680 | 227.0 / 5 393 | 215.9 / 5 137 | 203.4 / 4 848 |
| page | flat | 238.2 / 5 651 | 226.2 / 5 375 | 215.4 / 5 126 | 203.4 / 4 847 |
| page | area_profile | 242.0 / 5 740 | 229.8 / 5 458 | 218.9 / 5 206 | 206.6 / 4 921 |
| capped | load | 239.4 / 5 680 | 231.5 / 5 497 | 229.1 / 5 443 | 227.8 / 5 411 |
| capped | flat | 238.2 / 5 651 | 230.4 / 5 471 | 227.9 / 5 415 | 226.5 / 5 381 |
| capped | area_profile | 242.0 / 5 740 | 234.1 / 5 557 | 231.7 / 5 501 | 230.3 / 5 468 |

### Sensitivity: supplier markup (central load, page model; central is 7.0 öre/kWh)

The markup adds the same kr to both bills, so the saving in kr does not change; only the
level and the percentage do.

| markup (excl. VAT) | 0 % kr | 25 % | 50 % | 100 % | saving at 50 % kr | 50 % vs 0 % |
|---|---|---|---|---|---|---|
| 2.55 öre/kWh | 5 587 | 5 301 | 5 044 | 4 755 | 543 | -9.7 % |
| 12.5 öre/kWh | 5 794 | 5 508 | 5 251 | 4 963 | 543 | -9.4 % |

### Checks

- check ok: eur_sek 11.10174 = Riksbank SEKEURPMI monthly average 2026-11 (21 days)
- check ok: 0.011: re-drawn period-mean SE4 price matches data/sim/summary.pqt (mean and median over K = 2000 draws, all 101 pct; max diff 0.0e+00)
- check ok: 0.011_cap2000: re-drawn period-mean SE4 price matches data/sim/summary.pqt (mean and median over K = 2000 draws, all 101 pct; max diff 0.0e+00)
- check ok: 0.016: re-drawn period-mean SE4 price matches data/sim/summary.pqt (mean and median over K = 2000 draws, all 101 pct; max diff 0.0e+00)
- check ok: pct 0 reproduces the actual-price bill exactly (every draw, page and capped rules)
- check ok: every draw's November bill is non-increasing in pct (page, capped, beta_0.016)
- check ok: every draw's bill with beta_0.016 is <= the page model's (same draws)

<!-- results:end -->
