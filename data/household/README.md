# data/household — November 2026 bill for a model SE4 heat-pump villa

Step 12 in TASK.md (user decision 2026-12-14). Made by `tools/household-bill/household_bill.py`:

    uv run --package household-bill household-bill [--no-fetch]

Deterministic. It rewrites every file here except `params.toml` (the inputs and their sources) and
the hand-written part of this README; the block between the `results` markers is rewritten.
Status: **unreviewed** (author agent, 2026-12-14).

## Files

| file | content |
|---|---|
| `params.toml` | every model and bill parameter, with source ids (below) or marked ASSUMPTION |
| `load.pqt` | per QH on the simulation grid where ERA5 exists (2026-10-12 to about 2026-12-08): `ts_utc, temp_c, soil_temp_c` (population-weighted ERA5), `household_kwh, heat_pump_kwh, load_kwh`, `cop_space_heat` (central model) |
| `bill.csv` | per setup (`page` = rule 0.016, uncapped, the page model; `capped` = rule 0.016_cap2000) and pct 0..100: November kWh, median load-weighted SE4 price, electricity cost p50/p5/p95/mean over draws, whole bill (p50) |
| `bill_draws.pqt` | per setup, pct and draw (K = 2000): Σ load × price (EUR/MWh·kWh) and the electricity cost, SEK |
| `sensitivity.csv` | load-model variants, contract types (per-QH / plain monthly average / SE4-consumption-weighted average) and markups |
| `site.json` | input to tools/export-site-data → site/data/household.json |

## Method

**House.** A detached house (villa) in SE4 heated by a ground-source heat pump (bergvärme) with
radiators, normal insulation, no EV. Ground source because it is the one heat-pump category
with its own electricity figures in the official statistics [EM-13]. Air-to-water and
floor heating are sensitivities.

**Annual scaling.** Energimyndigheten's småhus statistics for 2024 give, for houses heated
*only* by a ground/rock/lake heat pump, 3521 GWh electricity including household electricity and
2217 GWh excluding it, over 243.4 thousand houses [EM-13, EM-6]. Per house: **14 466 kWh/year**
in total, of which **5 357 kWh household electricity** and 9 109 kWh for heat and hot water
(our division; the statistic does not publish per-house values). This is a national average;
no table splits heating systems by region [EM-14], so for milder SE4 it is probably somewhat
high (sensitivity 12 000 kWh, an assumption). The 2024 values are model estimates carried
forward from the 2022 survey [EM-5 note].
Review 12 cross-check (EM-14 with EN0102_11 house counts, all heating systems, excl.
hushållsel): Skåne 13.3 MWh per house vs 14.2 for Riket (−6 %), Blekinge 9.9, Halland 11.5,
Kronoberg 14.8, Kalmar 15.7. So the SE4 heat part is likely a few to ~10 % below the national
figure, i.e. a total nearer 13 500–14 000 kWh than 12 000; the 12 000 sensitivity is a generous
lower bound. EN0102_13 has no year variable in the API; its release (2025-06-10) is the 2024
one, consistent with EN0102_6.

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
  - COP from Ruhnau et al. (2019) [RUHNAU]: GSHP COP = 0.85 × (10.29 − 0.21 ΔT + 0.0012 ΔT²),
    ΔT = sink − source; radiator sink 40 − 1.0 × T_out °C, hot-water sink 50 °C, source = ground
    temperature − 5 K (the paper's method; ERA5 soil 100–255 cm here). ASHP: 6.08 − 0.09 ΔT +
    0.0005 ΔT² with the outdoor air as source. Floor heating sink: 30 − 0.5 × T_out. The COP
    falls with outdoor temperature through the sink temperature (and the air source for ASHP).
    No backup electric heater (elpatron) is modelled: November in SE4 is mild.
- **Calibration.** The two heat coefficients are solved so that, over the 2024 reference year
  (2024 ERA5 temperatures, local calendar year), the heat-pump electricity equals 14 466 − 5 357
  kWh and hot water is 20 % of heat. The same coefficients are then run on the actual
  November 2026 temperatures. Each load sensitivity is re-calibrated the same way.

**Monthly sanity check.** No published monthly profile for heat-pump villas was found. The
closest is SCB's monthly electricity use in SE4, category "övrigt (bostäder, service m.m.)"
(table ElEO [SCB-ELEO]; shares are our computation): November was 8.3–10.2 % of the year in
2021–2025, January 10.3–12.5 %, July about 6 %. That category includes services and
non-electrically heated homes, so it is flatter than a heat-pump villa. The model gives
November 2024 = 9.0 % (inside the range) and a steeper winter/summer contrast (January 16.3 %,
July 4.5 %) as expected; see the reference-year table below.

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

**Counterfactual.** The page model: `data/sim` headline `central_excl` (central production,
without Aurora, β 0.016, uncapped), K = 2000 nested draws with the simulation's seed and build
orders. The tool imports `simulate_parks_built` (read_parks, build_orders, subset_matrix,
reduction, load_base_wind, the constants) and rebuilds its QH grid the same way; it then checks
that its re-drawn period-mean SE4 price equals data/sim/summary.pqt for every pct (mean and
median over draws; difference 0). Per draw, the November cost is Σ load × the draw's price;
the reported statistic is the **median across draws** of those costs, per pct. Because
Σ w·price_new is computed as Σ w·price_SE4 − Σ w·reduction, pct 0 reproduces the actual-price
bill exactly (checked, every draw). The capped rule (β applies only up to 2000 MW total SE4
wind, `0.016_cap2000`) is a sensitivity: the extrapolation beyond the observed range is the
model's known weak point (data/sim/README.md method 4b).

## Sources (accessed 2026-12-14)

| id | publisher | url | quote / value |
|---|---|---|---|
| EM-13 | Energimyndigheten (statistikdatabas, PxWeb) | https://pxexternal.energimyndigheten.se/pxweb/sv/Energimyndighetens_statistikdatabas/Energimyndighetens_statistikdatabas__Officiell_energistatistik__Bostader_och_lokaler__Smahus/EN0102_13.px | "Småhus: Total energianvändning för värme och varmvatten uppdelat på uppvärmningssätt och energimängd", 2024, GWh: "Enbart Berg/jord/sjöv.pump" El (inkl. hushållsel) 3521, El (exkl. hushållsel) 2217; "Berg/jord/sjöv.pump i kombination" 3705 / 2446 |
| EM-6 | Energimyndigheten | same database, table EN0102_6 | "Uppvärmningssätt antal och andel (%) 2014-", 2024, tusental: "Enbart Berg/jord/sjöv.pump" 243.4; "Berg/jord/sjöv.pump i kombination" 237.7 (2023: 234.9) |
| EM-5 | Energimyndigheten | same database, table EN0102_5 | "Småhus: Användning av hushållsel 1970-", 2024: 5654 kWh/hus; note: "Inga undersökningar har genomförts avseende år 2015, 2017, 2019, 2020,2021,2023 och 2024 istället har energianvändningen modellskattats utifrån föregående års resultat." |
| EM-14 | Energimyndigheten | same database, table EN0102_14 | electricity by län (Skåne 3009 GWh incl. hushållsel, 2024), no split by heating system |
| RUHNAU | Ruhnau, Hirth, Praktiknjo, Sci Data 6:189 (2019), doi 10.1038/s41597-019-0199-y (open access, read via Europe PMC PMC6773861; review 12 re-read it at https://pmc.ncbi.nlm.nih.gov/articles/PMC6773861/, Europe PMC returns 403 to fetch tools) | https://europepmc.org/article/PMC/PMC6773861 | ASHP "6.08 − 0.09ΔT + 0.0005ΔT²", GSHP "10.29 − 0.21ΔT + 0.0012ΔT²"; radiators "40 °C − 1.0·T"; floor "30 °C − 0.5·T"; "a constant heat sink temperature of 50 °C is assumed"; "a temperature difference of 5 K is subtracted from the ERA-Interim ground temperature"; "The magnitude of the correction factor is set to 0.85"; "the average heating threshold of approximately 15 °C"; "a portfolio of around 20% water heating and 80% space heating" |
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

Quotes for EM-*, RUHNAU, SMHI-GD, SCB-ELEO, ELPRIS24, HURBRA, ELNATSKOLLEN, VF-*, OK-MARKUP,
BOIO-TIBBER and SKV-* were read by a research agent through a fetch tool (near-verbatim
extraction); RB-FX, SCB-POP and the ERA5 data are fetched by the tool itself.

## Results

<!-- results:start (written by tools/household-bill) -->

Last run: 2026-12-14 (30 s). Population weights (SCB 2024):
Malmo 365 644, Helsingborg 152 091, Lund 131 590, Kristianstad 86 379, Karlskrona 66 301, Vaxjo 98 334, Halmstad 106 084, Kalmar 72 704.

### November 2026 bill (page model: central production, without Aurora, β 0.016, uncapped; median over 2000 draws)

| built | parks | Nov kWh | load-weighted SE4 €/MWh (p50) | electricity cost kr (p50) | vs actual | p5–p95 kr | whole bill kr (p50) | capped 2.0 GW: electricity kr (p50) |
|---|---|---|---|---|---|---|---|---|
| 0 % | 0 | 1510 | 239.5 | 5 150 | +0.0 % | 5 150–5 150 | 7 201 | 5 150 |
| 25 % | 13 | 1510 | 221.3 | 4 768 | -7.4 % | 4 476–5 090 | 6 819 | 4 907 |
| 50 % | 25 | 1510 | 209.1 | 4 513 | -12.4 % | 4 347–4 849 | 6 564 | 4 842 |
| 75 % | 38 | 1510 | 201.9 | 4 361 | -15.3 % | 4 302–4 524 | 6 412 | 4 812 |
| 100 % | 50 | 1510 | 198.7 | 4 294 | -16.6 % | 4 294–4 294 | 6 345 | 4 799 |

- November: 1510 kWh (439 household, 1070 heat pump; mean space-heat COP 4.38).
- Actual SE4 November: plain mean 238.2 €/MWh, load-weighted
  239.5 €/MWh.
- Electricity cost = Σ load × (spot × 11.10174 SEK/EUR + 7.0 öre/kWh) × 1.25.
- Whole bill = electricity cost + the parts below (they do not change with the counterfactual):

| part (incl. VAT) | kr |
|---|---|
| energy tax | 679 |
| grid fee, fixed part | 835 |
| grid fee, per kWh | 488 |
| supplier fixed fee | 49 |
| sum | 2 051 |

### Reference year 2024: monthly shares of the calibrated model

| month | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| share of the reference-year total | 16.3 % | 11.9 % | 11.9 % | 9.5 % | 5.6 % | 4.9 % | 4.5 % | 4.5 % | 4.8 % | 6.3 % | 9.0 % | 10.7 % |

Space heat coefficient 0.4573 kWh heat per K·h, hot water
6292 kWh heat per year, total heat 31546 kWh,
seasonal performance (heat / heat-pump electricity) 3.46.

### Sensitivity: load model (page model; each variant re-calibrated to its annual total)

| load model | Nov share of 2024 | SPF (heat/el) | Nov 2026 kWh | cost 0 % kr | cost 50 % kr | 50 % vs 0 % | 100 % vs 0 % |
|---|---|---|---|---|---|---|---|
| central | 9.0 % | 3.46 | 1510 | 5 150 | 4 513 | -12.4 % | -16.6 % |
| balance_temp_13C | 9.0 % | 3.39 | 1551 | 5 281 | 4 624 | -12.4 % | -16.7 % |
| balance_temp_17C | 8.9 % | 3.53 | 1470 | 5 021 | 4 403 | -12.3 % | -16.6 % |
| dhw_share_0.15 | 9.1 % | 3.52 | 1541 | 5 253 | 4 602 | -12.4 % | -16.7 % |
| dhw_share_0.3 | 8.8 % | 3.35 | 1450 | 4 954 | 4 344 | -12.3 % | -16.6 % |
| heat_pump_air_water_radiator | 10.1 % | 3.01 | 1704 | 5 808 | 5 090 | -12.4 % | -16.6 % |
| heat_pump_ground_floor_heating | 9.1 % | 4.11 | 1492 | 5 096 | 4 469 | -12.3 % | -16.6 % |
| total_12000_kwh | 8.9 % | 3.46 | 1220 | 4 179 | 3 666 | -12.3 % | -16.5 % |
| total_15587_kwh | 9.1 % | 3.46 | 1641 | 5 591 | 4 898 | -12.4 % | -16.6 % |
| household_5654_kwh | 9.0 % | 3.46 | 1499 | 5 120 | 4 488 | -12.3 % | -16.6 % |
| flat_household_shape | 9.0 % | 3.46 | 1510 | 5 075 | 4 441 | -12.5 % | -16.8 % |
| daily_mean_temperature | 9.1 % | 3.46 | 1535 | 5 252 | 4 605 | -12.3 % | -16.5 % |

### Sensitivity: contract type (median over draws; price and electricity cost for the central load)

`load` = per-QH variable price (the headline); `flat` = plain November average price;
`area_profile` = average weighted by SE4 consumption (eSett), the usual basis of a
"månadspris" contract.

| setup | price weighting | 0 % (€/MWh / kr) | 25 % | 50 % | 100 % |
|---|---|---|---|---|---|
| page | load | 239.5 / 5 150 | 221.3 / 4 768 | 209.1 / 4 513 | 198.7 / 4 294 |
| page | flat | 238.2 / 5 121 | 220.6 / 4 754 | 208.7 / 4 505 | 198.4 / 4 287 |
| page | area_profile | 242.0 / 5 202 | 224.2 / 4 828 | 212.1 / 4 575 | 201.6 / 4 355 |
| capped | load | 239.5 / 5 150 | 228.0 / 4 907 | 224.8 / 4 842 | 222.8 / 4 799 |
| capped | flat | 238.2 / 5 121 | 226.8 / 4 883 | 223.6 / 4 815 | 221.3 / 4 769 |
| capped | area_profile | 242.0 / 5 202 | 230.4 / 4 959 | 227.2 / 4 892 | 225.1 / 4 848 |

### Sensitivity: supplier markup (central load, page model; central is 7.0 öre/kWh)

The markup adds the same kr to both bills, so the saving in kr does not change; only the
level and the percentage do.

| markup (excl. VAT) | 0 % kr | 25 % | 50 % | 100 % | saving at 50 % kr | 50 % vs 0 % |
|---|---|---|---|---|---|---|
| 2.55 öre/kWh | 5 066 | 4 684 | 4 429 | 4 210 | 637 | -12.6 % |
| 12.5 öre/kWh | 5 254 | 4 872 | 4 617 | 4 398 | 637 | -12.1 % |

### Checks

- check ok: eur_sek 11.10174 = Riksbank SEKEURPMI monthly average 2026-11 (21 days)
- check ok: 0.016: re-drawn period-mean SE4 price matches data/sim/summary.pqt (mean and median over K = 2000 draws, all 101 pct; max diff 0.0e+00)
- check ok: 0.016_cap2000: re-drawn period-mean SE4 price matches data/sim/summary.pqt (mean and median over K = 2000 draws, all 101 pct; max diff 0.0e+00)
- check ok: pct 0 reproduces the actual-price bill exactly (every draw, page and capped rules)
- check ok: every draw's November bill is non-increasing in pct (page and capped)

<!-- results:end -->
