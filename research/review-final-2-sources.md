# Final review 2: sources and data audit (2026-12-17)

Adversarial audit of the sources and data behind the windvotes model and page. Nothing was changed except this file.
Severity scale: **wrong/fabricated** (claim not supported, or source does not exist), **material** (changes counts or MW by more than about 2 %, or a park is wrongly counted), **minor**.

## Verdict

**No fabricated source and no wrong refusal fact found.** All 19 government offshore refusals that are counted or listed were read in the primary decision PDFs (2024-11-04 x13, 2026-07-16 x6, plus 2016 Hanöbukten, 2023 Stora Middelgrund, 2024 Långgrund via regeringen.se); dates, applicants and "Regeringen avslår" all match. Prices match an independent source exactly. The risks are judgement calls and stale or overstated public text:

| # | Finding | Severity | MW at stake |
|---|---|---|---|
| 1 | **Rule A borderline parks still counted.** Simpevarp (800, SE3): Oskarshamn (95 of 98 turbines) made no formal decision, only an S+M majority statement; the developer says it "inväntar bättre kommunala förutsättningar" (a pause, not a stop). Vänerhavet (500, SE3): deciding body unknown; (b) rests on Cloudberry pausing "med anledning av ställningstagandet". Kranshällarna (190, SE3): no municipal decision at all, the developer withdrew before applying ("Vi fick politisk majoritet emot oss redan i samrådsfasen", SVT 2026-03-02, verified), and the same SVT article quotes the S kommunalråd saying they wanted a formal application first. Tretjärnsberget (170) was put OUT on the same kind of reason, so the two are inconsistent. Sjollen (240, SE4): a general KS stance before any application; Eolus now gives market conditions as its reason. | **material** (judgement under the strict rule) | SE3 up to 1 490 MW (7.6 % of 19 700); SE4 240 MW (2.1 % of the 48-park page set) |
| 2 | **Live page and site/data are pre-rule-A.** jakewins.github.io/windvotes and site/data/parks.json still show 147 counted / 146 in model (96 SE3, 50 SE4); the TOMLs now give 131 counted / 130 in model (82 SE3, 48 SE4). The page therefore includes 16 parks (about 1.41 GW) that the project itself has ruled out. Known and planned (JOURNAL overnight re-run); the "Preliminära siffror" banner is on. | **material for the published page** (known, pending) | about 1 411 MW |
| 3 | **Page copy describes the supply curves as cost-based.** site/src/strings/sv.json:120: "utbudskurva, byggd ur produktionen per kraftslag och kraftverkens kostnader". No build code reads inputs/costs.csv or fleet.csv; the curves are revealed-supply regressions anchored on the observed price (15b argues against a cost merit order). The README's "We estimate the actual bid ladder" plus its gas-price paragraph reads like a cost stack too (in SE4 the only gas unit, Öresundsverket, is out all period per UMM). It is labelled an estimate, so it is not passed off as real bids, but the mechanism described is wrong. | **material (wording)** | none |
| 4 | **Not rebuildable from git, contrary to the README's "complete model and source data".** data/raw/ (520 MB, incl. the Nord Pool snapshots) is gitignored; Nord Pool's free API now returns 401 for 2026-10-12, so the first days' flows cannot be refetched for free. | **material (claim)** | none |
| 5 | Broken/blocked links, stale CSV flags, small doc drift (details below) | minor | none |

Overall: the inventory is sourced unusually well (86 % of quotes found verbatim, every VBK record found) and appears complete against VBK and Chalmers. Fix the page copy (#3), the README claim (#4), and either resolve or disclose the borderline rule-A calls (#1) before the banner comes off.

## Method and coverage

- **All park sources were fetched.** 1 001 `[[sources]]` entries in 190 TOMLs (62 SE4, 128 SE3) cite 473 unique URLs. Every URL was fetched with plain curl (no TLS override, default user agent, no header spoofing), except 14 Nominatim geocoder queries, which are location look-ups and were not re-run. Each TOML `quote` was then matched against the fetched text (HTML stripped, PDFs through pdftotext, punctuation and case normalised, `...` splits a quote into fragments).
- **Vindbrukskollen (VBK) quotes** (267 entries citing the Länsstyrelsen shapefile zips) were checked field by field against today's VBK GeoPackage (1 404 project areas, 20 718 turbines, dataset changed 2026-11-20).
- **Manual reading:** the deciding source for 42 parks (table below), weighted toward the largest MW, plus every borderline rule-A park I could reach.
- **Page links:** all 277 external `href`s in `site/_site/index.html` (as built at 13:12 today; I did not rebuild) and the live page at https://jakewins.github.io/windvotes/.
- **Completeness, market data and supply curves:** two sub-audits, summarised in their sections below.

### Link and quote results (park TOMLs)

| Result | Entries | Notes |
|---|---|---|
| URL resolves (HTTP 200) | 452 of 459 fetched unique URLs | 13 needed a redirect host allowed in the sandbox; all then resolved |
| Broken | 1 | `https://www.svk.se/siteassets/om-oss/rapporter/2023/delrapport-1-havsvind-kapacitet-och-punkter2.pdf` returns **404**. It is cited for the zone basis of erik-segersall, olof-skotkonung, pleione, simpevarp-havsvindpark and skidbladner. Each of these has other zone evidence (minor). |
| Blocked to the agent (403/502) | 5 | projekt.vattenfall.se (bivatrygg, out of scope), vetlanda.se x2 (stora-moshult, stora-moshult-2015), energyglobal.com (olof-skotkonung zone), docplayer.se (ulatofta). Unverifiable by agent. |
| Malformed for curl | 1 | the overpass-api URL in trollestorp.toml contains unescaped `[]` (works in a browser; a location aid only) |
| Quote found verbatim in the fetched source | 633 of 734 non-VBK entries (86 %) | |
| Quote partly found | 38 | mostly ellipsis splits across PDF line breaks or tables |
| Quote not found | 37 | all inspected. Most are honest paraphrases that the TOML labels as such: Chalmers appendix table rows written as "col: value", "search engine snippet, page returned 403", "headline only", map/JPEG content, Nominatim coordinates. No quote was found that contradicts its source. |
| VBK project-area quotes (150) | 150 records found | every quoted TIO record exists and the quoted fields match. My first pass flagged 22 "mismatches"; all were quotes that describe two records in one string. Small drift since access: e.g. tonshult's quoted `ANS_ATER 2021-09-30` is no longer in the live record (minor, the dataset changes). |
| VBK turbine-level quotes (113) | 113 OK | every quoted TIO id exists in the turbine layer |

## Per-park check (42 parks, about 33.6 GW of the 36.5 GW in the TOMLs, sampled by MW plus small random ones)

"Src" = sources fetched / quote found. VBK = Vindbrukskollen record verified. Rule A: (a) formal municipal-body decision, (b) developer attributes the stop to the kommun, G/C/L = government, court or county-board refusal (counts in any case).

### SE4

| Park | MW | Claim | Source checked | Verdict |
|---|---|---|---|---|
| aurora | 5 500 | Govt refusal 2024-11-04; zone uncertain, not in model | regeringen II:2 PDF "Regeringen avslår AUR Energipark AB:s ansökan"; Espoo notice (Nybro SE4 or Ekhyddan SE3) | OK; exclusion from model is conservative |
| neptunus | 3 100 | Govt refusal 2024-11-04; same site group as Cirrus, not counted | regeringen PDF, date 2024-11-04 verified | OK (overlap rule) |
| blekinge-offshore-2016 | 2 500 | Govt refusal 2016-12-20 (defence), Sternö SE4 | regeringen decision PDF (quote 88 % matched, line breaks), SVT, HFD 755-17 | OK |
| baltic-offshore-beta | 2 500 | Govt refusal 2024-11-04; grouped with Cirrus, not counted | regeringen PDF verified | OK (conservative, no coordinates) |
| sodra-victoria | 2 000 | Govt refusal 2024-11-04; landfall Bergkvara, Nybro-Hemsjö line (SE4) | regeringen PDF, Emmaboda KS protocols, HFD news 2026-10-29 (refusal stands) | OK. Minor: HFD mål 576-25 is attributed to Södra Victoria in its TOML and to Triton in INDEX.md; the court page names neither |
| cirrus | 2 000 | Govt refusal 2024-11-04; "connection ... in SE4" | regeringen PDF, Freja consultation, press release | OK |
| skane-havsvindpark | 1 500 | Govt refusal 2024-11-04; grouped with Arkona | regeringen PDF verified | OK (overlap rule) |
| triton | 1 400 | Govt refusal 2024-11-04; grouped with Arkona | regeringen PDF verified; OX2 page numbers not matched (page changed) | OK |
| arkona | 1 200 | Govt refusal 2024-11-04; S Skåne EEZ, SE4 | regeringen II:1 PDF, Eolus pages | OK |
| blekinge-offshore-2024 | 1 000 | `decided_by = government`, 2025-03-05; not counted | Eolus/MFN PDF: the developer **withdrew** after Försvarsmakten's statement | Minor: not a govt decision (body text says so; the field is a schema workaround). Not counted, no impact |
| stora-middelgrund | 850 | Govt refusal 2023-07-27; Kårarp connection (SE4) | regeringen PDF + press release, Vattenfall samråd | OK |
| sydkustens-vind | 500 | Trelleborg KS no 2021-09-08, Skurup no; kept veto at MMD; withdrawn | 11 sources, all quotes found (kustvind, SVT x4, riksdagen) | OK, rule A (a) |
| taggen | 300 | `in_scope = false` (abandoned over defence) | not re-checked beyond scope flag | OK out; but SE4 CSV still says counted=true (minor, stale) |
| sjollen | 240 | Kävlinge KS 2021-09-22 "ställer sig negativ" | press release, samrådsunderlag, Esbo letter, Eolus page ("paused due to market conditions") all verified | **Borderline / material**: a general stance before any application; developer's stated reason is the market |
| valgrundet | 225 | Landskrona KS 2023-02-09 § 38, 8-3 | KS protocol (netpublicator) and SVT verified | OK. Capacity 15 x 15 MW is an estimate; thewindpower lists 375 MW, so 225 is conservative |
| ebbegarde | 208 | Kalmar KS 2025-12-02 § 251 avstyrkan 13-2; MPD avslag 2026-01-13 | KS protocol (opengov) and SR Energy page verified; VBK record matches | OK (a). Note Försvarsmakten also opposed |
| berg-floxhult | 160 | Court refusal 2018-03-22 | MÖD m-1633-18, Darpö list, Chalmers | OK; 40 x 4 MW is an estimate |
| bivatrygg | 133 | OUT under rule A | Vattenfall page 403 to agent; press quotes are search snippets (labelled) | OK out; SE4 CSV and page still count it (stale, #2) |
| skackarp | 112 | Ljungby KS no; MPD avslag 2021-05-12 | SR Energy page, SVT, VBK | OK |
| bostorp-2017 | 80 | MPD avslag (Uppvidinge veto), upheld MMD | Naturvårdsverket list, Uppvidinge KS 2025 protocol, SR | OK (chosen over bostorp-2025 by stage) |
| tonshult | 78 | Hultsfred KF no 2021-09-27 | SR (quote 75 %, timestamp line differs), SVT, SR Energy | OK (a). VBK no longer shows the quoted ANS_ATER (minor drift) |
| aspeland | 78 | Hultsfred KF § 8/2023 | KF + KS protocols, application PDF | OK |
| nycklemossen | 66 | Kalmar KS veto; MPD avslag | 11 sources, all verified | OK |
| mosjoberg | 66 | KS 7-4 avstyrkan, developer withdrew, KF 27-15 no | local press x7 verified | OK (a) |
| grashult | 42 | Ljungby KS round 2025-08 | press quotes are search snippets (page 403) | Minor/borderline, as the lead flagged |
| falkenbergsmotet | 26 | Falkenberg KS 2025-04-08 § 78 withheld tillstyrkan; MPD refused | KS document and 6 more verified | OK |
| grano | 9.9 | Nybro avstyrkte; MPD avslag | Naturvårdsverket list, Chalmers | OK |
| holm-tonshult-1-5 | 9 | Hultsfred KF veto 2019 | local press, Chalmers, Timbro | OK |
| mortorp | 4 | MPD avslag, Kalmar veto | Naturvårdsverket list, thewindpower | OK |
| ulatofta | 2.3 | MMD refusal (bats) 2017 | SkD articles (snippet-level, labelled), docplayer 502 | OK but thin; case number not found |

### SE3

| Park | MW | Claim | Source checked | Verdict |
|---|---|---|---|---|
| sylen | 8 675 | Govt refusal 2026-07-16; OUT (leans SE2) | regeringen II:2 PDF verified | OK out (user sign-off) |
| gavle-ost | 4 860 | Govt refusal 2026-07-16; OUT | regeringen II:3 PDF verified | OK out |
| langgrund | 2 505 | 4 kommuner withheld tillstyrkan; govt refused 2024-03-21 | regeringen status list, SVT x2, application PDF, Skärgården, map | OK. MW is an estimate at the low end (application implies 3.0-3.7 GW); user chose cautious |
| mareld | 2 500 | Govt refusal 2026-07-16 | regeringen II:11 PDF, Länsstyrelsen proposal | OK |
| dyning | 2 500 | Govt refusal 2024-11-04 | regeringen II:6 PDF | OK |
| skidbladner | 2 200 | Govt refusal 2024-11-04; SE3 via Stockholm Södra | regeringen II:11 PDF; SvK delrapport link **404** | OK; zone source link broken (minor) |
| baltic-offshore-delta-north | 2 100 | Govt refusal 2024-11-04 | regeringen PDF | OK |
| najaderna | 1 700 | Govt refusal 2026-07-16; Tierp (SE3) | regeringen II:13 PDF, MKB | OK |
| erik-segersall | 1 500 | Govt refusal 2024-11-04 | regeringen II:7 PDF; SvK link 404 | OK; broken zone link (minor) |
| olof-skotkonung | 1 400 | Govt refusal 2026-07-16; SE3 via Tierp/Mehedeby | regeringen II:14 PDF; energyglobal 403; SvK 404 | OK; zone rests on the developer quote (unverifiable by agent) and Fyrskeppet's Mehedeby point. Site (60.85 N) is beside Najaderna, south of Sylen/Gävle Öst, so not inconsistent with their exclusion |
| pleione | 1 050 | Govt refusal 2024-11-04 | regeringen PDF; SvK 404 | OK; zone "medium-high" as stated |
| vastvind | 1 000 | Govt refusal 2026-07-16 | regeringen II:12 PDF | OK |
| simpevarp-havsvindpark | 800 | Oskarshamn "no" + Borgholm KSAU § 113 | Cloudberry page (quotes verified), Borgholm protocol, Westander | **Material / borderline**: no formal Oskarshamn decision; developer pauses, not stops |
| vanerhavet | 500 | Mariestad position spring 2024; developer paused because of it | Cloudberry page verified | **Borderline**: (b) arguably met; body unknown |
| trollugnsberget | 220 | Smedjebacken KF; MPD avslag 2026-01-08, upheld 2026-06-01 | KS/AU protocols, VBK, OX2 | OK |
| kranshallarna | 190 | IN on (b): developer quote | SVT 2026-03-02 read in full | **Material**: no municipal decision; S kommunalråd wanted a formal application; inconsistent with tretjarnsberget OUT |
| skansen-2021 | 171.6 | Avesta KS PNU recommendation; developer withdrew citing it | Chalmers, TV MKB 2024, Avesta SPU | OK; note skansen-2025 is the same site and the inventory counts only one |
| halsingeskogen | 170 | Court refusal 2022-07-05 | VBK record; OX2 2021 press release (quote paraphrased) | OK; MMD ruling text not found |
| stormossen-sandviken | 168 | Hofors KF 2024-06-25 § 83 veto; Avesta KS; withdrawn | Hofors KF protocol, Avesta KS, branschaktuellt | OK (a) |
| lejmyran | 163.2 | Gagnef KS § 201 finding / KF motion answered | KF protocol, samrådsunderlag, SR | Borderline as the lead flagged (Mejdåsen = Lejmyran inferred) |
| hycklinge-2024 | 160.6 | Kinda KF 2025-10-13 | Corren x2, Fred Olsen, Westander | OK |
| trysslinge | 155.1 | MPD avslag "pga kommunalt veto" 2015 | Naturvårdsverket list, Chalmers, SVT | OK |
| tribbhult | 143 | MÖD M 5427-22 refused after Västervik KF revoked tillstyrkan | MÖD judgment PDF verified | OK |
| garpenberg | 140 | Avesta KF avstyrkan | energymagz, Avesta SPU, TT | OK |
| klinthogen | 115.6 | Dals-Ed KS samrådsyttrande | Dals-Ed protocol, Chalmers, Westander | Borderline as flagged (samråd statement, not a refusal) |
| eriksbratberget | 76.5 | Arvika KS § 33 "Ansökan avstyrks"; withdrawn | Arvika KS protocol verified | OK |
| hovero | 24 | Developer withdrew citing Falköping's view | Tekniska verken page verified | OK (b) |
| gastared | 18 | Ulricehamn KF § 90; MPD refused 2026-06-29 | Ulricehamn news x2 verified | OK; counted once for the Stigared site |
| sundborn | 33 | Govt refusal 2019, upheld HFD 6702-19 | HFD PDF verified | OK |
| kungshult | 26 | Tranås KF veto 33-7 | Tranås page, Westander | OK |
| mallby | 24 | County board refusal 2023 | VBK only | OK but single-sourced |
| botilsater | 4 | MPD avslag "pga kommunalt veto" | Naturvårdsverket list, Chalmers | OK |
| flottskar | 3.6 | Court refusal 2021 | VBK only | OK but single-sourced |

## Completeness (sub-audit, cross-checked against VBK, Chalmers 2023 and 2026 appendices, Westander, regeringen status list)

- Totals from TOMLs: **SE4 49 sites / 16 823 MW** (page set without Aurora 48 / 11 323 MW); **SE3 82 / 19 700 MW**. They match JOURNAL.
- **Government offshore:** all 13 refusals of 2024-11-04 are present (Poseidon, granted, correctly absent). 2026-07-16 refused Gävle Öst, Mareld, Najaderna, Olof Skötkonung, Sylen and Västvind (in the inventory) plus Lambda North, Sigma, Eystrasalt, Gretas Klackar 1 (SE2-coast) and Polargrund (SE1), which are correctly excluded; Fyrskeppet and Vidar were granted. No counted park was later approved or is pending.
- **No confirmed missing refusal > 50 MW** under rule A. Candidates to look at: Årjäng NO (~141 MW SE3, VBK shows an appeal-stage refusal 2014-06-23; ruling not found), Avundsåsen (~92 MW SE3, unanimous KF veto Dec 2024 but project continues; excluded on the same precedent as Ingarp/Uvberget, which sits awkwardly with Sjollen IN), Långhult part (~52 MW) and Äspäng (~61 MW), both unverified. Westander's 2021 SE4 vetoes (about 6 projects) have no published names.
- **Double counting:** the rule (furthest stage first, then smallest MW) is applied the same way everywhere. Residual risk: Boarp (counted) and Gästared/Stigared share VBK area TIO1099, so up to 18 MW may be counted twice (minor). Partial offshore overlaps (Najaderna, Skidbladner) are dropped whole, which understates.

## Market data (sub-audit)

| Source | Files | Check | Verdict |
|---|---|---|---|
| Nord Pool day-ahead prices | data/market/prices.pqt, se3_prices.pqt | 6 148 QH (2026-10-12..12-14), no gaps/dupes, 100 QH on the DST day; **identical to energy-charts** over 6 820 QH (max abs diff 0.0) and to a live Nord Pool spot check | OK |
| Nord Pool flows | se4_flows.pqt, se3_flows.pqt | components sum to total; sign matches JAO within 0.2 MW. SE3 SE2/NO1 flows null 10-01..10-14, SE4-AC null 10-01..10-11 (documented via `flows_source`) | OK, known gap confirmed |
| JAO flow-based | data/raw/jao (not in git) | 2026-11-06: 32 QH with no net positions, still null in today's fetch; excluded as signed off | OK |
| eSett production/consumption | se3/se4_prodcons*.pqt | MWh/QH x 4 = MW verified; 3 consumption spikes (e.g. SE3 145 547 MW on 12-10) replaced by rolling median (documented); December data is preliminary settlement | OK |
| Nord Pool UMM | supply-curves/inputs/umm_*.pqt | nuclear 6 units / 7 006 MW, correlation with eSett 0.954 | OK |
| Energinet (DK wind instrument) | market/dk.pqt | 8 QH null on the DST day (source gap), ends 12-14 07:00Z (63 QH short); not documented | minor |
| EEX EUA, EEX/THE gas, World Bank/EIA Brent | inputs/costs.csv, fuel_prices_daily.csv | EUA mean 85.49, TTF 87.71 recomputed; SRMCs (CCGT 189, OCGT ~263, nuclear 5.9-7.9 EUR/MWh) match 15b. Oil-condensing efficiency 0.38 uncited (flagged in file). Used only as a cross-check | OK |
| Riksbank FX | household/params.toml, site/data/display.json | November mean 11.10174 recomputed from 21 fixings; page prices use 2026-12-16 rate 11.3685 (1.9 % above Q4 mean; disclosed) | OK |
| Open-Meteo weather | data/weather/*.pqt (189) | UTC 15-min, 0 nulls/dupes, speeds 0.05-27.8 m/s | OK |
| NREL turbine models | raw/nrel-turbine-models | repo moved to github.com/NatLabRockies/turbine-models (redirect works) | OK |

Other minor points: the analysis window is 2026-10-12..12-14 (64 days), not the whole of Q4 as the README says (the page states the dates correctly); `data/supply-curves/inputs/fuel_prices_daily.csv` **is committed** although the supply-curves README says it is not; data/market/README.md still says "unreviewed" and "energy-charts not reachable"; committed SE3 energy-charts prices for 10-01..10-11 carry energy-charts' "internal use only" label (already noted in JOURNAL).

## Supply curves

- Honestly labelled as estimates in data/supply-curves/README.md and research/15b; S(p_obs) = demand + net position in every QH (max error 5e-11 MW), monotone, prices -2..1000, floor -2 matches observed minima (SE3 -1.97, SE4 -0.78).
- The **public description** is the problem (verdict #3): sv.json:120 says the curve is built from "kraftverkens kostnader"; it is not. Suggested wording: estimated statistically from how production responded to price, calibrated to the actual prices.

## Page citations

- 277 external links in site/_site/index.html: 183 are GitHub TOML links (all files tracked; sample link returns 200) and 94 are source links. **93 of 94 resolve (200); 1 blocked to the agent** (vetlanda.se KSAU protocol, 403). No paywalled primary link was found among the page's "källa" links; several TOMLs rely on paywalled press only as secondary sources and say so.
- Market sources (Nord Pool, Riksbank, Energimyndigheten, Vindbrukskollen) are named in the method text but not linked; the page links to GitHub for the rest (minor).
- Långgrund is shown as "Stoppades av: kommunen" although the formal refusal was the government's. This follows the documented convention (the government declined to override the veto) but could be read as a factual error by a reader (minor).

## Minor findings list

1. SvK delrapport PDF 404 (5 offshore zone bases).
2. 5 URLs blocked to the agent (vattenfall bivatrygg, vetlanda x2, energyglobal, docplayer); overpass URL needs escaping.
3. `data/vetoed-production-parks.csv` (SE4, dated 2026-12-14) still has counted=true for taggen, liasjon, bivatrygg and grindtorpet; the model reads the TOMLs, so results are unaffected.
4. blekinge-offshore-2024 `decided_by = "government"` for a developer withdrawal (not counted).
5. HFD mål 576-25 attributed to different parks in sodra-victoria.toml and INDEX.md (triton).
6. Galmsjömyran (128 MW SE3) is `final = false` (appeal pending with the government).
7. Boarp vs Gästared possible 18 MW double count.
8. Doc drift: supply-curves README says fuel_prices_daily.csv is not committed (it is); data/market/README.md stale; dk.pqt gaps undocumented.

