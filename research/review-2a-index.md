# Review of step 2a: index of refused SE4 wind projects

Reviewer: agent "2a-review", 2026-12-13. This review covers `data/wind-parks/INDEX.md` as written by "2a-index" (68 rows), the generator `lead_index.py`, and the raw sources in `data/raw/{vindbrukskollen,westander,chalmers,naturvardsverket}/`. The fixes listed here have been applied to INDEX.md (see its "Review changes" section).

## Verdict

**OK with caveats, after the fixes.** The draft was carefully built and well sourced, and the totals arithmetic was correct. It had four kinds of error:
1. Built capacity counted as lost. Two "refused" rows are height increases on parks that now stand.
2. Procedural dismissals counted as refusals.
3. One duplicate application.
4. Several offshore attributions that were wrong or overstated.

None of the four flatters the "refused" number downward: each one inflated it. The 2021 gap against Westander is still open, and it biases the index *down*, which is conservative for the site's argument.

Corrected index:

| | Rows | Counted sites | Turbines (counted) |
|---|---|---|---|
| Onshore | 46 | 43 | 411 |
| Offshore | 15 | 10 | 1 534 |

Counted offshore capacity is **15.1 GW**. It is **9.6 GW without Aurora** and **8.7 GW without Aurora and Stora Middelgrund**.

## Method

- **VBK.** I queried the Vindbrukskollen geopackage (`omr/*.gpkg`) for all 35 TIO IDs cited. I also ran an independent sweep for every SE4 area with status avslag or återkallad and any activity date from 2014 on: 73 areas, each compared against the index.
- **Other raw sources.** I converted the Chalmers 2023 and 2026 appendices, the Darpö case list and five Westander reports to text and cross-read them.
- **URL check.** All 48 URLs in the index were fetched. 46 returned HTTP 200. eolus.com and enbw.se are outside the sandbox allowlist and were not fetched. barometern.se, smalanningen.se, smp.se and kristianstadsbladet.se return paywall shells, so they need a human browser check. The others were read.
- **Spot checks.** I checked these rows against their primary source text: Tönshult, Holm, Aspeland, Gräsgärde, Trolleholm (Eslöv KF protocol), Uråsa/Karsamåla (SR), Liasjön (Osby), Skäckarp/Trollestorp (SVT), Kärnebo, Hömossen, Asmoarp, Hyllstorp, Rosendal, Ellanda, Lenhovda, Lilla Götestorp, Skäftesfall, Kånna, Ljunga, Simmarp, Mortorp, Kronobäck, Bostorp, Vraneke, Blötskog, Mörtelek, Gränö, Hånger, Bräkne-Hoby, Taggen, Sjollen, the 2024 offshore batch and Stora Middelgrund. That is more than 30 rows.
- **Delegated research.** Two sub-agents did web research:
  - the missing 2021 vetoes
  - offshore location, grid, overlap and finality, using the 13 regeringsbeslut of 2024-11-04 (parsed), Espoo notifications, application maps and SWEREF→WGS84 conversion of corner points.

## Findings

Severity: **B** = blocking, **S** = should-fix, **N** = nit. All are resolved in INDEX.md unless marked open.

### Wrongly included rows

1. **B: `horshaga-boestad-2019` (11) and `almedal-goljhult` (9) are height increases on parks that now exist.**
   - The Chalmers rows are 11/11 and 9/9 "not granted due to veto". Those counts equal the turbine counts in the original permits (Horshaga 12 applied / 11 granted in 2016; Älmedal/Göljhult 12 / 9 in 2015–18).
   - Both parks are built: VBK TIO777 Horshaga has 11 turbines, built 2025-10; TIO1139 Älmedal has 9, built 2025-09.
   - SMP 2021 headlines ("Stena ville bygga högre vindkraftverk: Kommunstyrelsen säger nej") show that Uppvidinge refused the 200 → 220 m change applications. The draft listed that very case as "excluded", so it counted the same turbines twice over: as excluded and as included.
   - Evidence: VBK export; Chalmers 537949 appendix p. 57; https://www.smp.se/uppvidinge/stena-ville-bygga-hogre-vindkraftverk-kommunstyrelsen-sager-nej-vi-vill-forst-se-effekten-av-det-som-redan-ar-paborjat-b393bae0/ (paywalled, snippet only).
   - **Removed.**
2. **S: Ellanda, Lenhovda, Lilla Götestorp and Skäftesfall (21 turbines) were *avvisade*, not *avslagna*.**
   - The Darpö list says:
     - Ellanda: "avvisas, samråd inte genomförts med försvaret"
     - Lenhovda: "avvisas mht otillräcklig MKB"
     - Lilla Götestorp: "avvisas pga dåligt underlag"
     - Skäftesfall: "avvisning pga MKB inte godkänd"
   - In each case the MMD upheld the dismissal. These are developer failures, not a public body saying no.
   - The draft also attributed Lenhovda to "court" when it was an MPD dismissal.
   - Evidence: https://www.naturvardsverket.se/contentassets/3cfac512e28b4aa8b1e75c33781db056/arendelista-vindkraft.pdf (pp. 19–20, 40).
   - **Moved to a new excluded list.**
3. **S: Stora Vädern is SE3 in VBK** (TIO1148, ELID = SE3, "20 km väster om Oskarshamn"). The draft kept it only because Westander's 2024 total "reconciles". That reconciliation is not unique: Kärnebo was 7 turbines applied and 5 at withdrawal, and Stora Moshult (2) is also a 2024 kommun no. **Moved to uncertain.**
4. **S: `herrakra-vraneke` duplicates `bostorp-2017`.**
   - Darpö: "Vraneke 1:9 (Herråkra) … Uppvidinge Energi, 20 verk om max 200m (identiskt med beslutet ovan)".
   - VBK splits the one 20-turbine layout into Bostorp (13) and Vraneke & Bihult (7).
   - Counting both adds 8 phantom turbines.
   - **Same site_group; Vraneke not counted.**
   - `bostorp-2025` (same VBK area) is a re-application and goes in the same group, also not counted.
   - Herråkra Hult (Kraftö, TIO821, 17 positions, avslag 2017-03-10) is a separate VBK area, but there is no Chalmers or Darpö record of it. Still not added (open).
5. **S: `stora-moshult-2015` and `stora-moshult` are the same site** (VBK TIO707). Grouped; the 2024 row (court) is counted.
6. **S: `blekinge-offshore-2024` was not vetoed as a project.**
   - Westander's sea report has Karlshamn veto 1 (7 turbines) and Sölvesborg tillstyrkan 1 (70).
   - The 2025 withdrawal (MMD Växjö M 1133-24, 2025-03-05) cited Försvarsmakten.
   - Evidence: `data/raw/westander/cision_4317738_b8be4563116db850.pdf` p. 9.
   - **Refuser changed.** It is the same site as the 2016 government refusal, so it is not counted.
7. **S: Taggen.** The refusing kommuner were Kristianstad and Sölvesborg, not the Försvarsmakten. SVT 2019-03-12: "Kristianstads kommun har redan sagt nej. Nu var det Sölvesborgs tur". The project was an amendment (fewer, 220 m turbines) to an unbuilt 2011 permit (83 turbines, ≤300 MW). MÖD quashed the MMD approval of the amendment on 2017-11-17 (M 8189-16). Kept: the park was never built and the kommun no ended it. Note that this is a different situation from the onshore height increases. Evidence: https://www.svt.se/nyheter/lokalt/blekinge/solvesborg-sager-nej-till-vindkraftparken-taggen
8. **S: Liasjön, Trolleholm and Sjollen are weaker refusals than the table implied.**
   - **Liasjön.** Osby: "Eurowind Energy kommer därför tillfälligt dra tillbaka ansökan", before the KS/KF vote. VBK still shows "inlämnad". Westander counts it as a veto.
   - **Trolleholm.** Eslöv KF on 2021-01-25 "avstyrks", but only 5 of the 10 turbines are in Eslöv. EnBW still filed samråd on 2022-06-16 (VBK). Svalöv's position was not found.
   - **Sjollen.** Kävlinge KS (2021-09-22) took a general negative position; Eolus "paused".
   - All three are kept, with refusal confidence set to medium.
   - Evidence: https://www.osby.se/nyheter/nyheter-2025/2025/2025-02-26-ansokan-om-vindkraftspark-pausad.html, https://eslov.se/wp-content/uploads/protokoll-kf-2021-01-25-2.pdf (§6), https://www.mynewsdesk.com/se/kavlinge/pressreleases/kaevlinge-kommun-staeller-sig-negativ-till-vindkraft-i-oeresund-3130526
9. **S: Asmoarp turbine count.** Darpö: "20vk, reviderat till 12vk/150m" before the MPD decision. 20 → 12.
10. **N: Skögle/Björkåkra/Åseda/Sjömåla (9).** The refuser and decision type are unknown. It appears only as a Chalmers row; it is not in VBK or Darpö. Kept, with refusal confidence low (open).
11. **N: smaller corrections.**
    - Mörtelek: MPD 2016-04-05, so year 2016, not 2017.
    - Karsamåla: the MMD upheld the refusal on 2022-05-20.
    - Kärnebo: 7 applied, then 2 withdrawn.
    - Bostorp 2017: the applicant per Darpö is Uppvidinge Energi.
    - Holm/Tönshult 1:5: Dagens Hultsfred says "ett vindkraftverk"; Chalmers says 2 (left at 2).
    - Ulatofta (1 turbine): VBK names "Hörby" as the operator, so this was probably a bygglov case. The refuser is still unknown (open).
12. **Checked and OK:**
    - Hyllstorp: MPD granted 2016-09-01; MÖD refused 2017-11-06 (M 3892-17), so "court" is right.
    - Rosendal: MPD avslag 2017; appeal avslag (VBK 2018-12-05).
    - Kånna, Ljunga, Simmarp, Mortorp, Gränö, Blötskog: avslag because of the veto (Darpö).
    - Kronobäck: MPD 2016-11-01 and MMD 2016-12-19, both on bats.
    - Hånger: MPD avslag on bats, not appealed.
    - Gräsgärde: MMD avslag 2022 (Dagens Kalmar).
    - Tönshult: KF no (SVT, SR 2021-09-27).
    - Aspeland: KS 6–5 no, KF 2023-02 (Dagens Hultsfred).
    - Berg: MÖD 2018-03-22.
    - Stora Moshult: kommun Nej 2024-04 (Chalmers 2026, App. 3); MPD bifall 2020, appeal avslag 2024.
    - Falkenbergsmotet: MPD avslag 2025-07-03.
    - All the onshore SE4 ELIDs match VBK.

### Offshore: location, zone, overlap and finality

| Project | Location (centroid) | Zone basis | Decision | Final? | Verdict |
|---|---|---|---|---|---|
| Triton | 55.14N 13.75E, 22 km off Skåne | Espoo: grid at Ystad/Trelleborg/Svedala/Kävlinge or Barsebäck → SE4 | Govt (Kristersson) 2024-11-04, defence | HFD 576-25 upheld it 2026-10-29 (per hurbra.se; the HFD PDF was not retrieved) | OK |
| Skåne HVP | 55.11N 13.73E | Svk "inte tilldelat någon anslutningspunkt"; Skåne coast → SE4 | same | no rättsprövning found | OK |
| Arkona | 55.10N 13.56E | Skåne coast → SE4 | same | none found | OK |
| Neptunus | 55.61N 16.31E | Espoo map shows only Nybro/Hemsjö/Karlshamn/Hurva → SE4 | same | none found | confidence medium → high |
| Cirrus | ~55.75N 16.35E (from map) | "connection … in the bidding area SE4" | same; applicant Passad Green Energy AB | none found | OK |
| Baltic Offshore Beta | ~60 km SE of Karlskrona; no coordinates | "needed in SE4"; Karlshamn land deal | same (decision II:3 confirmed in the batch) | none found | OK; 3 340 MW is from the 2021 consultation |
| Södra Victoria | ~55.75N 17.2E, Södra Midsjöbanken | cable to "stamnätsanslutning mellan Hemsjö och Nybro" → SE4 | same | none found | OK; lon corrected |
| Aurora | 56.67N 17.64E, "drygt 30 km öster om Öland … 20 km sydväst om Gotlands södra spets" | Espoo: Nybro (SE4) *or* Ekhyddan (SE3); the later AUR Nät consultation names a point between Emmaboda and Nybro → SE4 likely | same | none found | **S:** confidence low → medium; it is east of Öland, not south of Gotland |
| Stora Middelgrund | 56.65N 12.05E, 42 km off Halmstad | MKB: "dialog med SvK om anslutningspunkt", cites the Ringhals grid (SE3). **No source for Kårarp.** Halmstad coast (Breared) is SE4 | Govt (Kristersson) 2023-07-27, **nature/shipping, not defence**; refused an *amendment* of the 2008 permit (108 turbines / 864 MW), which lapses | no HFD case found | **S:** confidence high → medium |
| Blekinge Offshore 2016 | 55.96N 15.02E, near Hanö | Sternö/Karlshamn → SE4 | Govt (Löfven I) 2016-12-20 | final | OK |
| Blekinge Offshore 2024 | same site | SE4 | withdrawn 2025-03-05 (Försvarsmakten); Karlshamn vetoed 7 of 70 | final | see finding 6 |
| Taggen | ~11 km SE of Åhus | Hanöbukten → SE4 | Kristianstad + Sölvesborg veto 2019 | dead | see finding 7 |
| Sydkustens vind | 8–15 km off Skurup/Trelleborg | SE4 | Skurup (24) and Trelleborg (9) vetoed; at MMD 2023; later withdrawn | final | OK |
| Valgrundet | Öresund off Landskrona | SE4 | Landskrona no at samråd (Westander: 15) | final | OK; the veto was at samråd, so it is in scope |
| Sjollen | Öresund, Kävlinge/Malmö | SE4 | Kävlinge KS negative 2021-09-22 (Westander: 15) | paused | refusal medium |

Other refused offshore projects checked:
- **SE3, correctly excluded:** Dyning, Delta North, Pleione, Erik Segersäll, Skidbladner, and all of the 2026-07-16 batch.
- **Galatea:** refused 2023-05-15, 24 km W of Falkenberg, grid near Ringhals, so SE3. Now listed as excluded.
- **Kriegers Flak:** granted 2022.

Evidence:
- https://arkiv.regeringen.se/pressmeddelanden/2024/11/avslag-pa-13-havsbaserade-vindkraftparker-i-ostersjon/ (and its 13 decision PDFs)
- https://www.regeringen.se/pressmeddelanden/2023/07/den-havsbaserade-vindkraftparken-stora-middelgrund-far-inte-tillstand/
- https://sgavmst.dk/media/wjwpqij3/havvindmoelleprojekt-miljoekonsekvensbeskrivning.pdf (Stora Middelgrund MKB)
- https://sgavmst.dk/media/sfihuyqf/underraettelse-enl-esbo-konventionen-aurora-211102-svenska.pdf
- https://sgavmst.dk/media/nwwdwxdl/esbokonventionen-underraettelse-vindpark-triton.pdf
- https://sgavmst.dk/media/pychlmju/neptunus-esbo-230609-final-version-en.pdf
- https://www.uvp-portal.de/sites/default/files/2023-06/230517%20Consultation%20document%20OWF%20Cirrus%202023-04-03.pdf
- https://projects.eolus.com/wp-content/uploads/sites/2/2023/10/211210-Samradsunderlag-Arkona_rev1.pdf
- https://www.domstol.se/globalassets/filer/domstol/markochmiljooverdomstolen/avgoranden/2017/m-8189-16.pdf
- https://www.regeringen.se/contentassets/133d5d2c84504300bdf2fc7ec7a5642a/regeringsbeslut-kn2023-01077---galatea-galene.pdf

### Site groups (TASK.md overlap rule)

| site_group | members | counted | reason |
|---|---|---|---|
| `south-skane-eez` | Triton 1.9 GW, Skåne HVP 1.5 GW, Arkona 1.4 GW | **Arkona** | The three applications share corner points (A 403619/6112590, B 407304/6114240, C 410152/6115460 SWEREF99TM). Triton's application says Ørsted and Eolus plan "inom delvis samma område". All reached the same stage (government refusal), so the tie goes to the smallest nameplate. Triton's HFD rättsprövning is judicial review, not further permitting. |
| `blekinge-eez` | Neptunus 3.1, Cirrus 2.0, Beta 3.34 | **Cirrus** | Neptunus and Cirrus overlap on the maps. Beta has no coordinates, so grouping it in is conservative (it could add 3.34 GW). Tie goes to the smallest. |
| `hanobukten-blekinge-offshore` | Blekinge Offshore 2016 (2.5 GW), 2024 (1.0 GW) | **2016** | Furthest in permitting: a government decision versus a withdrawal. |
| `uppvidinge-bostorp` | Bostorp 2017 (20), Herråkra/Vraneke 2017 (8), Bostorp 2025 (12) | **Bostorp 2017** | A parallel application and a re-application. 2017 went to appeal, which is the furthest. |
| `vetlanda-stora-moshult` | Stora Moshult 2015 (2), 2024 (2) | **2024** | It went to court after an MPD grant. |

Södra Victoria, Aurora, Stora Middelgrund, Taggen, Sydkustens vind, Valgrundet and Sjollen overlap nothing. Taggen (off Åhus) is about 40 km from the Blekinge Offshore site.

### Missing rows

13. **S (open): the 2021 gap.** Westander counts 13 SE4 vetoes (215 turbines) in 2021; the index has 5 (53).
    - **Identified:** the Horshaga (11) and Älmedal (9) height increases, which Westander almost certainly counts. They are correctly excluded because the parks are built.
    - **Possible:** the Rosenholm height increase (6), at samråd and then dropped.
    - **Best candidate for a real new row:** Hökanäs-Hovgård (SR Energy, Uppvidinge, 37 × 270 m). KS in 2020-08 raised "antal verk, totalhöjd och respektavstånd", and the developer says "politiskt svårframkomligt". No dated 2021 no was found, and Uppvidinge's 2021 minutes are not online.
    - **Ruled out by date:** Kalmar/Läckeby (no decision in the Kalmar KF 2021 protocols), Mönsterås Grönskog/Kärnebo (2022–24), Torsås Videbäcksmåla (Försvarsmakten), Nybro Grindtorpet (2025).
    - **Skåne:** no 2021 onshore veto found. The Skåne noes of 2021 were offshore.
    - **Remaining unnamed:** about 6 projects and about 140 turbines. The index undercounts here; it does not overcount.
    - **Human follow-up:** ask Westander for the 2021 project list, or request Uppvidinge, Hultsfred, Mönsterås, Högsby, Emmaboda and Skåne kommun minutes for 2021.
14. **Checked 2014–2020 SE4 refusals against VBK and Chalmers:** no whole refusal is missing. Ävrö (Oskarshamn, MPD avslag 2014) is SE3 in VBK. Skruvshult (Mönsterås, applied 2014, withdrawn 2017) and five abandoned samråd areas have no veto source. All are added to the excluded lists so the next reviewer does not redo the work.

### Refuser attribution

15. **S: government rows now name the government.**
    - Bräkne-Hoby (2016-10-13, defence) and Blekinge Offshore (2016-12-20): Löfven I.
    - The 2024-11-04 batch (defence; Pourmokhtari and Jonson) and Stora Middelgrund (2023-07-27, **nature**): Kristersson.
    - The draft's column notes implied that every government refusal was on defence grounds. Stora Middelgrund was not.
16. **N: wrongly attributed refusers, now fixed:** Lenhovda (court → removed, it was an MPD dismissal), Blekinge Offshore 2024 and Taggen (see above).

### Totals arithmetic

17. **N:** I re-parsed the draft's totals: 68 rows, 53 onshore / 15 offshore, 492 / 2 305 turbines, 391 / 25 940 MW, and the per-refuser and per-year sums all match the table. The "~11.4 GW after overlaps" figure was arithmetically right but broke the overlap rule: it picked the largest member per group (Triton, Beta) instead of the furthest-or-smallest, and it excluded Aurora on confidence grounds rather than overlap. Totals have been recomputed from the corrected table.

## Corrected row list (summary)

- **Removed (7):** `horshaga-boestad-2019`, `almedal-goljhult`, `ellanda`, `lenhovda`, `lilla-gotestorp`, `skaftesfall`, `stora-vadern`.
- **Added (0)** to the main table. Ten names were added to the excluded and uncertain lists.
- **Changed (about 27 rows):**
  - Counts and dates: `asmoarp-navlinge` (20 → 12), `mortelek` (year), `karsamala`, `karnebo`.
  - Duplicates and groups: `herrakra-vraneke` (duplicate), `bostorp-2017`, `bostorp-2025`, `stora-moshult(-2015)`.
  - Refusal confidence: `trolleholm`, `liasjon`, `sjollen`, `skogle`.
  - Offshore: `aurora`, `stora-middelgrund`, `blekinge-offshore-2016/2024`, `taggen`, `sydkustens-vind`.
  - Government named: `brakne-hoby` and all government rows.
  - Overlap columns on the 13 grouped rows.

Corrected totals:

| | Rows | Counted sites | Turbines (counted) | MW known (counted) |
|---|---|---|---|---|
| Onshore | 46 | 43 | 411 | 289 (35 rows MW unknown) |
| Offshore | 15 | 10 | 1 534 | **15.1 GW** |

The offshore figure is 9.6 GW without Aurora and 8.7 GW without Aurora and Stora Middelgrund.

## What remains uncertain (for step 2b)

1. **Zone for Aurora (5.5 GW) and Stora Middelgrund (0.9 GW).** Both connection points are stated only as options. The site should show the GW headline with and without them, or use 9.6 GW as the conservative headline.
2. **Whether Beta is a separate site.** If it is, add 3.34 GW. A human should overlay the decision maps; coordinates are not public.
3. **About 6 unnamed 2021 SE4 vetoes** (see finding 13).
4. **Paywalled sources** need a human browser check. These rows rest on headlines and snippets only:
   - barometern.se: Ebbegärde, Nycklemossen, Grindtorpet
   - smalanningen.se: Fallnaveka, Gräshult
   - smp.se: Boön-Kistiga, Horshaga/Älmedal
   - kristianstadsbladet.se: BivaTrygg
   - vetlandaposten.se: Stora Moshult
   - The VBK data and Westander's kommun list corroborate each of these rows.
5. **HFD 576-25 (Triton)** is cited from a secondary site; the domstol.se PDF was not retrieved.
6. **MW** is unknown for 35 of 43 counted onshore sites. Step 2b must estimate it and mark it `is_estimate`.
7. **Unknown refusers:** Ulatofta (1 turbine) and Skögle (9 turbines).
