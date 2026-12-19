# Ringhals 1–2 in the flow-based model: where does the extra output go on Svk's cuts?

Research note, 2026-12-19. Follow-up to the private review of PR #1 (`research/review-pr1-ringhals.md`,
untracked). Nothing on the PR branch, in the code or in `data/` was changed. Scripts and
intermediate files are in the session scratchpad only.

## TL;DR

- **Ringhals is on the west/south side of Snitt 3.** Svk's map of the new Snitt 3, the ACER
  bidding-zone configurations and, most directly, the JAO data all agree. In the JAO domain the
  Konti-Skan hub `SE3_KS` is a *nodal* injection at Lindome, 40 km up the coast from Ringhals. Its
  PTDF on `SVK_SNITT_3` is **0.02 relative to SE4**, against 0.41 for SE3's zonal GSK. This is
  stable from Oct 2024 to Dec 2026. So the PR's "like SE4 on Snitt 3" is not a favourable
  extreme: it matches the nearest observable node to within 0.02.
- **The data back this up.** When Ringhals 4 comes back (late Nov 2026), Snitt 3's F0 falls by
  about 0.23 MW per MW (90 % CI −0.39 to −0.05). The sign is the one a west-side plant gives. A
  zonal plant would give 0. Forsmark serves as a check, with the opposite sign as expected (+0.36
  per MW; the Fenno-Skan hub at Forsmark predicts +0.54). Both are damped by about the same
  factor, about 0.6. A two-year history fetched from JAO (Oct 2024 – Oct 2026, one QH every 3rd
  day, 310 days, R3+R4 availability from UMM, year-month fixed effects) gives a Ringhals
  coefficient of **−0.40 (−0.54 to −0.18)**. The KS hub predicts −0.45 and the zonal SE3
  placement predicts 0.
- **The PR is incomplete, not too generous.** It moves Ringhals only on the two Snitt 3 rows.
  On the other binding Svk CNECs in southern and western SE3 (Hageskruv FL1_S5, Hall FL8,
  Timmersdala FL5, Åker CL3_S7, Kättbo CL1, …), the Lindome node also loads less than the SE3
  zone. Using the KS-hub column on every physical row gives a larger SE4 drop than the PR.
- **The capacity channel (voltage support) is real in the sources, but not visible in 2026.**
  Svk (2019) wrote that Snitt 2 and Snitt 4 capacity "påverkas av hur många
  kärnkraftsanläggningar som är anslutna". In 2026, `SVK_SNITT_4 (SE3>SE4)` is a pure sum of net
  positions (F0 = 0, PTDF 1/0).
  - In the two-year history its Fmax rises by **+0.38 MW per MW** of Ringhals (+0.13 to +0.62),
    but not within Oct–Dec 2026 (−0.06, −0.39 to +0.26). It binds in 3 of 6 116 QH this autumn.
  - Snitt 3's Fmax does not respond (+0.08, −0.05 to +0.22).
- **Numbers (41-QH sample, pct 0, SE4 mean change, €/MWh).** Zonal −10.2; PR (SE4 on Snitt 3)
  −17.6; KS column on all physical rows −23.1; SE4 column on all physical rows −29.4. At
  2 / 1.5 GW added wind: −24 / −34 / −56 / −64.
- **Recommendation.**
  - Central case: the KS-hub column on all physical CNECs. This is option (c), a custom row from
    the data.
  - Range: from the PR's Snitt-3-only placement up to SE4 on all physical rows.
  - Zonal SE3 should not be the low case. The data reject it.
  - No RAM uplift for voltage support (option (d)).
  - See §5.

## 1. Published sources

Sources in §1.1 and §1.3 were found and quoted by a research sub-agent on 2026-12-19. They were
not re-opened for this note, so check the quotes before they go on the page. Quotes are
verbatim; translations are ours. Page numbers are the PDF's slide or page numbers
unless marked "printed". Items marked *(map)* were read from a figure, not from text.

### 1.1 Which side of Snitt 3 is Ringhals on?

Svk has published no line list for Snitt 3. Every published picture of the split puts Ringhals on
the west/south side.

- **Svk, stakeholder meeting 5 Nov 2025 (bidding-zone review, "Det tredje alternativet
  fastställt"), slides 15–16.**
  <https://www.svk.se/4aafa8/contentassets/1e1f7bbfa32d4894b8359bb44a65fd1a/aktorsmote-20251105.pdf>
  - "Snitt 3 införs för en mer effektiv flaskhalshantering vid östvästliga flöden". Slide 15:
    "Snitt 3 ersätter 'Östra Svealandsområdet'".
  - *(map)* The cut runs diagonally from the Värmland/Norway border down to the east coast around
    Södermanland/Östergötland. Stockholm and Mälardalen are north-east of it; Västra Götaland,
    Halland and Småland are south-west of it.
- **Svk, Q&A from the same meeting, pp. 1–2.**
  <https://www.svk.se/4af4b3/contentassets/1e1f7bbfa32d4894b8359bb44a65fd1a/fragor-och-svar-fran-aktorsmote-20251105.pdf>
  - "snitt 3 representerar ledningar som vi ser är återkommande gränssättande för handeln vid
    öst-västligt flöde".
  - "Snitt 4 är idag framförallt gränssättande för marknaden under perioder då vi har avbrott i
    södra Sverige".
  - p. 4: the 2035 analysis includes "en ökning av 1500 MW installerad kärnkraft, lokaliserad i
    Ringhals".
- **Svk, Nätutvecklingsplan 2026–2035, fn 20** (already in the PR): "Snitt 3 går genom SE3 och
  används internt inom Svenska kraftnät för att övervaka det öst–västliga flödet."
- **ACER Decision 11/2022, Annex I, pp. 11–12** (configurations 8–9, SE3 split; config 9 was
  "modified … following remarks provided by Svenska Kraftnät").
  <https://www.acer.europa.eu/Individual%20Decisions_annex/ACER%20Decision%2011-2022%20on%20alternative%20BZ%20configurations%20-%20Annex%20I.pdf>
  - *(map)* The eastern zone is the Stockholm/Uppland/east-Mälaren cluster. The node at Ringhals
    (57.26 N, 12.11 E) sits in the western zone with Göteborg, Halland and Skåne.
- **Nordic TSOs, BZR alternative configurations (2020), pp. 5–6.**
  <https://energinet.dk/media/y1aooxyd/nordic-bzrr-alternative-configuration.pdf>
  - "a modified BZ SE3 is introduced in the Stockholm Metropolitan Area. The current BZ SE4 is
    expanded to include the remaining area of current BZ SE3."
  - That puts Ringhals in the enlarged SE4.

### 1.2 How the flow-based domain treats nuclear and cuts

- **Nordic CCM explanatory document** (ACER-hosted).
  <https://www.acer.europa.eu/en/Electricity/MARKET-CODES/CAPACITY-ALLOCATION-AND-CONGESTION-MANAGEMENT/16%20CCM/Action%201%20-%20CCM%20Nordic%20explanatory%20docuement.pdf>
  - p. 72: "Non-flexible units, such as e.g. nuclear, wind… receive a participation factor of
    zero." The JAO handbook says the same for Svk (GSK strategy 6).
  - p. 61: "Cuts are introduced in the Nordics in order to manage voltage or dynamic stability
    limits. A 'cut' is a flow limit spanning several lines…"
  - pp. 68–69: "Fmax for Cuts are found by performing a network analyses on a relevant grid
    model… considering an N-1 situation… Thermal limits are not considered in definition of the
    Fmax for Cuts."
  - p. 45: Fmax for cuts comes from "load flow and dynamic analysis… offline dynamic
    simulations".
- **Svk, FB webinar 28 May 2026, slide 7:** "Kombinerad dynamisk begränsning: SVK_SNITT_1
  (SE1->SE2)". CNEC names have been published in clear since 14 May 2026; before that, Svk's
  names on JAO are hashes.
  <https://www.svk.se/49bfe1/contentassets/6dc015a982ce48b28c1ae12fb7c5b7be/masterpresentation-webbinarium-fb-260528-slutversion.pdf>
- **What this means for the mechanism.**
  - Because nuclear has GSK 0, the SE3 zonal PTDF (≈ 0.41 on Snitt 3) describes SE3's *flexible*
    units, mostly hydro on the north/east side. It does not describe Ringhals.
  - In the real domain, a Ringhals unit enters through the base case. It changes F0, and hence
    RAM, by (PTDF_node − PTDF_SE3) × P. Possibly it also changes Fmax, through the stability
    studies.
  - The PR's `extra_supply_ptdf` correction is exactly this F0 term, written into the LP. The
    only question is which PTDF_node to use.

### 1.3 Ringhals and cut capacity (voltage support)

- **Svk, "Kärnkraftens roll i kraftsystemet" (15 Feb 2019), pp. 27–28.**
  <https://www.svk.se/siteassets/om-oss/rapporter/2019/karnkraftens-roll-i-kraftsystemet_2019_02_15.pdf>
  - "Överföringsförmågan i snitt 2 och 4 påverkas av hur många kärnkraftsanläggningar som är
    anslutna till kraftsystemet." (Transfer capability on Snitt 2 and 4 depends on how many
    nuclear units are connected.)
  - Nuclear units "håller emot och jämnar ut effektflöden i 'de tre benen' … inom SE3".
  - p. 25: "Överföringskapaciteten bestäms ofta av stabilitetsfenomen och mindre ofta av
    ledningarnas termiska kapacitet."
- **Svk Driftrådet 3/2020, "Driftläget".** Archived copy:
  <https://web.archive.org/web/2021id_/https://www.svk.se/siteassets/om-oss/organisation/vara-rad/driftradet/2020/drad_3_20_bilaga1_driftlage.pdf>
  - Slide 10: "Avtal om tillgänglighet för R1 (spänningsstabilitet)".
  - Slide 14: "Lågt snitt 4 i augusti pga varmt väder + Ringhals störningar".
  - Slide 34, SE3>SE4: "Påverkas bl.a. av omgivningstemperaturer och kärnkraftsrevisioner".
  - No MW figure is given.
- **Svk, Kraftbalansen 2021, fn 29 and printed p. 21.**
  <https://www.svk.se/siteassets/om-oss/rapporter/2021/kraftbalansen-pa-den-svenska-elmarknaden-rapport-2021.pdf>
  - fn 29: the R1 agreement was "bl.a. för att bidra med spänningsstabilitet och
    kortslutningseffekt".
  - p. 21: 3 March 2021 had "större begränsningar av kapaciteten till och från elområde SE3 i
    samband med störningen på Ringhals 4 och hantering av öst-västliga flöden".
- **O. Samuelsson (LTH), Energiforsk 2021, slides 6 and 19–20.** This is academic, not Svk.
  <https://energiforsk.se/media/30208/3-eloverforing-och-produktionsanlaggningars-roll-olof-samuelsson.pdf>
  - Slide 6: "Svk betalar 300 MSEK för att Ringhals 1 ska avbryta revision och förbli infasat
    under sommaren då överföringskapaciteten till södra Sverige begränsats för att klara
    stabiliteten".
  - Slide 20: "Stängning av kärnkraftverk stor försämring" (SE3→SE4).
- **Already in the PR.**
  - Energiforsk 2022:845: a "rough estimate" of −900 MW on Snitt 4 and −500 MW on Snitt 2.
  - ACER 17/2022: Ringhals and Oskarshamn outages hit the east-to-west capacities.
  - Svk SUP 2022–2031 §11.4.9: Stenkullen STATCOM and shunt compensation since then.
- **Not found.**
  - An official Snitt 3 line list.
  - Any Fmax rule that is conditional on nuclear availability.
  - An Svk MW figure for the R1 deal.
  - Svk's final 2026 bidding-zone report.
  - The Nordic RCC CNEC translation tables were not opened.

## 2. What the JAO data show

Data:
- `data/raw/jao/fb_nonredundant_*` and `shadowprice_*` (2026-10-01 to 12-14, all QH).
- A history fetched for this note: JAO `finalComputation`, Svk rows only, 10:00–10:15 UTC on
  every 3rd day from 2024-10-30 to 2026-10-11. That is 317 days; 20 days were lost to HTTP 429.
  It is kept in the session scratchpad and was *not* cached in `data/raw/jao/`.
- Unit availability for R3, R4, F1–F3 and O3, from the UMM file
  `data/raw/nordpool-umm/messages_latest_20261216.json` (active messages, max per generator,
  summed per unit). Over Oct–Dec 2026 its sum tracks eSett SE3 nuclear with r = 0.96 and a
  median gap of −37 MW.

Before May 2026 Svk's CNEC names on JAO are hashes. The cuts were therefore found by their PTDF
signature, relative to SE4:
- Snitt 3: SE2 ≈ 0.93, SE3 0.25–0.6, SE3_FS > 0.8, |SE3_KS| < 0.1.
- Snitt 4 (SE3>SE4): 1 for SE3, SE2, NO1 and SE3_KS.
- Snitt 2: SE2 ≈ 0.93, SE3 ≈ 0, SE3_FS ≈ 0.

All three are found on every fetched day.

### 2.1 Nodal hubs tell us where a west-coast injection sits

The AHC virtual hubs are nodal injections at the HVDC converter stations:
- SE3_KS: Konti-Skan at Lindome, Kungsbacka, about 40 km north of Ringhals on the same coast;
- SE3_SWL: SydVästlänken at Barkeryd, Småland;
- SE3_FS: Fenno-Skan at Dannebo, next to Forsmark.

On `SVK_SNITT_3`, relative to SE4 (so the PTDF reference drops out):

| injection | PTDF (median, Oct–Dec 2026) | 2024-10 … 2026-10 monthly range |
|---|---|---|
| SE3 zone (GSK: flexible units, nuclear 0) | 0.41 | 0.39–0.49 |
| SE3_KS (Lindome) | **0.02** | 0.012–0.025 |
| SE3_SWL (Barkeryd) | −0.01 | |
| SE3_FS (Forsmark) | 0.95 | |
| NO1 | 0.18 | |
| SE4 | 0 (by construction) | |

- A correction to the review: SE4's PTDF is *not* always about 0. The Nordic reference moves
  between days; on some days SE4 is −0.94 on Snitt 3. Only differences between columns mean
  anything, which is why the table is relative to SE4.
- The review's point stands in substance: "like SE4" was the reference's value, not evidence.
  The KS hub *is* evidence, because it is a physical node next to Ringhals.

### 2.2 Natural experiment: Snitt 3 F0 and RAM vs reactor availability

- **Setup.** Nuclear has GSK 0, so a unit's output change P moves the CNEC's F0 by
  (PTDF_node − PTDF_SE3)·P.
- **Predictions on Snitt 3.**
  - Ringhals at the KS node: −0.40 (2026) to −0.45 (history).
  - Ringhals at the zonal SE3 GSK: 0.
  - Forsmark at the FS node: about +0.5.
- **Results** (OLS; 90 % intervals from day-block bootstrap in 2026 and month-block bootstrap in
  the history):

| sample | dF0/dP Ringhals | dF0/dP Forsmark | dF0/dP O3 | dRAM/dP Ringhals | dFmax/dP Ringhals |
|---|---|---|---|---|---|
| Oct–Dec 2026, all QH, R4 only (R3 out throughout); controls: hour FE, SE3 wind/hydro/thermal/load, DK1/DK2 wind, trend | −0.23 (−0.39, −0.05) | +0.36 (+0.23, +0.47) | – | +0.61 (+0.42, +0.79) | +0.40 (+0.29, +0.51), see note |
| same, `ÖST>VÄST` name only (33 days) | −0.23 (−0.40, −0.03) | +0.32 (+0.19, +0.46) | – | +0.49 (+0.34, +0.64) | +0.25 (+0.17, +0.34) |
| 2024-10 … 2026-10, 310 days, R3+R4, year-month FE | **−0.40 (−0.54, −0.18)** | +0.32 (+0.20, +0.41) | −0.51 (−0.62, −0.43) | +0.52 (+0.21, +0.74) | +0.08 (−0.05, +0.22) |

- **Reading.**
  - The sign and size of the Ringhals F0 response match the Lindome node, not the zone. Zonal
    placement (0) lies outside every interval.
  - Forsmark, the positive control, has the opposite sign, as its location predicts. It is
    somewhat smaller than the FS hub predicts. A likely reason is that D-2 base cases do not
    match UMM availability exactly.
  - Oskarshamn 3 (east coast, Småland) also behaves as a south-side plant (−0.51). This fits
    ACER 17/2022, which names "Ringhals and Oskarshamn" for the east-to-west capacities.
- **The Fmax result in Oct–Dec 2026 is not robust.**
  - Snitt 3's Fmax rises in steps from 5 400 (Nov) to 6 800 (Dec), including days with R4 out
    (6 800 on 5–9 Dec).
  - In the two-year history, with month effects, the Fmax effect is about 0.
  - So Ringhals acts on Snitt 3 through F0 (location), not through the limit.

### 2.3 Snitt 4 and Snitt 2 limits (the voltage-support channel)

- **Snitt 4 is a pure net-position constraint.** `SVK_SNITT_4 (SE3>SE4)` has F0 = 0 and PTDF 1
  for every hub north of the cut, 0 south of it. Ringhals' location cannot show up there. Only
  Fmax can carry an effect.
- **History, within year-month.** Snitt 4 Fmax: **+0.38 per MW** of Ringhals (+0.13, +0.62).
  - For 1 733 MW that is about +650 MW (+230 to +1 070). This is the same order as Energiforsk's
    "rough" 900 MW and as Svk 2019 ("påverkas av hur många kärnkraftsanläggningar som är
    anslutna").
  - Confounder: Ringhals outages fall in May–Sep, when temperature and grid work also lower
    limits. Month effects absorb only part of that.
- **Oct–Dec 2026, R4 on/off.** No effect (−0.06; −0.39 to +0.26). In this window Snitt 4 Fmax
  moves between 3 700 and 6 300 with other things, probably grid outages.
- **Snitt 2.** Fmax: −0.34 (−0.61, +0.04). No support for the 2019 claim in today's data.
- **Price relevance is small.** Snitt 4 (SE3>SE4) binds in 3 of 6 116 QH this autumn. Extra
  Ringhals output lowers SE4's import need and makes it bind even less.

### 2.4 Market value of the location (shadow prices)

- **Method.** With the published CNEC shadow prices μ, the price at a node X minus the SE3 price
  is −Σ μ·(PTDF_X − PTDF_SE3). This was computed for 7 179 QH (2026-10-01 to 12-14), leaving out
  hub-capacity and Snitt 4 rows.
- **Mean value above the SE3 price, per MW injected (€/MWh).**
  - Lindome (KS) **62.8**.
  - Barkeryd (SWL) 67.3.
  - SE4 zone 70.0.
  - The PR's placement (SE4 PTDF on Snitt 3 rows only) 29.2.
  - NO1 47.1. Forsmark (FS) −81.9.
- **Where the value comes from.** Snitt 3 is the largest single source. Besides Snitt 3, a
  Lindome injection also relieves other binding Svk CNECs in western and southern SE3. Summed
  μ·(SE3−KS) over the period:

| CNEC | sum μ·(SE3−KS) |
|---|---|
| FL1_S5 Hageskruv | 63 k |
| FL8_S2-4 Hall | 51 k |
| SVK_SNITT_3 (both names) | 200 k |
| CL3_S7 Åker | 40 k |
| CL1 S4 Kättbo | 42 k |
| FL5_S3-4 Timmersdala | 13 k |
| RL6_S2 Hallsberg | 14 k |

- The PR captures only the Snitt 3 part.

## 3. Model runs (micro-Euphemia on the PR branch, read-only copy)

- **Setup.**
  - The PR head's `tools/` was extracted with `git archive` into the scratchpad; the repo's
    `data/` was used read-only.
  - 41 QH: every 37 h from 2026-10-12 09:15 UTC with shifting minutes, plus 2026-12-04 15:45.
  - `clear_points` with default curves; one 1 733 MW SE3 block at −2 €/MWh.
  - Placements via `extra_supply_ptdf`.
- **Placements.**
  - *zonal*: none.
  - *PR*: SE4 on the Snitt 3 rows.
  - *KS-all*: SE3_KS on every row except Konti-Skan, AC_Max/Min and rows where |KS − SE3| > 0.9.
  - *SE4-phys*: SE4 on every row except AC_Max/Min, Konti-Skan and rows where |SE4 − SE3| > 0.9
    (Snitt 4 and other zone-border sums).

Mean change vs no Ringhals, €/MWh (SE4 mean without Ringhals: 216.0 at 0 %, 162.3 at
2.0/1.5 GW added SE3/SE4 wind):

| placement | SE4, 0 % | SE4 median, 0 % | SE3, 0 % | SE4, 2/1.5 GW | SE3, 2/1.5 GW |
|---|---|---|---|---|---|
| zonal SE3 | −10.2 | −4.6 | −13.4 | −24.1 | −26.0 |
| PR (SE4 on Snitt 3) | −17.6 | −10.1 | −17.2 | −34.4 | −31.9 |
| **KS-all (Lindome node)** | **−23.1** | −14.2 | −13.1 | **−56.1** | −30.1 |
| SE4 on all physical rows | −29.4 | −19.4 | −13.3 | −64.0 | −33.3 |

- **Agreement with the review.** The review's 30-QH sample gave −12.0 (zonal) and −21.2 (PR).
  The ratio is the same, the level a little different (different QH).
- **Placements do not nest in every QH.** At 2026-12-04 15:45 the SE4 price is:

  | placement | SE4 (€/MWh) |
  |---|---|
  | actual | 745.8 |
  | zonal | 721.4 |
  | PR | 649.5 |
  | KS-all | 717.0 |
  | SE4-phys | 704.9 |

  Moving the block on all rows lets another CNEC bind, where KS or SE4 loads more than SE3.
  Examples: SVK_HASLE (SE3>NO1) and Snitt 2, KS +0.017 vs SE3 −0.019. So the PR is not
  everywhere the lowest of the location-aware placements.

## 4. Caveats

- **Lindome is not Ringhals.**
  - On Snitt 3, the F0 experiment confirms the proxy (−0.40 observed vs −0.45 predicted).
  - On the other rows (Hageskruv, Hall, Timmersdala …) the proxy is not validated. Before
    May 2026 Svk rows are hashed, and those CNECs appear too seldom in the named 2026 data for
    an R4 regression.
  - Ringhals sits 40 km nearer SE4 than Lindome, on lines that run east into Småland and
    Västergötland. On a line leaving Ringhals eastward it could load *more* than both KS and SE4.
  - A nodal model of the 400 kV grid, or the Nordic RCC CNEC tables with substation lists, would
    settle this.
- **What is not in the domain.** The F0 term assumes that the base case shifts the rest of SE3
  through the GSK when Ringhals runs. In reality, other plants (hydro, CHP) re-dispatch
  differently. The F0 regression measures what JAO actually publishes, so it includes this.
- **The history sample is thin.** It has one QH a day, at midday, with 2024–25 names unknown.
  The Snitt 3 F0 result is robust to sample (2026 all-QH and the 2-year history agree in sign).
  The Snitt 4 Fmax result is not: the two samples disagree.
- **The 41-QH run sample is small.** The full K-draw runs are for the owner.

## 5. Recommendation

| option | what | evidence | SE4 change at 0 % (41 QH) |
|---|---|---|---|
| (a) plain SE3 zonal PTDF | none | **rejected**: Snitt 3 F0 responds to Ringhals at −0.40/MW, zonal predicts 0; Svk and ACER maps put Ringhals west/south of the cut | −10 |
| (b-narrow) SE4 PTDF on Snitt 3 only (the PR) | as merged | **strong for Snitt 3** (KS hub 0.02 vs SE4 0; F0 test), silent elsewhere | −18 |
| **(c) KS-hub column on all physical CNECs** | `extra_supply_ptdf` SE3→SE3_KS on every row except Konti-Skan/AC_Max/Min/zone-sum rows | strong on Snitt 3; **medium-weak** on the other Svk rows (a 40 km proxy) | **−23** |
| (b-wide) SE4 PTDF on all physical CNECs | as (c) with SE4 | upper end; Ringhals is between Lindome and SE4 on most rows, but not necessarily on all | −29 |
| (d) RAM uplift for voltage support | +~650 MW Fmax on Snitt 4; nothing on Snitt 3 | Snitt 3: no effect (2-year history). Snitt 4: +0.38/MW in the history, 0 in Oct–Dec 2026; Svk 2019 and the 2020 R1 deal support the mechanism; the cut binds in 3/6 116 QH | ≈ 0 (not run) |

- **Central case.** Use (c): the Lindome (KS) column on all physical CNECs.
  - It is the only placement backed by a nodal injection the TSOs themselves compute, and it
    passes the one test the data allow.
  - It can be done with the PR's own mechanism: `like_zone` "SE3_KS". `HUB_IDX` already has it.
    The row list is built per QH by the same rule as here.
- **Range.** The PR's Snitt-3-only placement is the low end (−18 at 0 %, −34 at 2/1.5 GW).
  SE4 on all physical rows is the high end (−29 / −64).
- **Wording.**
  - Do not call the PR's −21 (review sample) an upper bound. In this sample it is the
    conservative end of the defensible range.
  - Zonal (−12 in the review sample) should be dropped as the low case.
  - Suggested copy: "Ringhals ligger väster om snitt 3, nära SE4; vi räknar dess el som om den
    matades in vid västkusten (Lindome)". Mention that the effect on other lines is an estimate.
- **Do not add a RAM uplift.**
  - Snitt 3: the data show no limit effect.
  - Snitt 4: the effect is uncertain and nearly price-irrelevant, because the cut rarely binds.
    If it is wanted at all, +650 MW on `SVK_SNITT_4 (SE3>SE4)` is a sensitivity at most.
- **For the PR's source note.**
  - Replace the SE4 = −0.005 argument with the KS-hub PTDF (0.02 relative to SE4) and the F0
    test.
  - The JAO handbook's GSK quote stays: it is why the zonal column is wrong for Ringhals.

## Reproduction

Scripts are in the session scratchpad (not committed):
- `extract.py`, `extract2.py`: pull Snitt rows from the cached JAO files.
- `units2.py`: UMM → unit availability.
- `reg.py`: 2026 regressions.
- `fetch_hist.py`, `hist_extract.py`, `hist_reg.py`: JAO history.
- `sp.py`: shadow-price nodal values.
- `runs.py`: micro-Euphemia placements.

The JAO history fetch used the public `finalComputation` API with normal TLS, without spoofing,
at about 1 request per 1.5 s.
