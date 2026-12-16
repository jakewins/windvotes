# Review of step 15A: index of refused SE3 wind projects

Reviewer: the 15A adversarial index reviewer, 2026-12-17. This review covers `data/wind-parks-se3/INDEX.md` as merged by the 15A index editor from fragments r1–r6 (117 rows), checked against the team rules (`15a/RULES.md`) and the lieutenant's decisions (`15a/LEAD-DECISIONS.md`). The fixes below are applied in INDEX.md (see its "Review changes" section). All sources were accessed on 2026-12-17.

## Verdict

**OK with caveats, after the fixes.** Coverage is good:
- Every VBK SE3 "Avslag" area decided from 2014 on is accounted for.
- Every Chalmers 2023 EO3 row with turbines not granted is accounted for.
- Every Darpö SE3 refusal is accounted for.
- Every regeringen.se offshore refusal is accounted for.

The totals arithmetic was correct. The review found:
- **One missed veto with a published source:** Mörtsjö.
- **Three samråd vetoes left in Uncertain** that LEAD-DECISIONS #5 puts in the table: the Gagnef/Leksand trio.
- **One wrong site group:** Forsviden Norra and Forsviden Södra do not overlap.
- **One site that was later granted:** Ekesbo, which overlaps Strängsered.
- **One wrong refuser:** Trollugnsberget was a kommun veto, not a county-board refusal.
- **One stale "not final" flag:** Näsudden Öst.
- **Small figure errors:** Västerlisa and Galmsjömyran.

Net effect: counted onshore goes up from 5 471 to 6 024 MW (+553 MW), and from 92 to 96 counted rows. The added rows are all at refusal confidence medium. The share of counted onshore MW at confidence "medium" rises from 32.5 % to 37.2 %.

| | Rows | Counted sites | Turbines (counted) | MW central (counted) |
|---|---|---|---|---|
| Before | 117 | 104 | 1 905 | 21 448 |
| After | 120 | 108 | 1 997 | 22 001 |
| of which onshore, after | 104 | 96 | 1 176 | 6 024 |

## Method

- **VBK sweep.** I took every SE3 (or null-ELID) project area in the export with ANS_UTFALL or OVERKL_UTF = "Avslag" and a decision in 2014 or later, or Avslag with no date: 68 areas. Each one was matched against the INDEX text by TIO id. All are in the table, are named as same-project sub-areas, or are excluded with a reason.
- **VBK withdrawals.** I also swept every SE3 area with an application or samråd withdrawn in 2014 or later. Only three were not cited anywhere: TIO114 Anga and TIO455 Lojstahed (samråd only, in the fragments) and TIO793 Lejdebergen, which was granted.
- **ELID check.** I checked the ELID of every TIO cited in the main table: all are SE3, and none is "Uppförd".
- **Chalmers 2023.** I parsed the appendix (537949) for all SE3 län rows with turbines not granted. All are covered: in the table, under partial refusals, or excluded with a reason (Lunnekullen, Norrberget, Lyckås, Boarp 2022, Väddö Tomta in Uncertain). The SE4-side Kalmar and Halland rows are in the SE4 set.
- **Chalmers 2026.** I read all 48 rows of Appendix 3 (553097). One SE3 "Nej" was missing from the table: **Mörtsjö**.
- **Darpö list.** I converted the list to text and read every SE3 case with avslag, undanröjande or veto, more than 30 cases in total. That reading confirms Buråsen (MPD granted, MMD refused; VBK's MPD "Avslag" is a VBK error), Stigared, Nyckelhult (re-decision 2015-10-21), Häljelöt, Trysslinge (47 × 210 m), Ekesbo/Gullered (labels correct) and Vartofta. Older Darpö cases in Västra Götaland are either in the table or decided before 2014.
- **Westander 2021–2025 veto report.** I compared the 2025 per-kommun list and the 2021–25 per-län tables with the table. 2025 now reconciles for Dalarna: Avesta ×2, Gagnef ×4, Hedemora, Leksand ×2 and Smedjebacken ×2 (Trollugnsberget for the ansökan veto, Styggtjärnsberget for the samråd veto). The Westander H1 2026 note (via sub-agent) counts 9 SE3 vetoes / 90 turbines.
- **Offshore.** I read the regeringen.se status page. It lists 26 refusals and 6 grants, and each refusal is placed:
  - SE3 rows: Långgrund, Mareld, Dyning, Skidbladner, Delta North, Najaderna, Erik Segersäll, Olof Skötkonung, Pleione, Västvind.
  - Pending rows: Gävle Öst, Sylen.
  - SE2/SE1 excluded: Lambda North, Sigma, Eystrasalt, Gretas Klackar 1, Polargrund.
  - SE4 set: Arkona, Aurora, Beta, Cirrus, Neptunus, Skåne HVP, Stora Middelgrund, Södra Victoria, Triton.
  - The Mareld and Västvind decision PDFs were read and their quotes match: "Regeringen avslår Mareld Green Energy AB:s ansökan" and "Regeringen avslår West Wind Offshore AB:s ansökan".
- **Polygon overlap.** I parsed the VBK geometries with a small WKB reader (no GIS library available) and computed grid-sampled area overlap:
  - for every site group;
  - for every main-table area against every granted, built or appealed area, to catch "later approved on the same site".
- **Duplicates.** I checked slugs within the table and against `data/wind-parks/*.toml` and the SE4 INDEX. There are no collisions and no project is in both sets.
- **Source spot checks.** A sub-agent checked 30 rows against their primary sources: the 15 largest onshore rows plus Rosberget, Tribbhult, Siksberget, Skansen II, Garpenberg, Eriksbråtberget, Björnetjärnsberget, Hagåsen, Älgfallet, Västerlisa, Gästared, Höverö, Stigared/Boarp, Buråsen, Odensvi, Skottfjället, Stora Vädern, Galmsjömyran, Näsudden Öst and Våssberg. A second sub-agent searched the web for missing large SE3 refusals from 2014 to 2026 and checked the open items: Gagnef/Leksand, Trollugnsberget, Röknölen, Sjönnebol, Lunnekullen, Årjäng NO, Kesemossen, 2026 vetoes and Ulvås. Together with the Darpö reading, the offshore PDFs and the Chalmers rows, more than 25 rows were checked against primary text, including all 15 largest.

## Findings

Severity: **B** = blocking (wrong count or MW), **S** = should fix, **N** = nit. All are resolved in INDEX.md unless marked open.

### Misses

1. **B: Mörtsjö (SR Energy, Finspång, VBK TIO897, 34 positions × 270 m) is a veto with a published source.**
   - Chalmers 2026 Appendix 3: "Finspång SR Energy Mörtsjö 2024-04 Nej" (https://research.chalmers.se/publication/553097/file/553097_Fulltext.pdf).
   - The index listed it as "withdrawn with no veto source" and named it only as a candidate for the unnamed Westander Östergötland veto (1 / 26).
   - Finspång's TÖP vind (KF 2025-09-24) leaves no area suitable for wind.
   - **Added** as municipality 2024, consultation, refusal medium. MW central is est 26 × 6.8 = 177, where 26 is the Westander residual (inferred); the VBK samråd layout has 34 positions. The Östergötland reconciliation is now exact.
2. **B: Hissberget, Långsberget (Vasa Vind, 10 × 260 m each) and Lejmyran (Galileo Empower, 24 turbines) were left in Uncertain against LEAD-DECISIONS #5.**
   - Westander 2025 lists Gagnef with 3 × "Samråd Veto" plus 1 Ansökan veto (Rosberget), and Leksand with 2 × "Samråd Veto".
   - These three are the only Gagnef samråd projects in VBK. Hissberget and Långsberget straddle Gagnef and Leksand.
   - SR, 2025-10-09: "Gagnefs politiker säger nej till all storskalig vindkraft i framtiden" (https://www.sverigesradio.se/artikel/beslutet-gagnef-sager-nej-till-vindkraftsparker).
   - Gagnef's samrådsredogörelse (2026-03): "De övriga projekten kom aldrig så långt med en formell ansökan".
   - VBK still shows them in Samråd, but there is no evidence of continuation. #5 therefore puts them in the main table at medium.
   - **Added** (290 MW est). The per-project identification is inferred from the Westander counts. The Leksand KS 2025-09-08 PDF (403) and the Gagnef KS 2025-12-16 protocol (404) need a human browser check.
3. **S (open, lead decision): Galleråberget (Zephyr, Älvkarleby, 30 × 285 m, ~204 MW).**
   - LEAD-DECISIONS #3 excluded it as a Försvarsmakten-objection stop.
   - But the kommunstyrelse was unanimously against it. SR: "Kommunstyrelsen är enig om att de inte vill ha parken där" (https://www.sverigesradio.se/artikel/politiker-i-alvkarleby-eniga-sager-nej-till-energipark).
   - Westander's H1 2026 note counts exactly one Uppsala veto of 30 turbines.
   - This differs from the Taggen precedent, where no kommun had decided. **Moved to Uncertain with a recommendation to count it.**
4. **N (open): Äspäng** (Töreboda/Mariestad, 9 × 330 m). Mariestad's KSAU advised against it in March 2026 (Mariestads-Tidningen, paywalled). No Töreboda decision was found. Added to Uncertain.
5. **N: no other large SE3 refusal was found.** Kesemossen was granted (MMD 2026-06, eolus.com). Gävle tillstyrkte Hamrånge and Gävle Norra (2026). Hultsfred's Ryningsnäs is SE4 by VBK.

### Wrong inclusions or wrong counting

6. **B: `gotland-forsviden` site group was wrong.**
   - The VBK polygons of Forsviden Norra (TIO191) and Forsviden Södra (TIO934) share 0 % of their area.
   - The editor had noted "the polygons were not compared".
   - The applicants also differ: wpd/Forsvidar and Forsviden Vind.
   - **Group dissolved; Södra counted** (+17 turbines, +85 MW). The 2024 Forsviden samråd (TIO1301) lies wholly inside Södra.
7. **S: Ekesbo (3 × 180 m, 9 MW) sits on a site that was later granted.**
   - 63 % of the Ekesbo area lies inside TIO383 Strängsered (Tekniska verken), which got MPD Bifall for 5 × 250 m on 2026-01-20 (VBK; status Överklagad).
   - TASK.md excludes parks later approved on the same site.
   - The permit is not final, so **moved to Uncertain** rather than Excluded. It comes back in if the permit is quashed.
   - The same overlap test found no other main-table site that was later granted or built. Näsudden Öst overlaps the existing Näsudden parks, but it is a repowering and is flagged as one.
8. **S: Trollugnsberget's refuser was wrong.**
   - Smedjebacken KS, 2025-12-09: "Kommunen vill inte tillstyrka något ytterligare vindkraftsprojekt innan det finns en modell för ersättning till lokalsamhället". It refers back to KS § 63/2025 and KF § 41/2024.
   - NLT, 2026-01-16: "Huvudskälet är att Smedjebackens kommun – som har vetorätt – två gånger valt att vare sig tillstyrka eller avstyrka projektet."
   - **Refuser changed to `municipality→county_board`**, which fills Westander's "Smedjebacken Ansökan Veto".
   - **MW central changed** from est 204 to OX2's stated 220 MW (max 27 turbines; the VBK count of 30 is kept as the as-applied maximum).
   - Sources: https://www.smedjebacken.se/download/18.2069563719afccef1b15e54/1765285386464/Protokoll%20ks%20%C2%A7%20155-185.pdf, https://www.nyaludvikatidning.se/2026-01-16/bakslag-for-ox2-ansokan-om-vindkraft-avslas/, https://www.ox2.com/projects/trollugnsberget.
9. **S: Näsudden Öst is final, not "under appeal".** VBK TIO525 has LAGAKRAFT 2025-02-24 and status "Tillståndsansökan avslagen". The flag was removed. The repowering caveat stays.
10. **N: Västerlisa** has VBK PLAN_EFFEKT_TOT 42 and Akt_verk 7, so MW was changed from 48 to 42. The press release is a coalition pledge ("Vi kommer inte godkänna vindkraft i Länna"), not a decision, so the refusal stays medium.
11. **N (open, lead may decide): Skottfjället.**
    - The KF veto of 2021-09-28 was annulled by Förvaltningsrätten (Bohusläningen 2021-12-13: "Det beslut som tagits är olagligt").
    - No new decision was found, and no permit was found either. The 2021 application is not in VBK.
    - Chalmers 2023 still counts 8 of 8 turbines vetoed.
    - Kept at medium, flagged in the row. A strict reading would move it to Uncertain (−48 MW).
12. **N: smaller corrections in the row text.**
    - Stormossen: Avesta is a third kommun (Avesta KF avstyrkte in May 2026).
    - Hälsingeskogen: VBK laga kraft 2023-03-23, so the decisive year may be 2023 (the year was left at 2022).
    - Kranshällarna: the cited SVT article does not name the project; it only says "between Skultuna and Surahammar".
    - Galmsjömyran: OX2 gives 16 turbines, VBK 17.

### Checked and fine

- **Lunnekullen.** The government refused it on 2013-02-14, and HFD upheld that on rättsprövning on 2014-04-28 (https://lagen.nu/dom/hfd/2014/not/23). The exclusion as a pre-2014 refusal is correct.
- **Årjäng NO.** No court ruling was found (VBK TIO62 laga kraft 2014-07-14). It stays in Uncertain. A court check is needed.
- **Röknölen.** SVT (2022-05-05) says "Frågan om att använda det kommunala vetot ... kom därför aldrig upp i Torsby kommun". It stays in Uncertain, which supports LEAD-DECISIONS #6.
- **Other site groups.** Polygon overlap confirms Kinda (both Hycklinge areas lie 99–100 % inside Gröninge), Örserum/Mällby (98 %), Valdemarsvik (50–65 %), Buråsen/Ed SV (78–86 %), Skansen (94 %), Hjärtsöla (77–93 %) and Åmjölkesbo (the 2025 position lies inside the 2017 area). The tie-breaking follows LEAD-DECISIONS #1.
- **Boarp/Stigared.** One VBK area (TIO1099, 25 × 240 m). Darpö has only Stigared, Chalmers has two rows, and the case stays open in Uncertain. If they are one site, the tie rule would count Stigared (30 MW) and drop Boarp (105 MW).
- **Zones.** All cited TIOs have ELID SE3. The border kommuner (Ovanåker, Oskarshamn, Vetlanda, Gislaved, Gnosjö, Hultsfred) follow VBK. Ingarp (not in VBK) stays at zone medium. Pleione's "Gotland eller Sveriges fastland" leaves a small SE4 risk on the mainland option; it was left at medium-high.
- **Totals.** The pre-review arithmetic reproduced exactly: 115 gross rows, 2 255 turbines and 26 017 MW; counted 104 rows, 1 905 turbines and 21 448 MW; onshore 5 471 MW. The TOML-scope cut-offs also reproduced. All totals, the by-refuser and by-län figures, the confidence shares and the TOML scope have been recomputed after the changes.

## Changes for TOML authors (sync list)

| slug | change |
|---|---|
| `mortsjo` | **new row**, counted; municipality 2024, consultation; 34 positions (VBK), est 26 × 6.8 = 177 MW; TIO897; Chalmers 2026 source |
| `hissberget` | **new row**, counted; municipality 2025, consultation; 10 × 260 m, est 66 MW; TIO622 |
| `langsberget` | **new row**, counted; municipality 2025, consultation; 10 × 260 m, est 66 MW; TIO1105 |
| `lejmyran` | **new row**, counted; municipality 2025, consultation; 24, est 158 MW; TIO969 |
| `ekesbo` | **removed** (to Uncertain: site later granted as Strängsered) |
| `forsviden-sodra` | counted no → **yes**; site_group → none |
| `forsviden-norra` | site_group `gotland-forsviden` → none (still counted) |
| `trollugnsberget` | refuser → `municipality→county_board`; MW central 204 est → 220 stated (OX2, max 27 turbines); grounds = no tillstyrkan |
| `nasudden-ost` | final: no → **final** (VBK laga kraft 2025-02-24) |
| `vasterlisa` | MW 48 → 42 |
| `stormossen-sandviken` | kommun + Avesta (text) |

## Open items for the lead

- Galleråberget (recommend IN, +204 MW).
- Skottfjället (keep at medium, or move to Uncertain).
- Boarp/Stigared overlap.
- Äspäng.
- The 2026 VG vetoes: Westander counts 4 / 28; Gästared and Höverö are named.
- Pages needing a human browser check: Leksand KS 2025-09-08, Gagnef KS 2025-12-16, Mariestads-Tidningen (Äspäng), gd.se (Sandviken 2026), Vattenfall Näsudden and Västra Tjust pages.
