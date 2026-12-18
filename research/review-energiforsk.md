# Review: Energiforsk/Profu 2026:1213 vs the windvotes model

Reviewer note, 2026-12-18. Requested by the user. This note does not change code, data or the page.

**Their report.** Mikael Odenberger and Viktor Walter (Profu), *Elprispåverkan av ökat utbud av
vindkraft i Skåne/SE4. En marknadsanalys av hur ökat utbud av väderberoende kraftproduktion hade
påverkat elpriserna i SE4*. Energiforsk rapport 2026:1213, September 2026, ISBN
978-91-89917-56-9. It was ordered and paid for by Region Skåne.
- News item (16 Sep 2026): <https://energiforsk.se/nyheter/havsbaserad-vindkraft-hade-sankt-skanes-elpris-med-9-procent/>
- Report page: <https://energiforsk.se/rapporter/elprispa-verkan-av-o-kat-utbud-av-vindkraft-i-ska-nese4/>
- PDF: <https://energiforsk.se/media/zcsnovul/elprispa-verkan-av-o-kat-utbud-av-vindkraft-i-ska-ne-se4.pdf>

All files were fetched with curl on 2026-12-18 (normal TLS, no blocking). The PDF has 30 pages
and no appendix; the report page links to nothing else. Page numbers below are the report's
printed page numbers.

## TL;DR

- **What the 9 % is:** +1 300 MW of offshore wind ("two Kriegers Flak"), added in SE4 only. It
  lowers the **load-weighted annual mean SE4 day-ahead price** by 5.1 €/MWh in 2024 (54.5 → 49.4)
  and by 6.2 €/MWh in 2025 (65.2 → 59.0). That is −9.4 % and −9.5 %, "drygt 9 procent".
- **There is no 7 % in the report.** The "7" is in the summary's "omkring 6–7 **öre/kWh** eller
  drygt 9 procent" (p. 4): 6.8 öre/kWh is the 2025 drop, converted at 11 kr/€.
- One park (650 MW) gives "knappt 4 %". The offshore + onshore combination gives about 8 %.
- **Like-for-like run in our model.** We cleared the same build with micro-Euphemia: +650 /
  +1 300 MW of offshore wind in SE4 only, on Profu's own profile (observed DK2 offshore,
  normalised and scaled), over our Q4 window. Result:
  - +650 MW: SE4 mean −5.7 €/MWh, **−2.7 %**;
  - +1 300 MW: SE4 mean −11.6 €/MWh, **−5.5 %** (load-weighted −5.1 %).
- **The two models agree more than the headlines suggest.** In €/MWh our drop is about 2× theirs
  (−11.6 against −5.0 to −6.2). In percent it is about 0.6× theirs (−5.5 % against −9.5 %). The
  whole difference fits the price level: our window averaged 211 €/MWh, against 50–65 €/MWh in
  their years. Several mechanism numbers match closely:
  - the value factor of the added wind is 76 % for us and 74–78 % for them;
  - the drop falls mostly in mid- and low-price hours;
  - most of the added wind leaves as export.
- **The page's large numbers do not conflict with Profu.** At 50 % built, the page builds about
  15 GW of nameplate in SE3 and SE4, more than ten times their 1.3 GW, in an exceptional autumn.
  Our 5 % slider step is the closest page setting (≈ 1.3 GW nameplate, mixed SE3/SE4). It gives
  −4.0 %, the same order as Profu's 4–9 %.

## 1. Their setup

| item | Profu / Energiforsk 2026:1213 | source in report |
|---|---|---|
| question | "hur hade elpriset i elområde SE4 sett ut om mer vindkraft eller solkraft redan hade funnits på plats under 2024 och 2025?" | p. 4 |
| years | calendar 2024 and 2025, each year separately; hourly data | p. 4, 12, fn 7 |
| zone | added supply **in SE4 only**. Prices for SE4 as a whole ("Prisresultaten avser genomgående hela elområdet SE4", p. 10). Nothing is added in SE3 | p. 10, 15 |
| scenarios | +650 MW offshore ("Kriegers Flak"; 2.0–2.3 TWh/yr); +1 300 MW offshore (4.1–4.6 TWh/yr); onshore repowering +1.7 TWh (≈ 650–700 MW); offshore 650 + repowering; +1 GW and +2 GW solar | Tabell 1, p. 15 |
| parks | **no real parks.** Generic capacity. Offshore profile = "observerad havsbaserad produktion i DK2 (ENTSO-E), normerad och skalad" (fn 13). Kriegers Flak is only a size reference. None of our refused parks is modelled | p. 15 |
| price metric | headline: **load-weighted annual mean** SE4 day-ahead price (fn 1, p. 4). Arithmetic mean, wind- and solar-weighted prices also reported | Tabell 2–3, p. 16–17 |
| model | "kortsiktig, empirisk kontrafaktisk metod" (p. 12). Hour by hour, the observed price is moved along an **empirically estimated SE4 supply curve for that hour's coupling regime** (coupled to the continent / isolated / coupled to SE3), from net load before to net load after (p. 13). Per dispatchable technology, output vs price is estimated over a **rolling one-month window** (fn 10). Wind and solar are price-takers. This is **not** a fundamental model (no Apollo/EMPS/BID3) and not a re-run of market coupling: "utan att prisbildningen i hela den nordeuropeiska marknaden räknas om från grunden" (p. 12) | p. 12–14 |
| network | the regime comes from the margin to an **NTC proxy**. That proxy is the rolling 97.5th percentile of the scheduled DA exchange per border and direction over 30 days, and a border is "binding" at < 100 MW margin (fn 12). Real NTC was used only for DE-LU–DK2. The continent (DK2, DE-LU, PL, LT) is one aggregate. The authors write that the 2025 flow-based switch "gör ... kapacitetsbegreppet svårtolkat" (p. 28) | p. 14, 28 |
| held fixed | "vattenvärden, bränslepriser och aktörernas budbeteende" (p. 5); transmission capacity; investments. No hydro re-optimisation and no new grid. The SE3 price is not modelled separately (SE3 only appears as one regime) | p. 5, 12, 27 |
| floor | the price may not go below 0. Output that would push it lower is **spill**: 1 300 MW spills 1.16 TWh of 4.6 in 2024 and 0.74 of 4.1 in 2025 (18–25 %) | p. 13, Tabell 2–3 |

**Key results** (Tabell 2–3, p. 16–17; €/MWh):

| scenario | 2024 arith | 2024 load-wt | 2025 arith | 2025 load-wt | load-wt % |
|---|---|---|---|---|---|
| reference | 49.7 | 54.5 | 60.5 | 65.2 | |
| +650 MW offshore | 47.7 | 52.5 | 58.3 | 62.8 | −3.7 / −3.7 |
| +1 300 MW offshore | 44.7 | 49.4 | 54.8 | 59.0 | −9.4 / −9.5 |
| repowering onshore | 48.6 | 53.3 | 58.8 | 63.2 | −2.2 / −3.1 |
| offshore 650 + onshore | 45.6 | 50.2 | 55.6 | 59.9 | −7.9 / −8.1 |

Other reported numbers:
- value factor of the added offshore wind: 80 / 84 % at 650 MW and 74 / 78 % at 1 300 MW
  (Tabell 5, p. 23);
- winter evenings (Dec–Feb, weekdays 17–21): 1 300 MW gives −8 % (2024) and −15 % (2025) (p. 19–20);
- SE4 "decouples" from the continent in 9–11 % of hours at 650 MW and 22–25 % at 1 300 MW (p. 22).

Key passages:
- Mechanism (p. 22): "Ett ökat utbud inom SE4 tas i första hand upp av exporten ... Prispåverkan
  uppstår därför främst genom att exporten oftare fyller utrymmet helt, varvid priskopplingen
  mot kontinenten bryts".
- Validity (p. 28): "endast är giltig så länge tillskottet kan anses vara måttligt i volym ...
  Tillförlitligheten blir alltså lägre ju större ökat utbud som undersöks, exempelvis för
  scenariot med dubbel Kriegers Flak".

**Small errors in the report** (none changes a conclusion):
- p. 4: "mer än de 2,2 och 2,4 öre/kWh som gäller för året" should say €/MWh. In öre the year
  figures are 2.2 / 2.6.
- Footnotes 15 and 16 are swapped. The Danish auction text cites the Vattenfall footnote.
- p. 19: 6.1 / 99 is 6.2 %, not 6.1 %.

## 2. Like-for-like run in our model

**Setup.** Scratch inputs only, nothing committed. Scripts:
`/tmp/claude-1000/-home-jake-Code-toy-windvotes/eff70ac6-27ca-481d-b5e0-24accc36d2bd/scratchpad/energiforsk/scripts/`.
- Model: `micro-euphemia-batch -j 6`, `ModelParams()` defaults, the same code as the page's
  `central_combined`.
- Period: 6 148 QH, 2026-10-12 to 12-14. The 32 QH of 11-06 without FB data are excluded, as
  on the page.
- **Added in SE4 only, nothing in SE3**, as Profu.
- Anchored change: model(case) − model(0).
- Profiles:
  - `dk2off`: observed DK2 offshore wind from `data/market/dk.pqt`, normalised by its window
    maximum (986 MW), so CF 0.435. This is Profu's method.
  - `se4off`: our own counted SE4 offshore parks, excluding Aurora, at the central ×1.171, so
    CF 0.497.
  - `flat`: a constant block, for scale.

| case | mean added MW | SE4 Δ €/MWh | SE4 Δ % (base 211.2) | load-wt Δ % | SE3 Δ €/MWh | value factor | added wind exported (ΔNP / added) | curtailed |
|---|---|---|---|---|---|---|---|---|
| dk2off 650 | 284 | −5.7 | **−2.7 %** | −2.5 % | −2.1 | 79 % | 96 % | 0 % |
| dk2off 1 300 | 567 | −11.6 | **−5.5 %** | −5.1 % | −4.6 | 76 % | 96 % | 0 % |
| dk2off 2 600 | 1 134 | −25.6 | −12.1 % | −11.3 % | −11.0 | 70 % | 95 % | 0 % |
| dk2off 3 900 | 1 701 | −40.3 | −19.1 % | −18.1 % | −19.1 | 62 % | 95 % | 0.2 % |
| dk2off 5 200 | 2 269 | −53.0 | −25.1 % | −24.0 % | −26.3 | 55 % | 91 % | 0.6 % |
| se4off 650 | 324 | −6.6 | −3.1 % | −2.9 % | −2.5 | 85 % | 96 % | 0 % |
| se4off 1 300 | 648 | −13.4 | −6.3 % | −5.9 % | −5.4 | 84 % | 96 % | 0 % |
| flat 650 | 650 | −11.6 | −5.5 % | −5.0 % | −4.7 | 100 % | 96 % | 0 % |
| flat 1 300 | 1 300 | −25.7 | −12.1 % | −11.2 % | −10.6 | 100 % | 96 % | 0 % |

All points lie inside 15C's validated range (SE4 ≤ 3.8 GW added). At 1 300 MW SE4 is near the
floor in 0.6 % of QHs. So these are the model's best-supported numbers, not the extrapolated
50–100 % slider region.

**Cross-checks.**
- Barsebäck (1 200 MW flat, −2 bid, `central_combined_barseback` pct 0) gives 211 → 188,
  −10.9 %. That is in line with flat 1 300 at −12.1 %.
- The old empirical page rule (β = 0.011, SE4 − min(spread⁺, β·MW)) on the same profiles gives
  −5.7 €/MWh (−2.7 %) at 1 300 MW, and −8.1 €/MWh at β 0.016. That is a regression in the same
  spirit as Profu's, and in €/MWh it lands right on their −5.0 to −6.2.

**Where the drop falls** (dk2off 1 300, by actual SE4 price): −47 % in QHs < 50 €/MWh, −34 % at
50–100, −19 % at 100–150, −9 % at 150–200, −3 % at 200–250, and under −2 % above 250. In the
hours where SE4 already sits at continental price levels, the effect is small. Profu say the
same (p. 18).
- SE4 "isolated" QHs (85 % of the window under FB) carry 93 % of the drop.
- Our window's weekday evenings 17–21 give −4.5 %. December gives −3.4 %.

## 3. Why the numbers differ, factor by factor

| factor | effect on the comparison | size |
|---|---|---|
| **capacity / parks** | Page 50 % ≈ 15 GW nameplate (9.2 SE3 + 5.9 SE4), against their 1.3 GW. The page's −49 % has nothing to do with 1.3 GW | ×11 capacity. At like capacity we get −5.5 % |
| **zone** | Theirs is SE4 only. On the page, SE3 parks make up most of the capacity, and they relieve the SE3→SE4 cut. Profu cannot see this channel: SE3 enters only as a regime, and no SE3 supply is added | Main driver of page-scale results. Not present at like-for-like |
| **price level / period** | Our window: SE4 211, SE3 139, SE2 45, DE 225 €/MWh (SE3 nuclear outages, 70 € SE4–SE3 spread). The same calendar window in 2024 / 2025: SE4 64 / 71, SE3 50 / 62 (`data/market-history`). A similar € drop is a third of the percentage at a 3–4× price. Our €/MWh is 2× theirs; our % is 0.6× theirs | Explains the whole gap in sign and size, by inspection |
| **annual vs Q4** | Full year includes summer (small effect) and Dec–Feb winter (big effect, −8 / −15 % on winter evenings). Q4 has higher CF: DK2 profile CF 0.435 in our window against their implied ≈ 0.36–0.40 annual. So per installed MW we add ~15 % more energy | ~+15 % on ours in €/MWh |
| **profile** | Our own offshore parks (central ×1.171) produce 14 % more than the DK2 fleet in the same QHs (CF 0.497 vs 0.435) and earn a better value factor (84 vs 76 %). At equal nameplate they give a 15 % bigger drop | +15 %. See section 4 |
| **load-weighted vs arithmetic** | Theirs: load-weighted headline. Ours: arithmetic. Load-weighting makes ours a bit smaller (−5.1 vs −5.5 %); for Profu the % is about the same | ≤ 0.5 pp |
| **model type** | Both are short-run, observed-period counterfactuals with water values, fuels and investment held fixed. **Neither re-optimises hydro or investment.** Neither is a long-run fundamental model, so the type difference is smaller than it looks | — |
| **network** | Ours: published JAO flow-based domain per QH, neighbours respond (assumed elasticities). Theirs: an NTC proxy from scheduled flows under FB, which the authors themselves call hard to interpret. Under FB, SE4 is priced apart from SE3 and from every continental neighbour in 85 % of our window's QHs (49–68 % in the same weeks of 2024 / 2025). So "coupled to the continent, flat curve" is a regime that the NTC proxy may assign too often | Direction for Profu unclear (below) |
| **low end / floor** | Theirs: floor at 0 with no export response once "isolated", so 18–25 % of the 1 300 MW output is spilled and many hours go to 0. Ours: −2 floor, but 96 % of added wind leaves as extra export (ΔNP) and nothing curtails at 1 300 MW. Data on this: 15B measured 72–82 % of extra SE4 wind leaving via NP | Makes Profu's % larger at low prices |
| **counterfactual design** | Both hold all other plants, grid and bidding fixed. Our draws are random subsets of real refused parks, while Profu use a generic block. For the comparison we used a generic block | — |

**Adversarial reading of Profu.**
- *More credible than ours:*
  - two full years, so seasons and weather years are covered;
  - empirical bid behaviour inside the observed range;
  - the low price level is more representative of a normal year;
  - they model a modest addition and say so;
  - a single, clear metric.
- *Weaker:*
  - The regime classifier rests on a percentile of scheduled flows, applied to a flow-based
    market from Oct 2024. Their "coupled" hours, which are flat and have little effect, are not
    tested against prices. In our 2024 / 2025 Q4 data, SE4 was ≥ 0.5 € below DK2 in 70–80 % of
    QHs, with a mean DK2−SE4 gap of 18–35 €/MWh.
  - The isolated regime has no export or SE3 response at the margin, hence 18–25 % spill.
  - It is hourly, and the identification problem is acknowledged (p. 28).
  - The SE3 price, and SE3 additions, are absent.
- Their result could be biased either way: too small where coupling is assumed wrongly, too large
  in decoupled low-price hours.

**Adversarial reading of ours.**
- *More credible:*
  - the real FB domain per QH, so SE3 and SE4 interact;
  - quarter-hourly;
  - the export response is explicit;
  - real refused parks with sited weather.
- *Weaker:*
  - one exceptional 9-week window;
  - neighbour elasticities are assumptions (×0.25–×4 band);
  - supply curves are revealed from one autumn;
  - the slider's upper half is far outside the validated range, which is not the case for this
    comparison;
  - the offshore production level is optimistic relative to DK2 observed.

## 4. Does their study point to an error or a missing effect in ours?

- **No error found.** Our model's mechanism matches theirs in the regime where both are valid:
  - value factor 76 vs 74–78 %;
  - the drop concentrated in mid / low-price hours;
  - most added energy exported.
  The €/MWh drop is 2× theirs. That is consistent with our higher prices and the steeper
  supply curve at high prices, which Profu also note for 2025 ("2025 hade fler timmar med högt
  pris, då utbudskurvan är brantare", p. 20).
- **Offshore production level.** At the same nameplate, our central offshore case (×1.171)
  yields 14 % more energy than the observed DK2 offshore fleet in the same QHs. The fleet is older
  and smaller; modern 15 MW turbines may justify part of the gap. This is already a production
  case choice, but it is worth one line in the uncertainties if the page is challenged.
- **Seasonality / period.** Profu show that the effect in % depends strongly on the year: 2025
  winter evenings were twice 2024's. The page already says that the autumn was exceptional
  ("Hösten"). Profu's numbers support that caveat with data: the same build would have lowered
  the price by 2–2.5 €/MWh (≈ 4 %) in 2024–2025.
- **Missing effect in both:** hydro re-optimisation and investment response. The page covers
  this in "Andra antaganden".

## 5. Suggested page text (optional)

A sentence for "Osäkerheter" or the method section (Swedish, user's call):

> Energiforsk/Profu har räknat på ett liknande sätt för 2024 och 2025: 1 300 MW ny havsvind i SE4
> hade sänkt årsmedelpriset där med drygt 9 procent, eller 5–6 €/MWh. Samma tillskott i vår
> modell sänker priset i SE4 i höstas med ungefär 12 €/MWh, eller 5–6 procent. Det är fler kronor
> men en mindre andel, eftersom elen i höstas var ungefär tre gånger så dyr. Sidans större
> sänkningar kommer av att långt fler parker, också i SE3, räknas med.

If it is used, it needs a `[[...]]` token or a data file for 11.6 €/MWh and −5.5 %; they are not in
the page data today. The source run is the scratch batch above. It would have to be added to
`tools/sim-mm` to be reproducible.

## Update 2026-12-18: on the page

At the user's request, the comparison is now in the method's "Osäkerheter" list as "Andra
beräkningar", after "Grannländerna". It is reproducible:
- sim-mm run `profu_se4_offshore` (`sim-mm points / run / compare`) writes
  `data/sim-mm/profu_se4_offshore.json`. The numbers match section 2: −11.6 €/MWh and −5.5 % at
  1 300 MW.
- Profu's figures are in `data/market/energiforsk_2026_1213.json`.
- The data path is `tools/sim-mm-site` (`site.json` `energiforsk`), then
  `tools/export-site-data` (`sim.json` `energiforsk`). The export and `check-numbers` guard the
  paragraph's words ("en mindre andel", "ungefär dubbelt", "tre till fyra gånger") against the
  data.

The copy uses no € figures, because the page's guardrails allow no EUR in reader copy. It gives
both sides as percentages.
