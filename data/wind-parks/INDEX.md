# Rejected wind parks that would have connected to SE4: candidate index

Step 2a in TASK.md. **Status: reviewed (verdict: ok with caveats), with the reviewer's fixes applied.** Written 2026-12-13 by agent "2a-index"; reviewed and corrected the same day by agent "2a-review" (see `research/review-2a-index.md` and "Review changes" at the bottom).

There is one row per candidate project that was refused since 2014-01-01 and that would plausibly have connected in bidding zone SE4. The reviewer (step 2a, second agent) should hunt for missing rows and wrongly included rows. Look first at the uncertain rows and at "Known gaps" below.

Column notes:
- **turbines** and **MW** are the figures as applied for (the maximum). MW is often not stated in the sources. "?" means unknown, never zero.
- **refused by**: `municipality` covers a municipal veto at any stage, including a withdrawal after a stated veto. `county_board→court` means the MPD refused and a court upheld the refusal. `municipality→court` means the kommun withdrew its tillstyrkan and the court then refused.
- **year** is the year of the decisive refusal or veto (for appeals, the final instance).
- **lat, lon** is the centroid of the Vindbrukskollen (VBK) project area where available (WGS84, converted from SWEREF99 TM). For offshore rows it is the developer's figure or an estimate (about ±0.2°).
- **VBK TIOnnn** is the project's `TIO_ID` in Länsstyrelsernas Vindbrukskollen export. A copy of that export is in `data/raw/vindbrukskollen/` (gitignored). The `ELID` field in the export gives the elområde.
- "Chalmers appendix" means the per-application table in Johnsson/Westander, *Kommunala vetot – landbaserad vindkraft* (Chalmers, 2023-10-11). It covers every application decided 2014–2022 where the kommun voted, with turbines applied, granted, not granted, and not granted because of the veto.

## Index (61 rows: 46 onshore, 15 offshore; 53 counted sites)

`site_group` / `counted` follow the TASK.md overlap rule: rows on the same site (overlapping offshore areas, re-applications, parallel applications) share a group, and exactly one per group has `counted = yes` (furthest in permitting; on a tie, the smallest nameplate). "–" means the row has no overlap and is counted.

| # | slug | name | kind | kommun | län | lat, lon | turbines | MW (as applied) | refused by | year | stage | SE4 / refusal confidence | site_group | counted | primary source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `asmoarp-navlinge` | Asmoarp m.fl. (Nävlinge/Nävlingeåsen, BayWa) | onshore | Hässleholm | Skåne | 56.08, 13.79 | 12 | ? | county_board→court | 2017 | appeal | high: Skåne; VBK ELID=SE4 (TIO1135). Applied 20, revised to 12 × 150 m before the MPD decision (Darpö list); refused on bats | – | yes | https://www.naturvardsverket.se/contentassets/3cfac512e28b4aa8b1e75c33781db056/arendelista-vindkraft.pdf (MPD 2016-08-31, MMD M 3888-16 2017-03-30) |
| 2 | `hyllstorp` | Hyllstorp 3:7 (GiroVind) | onshore | Helsingborg | Skåne | 56.09, 12.80 | 2 | 6 (VBK) | court | 2017 | appeal | high: Skåne; VBK SE4 (TIO1001) | – | yes | https://www.domstol.se/globalassets/filer/domstol/markochmiljooverdomstolen/avgoranden/2017/m-3892-17.pdf |
| 3 | `rosendal-lydinge-benarp` | Rosendal/Lydinge/Benarp (Öresundskraft) | onshore | Helsingborg | Skåne | 56.09, 12.86 | 6 | ? | county_board→court | 2018 | appeal | high: Skåne; VBK SE4 (TIO628) | – | yes | https://www.naturvardsverket.se/contentassets/3cfac512e28b4aa8b1e75c33781db056/arendelista-vindkraft.pdf (MPD 2017-11-28, MMD M 5510-17 2018-08-28) |
| 4 | `ulatofta` | Ulatofta | onshore | Hörby | Skåne | 55.80, 13.71 | 1 | 2.3 (VBK) | ? (VBK: avslag 2015-12-01, appeal avslag 2017-01-05) | 2017 | appeal | high: Skåne; VBK SE4 (TIO80) | – | yes | https://ext-dokument.lansstyrelsen.se/gemensamt/geodata/ShapeExport/ext_foms_val.VBK_miljotillstand_projektomrade.zip (TIO80) |
| 5 | `trolleholm` | Vindkraft Trolleholm (EnBW) | onshore | Eslöv (+Svalöv) | Skåne | 55.93, 13.28 | 10 | ? | municipality | 2021 | early_dialogue | high SE4; refusal medium: Eslöv KF avstyrkte 2021-01-25, but only 5 of the 10 turbines are in Eslöv (other 5 in Svalöv, position not found); EnBW still filed samråd 2022-06-16 (VBK TIO1035), now "inte aktuellt" | – | yes | https://eslov.se/wp-content/uploads/protokoll-kf-2021-01-25-2.pdf |
| 6 | `liasjon` | Vindpark Liasjön (Eurowind) | onshore | Osby | Skåne | 56.46, 14.02 | 10 | ? | municipality | 2025 | withdrawn | high SE4 (VBK TIO1128); refusal medium: Eurowind paused/withdrew the application 2025-02-26 before the KS/KF vote; VBK still shows "inlämnad"; Westander counts it as a 2025 Osby veto | – | yes | https://www.osby.se/nyheter/nyheter-2025/2025/2025-02-26-ansokan-om-vindkraftspark-pausad.html |
| 7 | `bivatrygg` | BivaTrygg (Tryggaröd & Bivaröd; Vattenfall/Wanås) | onshore | Östra Göinge | Skåne | 56.20, 14.07 | 19 | ? | municipality | 2025 | consultation | high: Skåne; VBK SE4 (TIO20) | – | yes | https://www.kristianstadsbladet.se/ostra-goinge/kommunen-sager-nej-till-jattevindkraft-ett-experiment |
| 8 | `falkenbergsmotet` | Falkenbergsmotet (Tekniska verken) | onshore | Falkenberg | Halland | 56.95, 12.48 | 4 | ? | municipality | 2025 | application | high: VBK SE4 (TIO215); Falkenberg kommun SE4 | – | yes | https://kommun.falkenberg.se/media/evolution/822b1116-fe85-4bb3-b9ee-a0a83df4d44d/d4390a18-d750-4d57-a62a-2e32f4009126.pdf |
| 9 | `brakne-hoby` | Bräkne-Hoby, along E22 (Eolus) | onshore | Ronneby | Blekinge | 56.23, 15.12 | 22 | ? | government (Löfven I) | 2016 | appeal | high: Blekinge (all SE4) | – | yes | https://www.naturvardsverket.se/contentassets/3cfac512e28b4aa8b1e75c33781db056/arendelista-vindkraft.pdf (Regeringen 2016-10-13, M2013/02747/Me) |
| 10 | `tonshult` | Tönshult (SR Energy) | onshore | Hultsfred | Kalmar | 57.25, 15.59 | 12 | ? | municipality | 2021 | application | high: VBK SE4 (TIO138); Hultsfred is split SE3/SE4 | – | yes | https://www.svt.se/nyheter/lokalt/smaland/kommunalt-veto-stoppar-vindkraft |
| 11 | `aspeland` | Aspelands vindkraftpark (Njordr) | onshore | Hultsfred | Kalmar | 57.37, 15.88 | 12 | ? | municipality | 2023 | application | high: VBK SE4 (TIO1100) | – | yes | https://www.dagenshultsfred.se/nyheter/e/133156/stort-drama-nar-ks-sa-nej-till-vindkraftsprojekt/ |
| 12 | `karnebo` | Kärnebo (SR Energy) | onshore | Mönsterås | Kalmar | 57.05, 16.27 | 7 | ? | municipality | 2024 | withdrawn | high: VBK SE4 (TIO739). Applied 7; 2 withdrawn before the full withdrawal 2024-02-09 because Mönsterås would not tillstyrka (SR Energy page) | – | yes | https://srenergy.se/vindparker/karnebo/ |
| 13 | `grindtorpet` | Grindtorpet (Eolus) | onshore | Nybro | Kalmar | 57.06, 15.82 | 8 | ? | municipality | 2025 | withdrawn | high: VBK SE4 (TIO729) | – | yes | https://www.barometern.se/nybro/politiken-rorande-overens-projektet-grindtorpet-begravs/ |
| 14 | `ebbegarde` | Ebbegärde (SR Energy) | onshore | Kalmar (+Nybro) | Kalmar | 56.85, 16.23 | 33 | ? | municipality | 2025 | application | high: VBK SE4 (TIO942) | – | yes | https://www.barometern.se/kalmar/s-sager-nej-till-vindkraftpark-i-ebbegarde-men-ja-i-nycklemossen/ |
| 15 | `nycklemossen` | Nycklemossen/Böle (Fred. Olsen) | onshore | Kalmar | Kalmar | 56.88, 16.30 | 10 | ? | municipality | 2025 | application | high: VBK SE4 (TIO230) | – | yes | https://www.barometern.se/kalmar/beskedet-kommunen-ska-lagga-veto-pa-vindkraftpark-i-nycklemossen |
| 16 | `grasgarde` | Gräsgärde/Halltorp (Eurowind) | onshore | Kalmar | Kalmar | 56.53, 16.02 | 12 | ? | county_board→court | 2022 | appeal | high: VBK SE4 (TIO182) | – | yes | https://www.dagenskalmar.nu/nyheter/e/122351/vindkraftspark-stoppas-i-grasgarde/ |
| 17 | `hogehult` | Högehult (Eurowind) | onshore | Nybro (+Högsby) | Kalmar | 56.97, 16.14 | 9 | ? | county_board→court | 2022 | appeal | high: VBK SE4 (TIO1063) | – | yes | https://ext-dokument.lansstyrelsen.se/gemensamt/geodata/ShapeExport/ext_foms_val.VBK_miljotillstand_projektomrade.zip (TIO1063: MPD avslag 2021-12-10, appeal avslag 2022-12-01) |
| 18 | `holm-tonshult-1-5` | Holm / Tönshult 1:5 (Billyvind) | onshore | Hultsfred | Kalmar | 57.25, 15.53 | 2 | ? | municipality | 2019 | application | high: VBK SE4 (TIO1332) | – | yes | https://www.dagenshultsfred.se/nyheter/politik/e/49843/kommunen-utnyttjar-vetoratten-sager-nej-till-vindkraft/ |
| 19 | `mosjoberg` | Målilla/Mösjöberget (Dackevind) | onshore | Hultsfred | Kalmar | 57.33, 15.74 | 11 | ? | municipality | 2020 | withdrawn | high: VBK SE4 (TIO67) | – | yes | https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf (appendix, 11 turbines not granted due to veto) |
| 20 | `grano` | Gränö/Lindås (Kumbro Vind) | onshore | Nybro | Kalmar | 56.79, 15.77 | 3 | 9.9 (VBK) | municipality | 2017 | application | high: VBK SE4 (TIO287) | – | yes | https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf (appendix) |
| 21 | `mortorp` | Mortorp 6:1 | onshore | Kalmar | Kalmar | ? | 1 | ? | municipality | 2017 | application | high: Kalmar kommun entirely SE4 in VBK | – | yes | https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf (appendix); https://www.naturvardsverket.se/contentassets/3cfac512e28b4aa8b1e75c33781db056/arendelista-vindkraft.pdf |
| 22 | `kronoback` | Kronobäck/Rävemåla (Solid Vind) | onshore | Mönsterås | Kalmar | 57.02, 16.39 | 4 | ? | county_board→court | 2016 | appeal | high: VBK SE4 (TIO1330) | – | yes | https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf (appendix); https://www.naturvardsverket.se/contentassets/3cfac512e28b4aa8b1e75c33781db056/arendelista-vindkraft.pdf |
| 23 | `skarvesjo` | Skarvesjö (Solid Vind) | onshore | Mönsterås | Kalmar | 56.91, 16.36 | 4 | ? | county_board→court | 2017 | appeal | high: VBK SE4 (TIO414) | – | yes | https://ext-dokument.lansstyrelsen.se/gemensamt/geodata/ShapeExport/ext_foms_val.VBK_miljotillstand_projektomrade.zip (TIO414: appeal avslag 2017-01-02) |
| 24 | `skackarp` | Skäckarp (SR Energy) | onshore | Ljungby | Kronoberg | 56.71, 13.67 | 20 | ? | municipality | 2021 | application | high: Kronoberg (all SE4) | – | yes | https://www.svt.se/nyheter/lokalt/smaland/ljungby-sager-ja-till-vindkraft-i-tatorten-for-att-gynna-lokala-arbetstillfallen |
| 25 | `urasa` | Uråsa vindbrukspark (BayWa) | onshore | Tingsryd (+Växjö) | Kronoberg | 56.68, 14.95 | 4 | ? | municipality | 2021 | application | high: Kronoberg | – | yes | https://www.sverigesradio.se/artikel/kommunen-vill-stoppa-tva-vindkraftsprojekt |
| 26 | `karsamala` | Karsamåla/Björsamåla/Skåramåla (Billyvind) | onshore | Tingsryd | Kronoberg | 56.44, 14.63 | 7 | ? | municipality | 2021 | application | high: Kronoberg. Veto 2021; MPD avslag 2021-10-14, MMD upheld 2022-05-20 (VBK TIO924; Chalmers year 2022) | – | yes | https://www.sverigesradio.se/artikel/kommunen-vill-stoppa-tva-vindkraftsprojekt |
| 27 | `sallebraten` | Sällebråten (Arise) | onshore | Ljungby | Kronoberg | 56.83, 13.34 | 3 | ? | municipality | 2022 | withdrawn | high: Kronoberg | – | yes | https://ext-dokument.lansstyrelsen.se/gemensamt/geodata/ShapeExport/ext_foms_val.VBK_miljotillstand_projektomrade.zip (TIO187: applied 2021-12-17, withdrawn 2022-04-14) |
| 28 | `fallnaveka` | Fallnaveka (EnBW) | onshore | Ljungby | Kronoberg | 56.87, 14.01 | 6 | ? | municipality | 2025 | consultation | high: Kronoberg | – | yes | https://www.smalanningen.se/artikel/massiva-protester-hjalpte-vindkraftsparkerna-stoppas-nojda-med-beslutet |
| 29 | `grashult` | Gräshult (Hydro REIN/IOWN) | onshore | Ljungby | Kronoberg | 56.86, 13.40 | 6 | ? | municipality | 2025 | consultation | high: Kronoberg | – | yes | https://www.smalanningen.se/artikel/massiva-protester-hjalpte-vindkraftsparkerna-stoppas-nojda-med-beslutet |
| 30 | `boon-kistiga` | Boön-Kistiga (Hydro REIN/IOWN) | onshore | Älmhult | Kronoberg | 56.66, 14.38 | 7 | ? | municipality | 2025 | consultation | high: Kronoberg | – | yes | https://www.smp.se/almhult/lattade-narboende-efter-kommunens-nej-till-vindkraftverk-men-vart-arbete-ar-langt-ifran-over |
| 31 | `bostorp-2025` | Bostorp vindkraftpark (Uppvidinge Energi) | onshore | Uppvidinge | Kronoberg | 56.96, 15.28 | 12 | ? | municipality | 2025 | consultation | high: Kronoberg. Re-application on the `bostorp-2017` site (same VBK area) | uppvidinge-bostorp | no | https://www.uppvidinge.se/download/18.28b8560c19a0513737d7455/1761227196885/Protokoll%20KS%202025-10-20.pdf |
| 32 | `kanna` | Kånna (Scanergy South) | onshore | Ljungby | Kronoberg | 56.77, 13.94 | 7 | ? | municipality | 2014 | application | high: Kronoberg | – | yes | https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf (appendix) |
| 33 | `ljunga` | Ljunga (Scanergy South) | onshore | Ljungby | Kronoberg | 56.88, 14.12 | 10 | 35 (VBK) | municipality | 2015 | application | high: Kronoberg | – | yes | https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf (appendix) |
| 34 | `byholma` | Byholma (Byholma Vind) | onshore | Ljungby | Kronoberg | 56.76, 13.61 | 15 | 45 (VBK) | municipality | 2014 | application | high: Kronoberg | – | yes | https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf (appendix) |
| 35 | `simmarp` | Simmarp 1:18 | onshore | Ljungby | Kronoberg | ? | 16 | ? | municipality | 2016 | application | high: Kronoberg | – | yes | https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf (appendix); https://www.naturvardsverket.se/contentassets/3cfac512e28b4aa8b1e75c33781db056/arendelista-vindkraft.pdf |
| 36 | `trollestorp` | Trollestorp/Bäckaryd/Berghem | onshore | Ljungby | Kronoberg | ? | ? | ? | municipality | 2019 | early_dialogue | high: Kronoberg | – | yes | https://www.svt.se/nyheter/lokalt/smaland/ljungby-sager-ja-till-vindkraft-i-tatorten-for-att-gynna-lokala-arbetstillfallen |
| 37 | `bostorp-2017` | Bostorp 1:10 (Uppvidinge Energi / Väktaren Vind) | onshore | Uppvidinge | Kronoberg | 56.96, 15.28 | 20 | ? | municipality | 2017 | appeal | high: Kronoberg. Same 20-turbine project as `herrakra-vraneke` (Darpö: Vraneke application "20 verk … identiskt"); VBK splits it as Bostorp 13 + Vraneke & Bihult 7 | uppvidinge-bostorp | yes | https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf (appendix; VBK TIO885 shows 13 positions) |
| 38 | `herrakra-vraneke` | Herråkra/Vraneke 1:9 (Väktaren Vind) | onshore | Uppvidinge | Kronoberg | 56.92, 15.23 | 8 | 21 (VBK (7 positions)) | municipality | 2017 | application | high: Kronoberg. DUPLICATE of `bostorp-2017` (parallel application for the same site, Darpö list p. 26); not counted | uppvidinge-bostorp | no | https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf (appendix; VBK TIO241) |
| 39 | `blotskog` | Blötskog (Billyvind) | onshore | Uppvidinge | Kronoberg | 57.04, 15.49 | 3 | 6 (VBK) | municipality | 2017 | application | high: Kronoberg | – | yes | https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf (appendix) |
| 40 | `mortelek` | Mörtelek 1:4 / 9:1 (Billyvind) | onshore | Uppvidinge | Kronoberg | 57.14, 15.42 | 2 | 5 (VBK) | municipality | 2016 | application | high: Kronoberg. MPD avslag pga veto 2016-04-05, MMD upheld (Darpö list; Chalmers gives 2017) | – | yes | https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf (appendix: one Mörtelek application refused, a second one granted) |
| 41 | `berg-floxhult` | Berg/Flöxhult (SR Energy) | onshore | Uppvidinge | Kronoberg | 57.09, 15.53 | 40 | 180 (VBK (45 positions)) | court | 2018 | appeal | high: Kronoberg | – | yes | https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf (appendix; MÖD 2018-03-22 per VBK TIO300) |
| 42 | `skogle` | Skögle/Björkåkra/Åseda/Sjömåla | onshore | Uppvidinge | Kronoberg | ? | 9 | ? | ? (not veto per Chalmers) | 2015 | application | high SE4; refusal low: refuser, grounds and decision type unknown (only the Chalmers appendix row; not in VBK or the Darpö list) | – | yes | https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf (appendix) |
| 43 | `stora-moshult-2015` | Stora Moshult 1:12 (2015 application) | onshore | Vetlanda | Jönköping | 57.21, 15.03 | 2 | ? | municipality | 2015 | application | medium: VBK SE4 (TIO707) but Vetlanda is split. Earlier application on the same site as `stora-moshult` | vetlanda-stora-moshult | no | https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf (appendix) |
| 44 | `stora-moshult` | Stora Moshult (Åkesson & Bjerknaes) | onshore | Vetlanda | Jönköping | 57.21, 15.03 | 2 | ? (press: 2 × 220 m (VBK 4 positions)) | municipality→court | 2024 | appeal | medium: VBK SE4 (TIO707); Vetlanda split. Kommun Nej 2024-04 (Chalmers 2026, App. 3); MPD bifall 2020-09-17, appeal avslag 2024-07-30 (VBK) | vetlanda-stora-moshult | yes | https://www.vetlandaposten.se/vetlanda/nytt-besked-om-vindkraftverk-i-stora-moshult |
| 45 | `hanger` | Hånger (ENO Energy) | onshore | Värnamo | Jönköping | 57.04, 13.92 | 11 | ? | county_board | 2016 | application | high: VBK SE4 (TIO758); Värnamo all SE4 in VBK | – | yes | https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf (appendix); https://www.naturvardsverket.se/contentassets/3cfac512e28b4aa8b1e75c33781db056/arendelista-vindkraft.pdf |
| 46 | `vimmelstorp` | Vimmelstorp (ENO Energy) | onshore | Gislaved | Jönköping | 57.12, 13.47 | 9 | ? | municipality | 2020 | withdrawn | medium: VBK SE4 (TIO953); Gislaved split | – | yes | https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf (appendix, 9 not granted due to veto) |
| 47 | `triton` | Triton (OX2/Ingka) | offshore | Ystad (EEZ, ~30 km S) | Skåne | 55.14, 13.75 | 129 | 1900 (applied 1 700–1 900 MW (OX2 now says 1.4 GW)) | government (Kristersson) | 2024 | application | high: cable to new station on SvK 400 kV Barsebäck–Hurva line; OX2 says SE4. HFD upheld refusal 2026-10-29 (mål 576-25) | south-skane-eez | no | https://arkiv.regeringen.se/pressmeddelanden/2024/11/avslag-pa-13-havsbaserade-vindkraftparker-i-ostersjon/ |
| 48 | `skane-havsvindpark` | Skåne Havsvindpark (Ørsted) | offshore | Trelleborg/Ystad (EEZ, ~22 km S) | Skåne | 55.10, 13.75 | 125 | 1500 (scoping 55–125 turbines, ≤1.5 GW) | government (Kristersson) | 2024 | application | high: S Skåne coast; Svk had not assigned a connection point. Same site as Triton/Arkona (shared corner points) | south-skane-eez | no | https://arkiv.regeringen.se/pressmeddelanden/2024/11/avslag-pa-13-havsbaserade-vindkraftparker-i-ostersjon/ |
| 49 | `arkona` | Arkona (Eolus) | offshore | Trelleborg/Ystad (EEZ, ~22 km S of Smygehuk) | Skåne | 55.09, 13.53 | 70 | 1400 (50–70 turbines, ≤1.4 GW) | government (Kristersson) | 2024 | application | high: S Skåne coast (22 km SSE of Smygehuk); no grid point named. Same site as Triton/Skåne HVP | south-skane-eez | yes | https://eolus.com/en/projects/arkona-vindkraftpark |
| 50 | `cirrus` | Cirrus (Freja Offshore; applicant Passad Green Energy AB) | offshore | Karlskrona (EEZ, ~50 km SE) | Blekinge | 55.55, 16.25 | 133 | 2000 (≤133 turbines, ≤2 GW) | government (Kristersson) | 2024 | application | high: consultation states connection in SE4. Overlaps Neptunus/Beta | blekinge-eez | yes | https://www.uvp-portal.de/sites/default/files/2023-06/230517%20Consultation%20document%20OWF%20Cirrus%202023-04-03.pdf |
| 51 | `neptunus` | Neptunus energipark (OX2/Ingka) | offshore | Karlskrona/Ronneby (EEZ, ~50 km) | Blekinge | 55.60, 16.31 | 207 | 3100 (incl. hydrogen option) | government (Kristersson) | 2024 | application | high: Espoo map shows only SvK stations Nybro/Hemsjö/Karlshamn/Hurva (all SE4). Overlaps Cirrus | blekinge-eez | no | https://sgavmst.dk/media/pychlmju/neptunus-esbo-230609-final-version-en.pdf |
| 52 | `baltic-offshore-beta` | Baltic Offshore Beta (Njordr/Statkraft) | offshore | Karlskrona (EEZ, ~60 km SE) | Blekinge | 55.60, 16.20 | 240 | 3340 (2021 consultation figures; application figure unverified) | government (Kristersson) | 2024 | application | medium-high: consultation says power needed in SE4; land deal with Karlshamn (Stilleryd). Likely next to/overlapping Neptunus/Cirrus; no coordinates found | blekinge-eez | no | https://sgavmst.dk/media/kp1fbi3u/consultation-_basis_baltic_offshore_beta_2021-11-11_translated_eng.pdf |
| 53 | `sodra-victoria` | Södra Victoria (RWE) | offshore | Torsås (landfall S of Bergkvara; park ~70 km SE of Öland) | Kalmar | 55.75, 17.20 | 100 | 2000 (1.5–2 GW (consultation)) | government (Kristersson) | 2024 | application | high: land cable to 400 kV Nybro–Hemsjö; SvK offshore point Vackamo reserved | – | yes | https://svk.se/contentassets/8e62179614654145b7a621d62d787060/231108-delrapport-anslutningsprocess-havsvind.pdf |
| 54 | `aurora` | Aurora (OX2/Ingka) | offshore | ~30 km E of Öland (Mörbylånga/Borgholm), EEZ; ~20 km SW of Gotland's south tip | Kalmar | 56.67, 17.64 | 370 | 5500 | government (Kristersson) | 2024 | application | medium: Espoo names station Nybro (SE4) or Ekhyddan (SE3) or via Gotland (SE3); the later AUR Nät consultation names a point between Emmaboda and Nybro (SE4) | – | yes | https://sgavmst.dk/media/sfihuyqf/underraettelse-enl-esbo-konventionen-aurora-211102-svenska.pdf |
| 55 | `stora-middelgrund` | Stora Middelgrund (Vattenfall) | offshore | Halmstad/Laholm (EEZ, Kattegat, ~35 km W) | Halland | 56.65, 12.05 | 50 | 900 (amendment: ≤50 × 12–18 MW (900 MW = upper bound)) | government (Kristersson) | 2023 | application | medium: 42 km off Halmstad (SE4 coast), but the MKB says the SvK connection point was still under discussion and cites the Ringhals grid (SE3). No source for Kårarp. Refused on nature/shipping grounds, not defence. It was an amendment of a 2008 permit (108 turbines / 864 MW) that lapses | – | yes | https://www.regeringen.se/pressmeddelanden/2023/07/den-havsbaserade-vindkraftparken-stora-middelgrund-far-inte-tillstand/ |
| 56 | `blekinge-offshore-2016` | Blekinge Offshore, Hanöbukten (1st application) | offshore | Sölvesborg/Karlshamn (territorial water) | Blekinge | 55.94, 14.99 | 700 | 2500 (1st choice 700 / 2.5 GW; 2nd choice 350 / 1 GW) | government (Löfven I) | 2016 | application | high: grid connection at Sternö, Karlshamn. Decision 2016-12-20 | hanobukten-blekinge-offshore | yes | https://www.regeringen.se/contentassets/5a5304ce813441b4b4bafe37d48300a4/beslut---ansokan-om-tillstand-enligt-miljobalken-till-uppforande-och-drift-av-gruppstation-for-vindkraft-i-hanobukten-i-slovesborgs-och-karlshamns-kommuner.pdf |
| 57 | `blekinge-offshore-2024` | Blekinge Offshore (revised application, Eolus) | offshore | Karlshamn/Sölvesborg (territorial water) | Blekinge | 55.94, 14.99 | 70 | 1000 | withdrawn after Försvarsmakten objection (Karlshamn vetoed its 7 of 70 turbines; Sölvesborg tillstyrkte 70) | 2025 | withdrawn | high: Eolus says SE4. Same site as the 2016 row. Application MMD Växjö M 1133-24, withdrawn 2025-03-05 | hanobukten-blekinge-offshore | no | https://www.svt.se/nyheter/lokalt/blekinge/planer-pa-vindkraftspark-i-hanobukten-dras-tillbaka |
| 58 | `taggen` | Taggen (Vattenfall/Wallenstam), amendment | offshore | Sölvesborg/Kristianstad (territorial water, Hanöbukten) | Blekinge/Skåne | 55.90, 14.40 | 40 | 300 (2011 permit: 83 turbines, ≤300 MW; amendment ~40 × 220 m) | municipality (Kristianstad, then Sölvesborg 2019-03) | 2019 | withdrawn | high: Hanöbukten, ~11 km SE of Åhus. An amendment (fewer, 220 m turbines) to an unbuilt 2011 permit (83 turbines / ≤300 MW); MÖD quashed the MMD approval of the amendment 2017-11-17 (M 8189-16), then both kommuner said no and the project was dropped 2019. Westander counts 37 turbines in Sölvesborg waters | – | yes | https://www.svt.se/nyheter/lokalt/blekinge/solvesborg-sager-nej-till-vindkraftparken-taggen |
| 59 | `sydkustens-vind` | Sydkustens vind (Kustvind) | offshore | Skurup/Trelleborg (territorial water) | Skåne | 55.33, 13.55 | 33 | 500 (25–33 turbines, ~500 MW) | municipality | 2023 | withdrawn | high: S Skåne coast. Skurup (24) and Trelleborg (9) vetoed; Kustvind took it to MMD 2023 and later withdrew | – | yes | https://www.svt.se/nyheter/lokalt/skane/vindkraftsstriden-pa-sydkusten-vidare-till-domstol |
| 60 | `valgrundet` | Valgrundet (Valgrundet Offshore) | offshore | Landskrona (territorial water, Öresund) | Skåne | 55.83, 12.82 | 15 | ? (375 MW per secondary source only) | municipality | 2023 | consultation | high: Öresund off Landskrona | – | yes | https://www.svt.se/nyheter/lokalt/helsingborg/styret-i-landskrona-sager-nej-till-vindkraftspark |
| 61 | `sjollen` | Sjollen (Eolus) | offshore | Kävlinge (+Malmö) (territorial water, Öresund) | Skåne | 55.68, 12.89 | 23 | ? | municipality | 2021 | early_dialogue | high SE4; refusal medium: Kävlinge KS 2021-09-22 took a negative position before samråd; Eolus paused the project. Westander counts it (Kävlinge, 15 turbines) | – | yes | https://www.mynewsdesk.com/se/kavlinge/pressreleases/kaevlinge-kommun-staeller-sig-negativ-till-vindkraft-i-oeresund-3130526 |


### Partial refusals (not in the main table)

In these applications the project was granted, but some turbines were refused. Westander's "turbines not granted" totals include them. Whether the refused turbines belong in the simulation is a decision for step 2b. Source for all rows: Chalmers appendix.

| slug (proposed) | name | kommun | turbines applied / granted / refused | year | refused because of veto? |
|---|---|---|---|---|---|
| `karskruv-partial` | Karskruv | Uppvidinge | 50 / 26 / 24 | 2016 | no |
| `skaramala-karshult-partial` | Skåramåla/Karshult | Tingsryd | 11 / 8 / 3 | 2017 | no |
| `almedal-2018-partial` | Älmedal | Uppvidinge | 12 / 9 / 3 | 2018 | no |
| `ashult-partial` | Åshult | Växjö/Uppvidinge | 11 / 9 / 2 | 2017 | no |
| `horshaga-2016-partial` | Horshaga/Boestad | Uppvidinge | 12 / 11 / 1 | 2016 | no |
| `frostnas-partial` | Frostnäs | Gislaved (VBK SE4) | 4 / 3 / 1 | 2019 | no |
| `orken-munkabol-partial` | Örken-Munkabol | Halmstad/Hylte | 4 / 2 / 2 | 2019 | yes (Hylte avstyrkte its 2) |

Total: 36 turbines refused.

## Lead decisions (in the table but out of scope)

These rows keep their TOML and their table row, but the TOML has top-level `in_scope = false` and a `lead_decision` that gives the reason. They are in no simulation total. The table and the Totals section below predate these decisions and still include them.

- `liasjon` (2026-12-14): no municipal body voted. The official text gives the developer's pause a different reason.
- `taggen` (2026-12-14): abandoned over a Försvarsmakten objection while the 2011 permit stayed valid. Not refused.
- `bivatrygg` (2026-12-17, rule A): only the KS majority's stated position (no KS/KF decision found, no application filed). Vattenfall gives "förutsättningarna ... inte tillräckliga" as its reason for the pause, not the kommun.
- `grindtorpet` (2026-12-17, rule A): only party positions (S, Blå union, C, SD motion) before Eolus withdrew on 2025-04-22. No KF/KS decision found, and no Eolus statement links the withdrawal to the kommun.
- `sjollen` (2026-12-17, rule A, user decision after review-final-2, `research/review-final-2-sources.md`): Kävlinge KS's 2021-09-22 negative stance was a general position before any application, and Eolus kept developing and now cites market conditions. First kept in under (a) (below), then put out.

**Rule A** (user sign-off 2026-12-17): a refusal counts only if (a) a municipal body (KF, KS or a nämnd) formally decided no, or (b) the developer itself publicly attributed the stop to the municipality's no. A party or coalition position alone does not count, and a journalist's inference does not satisfy (b). Refusals by the MPD, a court or the government stay in scope, and an MPD avslag "pga kommunalt veto" counts under (a). The 2026-12-17 sweep also recorded the decision in these TOMLs, which stay in scope:
- `fallnaveka`: (b). Eurowind says Ljungby KS "använt sitt veto".
- `grashult`: (a), borderline. It went to KS in the same round as Fallnaveka, but no protocol was found and no developer statement exists. It goes out if Ljungby's August 2025 KS protocol has no Gräshult item.
- `sallebraten` and `trollestorp`: (a). SVT reports these as Ljungby KS decisions.

With Liasjön and BivaTrygg out, the in-scope Skåne 2025 subtotal is 0, not Westander's 29, and Nybro 2025 (Grindtorpet) is gone too. Westander and Chalmers 2026 both count majority positions and pre-vote withdrawals as vetoes, so their totals are expected to be higher than ours.

## Excluded / uncertain

### Uncertain: probably out of scope, but a reviewer should decide
- **Vilemossen (Njordr, Högsby, 16 turbines, VBK SE4 TIO498).** In 2024 Högsby KS called the size "inte lämplig". In Nov 2025 a distance rule was adopted that "stoppar alla projekt" (SR). It is still in samråd, with no formal veto, and Westander does not list Högsby. https://www.sverigesradio.se/artikel/beslut-stoppar-alla-projekt-men-vindkraftsbolaget-hoppas-pa-vandning
- **Fagerhult (LandInfra, Högsby, ≤4 turbines).** KS 2024-08-20 samråd statement: "omöjligt att bifalla". https://hogsby.se/wp-content/uploads/KS_2024_08_20_246800.pdf
- **Ingarp (Galileo Empower, Gnosjö, 13–15 turbines, veto 2025-03/04).** Vetoed, but the site lies near the SE3/SE4 border between Hestra and Skillingaryd. It is not in VBK. Westander's 2025 SE4 count (10) only reconciles if Gnosjö is SE3. Excluded as SE3-likely. https://skillingaryd.nu/nyheter/avslag-blev-besvarat-vindkraftsarende/
- **Uppvidinge height increases, 2021.** See "Excluded by the reviewer: height increases" below. The main table's `horshaga-boestad-2019` and `almedal-goljhult` were these same applications.
- **Hökanäs-Hovgård (SR Energy, Uppvidinge, 37 × 270 m, samråd 2020).** The developer says it is "politiskt svårframkomligt". No decision found. https://srenergy.se/vindparker/hokanas-hovgard/
- **Herråkra Hult (Kraftö, Uppvidinge, VBK TIO821: 17 positions, 34 MW, avslag 2017-03-10).** Probably the same application as `herrakra-vraneke`. The Chalmers appendix has only "Herråkra/Vraneke" (8) and "Bostorp" (20) on that date, while VBK has three areas: Bostorp 13, Vraneke & Bihult 7 and Herråkra Hult 17. Not added, to avoid double counting.
- **Nävlinge (EnBW, Hässleholm, ≤10–12 × 250 m, applied 2023-05, withdrawn 2024-02).** No veto source was found. The new ÖP (Oct 2023) dropped Nävlingeåsen as a wind area. It may be one of Westander's unidentified Skåne cases. https://www.enbw.se/media/enbw-schweden/projekt_/naevlinge/ansoekan-230526-sign.pdf
- **Hömossen (EnBW→Eurowind, Falkenberg, 8–9 × 290 m, applied 2024-12, withdrawn spring 2026).** No reason given. Falkenberg's 2022 KF policy is to tillstyrka no applications, so this is likely veto-driven, but no source says so. https://www.eurowindenergyprojekt.se/vaara-parker/vindpark-hoemossen/
- **Ryningsnäs (BayWa, Hultsfred, VBK SE4 TIO706).** Applied 2025-12-15 and withdrawn 2026-05-11. The reason was not found.
- **Kalmar north / Läckeby (Stena/SR Energy, 60–75 × 270 m, 2021).** Only a party blog says the majority would approve nothing before the new ÖP. It may have become Ebbegärde/Nycklemossen. https://framtidkalmar.wordpress.com/2021/07/11/framtid-kalmar-sager-nej-till-75-vindkraftverk/
- **Värnanäs (Kalmar, 2019, 6 turbines not granted).** A change application for an existing permit (Darpö list), not a veto. Excluded.
- **Simpevarp offshore (Cloudberry, Oskarshamn/Borgholm, vetoes 95 + 3 turbines).** Vetoed, but it would connect at Simpevarp/Ekhyddan, which is SE3: SvK describes Ekhyddan–Nybro as crossing snitt 4. Excluded as SE3. https://www.svk.se/contentassets/911ee973719d4638988f2b15e69f0bf2/ekhyddan-nybro-beslut_2015_103122.pdf

- **Stora Vädern/Bråbo (Fred. Olsen, Oskarshamn, 10 × 270 m, 66 MW, withdrawn 2024-03-20 after the KSAU proposed to avstyrka).** Moved here from the main table by the reviewer. VBK gives ELID = SE3 (TIO1148), and the Westander 2024 reconciliation is ambiguous (Kärnebo was 7 turbines applied, 5 at withdrawal), so it is not evidence for SE4. Include only if a grid source puts it in SE4. https://fredolsenrenewables.com/all-projects/stora-vaedern/
- **Rosenholm height increase (Stena/SR Energy, Uppvidinge, 6 × 220 m in place of 16 permitted, samråd 2021).** Dropped after the 2021 no to Horshaga/Älmedal. The park is built (VBK TIO939). https://srenergy.se/app/uploads/2021/02/posters-samrad-rosenholm-210218-web.pdf

### Excluded by the reviewer: height increases on parks that were later built
- **Horshaga/Boestad (11) and Älmedal/Göljhult (9).** These were in the main table as `horshaga-boestad-2019` and `almedal-goljhult`. The Chalmers rows (11 of 11 and 9 of 9 "not granted due to veto") match exactly the turbine counts of the permitted parks. Both parks are built: VBK TIO777 Horshaga has 11 turbines, built 2025, and TIO1139 Älmedal has 9, built 2025. They are the Stena height-increase change applications that Uppvidinge KS/KF refused in spring 2021, and Länsstyrelsen then rejected them (SMP, 2021; paywalled, needs a browser check). Counting them would count built turbines as lost capacity. Westander most likely counts them among its 13 SE4 vetoes in 2021. https://www.smp.se/uppvidinge/stena-ville-bygga-hogre-vindkraftverk-kommunstyrelsen-sager-nej-vi-vill-forst-se-effekten-av-det-som-redan-ar-paborjat-b393bae0/

### Excluded by the reviewer: procedural dismissals (avvisning), not refusals on the merits
In each case the MPD *dismissed* the application because the developer's EIA or consultation was incomplete, and the MMD upheld the dismissal. No authority weighed the project and said no, so these do not fit "refused" in TASK.md. Source for all four: the Darpö list, https://www.naturvardsverket.se/contentassets/3cfac512e28b4aa8b1e75c33781db056/arendelista-vindkraft.pdf
- **Ellanda (Billyvind, Växjö, 5):** MPD 2014-04-17 "avvisas, samråd inte genomförts med försvaret"; MMD 2014-08-13.
- **Lenhovda 4:2 (Billyvind, Uppvidinge, 4):** MPD 2014-03-27 "avvisas mht otillräcklig MKB"; MMD 2014-11-03.
- **Lilla Götestorp (Billyvind, Vetlanda, 4):** MPD 2015-06-26 "avvisas pga dåligt underlag"; MMD 2015-10-29.
- **Skäftesfall (Statkraft Södra, Vetlanda, 8):** MPD 2014-06-11 "avvisning pga MKB inte godkänd"; MMD 2015 rejected the appeal.

### Excluded: granted, pending, pre-2014, SE3, or not a qualifying refusal
- **Granted or pending:**
  - Gårdsryd (Eolus, Nybro): VBK shows "avslagen", but MÖD 2014:36 kept the permit.
  - Gräsås (Aneo, Halmstad): remitted and re-applied 2024, pending.
  - Bräknesbacken (Vasa Vind, Halmstad): granted, appeal pending.
  - Lundåkra (Landskrona) and Staverhult (Ljungby): granted.
  - Björnåsen (Falkenberg): granted 2015 after MMD.
  - Kriegers Flak, Kattegatt Syd, Galene, Kattegatt Offshore: granted.
- **Withdrawn with no source tying the withdrawal to a veto:**
  - Tritteboda (Vattenfall, Sävsjö, 15 turbines, withdrawn 2014-02)
  - Holma (GiroVind, Torsås, 4 turbines, 2015)
  - Strömby (Torsås, 6 turbines, 2017)
  - Kila, Bästhult, Varvhult (EnBW and others, Falkenberg/Hylte)
  - Bondrum (Tomelilla): stopped by Försvarsmakten before application
  - Torsås Videbäcksmåla (Försvarsmakten, 2021)
  - Mjösebo (Högsby; Försvarsmakten)
  - Skruvshult (Arise, Mönsterås; applied 2014-06, withdrawn 2017-09, VBK TIO360); Grönskog (SR Energy, Mönsterås, samråd 2022); Torp (Mönsterås, 2020); Träthult (Eurowind, Högsby, 2023); Gudmundsås (Vetlanda, 2022); Tubbamåla (EnBW, Alvesta, 2026). All are "inte aktuellt" in VBK, and the reviewer found no veto source. Added by the reviewer.
  - Karlsmåla (Oskarshamn; Försvarsmakten)
- **Refusal decided before 2014:** Hamneda (Ljungby, 2013), Harstensbo (Kalmar, 2012), Strömby/Karlshult (Torsås, 2013), Söderto-Mossarp, Ignaberga-Attarp, Ullstorp-Åkeboda (Skåne, 2013), Äskåsen, Ramsjö, Brånalt (Halland, 2011–2013), and all Skåne refusals from 2000–2010 in VBK.
- **SE3 per VBK ELID or geography:**
  - Jönköping län: Palsbo, Gunnilstorp/Tranhult, Åmjölkesbo (vetoed 2024-12), Kullboarp, Lockarp, Kungshult (Tranås, vetoed 2025), Fjällmossen
  - Kalmar län: Rakenäs, Järnforsen (Hultsfred north); Orreklint, Västra Tjust, Tribbhult (Västervik/Vimmerby)
  - Västra Götaland: Håcksvik, Vindåsen, Ommaberget
  - Varberg and Kungsbacka are SE3
  - Ävrö 1:16 (E.ON, Oskarshamn, 3 turbines, MPD avslag 2014 on birds): VBK TIO1309 ELID = SE3 (added by the reviewer)
  - Galatea (Kattegat, 24 km W of Falkenberg, refused 2023-05-15): grid near Ringhals, so SE3 (added by the reviewer)
  - Offshore: Erik Segersäll, Pleione, Skidbladner, Dyning, Baltic Offshore Delta North (all refused 2024-11-04); Långgrund (2024); all 11 refusals of 2026-07-16 (Gulf of Bothnia, Åland Sea, Skagerrak/Västvind, Mareld). None of the 2026 decisions concerns Kattegat or the Halland coast.
- **Not a permit refusal:** Köpinge (Ystad, enforcement against an existing turbine, government 2018); Lilla Kulleryd (Ronneby, government 2022, same type); a Trelleborg single-turbine bygglov (remand); Sörby (Hässleholm, 1 turbine, bygglov/anmälan 2022).

## Methodology

**Sources searched**
1. **Vindbrukskollen.** Downloaded via the Länsstyrelsen geodata ATOM feed (`https://ext-dokument.lansstyrelsen.se/gemensamt/geodata/ATOM/ATOM_ext_foms_val.VBK_miljotillstand_vindkraftverk.xml`). The files are `ext_foms_val.VBK_miljotillstand_projektomrade.zip` (1,403 project areas with an `ELID` = elområde field, status, application and appeal dates and outcomes) and `ext_foms_val.VBK_miljotillstand_vindkraftverk.zip` (turbine positions). Copies are in `data/raw/vindbrukskollen/`. The web UI (vbk.lansstyrelsen.se) refused TLS from this sandbox. VBK covers only permits under miljöbalken, and it lags: projects stopped in samråd usually show as "Samråd" or "Inte aktuellt" with no reason.
2. **Westander Klimat och Energi reports** for Green Power Sweden / Svensk Vindenergi. Copies are in `data/raw/westander/`.
   - *Kommunala vetot landbaserad vindkraft 2021–2025* (2026-02-23)
   - *2020–2024* (2025-04-07)
   - *Statistik om landbaserad vindkraft 2014–2023* (2024)
   - *Tillstånd landbaserad vindkraft 2014–2025* (2026-02-23)
   - *Kommunala vetot i sjöterritoriet 2019–2025* (2026-02-25)
   - the 2025-09-12 summary
3. **Chalmers/Westander reports.** *Kommunala vetot – landbaserad vindkraft* (2023), whose per-application appendix is the main source for 2014–2022, and *Faktorer kommunala vindkraftsbeslut* (2026), whose Appendix 3 lists all kommun decisions 2024 to Aug 2025. Copies are in `data/raw/chalmers/`.
4. **Jan Darpö's case list** "Hur många fick lov?" (Naturvårdsverket, 2021). It lists MPD, MMD, MÖD and government cases up to about 2019. Copy in `data/raw/naturvardsverket/`.
5. **Regeringen.se.** The 2024-11-04 press release and the 13 decision PDFs; Stora Middelgrund (2023-07-27); Hanöbukten (2016-12-20); the status page https://www.regeringen.se/regeringens-politik/miljo-och-klimat/havsbaserad-vindkraft/ (updated 2026-10-13); and the 2026-07-16 decisions.
6. **Other sources.** Developer pages (OX2, Eolus, RWE, Mainstream/Freja, Njordr, Vattenfall, SR Energy, Fred. Olsen, Eurowind, EnBW), kommun protocols, SVT, Sveriges Radio and local papers. Several local papers (Barometern, Smålänningen, SMP, Kristianstadsbladet, NSK) refused automated fetches, so some rows rely on headlines and search snippets. A reviewer should re-check those URLs in a browser.

**How SE4 membership was decided**
- Elområde borders follow grid bottlenecks, not kommun borders, and Svenska kraftnät does not publish a kommun list: https://www.svk.se/om-kraftsystemet/om-elmarknaden/elomraden/ states that "Gränserna mellan elområdena går där det finns strukturella flaskhalsar".
- For onshore rows, the primary basis is VBK's per-project `ELID` attribute, which Länsstyrelsen assigns. In VBK:
  - SE4 only: all of Skåne, Blekinge and Kronoberg; Halland's Laholm, Halmstad, Hylte and Falkenberg; Kalmar län except Västervik and Vimmerby; and Värnamo.
  - SE3 only: Varberg and Kungsbacka.
  - Split SE3/SE4 (per project): Hultsfred, Oskarshamn, Gislaved, Gnosjö, Sävsjö and Vetlanda.
- So SE4 does reach into southern Jönköpings län, but not into Västra Götaland or Östergötland.
- Confidence levels:
  - "high": the row is in an all-SE4 kommun, or VBK says SE4 and the location is clear.
  - "medium": VBK says SE4 but the kommun is split.
  - "low": no row is left at low after review. Stora Vädern (VBK SE3) was moved to the uncertain list. Some rows carry a separate *refusal* confidence: Trolleholm, Liasjön, Sjollen and Skögle.
- For offshore rows the basis is the stated grid connection (Svenska kraftnät station or landfall) where the source gives one. Otherwise it is the nearest coast. Stations such as Nybro, Hemsjö, Karlshamn/Sternö, Hurva, the Barsebäck–Hurva line and Breared (Halmstad) are SE4. Ringhals (Varberg) is SE3, which matters for Stora Middelgrund. Ekhyddan/Simpevarp is SE3: the Ekhyddan–Nybro line crosses snitt 4.

**Inclusion rules**
- A refusal decided on or after 2014-01-01 is in scope, even if the application was filed earlier (e.g. Bräkne-Hoby, Blekinge Offshore 2016).
- Withdrawals are included only when a source links them to a veto or to the kommun's stated no.
- Change applications for parks that were already built or permitted are excluded (Värnanäs, the Uppvidinge height increases).
- Turbine counts follow the decided application (Chalmers) where VBK positions differ. Both figures are noted.

**Known gaps**
1. **Westander's 2021 SE4 vetoes cannot be fully named.** Westander counts 13 projects and 215 turbines in 2021. This index has 5 projects and 53 turbines. The reviewer attributes 2 more projects (20 turbines) to the Horshaga and Älmedal height increases, which are excluded because the parks were built. That leaves about 6 projects and about 140 turbines unnamed. By län arithmetic: roughly 1–2 in Kronoberg (Hökanäs-Hovgård, 37, is the best candidate; SR Energy calls it "politiskt svårframkomligt"), about 3 in Kalmar län SE4 and about 2 in Skåne. A search of Kalmar KF 2021 protocols found no Läckeby decision, Mönsterås' Grönskog/Kärnebo are not 2021, and no 2021 onshore veto was found in Skåne. Uppvidinge's 2021 minutes are not online. Westander does not publish project names for 2021–2024. The gap is a documented undercount, so the index is conservative here.
2. **MW is unknown for most onshore rows** (42 of 53). Step 2b will need per-project MW, or an estimate from turbine count × era-typical rating.
3. **Offshore overlaps** are now handled with `site_group`. Triton, Skåne HVP and Arkona share corner points (south-skane-eez). Neptunus and Cirrus overlap on the maps. Beta has no published coordinates; it is grouped with them, which is conservative. Södra Victoria (Södra Midsjöbanken, ~50 km east) and Aurora (east of Öland) overlap nothing.
4. **Dates.** For several veto rows the date of the kommun decision is only approximate (BivaTrygg, Trolleholm, Sydkustens vind, Blekinge Offshore 2024).
5. **Pre-2021 early-stage vetoes** (before samråd) are poorly documented anywhere. The Chalmers report gives aggregate counts only: 365 turbines in 15 samråd-stage projects 2014–2019, and 664 turbines in 27 projects 2020–2022, nationwide.
6. **VBK coordinates** for Högehult, Kånna, Skäckarp and Gräsgärde were missing or broken at turbine level, so the area centroid was used. Some areas, e.g. Kalmar/Nybro Ebbegärde, span two kommuner.

## Totals

**TOML-based totals after rule A (2026-12-17; these supersede the index-era tables below for anything the simulation uses):** counted and in scope, from `data/wind-parks/*.toml` (`overlap.counted` and `in_scope`, nameplate as in the TOMLs): **48 sites, 16 583.1 MW** (before rule A: 51 sites, 17 012.1 MW; BivaTrygg 133 MW and Grindtorpet 56 MW went out, then Sjollen 240 MW after review-final-2). The page's SE4 set is 47 parks (Aurora, uncertain zone, excluded). Liasjön and Taggen were already out.

All figures are recomputed by the reviewer from the corrected table. "Gross" sums every row. "Counted" sums only rows with `counted = yes`, one per site_group. Turbines and MW are as applied for. MW sums cover only rows where MW is known.

**By onshore / offshore**

| kind | rows | turbines (gross) | MW known (gross) | counted sites | turbines (counted) | MW known (counted) | counted rows with MW unknown |
|---|---|---|---|---|---|---|---|
| onshore | 46 | 433 (+ Trollestorp ?) | 310 | 43 | 411 | 289 | 35 |
| offshore | 15 | 2 305 | 25 940 | 10 | 1 534 | 15 100 | 2 (Valgrundet, Sjollen) |
| **total** | **61** | **2 738** | **26 250** | **53** | **1 945** | **15 389** | 37 |

Plus 7 partial refusals with 36 turbines, listed above and not included in these totals.

**Counted offshore capacity: 15.1 GW across 10 sites** (8 with known MW):
- Arkona 1.4 (south-skane-eez; the smallest of three on a tie, since all three were refused by the government at application stage)
- Cirrus 2.0 (blekinge-eez; the smallest of three)
- Södra Victoria 2.0
- Aurora 5.5
- Stora Middelgrund 0.9
- Blekinge Offshore 2016 2.5 (furthest in permitting of the two Hanöbukten applications)
- Taggen 0.3
- Sydkustens vind 0.5
- Valgrundet and Sjollen, MW unknown

Sensitivities: without Aurora (SE4 "medium") it is 9.6 GW. Without Aurora and Stora Middelgrund (both zone "medium") it is 8.7 GW. If Baltic Offshore Beta is a separate site from Neptunus/Cirrus (no coordinates found), add 3.34 GW.

**By refuser (gross rows / turbines / MW known)**

| refuser | onshore | offshore |
|---|---|---|
| municipality (incl. veto-driven withdrawals) | 34 / 301 / 122 | 4 / 111 / 800 (+2 MW unknown) |
| county_board (→court) | 7 / 58 / – | – |
| court (after MPD grant) | 2 / 42 / 186 | – |
| government | 1 / 22 / – (Bräkne-Hoby, Löfven I, defence) | 10 / 2 124 / 24 140 (Kristersson: 9 in 2024 on defence grounds, plus Stora Middelgrund 2023 on nature grounds; Löfven I: Blekinge Offshore 2016) |
| withdrawn after Försvarsmakten objection | – | 1 / 70 / 1 000 (Blekinge Offshore 2024, not counted) |
| unknown | 2 / 10 / 2 (Ulatofta, Skögle) | – |

**By year, onshore municipal vetoes compared with Westander (2021–2025, SE4, all stages)**

| year | this index (projects / turbines) | Westander SE4 vetoes | note |
|---|---|---|---|
| 2021 | 5 / 53 | 13 / 215 | +2 / 20 explained by the excluded Horshaga/Älmedal height increases; about 6 / 140 still unnamed |
| 2022 | 1 / 3 | 1 / 3 | Sällebråten |
| 2023 | 1 / 12 | 1 / 12 | Aspeland |
| 2024 | 2 / 9 (Kärnebo 7, Stora Moshult 2) | 2 / 17 | Stora Vädern (10, VBK SE3) would close it; left out |
| 2025 | 10 / 115 | 10 / 120 | same 10 kommuner |
| **total** | **19 / 192** | **27 / 367** | |

**Reconciliation with Westander**
- **2022, 2023 and 2025 match.** 2025 has the same 10 kommuner as Westander's 2025 appendix list. The Skåne 2025 subtotal (29 = Liasjön 10 + BivaTrygg 19) and the Kronoberg subtotal (31) match exactly. The 5-turbine gap is therefore in Kalmar län, where Westander's 4 Kalmar 2025 vetoes include Åtvidaberg (Östergötland).
- **2024.** Westander's 17 turbines can be read as Kärnebo 7 + Stora Vädern 10, but VBK says Stora Vädern is SE3, so it stays on the uncertain list.
- **2021 is the gap.** See Known gaps #1.
- **Applications 2014–2025.** Westander's *Tillstånd 2014–2025* gives 64 decided SE4 applications, 43 of them refused (Skåne 5 applications / 48 turbines, all refused; Halland 3 / 10 with 4 granted). After this review the index has fewer whole application-stage refusals than before, because 4 dismissals and 2 height increases were removed. Westander counts avvisningar and withdrawals as "not granted", so its totals are expected to be higher than ours.

## Review changes

Applied 2026-12-13 by agent "2a-review". The full findings and evidence are in `research/review-2a-index.md`.

**Removed from the main table (7 rows, 59 turbines):**
- `horshaga-boestad-2019` (11) and `almedal-goljhult` (9): height increases on parks that were later built (VBK TIO777/TIO1139).
- `ellanda` (5), `lenhovda` (4), `lilla-gotestorp` (4) and `skaftesfall` (8): procedural dismissals (avvisning), not refusals.
- `stora-vadern` (10): VBK ELID SE3. Moved to the uncertain list.

**New columns:** `site_group` and `counted`, following the TASK.md overlap rule. Five groups:
- `south-skane-eez`: Arkona counted.
- `blekinge-eez`: Cirrus counted.
- `hanobukten-blekinge-offshore`: 2016 counted.
- `uppvidinge-bostorp`: 2017 counted.
- `vetlanda-stora-moshult`: 2024 counted.

**Changed rows:**
- `asmoarp-navlinge`: 20 → 12 turbines (revised application).
- `herrakra-vraneke`: flagged as a duplicate of `bostorp-2017` (not counted).
- `bostorp-2017`: added the Uppvidinge Energi applicant.
- `mortelek`: year 2017 → 2016.
- `karsamala`: noted MMD 2022.
- `trolleholm`, `liasjon` and `sjollen`: refusal confidence lowered to medium, with reasons.
- `skogle`: refusal confidence low.
- `karnebo`: noted the partial withdrawal.
- `stora-moshult`: added the kommun Nej 2024-04.
- Government rows now name the government: Löfven I for Bräkne-Hoby and Blekinge Offshore 2016, Kristersson for the 2024 batch and Stora Middelgrund.
- `aurora`: SE4 confidence low → medium, centroid corrected to 56.67, 17.64 (east of Öland).
- `stora-middelgrund`: SE4 confidence high → medium. Kårarp is not supported, Ringhals (SE3) is possible, and the decision was an amendment refusal on nature grounds.
- `blekinge-offshore-2024`: refuser changed to "withdrawn after Försvarsmakten objection". Karlshamn vetoed only 7 of 70 turbines and Sölvesborg tillstyrkte.
- `taggen`: refusers are Kristianstad and Sölvesborg. It was an amendment to an unbuilt 2011 permit.
- Offshore confidence notes updated for Skåne HVP, Arkona, Neptunus and Beta.
- Coordinates updated for Södra Victoria and Stora Middelgrund.

**Added to the excluded lists:**
- Ävrö (SE3)
- Galatea (SE3)
- Skruvshult, Grönskog, Torp, Träthult, Gudmundsås and Tubbamåla (no veto source)
- Rosenholm height increase

**Totals and Known gaps #1 and #3 rewritten.**

No new main-table rows were added. The 2021 gap search did not find a named SE4 veto with a source.
