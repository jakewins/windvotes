# Step 13b: rough size of refused wind capacity that would have connected to SE3

Status: **author draft, adversarially reviewed** (agent "13b-author", 2026-12-16; review fixes applied, see `research/review-13b-se3-capacity.md`). This is a scoping estimate. It has no per-park TOMLs. Machine-readable rows: `data/se3-refused-rough.csv`. All sources were accessed 2026-12-16.

## Answer

Refused since 2014-01-01, using the same definition of "refused" as SE4 (TASK.md step 2). MW is the nameplate that would have been built (offshore: as applied, max). Estimates are marked.

| | low | central | high |
|---|---|---|---|
| **Onshore** (estimate: turbines × era rating) | 4.6 GW (≈1 050 turbines) | **7.3 GW** (≈1 410 turbines) | 11.0 GW (≈1 850 turbines) |
| **Offshore** (named projects) | 13.2 GW (8 projects) | **17.5 GW** (11 projects) | 25.3 GW (15 projects) |
| **Total** | **17.9 GW** | **24.7 GW** | **36.2 GW** |

By decision type (central; low–high in brackets):

| decided by | onshore | offshore | total |
|---|---|---|---|
| municipality (veto at any stage; incl. Långgrund, which the government refused because of the vetoes) | 5.3 GW (3.4–8.0) | 3.3 GW (2.2–4.6) | **8.6 GW** |
| county board (MPD) / court | 2.0 GW (1.3–3.0) | – | **2.0 GW** |
| government (all offshore ones on defence grounds; Galatea, high only, went to a competing project) | ≈0 (none found) | 14.2 GW (11.1–20.7) | **14.2 GW** |

**In one sentence:** the central SE3 figure (about 25 GW) is about 1.4 times the SE4 refused set (17.4 GW counted). Onshore SE3 is about 3.5 times SE4 onshore (7.3 vs 2.1 GW). Offshore is about the same size (17.5 vs 15.3 GW). Government defence refusals in the Baltic and Skagerrak make up the largest single block.

Not done here: TASK.md 13b also asks to apply the 13a β to this capacity. 13a is running in parallel, so that step is left to the lead once β_SE3 exists.

## Method

### Onshore: from published aggregates, calibrated on SE4

No onshore project list was built. Three published aggregates for elområde 3 (EO3) cover the period with little overlap between them:

| component | what | EO3 turbines | source and quote |
|---|---|---|---|
| A | Not-granted turbines in EO3 applications decided 2014–2025 (all reasons: veto, MPD/court refusals, also avvisningar, withdrawals and partial reductions) | 1 793 − 647 = **1 146** | Westander, *Statistik om landbaserad vindkraft 2014–2025* (Green Power Sweden, 2026-02-23), table 3.4: "Elområde 3 … 154 … 75 … 49% … 1793 … 647 … 36%". https://greenpowersweden.se/wp-content/uploads/2026/03/Tillstand-landbaserad-vindkraft-2014-2025-slutversion-2026-02-23.pdf (local copy `data/raw/westander/`) |
| B | Municipal vetoes 2021–2025 before an application was filed (samråd, före samråd) | 928 × 0.629 = **584** (estimate) | Westander, *Kommunala vetot landbaserad vindkraft 2021–2025* (2026-02-23), table p. 18: "EO3 18 65 83 EO3 127 928 1055" (Nej = 65 projects, 928 turbines, all phases). National phase split p. 6: 316 före samråd + 922 samråd + 730 ansökan of 1 968 turbines, so 1 238 / 1 968 = 0.629 pre-application. https://mb.cision.com/Public/155/4317738/84b17ae511624e72.pdf |
| C | Samråd projects 2014–2019 dropped because of an expected veto | 365 × 444/1 410 = **115** (estimate) | Chalmers/Westander, *Kommunala vetot – landbaserad vindkraft* (2023-10-11), p. 14: "minst 365 verk i 15 projekt i samråd under perioden 2014–2019" (national). EO3 share from p. 17: EO3 "444" of "1 410" veto turbines. https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf |

Notes on the components:
- **No EO3 phase split exists** in Westander's 2021–2025 report. B applies the national pre-application share (0.629) to EO3. This is an assumption. If EO3 had the national share of application-stage vetoes, A and B do not overlap.
- **2020 pre-application vetoes** are small nationally (Chalmers p. 15: "Under 2020 … 1 före samråd, 1 efter inlett samråd") and are left out.
- **2026 decisions** in Vindbrukskollen (VBK) mostly repeat 2025 vetoes (Skansen/Avesta, Trollugnsberget/Smedjebacken, Kungshult/Tranås). The one new item is Vindpark Ulricehamn (3 turbines, tillstyrkt 2025, MPD avslag 2026-06-29), which is negligible.

**Gross sum:** 1 146 + 584 + 115 = **1 845 turbines**.

**Calibration on SE4 (overlap rule "in spirit").** The aggregates count things the SE4 inventory excluded:
- partial reductions (17 % of not-granted turbines in the unambiguous SE3 rows of the Chalmers appendix),
- avvisningar and withdrawals with no veto source,
- height-increase change applications, and
- re-applications (VBK has SE3 pairs such as Hjärtsöla 2021/2024, Åmjölkesbo 2017/2025, Buråsen 2015 / Ed SV 2021, and Skansen veto 2021 / MPD 2026).

The same formula applied to SE4 gives:
- A = 663 − 216 = 447 (Westander table 3.4, "Elområde 4 … 663 … 216")
- B = 367 × 0.629 = 231 (veto report, "EO4 5 27 32 EO4 33 367 400")
- C = 365 × 170/1 410 = 44
- Total: **722 turbines**.

The reviewed SE4 inventory counts **411** onshore turbines (INDEX.md Totals, counted). Adding the ~140 turbines of Westander's 2021 SE4 vetoes that the index could not name (INDEX.md Known gaps #1) gives 551. So an inventory built under our rules keeps **0.57** (named only) to **0.76** (incl. the documented gap) of the aggregate. These ratios are used as the low and central multipliers. High = the unadjusted aggregate.

**MW per turbine (estimate, as in step 2b).** Era ratings follow the bands used in the SE4 TOMLs:
- ~3.0–3.6 MW for 2013–2015 applications,
- 4–4.5 MW for 180–200 m,
- 5.5–6.5 MW for 220–250 m,
- 6.5–7 MW for >250 m.

Applied here:
- **A:** 809 turbines from 2014–2022 (Chalmers EO3: "EO 3 127 1419 610 809") are split by the year mix of the SE3 rows in the Chalmers appendix: 52 % 2014–16 at 3.3 MW, 22 % 2017–19 at 4.2 MW, 26 % 2020–22 at 5.5 MW. The other 337 turbines (2023–2025) are at 6.5 MW. That gives 5 478 MW (4.78 MW per turbine).
- **B:** 6.26 MW (5.75 for 2021–22 and 6.75 for 2023–25, weighted by EO3 veto turbines per year: 342, 116, 37, 103, 330), which gives 3 652 MW.
- **C:** 3.5 MW, which gives 402 MW.
- **Gross:** 9 532 MW (5.17 MW per turbine).

For comparison, SE4 counted onshore is 2 069 MW over 411 turbines, or 5.03 MW per turbine (`data/vetoed-production-parks.csv`).

Range:
- low = gross × 0.569 × 0.85 (rating −15 %) = **4.6 GW**
- central = gross × 0.763 = **7.3 GW**
- high = gross × 1.15 = **11.0 GW**

Split by decision type: B and C are vetoes. For A, the veto share is 55 % for 2014–2022 (Chalmers EO3: 444 of 809). For 2023–2025 the national 47 % is used (Westander 2014–2025, reasons table: "Ingen kommunal tillstyrkan 118 48% 1 821 47%"). Weighted, A is 52.6 % veto. The rest of A is MPD/court refusals.

**Cross-check against VBK.** Of the VBK project areas with ELID = SE3 and a final avslag decided ≥ 2014 (MPD refusal not reversed, or court refusal after an MPD grant), there are 58 areas with 667 turbine positions, excluding 2 areas later built. That is consistent with A (1 146), which also includes application-stage vetoes, withdrawals and partial reductions that VBK does not show as avslag. VBK gives MW for only 289 of the 667 positions (960 MW).

### Offshore: named projects

Offshore refusals are few and large, so they are listed one by one (table below). Sources:
- regeringen.se: the status page https://www.regeringen.se/regeringens-politik/miljo-och-klimat/havsbaserad-vindkraft/ ("Uppdaterad 13 oktober 2026"), the 2024-11-04 decisions, the 2026-07-16 decisions (https://arkiv.regeringen.se/pressmeddelanden/2026/07/nya-beslut-om-havsbaserad-vindkraft/) and the Långgrund and Galatea-Galene decisions.
- Westander, *Kommunala vetot i sjöterritoriet 2019–2025* (https://mb.cision.com/Public/155/4317738/b8be4563116db850.pdf), for territorial-sea vetoes. It gives turbines per kommun but no project names, and it says: "Eftersom det för vissa projekt inte går att säga var elen skulle anslutas har vi inte delat upp statistiken per elområde."
- Developer pages and Espoo documents for MW.

Every refusal decision of 2024-11-04 and 2026-07-16 that we read says the same thing: "Försvarsmakten bedömer att vindkraftsparken kommer i konflikt med riksintresse för totalförsvaret" (2024). The 2026 text reads "… under de förutsättningar som råder i dag inte kan tillåtas".

Overlap rule (TASK.md), applied in spirit:
- **Najaderna and Olof Skötkonung overlap.** One is counted: the smaller, Olof Skötkonung 1 400–1 625 MW. High swaps in Najaderna (1 700). Source (re-fetched in review): Najaderna MKB (2023-12-15), "Olof Skötkonung har inkluderats eftersom det delvis överlappar med Najaderna vindkraftpark". (The draft cited a Sylen MKB quote via a subagent with no URL; it was replaced.)
- **Skidbladner and Erik Segersäll** both lie by Gotska Sandön (20 km N, and ~30 km away). Whether they overlap is not verified. Low counts only the smaller (Erik Segersäll). Central and high count both.
- **Västvind:** Poseidon, granted 2024-11-04, overlaps it: the Västvind MKB says Poseidon Syd "Ligger i sin helhet inom Västvind vindkraftpark" (Västvind is 130 km²). That part of the site is not lost. Low excludes Västvind; central counts the remainder, about 700 MW (1 000 minus Poseidon Syd, ~285 MW per GEM, secondary; estimate, review 13b); high counts 1 000.
- **Galatea:** the site was given to Kattegatt Syd (granted), so it is not lost. High only.
- **Långgrund's territorial vetoes** (Trosa 63, Oxelösund 58, Norrköping 23, Nyköping 19) and **Öckerö's veto** (14, part of Västvind) are the same projects as the government refusals. They are counted once.

## Largest items

Offshore dominates. Onshore items are shown only to illustrate component A; they are not added separately. "Zone basis" explains why we think SE3. Where no source states a grid point, the basis is geography: the coast is SE3 and no other zone is reachable.

| # | name | kind | zone basis | MW (central) | decision | date | source + quote |
|---|---|---|---|---|---|---|---|
| 1 | Mareld (Freja Offshore) | offshore, floating, EEZ | Skagerrak ~40 km W of Lysekil/Orust; west-coast landfall is SE3 | 2 500 | government, defence | 2026-07-16 | Länsstyrelsen V. Götaland, förslag till beslut: "Den totala installerade effekten beräknas uppgå till cirka 2 500 MW" https://www.lansstyrelsen.se/download/18.17c5f1d19e49ebfbb698ea/1779440127480/L%C3%A4nsstyrelsens%20f%C3%B6rslag%20till%20beslut%20f%C3%B6r%20Mareld.pdf |
| 2 | Dyning (Freja Offshore) | offshore, EEZ | ~45 km SE of Oxelösund; no grid point named | 2 500 | government, defence | 2024-11-04 | Freja Offshore 2023-10-31: "up-to 2.5 GW Dyning floating offshore wind farm" https://www.mynewsdesk.com/se/freja-offshore-ab/pressreleases/freja-offshore-applies-for-2-dot-5-gw-offshore-wind-permit-on-swedens-east-coast-3282836 |
| 3 | Skidbladner (Eolus) | offshore, EEZ | ~100 km SE of Stockholm, 20 km N of Gotska Sandön | 2 200 | government, defence | 2024-11-04 | Eolus 2024-07-01: "Planned installed capacity: 2.2 GW", "max 147" https://www.eolus.com/en/?p=56055 |
| 4 | Baltic Offshore Delta North (Statkraft) | offshore, EEZ | ~55 km E of Sandhamn (Stockholm) | 2 100 | government, defence | 2024-11-04 | Zephyr Espoo doc 2026-02-16: "Estimated total installed power Approx. 2100 MW"; "submitted by Statkraft to the Swedish Government on 18 October 2024 and was denied shortly thereafter, on 4 November" https://www.ymparisto.fi/sites/default/files/documents/Espoo_ENG_Consultation_20260216_0_0_0.pdf |
| 5 | Långgrund (Svea Vind Offshore) | offshore, territorial sea | off Trosa/Nyköping/Oxelösund/Norrköping | 2 000 (estimate; 1 395–2 505) | government, after 4 municipal vetoes | 2024-03-21 | Svea Vind: "Antal vindturbiner: max 167", "12,5 TWh" https://www.sveavindoffshore.se/langgrund; regeringen.se status page: "Långgrund (inom territorialhavet) 2024-03-21 Avslag"; SVT 2023-10-17: "Norrköping, Nyköping, Oxelösund och Trosa kommun tänker säga nej" |
| 6 | Olof Skötkonung (Deep Wind Offshore) | offshore, EEZ | Finngrundet, NE of Gävleborg/Uppsala; Svk investigation areas Tierp/Söderhamn | 1 625 (1 400–1 625) | government, defence | 2026-07-16 | teknisk beskrivning: "Tillstånd söks för upp till 70 vindkraftverk… cirka 1400-1625 MW" |
| 7 | Erik Segersäll (Deep Wind Offshore) | offshore, floating, EEZ | ~74 km E of Nynäshamn, >40 km from the Stockholm archipelago | 1 500 (secondary source) | government, defence | 2024-11-04 | Enerdata 2024-05-30: "The 1.5 GW capacity represents the first phase of the project" https://www.enerdata.net/publications/daily-energy-news/deep-wind-offshore-applies-15-gw-floating-wind-project-sweden.html |
| 8 | Pleione (OX2/Ingka) | offshore, EEZ | ~37 km E of Gotland; "kunna anslutas till Gotland eller Sveriges fastland" (both SE3) | 1 050 | government, defence | 2024-11-04 | OX2 MKB 2024-06-12: "Uppskattad total installerad effekt 1,05 GW" https://ox2.com/files//miljokonsekvensbeskrivning_energipark_pleione.pdf |
| 9 | Västvind (Eolus) | offshore, EEZ + territorial | 20 km NW of Göteborg; MKB: "en nordlig utredningskorridor med anslutningspunkt på Tjörn och en sydlig utredningskorridor med anslutningspunkt på Hisingen" (both SE3) | 700 (estimate; 0–1 000; Poseidon Syd lies inside it) | government, defence (Öckerö also vetoed its part) | 2026-07-16 | MKB: "maximalt 50 vindkraftverk… maximal installerad effekt på cirka 1000 MW" https://sgavmst.dk/media/55ingrno/c-miljoekonsekvensbeskrivning_id15417_9478551_1_1.pdf |
| 10 | Simpevarp havsvindpark (Cloudberry/Svea Vind) | offshore, territorial | connection Ekhyddan or Simpevarp (SE3; INDEX.md: Ekhyddan–Nybro crosses snitt 4) | 800 | municipal (Oskarshamn 95, Borgholm 3 turbines) | 2023-05 | Cloudberry: "800 MW", "Max 98 verk" https://www.cloudberry.no/sv/project/simpevarp-havsvindpark; Borgholm KSAU 2023-05-30: "vi avstyrker nya vindkraftsetableringar på kommunen västra kuststräcka, både till havs och på land" |
| 11 | Vindpark Vänerhavet (Cloudberry) | lake Vänern | Mariestad; SE3 | 500 (estimate; 500–1 000) | municipal, before samråd | 2024-04 | Cloudberry: "Runt 500 - 1000 MW" https://www.cloudberry.no/sv/project/vanern; Westander sjöterritoriet: "Mariestad 1 (67)" |
| h1 | Gävle Öst Havsvindpark | offshore, EEZ | **zone unknown, leans SE2**: "about 80 km east of Söderhamn and about 65 km from the Swedish island of Agö outside Hudiksvall", i.e. further north than Sylen, which is excluded as SE2; named for Gävle | high only: 4 860 | government, defence | 2026-07-16 | Finnish Espoo response 2024-05-23: "a maximum of 324 wind turbines with a maximum effect of approx. 4,860 megawatts (MW)" |
| h2 | Najaderna (Eolus) | offshore | Tierp coast (SE3) | high only: 1 700 (overlaps #6) | government, defence | 2026-07-16 | Eolus MKB: "maximalt 67 vindkraftverk… installerad effekt på cirka 1 700 MW" |
| h3 | Galatea (OX2) | offshore, EEZ Kattegat | "anslutning … i närheten av kärnkraftverket Ringhals" (SE3) | high only: ~1 300 (derived 1 700 − 400) | government: site given to Kattegatt Syd; FM also avstyrkte | 2023-05-15 | regeringsbeslut KN2023/01077: "uppskattad maxeffekt om cirka 1700 megawatt … upp till 80 vindkraftverk förläggs i delområdet Galatea"; "Ansökan bör därför avslås i den del som avser Galatea" |
| h4 | Gävle territorial-sea veto (project not identified) | offshore | Gävle (VBK: split SE2/SE3) | high only: 260 (estimate: 26 × 10 MW) | municipal | 2019–2025 | Westander sjöterritoriet: "Gävle 1 (26)" |
| o1 | Lunnekullen (Karlsborg/Tibro) | onshore | VBK ELID SE3 (TIO815, TIO724) | 195 (VBK: 27 × 3 + 38 × 3 MW) | MPD avslag | 2014-04-30 | VBK export, ANS_UTFALL "Avslag"; Chalmers appendix: "Lunnekullen 2014 65 65" |
| o2 | Galmsjömyran (Sandviken) | onshore | VBK SE3 (TIO791) | ~250 (estimate: 36 × 7 MW) | MPD avslag, under appeal | 2025-06-05 | VBK: status "Överklagad", ANS_UTFALL "Avslag" |
| o3 | Hälsingeskogen (Ovanåker) | onshore | VBK SE3 (TIO773) | ~220 (estimate: 40 × 5.5 MW) | court, after MPD grant | 2022-07-05 | VBK: ANS_UTFALL "Bifall", OVERKL_UTF "Avslag" |
| o4 | Tribbhult (Västervik) | onshore | VBK SE3 (TIO235) | ~200 (estimate: 34 × 6 MW) | court, after MPD grant | 2023-08-11 | VBK: OVERKL_UTF "Avslag" |
| o5 | Trysslinge (Degerfors/Laxå) | onshore | Örebro län, SE3 | ~155 (estimate: 47 × 3.3 MW) | municipal veto | 2015 | Chalmers appendix: "Trysslinge 2015 47 47 47" |
| o6 | Skansen (Avesta) | onshore | VBK SE3 (TIO221) | ~160 (estimate: 26 × 6 MW) | municipal veto 2021; MPD avslag 2026 | 2021 / 2026-02-12 | Chalmers appendix: "Skansen 2021 26 26 26" |
| o7 | Boarp och Stigared (Ulricehamn) | onshore | VBK SE3 (TIO1099) | 105 (VBK) | municipal veto, MPD avslag | 2019-01-11 | VBK PLAN_EFFEKT 25 × 4.2 MW; Chalmers: "Boarp 2019 25 25 25" |

VBK export: https://ext-dokument.lansstyrelsen.se/gemensamt/geodata/ShapeExport/ext_foms_val.VBK_miljotillstand_projektomrade.zip (local copy `data/raw/vindbrukskollen/`, read 2026-12-16).

## How SE3 membership was decided

- **Onshore:**
  - Westander assigns each project to an elområde. The A and B totals use Westander's own EO3 numbers, so we did not place each project ourselves.
  - For the VBK cross-check and the named onshore items we used VBK's `ELID` per project area, the same basis as INDEX.md.
  - VBK kommun-level picture in the border län:
    - **Värmland:** all SE3.
    - **Dalarna:** SE3 except Orsa (SE2) and part of Rättvik.
    - **Gävleborg:** mostly SE2. Bollnäs, Hudiksvall, Ljusdal, Nordanstig, Ockelbo and Söderhamn are SE2. Hofors and Sandviken are SE3. Gävle and Ovanåker are split.
    - **SE4 side:** INDEX.md's split kommuner Hultsfred, Oskarshamn, Gislaved, Gnosjö, Sävsjö and Vetlanda are split per project. Varberg and Kungsbacka are SE3. Halland south of Varberg, Kronoberg, Skåne and Blekinge are SE4.
- **Offshore:**
  - **Stated grid point**, where there is one:
    - Västvind: Tjörn or Hisingen (MKB corridors).
    - Simpevarp: Ekhyddan or Simpevarp, SE3 per INDEX.md's Svk source.
    - Galatea: Ringhals.
    - Pleione: Gotland or mainland, both SE3.
  - **Otherwise the coast faced:**
    - Stockholm/Sörmland/Östergötland/Gotland waters, Uppland/Tierp, the west coast and Vänern are SE3.
    - The Bothnian Sea off Söderhamn, Hudiksvall and Sundsvall is SE2.
  - **Excluded as SE2-coast**, all refused 2026-07-16 and none with a stated grid point:
    - Bothnia Offshore Lambda North (≤1 580 MW, "cirka fem mil öster om Hudiksvall")
    - Bothnia Offshore Sigma (3 700 MW)
    - Eystrasalt (3 900 MW)
    - Sylen (8 675 MW, "ca 59 km från Söderhamn")
    - Gretas Klackar 1 (Hudiksvall territorial sea, landfalls Iggesund/Näsudden)
  - **Polargrund (Kalix)** is SE1.
  - Westander's Hudiksvall (103) and Söderhamn (38) territorial-sea vetoes are SE2 by VBK kommun. Robertsfors and Piteå are SE1/SE2.
  - Lambda North's MKB says it "kan anslutas till elområdena 1, 2 och 3". If any of these had been routed to SE3 it would add GWs. This is the main upside risk not in "high".
- **Kept in SE4, not added here** (zone-ambiguous, already counted in `data/wind-parks/`):
  - Aurora (5.5 GW; Espoo names Nybro SE4, or Ekhyddan/Gotland SE3)
  - Stora Middelgrund (0.9 GW; Halmstad coast vs Ringhals)

  Moving them would shift up to 6.4 GW from SE4 to SE3.

## Comparison with the SE4 refused set

| | SE4 (counted, `data/vetoed-production-parks.csv`) | SE3 central (this note) |
|---|---|---|
| onshore | 2 069 MW, 43 sites, 411 turbines (inventory, per-park TOMLs) | 7 300 MW, ≈1 410 turbines (aggregate × SE4 calibration) |
| offshore | 15 315 MW, 10 sites | 17 475 MW, 11 projects |
| total | 17.4 GW | 24.7 GW (17.9–36.2) |

Why SE3 onshore is larger:
- Westander's 2021–2025 veto table has 928 vetoed turbines in EO3 against 367 in EO4.
- Over 2014–2025, 1 146 not-granted turbines in EO3 applications against 447 in EO4.

SE3 offshore is similar in size to SE4, but its refusals are more recent: 5 of the 11 central projects were refused on 2026-07-16. They are also more often floating projects (Mareld, Dyning, Erik Segersäll).

The SE3 market is much bigger than SE4, so the same MW should move SE3 prices less. Whether it does is a 13a question; no SE3 load figure is used here.

## Open issues and weak points

1. **The onshore figure is an aggregate, not an inventory.** The 0.57–0.76 calibration rests on one zone (SE4) and on a 2021 gap estimate (~140 turbines) that INDEX.md itself could not resolve.
2. **The EO3 phase split is assumed national** (0.629 pre-application). If EO3 vetoes were mostly at application stage, B overlaps A and the central onshore figure falls by up to ~2.8 GW. If they were mostly earlier, it rises a little.
3. **Westander's "not granted" (A)** includes avvisningar and company withdrawals with no stated reason. Under our rules these are not refusals. They are handled only through the SE4 calibration.
4. **MW ratings are era guesses** (step-2b bands). They cover ±15 % in low/high, not a systematic bias.
5. **Offshore MW figures that need a primary source or a human browser check:**
   - Erik Segersäll's 1.5 GW is secondary (Enerdata). offshorewind.biz returned 429.
   - Långgrund has no primary MW. The 2 000 MW is our estimate (167 × ~12 MW); range 1 395 (GlobalData) to 2 505 (167 × 15 MW, review 13b).
   - Vänerhavet's 67 turbines come only from Westander. Mariestadstidningen (2024-04-18) returned 403.
   - Oskarshamn's Simpevarp no is documented only as party positions. No KF decision was found.
   - The Gävle 26-turbine territorial veto is not identified. Arbetarbladet and GD returned 403.
   - Pleione planned part of its output for hydrogen.
6. **Gävle Öst (4.86 GW)** is the largest zone-unknown item. It is in high only. By the geography rule used for Sylen (59 km from Söderhamn, excluded) it leans SE2, so even "high" is generous here.
7. **Unverified overlaps:** Erik Segersäll vs Skidbladner. Both lie just north of Gotska Sandön (Skidbladner 1 423 km² bordering the Gotska Sandön–Salvorev Natura area; Erik Segersäll 1 098 km², 28–32 km N of the island), and the Pleione MKB puts them at 110 km N and 112 km N of Pleione, so they are at least adjacent; coordinates were not compared. Dyning (EEZ, ~45 km SE of Oxelösund) and Långgrund (territorial sea, 16–24 km off the coast) cannot overlap much, since one is EEZ and the other territorial (review 13b).
8. **Pre-2019 territorial-sea or lake vetoes** in SE3 are not covered: the Westander sea report starts in 2019. Onshore 2014–2019 early-stage vetoes are covered only by the apportioned C.
9. **Several offshore quotes were collected by a research subagent**, and the author did not re-fetch them: Mareld, Najaderna, Olof Skötkonung, Gävle Öst, Galatea, Simpevarp, Vänerhavet and Långgrund (SVT). The author did re-fetch Dyning, Skidbladner, Delta North, Långgrund (Svea Vind page), and the regeringen.se status page and decision PDFs.
10. **Defence refusals as "lost capacity":** 14.2 GW of the central figure was refused by the government on defence grounds, many of them in 2024–2026. None could have been built by Q4 2026. The same caveat applies to SE4.

What a full inventory would need:
- Per-project lists from Westander. Their EO3 project names for 2021–2025 are not published, so ask Westander or Green Power Sweden.
- A VBK pass over all EO3 areas with avslag or "inte aktuellt", with veto sources.
- The Chalmers appendix rows for EO3 (about 120 rows, already parsed in the author's scratch work).
- Espoo coordinates for every offshore project, to settle overlaps.
- A grid-point check for the Bothnian Sea projects.
- About 150–200 TOMLs in total, against 61 for SE4.
