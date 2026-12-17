# data/raw — raw source data

Files exactly as downloaded, kept so every derived file in `data/` can be rebuilt
without re-fetching. Everything here except this README is stored with **Git LFS**
(`.gitattributes`); run `git lfs install && git lfs pull` after cloning.

Third-party **reports and documents** (all `*.pdf`, and one saved web page) are **not
republished**. They are gitignored and listed with their source URL at the end of this file;
download them there if you need them.

## Data (included)

| Directory | Source | Contents | Fetched by | Licence |
|---|---|---|---|---|
| `energy-charts/` | Fraunhofer ISE, api.energy-charts.info | Day-ahead prices per zone and day (`price_*`), cross-border flows and public power history (`history/`), DE installed power | `tools/fetch-market*`, `tools/calibrate-headroom`, `micro-euphemia/fetch_prices.py` | |
| `nordpool/` | Nord Pool, dataportal-api.nordpoolgroup.com | Day-ahead prices (SE4 and all zones), flows, SE4 production/consumption, `15a/` SE3 flows | `tools/fetch-market`, `tools/fetch-market-se3` | |
| `nordpool-snapshot-2026-12-13.tar.gz`, `nordpool-prodcons-snapshot-2026-12-13.tar.gz` | Nord Pool | Frozen snapshots of `nordpool/` flows/prices and SE4 production/consumption used for the published run (see `data/wind-parks-se3/MARKET-INPUTS.md`) | manual `tar` | |
| `nordpool-abc/` | Nord Pool, dataportal-api.nordpoolgroup.com | Two free daily aggregated bid-curve samples (2026-12-16/17) | manual | |
| `nordpool-umm/` | Nord Pool UMM API, ummapi.nordpoolgroup.com | REMIT unavailability messages and enum tables | `tools/supply-curves/fetch_umm.py` | |
| `jao/` | JAO Nordic publication tool, publicationtool.jao.eu | Flow-based domains (`fb_nonredundant_*`), net positions, shadow prices (gzipped JSON) | `tools/fetch-market*`, `micro-euphemia` | |
| `esett/` | eSett Open Data, api.opendata.esett.com | SE3/SE4 production and consumption per month | `tools/fetch-market-history`, `tools/fetch-market-se3` | |
| `mimer/` | Svenska kraftnät Mimer, mimer.svk.se | SE4 settled wind production (`SN4_VI_*.txt`, semicolon CSV) | `tools/fetch-market-history` | |
| `energinet/` | Energinet, api.energidataservice.dk | DK 5-minute production/exchange (`ElectricityProdex5MinRealtime`) | `tools/calibrate-headroom/fetch_dk.py` | Energi Data Service, CC BY 4.0. |
| `open-meteo/` | Open-Meteo archive and historical-forecast APIs (ECMWF IFS) | Wind and temperature series at park, fleet and proxy points | `tools/fetch-weather`, `tools/compute-production`, `tools/calibrate-headroom`, `tools/household-bill` | CC BY 4.0 (attribution: Open-Meteo.com). |
| `vindbrukskollen/` | Länsstyrelserna geodata ATOM feed (Vindbrukskollen) | Wind permit project areas (`omr/`) and turbines (`verk/`): shapefile, GeoPackage, CSV, metadata and the export's `ReadMe.html` | manual (see `data/wind-parks/INDEX.md`) | CC0 1.0 (per the metadata XML). |
| `nrel-turbine-models/` | github.com/NREL/turbine-models | Turbine power curves (CSV + YAML) and the repo's licence file | manual | BSD 3-Clause. |
| `eex/` | EEX | EUA auction report 2026 (xlsx), `ngp/` TTF/ETF/FIN gas reference prices (gasandregistry.eex.com) | manual | |
| `tradinghub/` | Trading Hub Europe, api.tradinghub.eu | German gas imbalance prices 2026-09-01..12-16 | manual | |
| `eia/` | US EIA, eia.gov/dnav/pet/hist_xls/RBRTEd.xls | Brent daily spot price | manual | US government work, public domain. |
| `worldbank/` | World Bank Commodity Markets (Pink Sheet), `CMO-Historical-Data-Monthly.xlsx` | Monthly commodity prices | manual | CC BY 4.0. |
| `dea/` | Danish Energy Agency, ens.dk/media/8615/download | Technology data for electricity and district heating (2026-08) | manual | |
| `naturvardsverket/` (xlsx) | Naturvårdsverket, `ef-bilaga-klimat-20260302.xlsx` | Emission factors | manual | |
| `riksbank/` | Sveriges Riksbank SWEA API, api.riksbank.se | SEK/EUR and SEK/USD exchange rates | `tools/household-bill` | |
| `scb/` | Statistics Sweden API, api.scb.se | Population 2024 for the SE4 kommuner used | `tools/household-bill` | SCB open data (CC0). |
| `lagen/` | Riksdagen open data, data.riksdagen.se (SFS 1994:1776, SFS 2016:423) | Statute text (energy tax act; power reserve ordinance) | manual | Swedish statutes are not covered by copyright (URL 9 §). |

`supply-curves` costs and fleet rows cite their own source URLs in
`data/supply-curves/inputs/costs.csv` and `fleet.csv`.

## Documents (excluded — download from the source)

| Local path (gitignored) | Document | Source URL |
|---|---|---|
| `chalmers/537949.pdf` | Johnsson/Westander, *Kommunala vetot – landbaserad vindkraft* (Chalmers, 2023) | https://research.chalmers.se/publication/537949/file/537949_Fulltext.pdf |
| `chalmers/553097.pdf` | Johnsson/Westander, *Faktorer kommunala vindkraftsbeslut* (Chalmers, 2026) | https://research.chalmers.se/publication/553097/file/553097_Fulltext.pdf |
| `westander/Kommunala-vetot-landbaserat-2021-2025-slutversion-2026-02-23.pdf` | Westander, *Kommunala vetot landbaserad vindkraft 2021–2025* (2026-02-23) | https://greenpowersweden.se/wp-content/uploads/2026/03/Kommunala-vetot-landbaserat-2021-2025-slutversion-2026-02-23.pdf |
| `westander/cision_4317738_84b17ae511624e72.pdf` | same report, press-release copy | https://mb.cision.com/Public/155/4317738/84b17ae511624e72.pdf |
| `westander/cision_4317738_b8be4563116db850.pdf` | Westander, *Kommunala vetot i sjöterritoriet 2019–2025* (2026-02-25) | https://mb.cision.com/Public/155/4317738/b8be4563116db850.pdf |
| `westander/cision_4133892_876829f6f1b49359.pdf` | Westander, *Kommunala vetot landbaserad vindkraft 2020–2024* (2025-04-07) | https://mb.cision.com/Public/155/4133892/876829f6f1b49359.pdf |
| `westander/cision_4133892_8b506b59aafeb9c7.pdf` | Westander, *Kommunala vetot i sjöterritoriet 2019–2024* (2025-04-01) | https://mb.cision.com/Public/155/4133892/8b506b59aafeb9c7.pdf |
| `westander/cision_4308306_bcdc46d604142378.pdf` | Westander, *Tillståndsstatistik och kommunala vetot* (2025-09-12) | https://mb.cision.com/Public/155/4308306/bcdc46d604142378.pdf |
| `westander/Tillstand-landbaserad-vindkraft-2014-2025-slutversion-2026-02-23.pdf` | Westander, *Statistik om landbaserad vindkraft 2014–2025* (2026-02-23) | https://greenpowersweden.se/wp-content/uploads/2026/03/Tillstand-landbaserad-vindkraft-2014-2025-slutversion-2026-02-23.pdf |
| `westander/Statistik-om-landbaserad-vindkraft-2014-till-2023.pdf` | Westander, *Statistik om landbaserad vindkraft 2014 till 2023* (2024) | https://greenpowersweden.se/wp-content/uploads/2024/07/Statistik-om-landbaserad-vindkraft-2014-till-2023.pdf |
| `greenpowersweden/kvartalsstatistik-q4-2025.pdf` | Green Power Sweden, *Kvartalsstatistik Q4 2025* (2026-02-19) | https://mb.cision.com/Main/155/4309664/3941576.pdf |
| `greenpowersweden/kvartalsstatistik-q1-2026.pdf` | Green Power Sweden, *Kvartalsstatistik Q1 2026* (2026-06-02) | https://mb.cision.com/Main/155/4355787/4125315.pdf |
| `naturvardsverket/arendelista-vindkraft.pdf` | Darpö, *Hur många fick lov?* case list | https://www.naturvardsverket.se/contentassets/3cfac512e28b4aa8b1e75c33781db056/arendelista-vindkraft.pdf |
| `nrel/cost-of-wind-energy-review-2024-edition-91775.pdf` | Stehly, Duffy, Mulas Hernando, *Cost of Wind Energy Review: 2024 Edition* (NREL/TP-5000-91775) | https://www.nrel.gov/docs/fy25osti/91775.pdf |
| `svk/kraftbalansen-pa-den-svenska-elmarknaden-rapport-host-2025.pdf` | SvK, *Kraftbalansen*, autumn 2025 | https://www.svk.se/4a93b2/siteassets/om-oss/rapporter/2025/kraftbalansen-pa-den-svenska-elmarknaden-rapport-host-2025.pdf |
| `svk/kraftbalansen-pa-den-svenska-elmarknaden-rapport-var-2026.pdf` | SvK, *Kraftbalansen*, spring 2026 | https://www.svk.se/49aa58/siteassets/om-oss/rapporter/2026/kraftbalansen-pa-den-svenska-elmarknaden-rapport-var-2026.pdf |
| `svk/kraftbalansen-pa-den-svenska-elmarknaden-rapport-host-2026.pdf` | SvK, *Kraftbalansen*, autumn 2026 | https://www.svk.se/4a9664/siteassets/om-oss/rapporter/2026/kraftbalansen-pa-den-svenska-elmarknaden-rapport-host-2026.pdf |
| `svk/uppdrag-3.1.pdf` | SvK, *Uppdrag 3.1 – planering för ett leveranssäkert elsystem* (2026) | https://www.svk.se/49c81e/siteassets/om-oss/rapporter/2026/uppdrag-3.1-planering-for-ett-leveranssakert-elsystem.pdf |
| `energiforsk/el-fran-nya-anlaggningar-2021-714.pdf` | Energiforsk 2021:714, *El från nya anläggningar* | https://energiforsk.se/media/30970/el-fra-n-nya-anla-ggningar-energiforskrapport-2021-714.pdf |
| `energiforsk/bilagor-el-fran-nya-anlaggningar-2021.pdf` | Appendices to the above | https://energiforsk.se/media/30709/bilagor-till-rapporten-el-fran-nya-anlaggningar.pdf |
| `ei/JBZ-evaluation.pdf` | Energimarknadsinspektionen, JBZ evaluation | https://ei.se/download/18.70ac4ae917c7db97a2769e/1634214742236/JBZ-evaluation.PDF |
| `energimyndigheten/Energiindikatorer-i-siffror-2026.pdf` | Energimyndigheten, *Energiindikatorer i siffror 2026* | https://www.energimyndigheten.se/remissvar-och-uppdrag/Download/?documentName=Energiindikatorer-i-siffror-2026.pdf&id=2230 |
| `energimyndigheten/tradbransle-torvpriser-page-2026-12-16.html` | Energimyndigheten, *Trädbränsle- och torvpriser* (web page, saved 2026-12-16) | https://www.energimyndigheten.se/statistik/officiell-energistatistik/prisutveckling-inom-energiomradet/tradbransle--och-torvpriser/ |
| `drivkraft/Berakningsfaktorer-2026_V1.pdf` | Drivkraft Sverige, *Beräkningsfaktorer 2026* | https://drivkraftsverige.se/wp-content/uploads/2026/07/Berakningsfaktorer-2026_V1.pdf |
| `regeringen/promemoria-strategisk-reserv.pdf` | Regeringen, promemoria KN2025/00292, *strategisk reserv* (2025-02-05) | https://regeringen.se/contentassets/87f011ceb4dd44d384c7431169953eb2/promemoria-inforande-av-en-kapacitetsmekanism-for-elmarknaden-i-form-av-en-strategisk-reserv.pdf |
| `riksgalden/remiss-karnavfallsavgifter-2027-2029.pdf` | Riksgälden, remiss of nuclear waste fees 2027–2029 (2026-06-29) | https://www.riksgalden.se/contentassets/0bbd0b4a7b384b2aa44a8908c642121a/remiss-av-karnavfallsavgifter-och-sakerhetsbelopp-for-2027-2029.pdf |
| `riksgalden/regeringsbeslut-2023-12-21-nr-ii-7.pdf` | Regeringsbeslut 2023-12-21 nr II:7, nuclear waste fees 2024 | https://www.riksgalden.se/contentassets/2cae3e085fdb41b3b80ceb730520f3dc/regeringsbeslut-2023-12-21-nr-ii-7.pdf |
