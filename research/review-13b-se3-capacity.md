# Review of step 13b: rough refused SE3 wind capacity

Reviewer: agent "13b-review" (adversarial), 2026-12-16. Reviewed commit cdb5b81: `research/13b-se3-refused-capacity.md`, `data/se3-refused-rough.csv` and its README. All sources below were accessed 2026-12-16.

## Result after review

| | low | central | high |
|---|---|---|---|
| onshore | 4.6 GW | 7.3 GW | 11.0 GW |
| offshore | 13.2 GW | **17.5 GW** (was 17.8) | **25.3 GW** (was 24.8) |
| total | 17.9 GW | **24.7 GW** (was 25.0) | **36.2 GW** (was 35.8) |

By decision type (central): government 14.2 GW (was 14.5), municipality 8.6 GW, county board/court 2.0 GW. The order of magnitude does not change: SE3 refused capacity is about 1.4 times the SE4 set.

## Findings

No high-severity findings. All subagent quotes I re-fetched were genuine and matched their sources. The arithmetic reproduces exactly.

### Medium

- **M1. Västvind was counted in full in central although a granted park lies inside it.** The Västvind MKB's table of nearby projects says that Poseidon Syd (granted 2024-11-04 as part of Poseidon) "Ligger i sin helhet inom Västvind vindkraftpark". Västvind covers 130 km². Galatea was made high-only for the same reason (its site went to a granted project), so counting all 1 000 MW of Västvind in central is inconsistent. **Fixed:** central is now about 700 MW (1 000 minus Poseidon Syd, which is ~285 MW per GEM, a secondary source; marked as an estimate). Low stays 0 and high stays 1 000.
- **M2. Gävle Öst's zone treatment is inconsistent with the SE2 exclusions.** The Finnish Espoo response places it "about 80 km east of Söderhamn and about 65 km from the Swedish island of Agö outside Hudiksvall". That is further north than Sylen (59 km from Söderhamn), which the draft excludes as SE2. Its 4.86 GW in "high" is generous. I relabelled it "leans SE2" but kept it in high so the high case does not move. The lead may drop it, which would put high at 31.4 GW.
- **M3. The 13a β cannot be applied linearly to this capacity.** This step is still open (13b asked for it; the author deferred it). A rough production proxy for the central case is 7.3 GW × ~0.30 + 17.5 GW × ~0.45 ≈ 10 GW mean. Step 13a's largest observed SE3 wind is 3.87 GW (p99 ≈ 3.6 GW). So the added production is about 2.5 times the maximum in the β sample, and any "50 % / 100 % built" number from β × MW is far outside the data. The lead should present it as an extrapolation, or cap it.
- **M4. The onshore central rests on one-zone calibration and an assumed phase split.**
  - I re-derived A, B and C from the local Westander and Chalmers PDFs:
    - Table 3.4 gives EO3 1 793 / 647 and EO4 663 / 216.
    - The veto table gives EO3 928 and EO4 367.
    - Chalmers gives EO3 1 419 / 610 / 809 with 444 vetoed, EO4 170 of 1 410, and "minst 365 verk i 15 projekt i samråd".
    - With these, the SE4 formula does give 722 (447 + 231 + 44). The calibration against 411 and 551 is used as described.
  - The 0.629 pre-application share is reasonable for EO3. Westander's 2025 kommun list (veto report pp. 21–22) has 29 EO3 vetoes:
    - 12 at application stage, 15 in samråd and 2 before samråd. That is 17/29 = 0.59 of projects before application, against 25/43 = 0.58 nationally in 2025.
    - EO3 is concentrated in 2021 and 2025 (342 and 330 of 928 turbines), the two years with the highest pre-application shares.
  - The bias is that 2022–2024 nationally were mostly application-stage (9/15, 6/8, 12/17 projects). Weighting the per-year national project shares by EO3 turbines gives about 0.53 by projects. Scaled by the national turbine/project ratio, that is about 0.65 by turbines. So B is uncertain by roughly ±0.4 GW at central, which the low/high range already covers. No change.
  - Westander's "ej beviljade" includes withdrawals (19 % of applications, "oftast eftersom kommunen har meddelat att den kommer att lägga in sitt veto"). These are mostly veto-driven, so they belong in our definition, and the SE4 calibration absorbs the rest. No change.

### Low

- **L1. The Västvind grid-point quote was not in the source.** The draft quoted "anslutningspunkter … vid Hisingen Göteborg alternativt i Stenungsund", but the MKB has "en nordlig utredningskorridor med anslutningspunkt på Tjörn och en sydlig utredningskorridor med anslutningspunkt på Hisingen". Stenungsund appears only as a town name. Both points are SE3, so the zone is unaffected. **Fixed** in the table, the zone list and the CSV.
- **L2. The Najaderna/Olof Skötkonung overlap quote had no URL.** It was attributed to the "Sylen MKB as reported by the research subagent". I replaced it with a quote I verified from the Najaderna MKB: "Olof Skötkonung har inkluderats eftersom det delvis överlappar med Najaderna vindkraftpark". The MKB says "delvis", so the overlap is real but partial. Keeping one per site is the TASK rule and is conservative.
- **L3. Långgrund's MW reasoning was wrong.** The draft said "12.5 TWh at ~6000 h ≈ 2 GW", but 6 000 full-load hours (a capacity factor of 68 %) is not credible for the Baltic. 167 turbines at a 335 m tip height means 12–15 MW machines, or 2.0–2.5 GW. **Fixed:** central stays 2 000; high is now 2 505 (167 × 15 MW), up from 2 046.
- **L4. Erik Segersäll vs Skidbladner: probably adjacent, overlap still unproven.** Both lie just north of Gotska Sandön:
  - Skidbladner covers 1 423 km² and its west end borders the Gotska Sandön–Salvorev Natura area (SMHI).
  - Erik Segersäll covers 1 098 km² and lies 28–32 km north of the island (Deep Wind consultation).
  - The Pleione MKB lists them at "110 N" and "112 N" of Pleione.
  The low case already counts only one. The text is updated. **Dyning vs Långgrund cannot overlap much:** Dyning is in the EEZ ~45 km SE of Oxelösund (Freja press release), and Långgrund is in the territorial sea 16–24 km off the coast. The text is updated.
- **L5. Simpevarp's finality is weaker than the other items.** Cloudberry's page still says "Status Samråd inom tillståndsprocessen" (Vänerhavet's says "Projektutvecklingen är för närvarande pausad", citing Mariestad's spring-2024 position). Westander counts Oskarshamn 95 + Borgholm 3 as vetoes, and INDEX.md accepted it under the same rule. Kept; flagged.
- **L6. The Mareld developer label "Freja Offshore" is unverified.** The applicant in the Länsstyrelsen document is "Mareld Green Energy AB". The Västvind MKB lists "Hexicon AB" for Mareld. MW and zone are unaffected. I added the Länsstyrelsen text "förnybar elproduktion i elområde 3" to the zone basis.
- **L7. Delta North is being re-launched.** The 2026 Espoo document says it is being developed "with the same design and within the same geographical area". That does not undo the 2024-11-04 refusal under our rules (re-applications share a site), but it is worth knowing.
- **L8. Asymmetric range.** Low applies both the calibration and −15 % on ratings. High applies neither the calibration nor the exclusions, and adds +15 %. That is acceptable for a scoping bound, but "high" is not a symmetric 1σ.

## What I verified

- **Arithmetic.** Recomputed from the CSV: 17 855 / 25 049 / 35 778 MW before the fixes and 17 855 / 24 749 / 36 237 after. Gross onshore is 9 532 MW, which gives 4 610 / 7 273 / 10 962. The A, B and C ratings reproduce (A = 5 478–5 483 MW, B = 6.256 MW per turbine). The decision-type split reproduces.
- **regeringen.se status page** (fetched; "Uppdaterad 13 oktober 2026"):
  - Every offshore date in the CSV matches.
  - The 2026-07-16 press release lists 11 refusals (Lambda North, Sigma, Eystrasalt, Gretas Klackar 1, Gävle Öst, Mareld, Najaderna, Olof Skötkonung, Polargrund, Sylen, Västvind) and 2 grants (Fyrskeppet, 54 km E of Söderhamn; Vidar, 35 km SW of Strömstad).
  - Fyrskeppet lies 15 km from Najaderna (Najaderna MKB), so there is no overlap.
- **Defence grounds.** The 2024-11-04 decision PDFs (Erik Segersäll, Dyning, Skidbladner) and the 2026 Västvind decision each say "Försvarsmakten bedömer att vindkraftsparken kommer i konflikt med riksintresse för totalförsvaret". Västvind's territorial part in Kungälv/Öckerö was also refused. Galatea: "Försvarsmakten avstyrker ansökan såvitt avser området Galatea" and "Ansökan bör därför avslås i den del som avser Galatea" (KN2023/01077).
- **Quotes re-fetched; each matched its source** (the seven the author had not re-fetched, plus spot checks):
  - Mareld (Länsstyrelsen PDF): "cirka 2 500 MW", 165 turbines.
  - Olof Skötkonung (teknisk beskrivning): "Tillstånd söks för upp till 70 vindkraftverk … cirka 1400-1625 MW".
  - Najaderna MKB: "maximalt 67 vindkraftverk … installerad effekt på cirka 1 700 MW".
  - Gävle Öst (SYKE): "324 wind turbines … approx. 4,860 megawatts (MW)".
  - Galatea (regeringsbeslut): "cirka 1700 megawatt och omfatta upp till 101 vindkraftverk, varav upp till 80 … Galatea".
  - Simpevarp (Cloudberry): "Planerad effekt 800 MW … Max 98 verk".
  - Vänerhavet (Cloudberry): "Runt 500 - 1000 MW".
  - Spot checks: Delta North (Espoo 2026: "Approx. 2100 MW"; "denied … on 4 November"), Pleione MKB ("1,05 GW"; "anslutas till Gotland eller Sveriges fastland"), Dyning (Freja: "up-to 2.5 GW", "approximately 45 kilometers southeast of Oxelösund"), Långgrund (Svea Vind: "max 167", "12,5 TWh"), Västvind MKB ("cirka 1000 MW").
  - Långgrund SVT article: its existence and content are confirmed by search; the text was not fetched.
- **Westander territorial-sea report (local PDF).** Every SE3 kommun veto is accounted for: Borgholm 3 and Oskarshamn 95 (Simpevarp), Mariestad 67 (Vänerhavet), Trosa 63, Oxelösund 58, Norrköping 23 and Nyköping 19 (Långgrund, with Söderköping tillstyrkan 4 = 167), Öckerö 14 (Västvind), and Gävle 26 (unidentified, high only). There are no missed SE3 items.
- **No double counting with SE4.** None of the counted rows is in `data/wind-parks/` (checked against the TOML list and INDEX.md). Simpevarp, Galatea and the Baltic SE3 parks are listed in INDEX/review-2a as excluded from SE4 because they are SE3. Aurora and Stora Middelgrund stay in SE4.
- **Erik Segersäll 1.5 GW** is still secondary (Enerdata and other trade press agree). The 2024 decision PDF has no MW.

## Changes made

- `data/se3-refused-rough.csv`:
  - `vastvind`: central 1 000 → 700 (estimate), new overlap group `poseidon-vastvind`, zone basis corrected (Tjörn/Hisingen).
  - `langgrund`: high 2 046 → 2 505, MW reasoning corrected.
  - `mareld`: elområde 3 text added.
  - `gavle-ost`: zone basis and notes ("leans SE2").
  - `olof-skotkonung`: verified overlap quote.
- `research/13b-se3-refused-capacity.md`: status line; answer, decision-type and comparison tables; the overlap section (Najaderna quote, Västvind); item rows 5, 9 and h1; the zone list; open issues 5, 6, 7 and 10.
- `data/se3-refused-rough.README.md`: totals and status.

## Open items

1. **13a β application (M3):** for the lead, using 13a's β once 13a is reviewed. State that it is an extrapolation.
2. **Human browser checks:**
   - Mariestadstidningen 2024-04-18 (Vänerhavet, 67 turbines)
   - the Oskarshamn KF/KS decision on Simpevarp
   - the Gävle 26-turbine territorial veto (Arbetarbladet/GD)
   - the Erik Segersäll application MW (offshorewind.biz returned 429)
   - Långgrund MW in the MMD application (M 2023, May 2023)
   - the Poseidon Syd area/MW in the Poseidon permit, to firm up the Västvind remainder
3. **Coordinates:**
   - Erik Segersäll vs Skidbladner, to settle the low/central difference of 2.2 GW
   - Vidar (granted) vs Mareld (refused) in Skagerrak; the sources put them ~38 km off Grebbestad and ~40 km off Lysekil/Orust, so probably separate
4. **Gävle Öst in high:** the lead decides whether to keep it (M2).
5. **Zone of the Bothnian Sea refusals** (≈20 GW, excluded as SE2-coast): unchanged and still the main upside risk.
