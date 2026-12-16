# SE3 market inputs — inventory and status (step 15A, deliverable 5)

Study period: 2026-10-01 00:00 CET (`2026-09-30T22:00Z`) to the latest published day-ahead day,
2026-12-17 24:00 CET (`2026-12-17T22:45Z` QH start): 7492 QH, `ts_utc` = QH start, UTC.
Written 2026-12-17 (data fetched 2026-12-16 23:03 CET). Details, column definitions and checks:
`data/market/README.md`, section "Step 15A additions (2026-12-17): SE3 inputs". Tool:
`tools/fetch-market-se3/` (`uv run --package fetch-market-se3 fetch-market-se3`).

## Final status

| input | status | file | coverage in the study period | resolution | source |
|---|---|---|---|---|---|
| SE3 day-ahead price | exists (to 12-14) + **fetched** (gaps filled) | `data/market/se3_prices.pqt` | 100 % (7492 QH) | QH | Nord Pool 10-12…12-17; energy-charts 10-01…10-11 (**internal use only** licence) |
| SE3 production by type | **fetched** | `data/market/se3_prodcons.pqt` | 10-01 … 12-15 (7300 QH, 97.4 %); 12-16/17 not yet published by eSett | native QH, mean MW | eSett EXP16 (CC0) |
| SE3 consumption | **fetched** | `data/market/se3_prodcons.pqt` | 10-01 … 12-15 (7298 QH; 2 spike QH nulled) | native QH, mean MW | eSett EXP15 (CC0) |
| SE3 border flows | **fetched**, partly missing | `data/market/se3_flows.pqt` | FI, DK1, SE4-SWL 100 %; SE4-AC from 10-12 (85.9 %); SE2, NO1 from 10-15 (82.1 %) | QH | Nord Pool DayAheadFlow SE3; JAO hubs; SE4 flow cache |
| SE3 net position | **fetched** | `data/market/se3_flows.pqt` (`net_position_jao_mw`; `net_export_total_mw` from 10-15) | 99.6 % (32 QH on 11-06 missing at JAO) | QH | JAO Nordic netPos `hub_SE3` |
| SE4 production by type (for 15B) | **fetched** | `data/market/se4_prodcons_esett.pqt` | 10-01 … 12-15 (7300 QH, 97.4 %; consumption 7299, 1 spike QH nulled) | native QH, mean MW | eSett EXP16/EXP15 (CC0) |

**Missing and why:** SE3–SE2 and SE3–NO1 DA flows for 2026-10-01…10-14, and SE3–SE4 AC for
10-01…10-11. Nord Pool's free data portal API serves only about the last 63 delivery days (HTTP 401
for 2026-10-14 when fetched on 2026-12-16); the step-5 cache held SE4 flows only, from 10-12.
eSett publishes no exchanges; energy-charts `cbet` is per neighbour country, not per bidding-zone
border; ENTSO-E Transparency needs an API token. eSett production and consumption for 12-16 and
12-17 are not published yet (re-run the tool later).

## Inventory of what existed before step 15A

| item | file | columns (SE3-relevant) | coverage in the study period | resolution | notes / gaps |
|---|---|---|---|---|---|
| DA prices (Nord Pool) | `data/market/prices.pqt` | `price_se3_eur_mwh` (+ SE2, SE4, DK1, DK2, DE-LU, LT, PL) | 2026-10-12 … 12-14 (6148 QH) | QH | 10-01…10-11 missing (Nord Pool window); 12-15+ not fetched |
| DA prices (energy-charts) | `data/market-history/q4_2026.pqt` | `price_se3_eur_mwh` | 2026-10-01 … 12-14 | QH | SE3 licence string: "for private and internal use only" |
| SE3 wind, SE3 total production (eSett) | `data/market-history/se_zones_q4_2026.pqt` | `se3_wind_mw`, `se3_prod_total_mw`, `se3_wind_native_resolution_min` | 10-01 … 12-11 (12-12…12-15 nulled by the step-13a guard) | QH (15-min native) | no type split besides wind; no consumption |
| SE3 production by type, consumption | none | – | – | – | eSett EXP16 SE3 raw existed (`data/raw/esett/exp16_SE3_2026-*.json`) but was only used for wind/total; no EXP15 SE3 |
| SE4 production by type, consumption (Nord Pool) | `data/market/se4_prodcons.pqt` | `prod_wind/solar/hydro/thermal_other/total_mw`, `consumption_mw` | 12-06 … 12-13 (768 QH) only | QH | Nord Pool's free window for these is ~8 days |
| SE4 wind, total production, consumption (eSett) | `data/market-history/q4_2026.pqt` | `se4_wind_mw`, `se4_prod_total_mw`, `se4_consumption_mw` | 10-01 … 12-11 | QH | no type split besides wind |
| SE3–SE4 flows | `data/market/se4_flows.pqt` | `net_import_se3_ac_mw`, `net_import_se3_swl_mw`, `net_import_se3_total_mw` (+ = into SE4) | 10-12 … 12-14 | QH | the only SE3 border that existed |
| other SE3 borders (SE2, NO1, FI, DK1) | none | – | – | – | – |
| SE3 net position + HVDC hubs (JAO) | `data/raw/jao/netpos_D.json.gz` (raw only) | `hub_SE3`, `hub_SE3_FS`, `hub_SE3_KS`, `hub_SE3_SWL` | 10-12 … 12-14 (11-06: 32 QH missing) | QH | used in step 5 only for SE4 |
| Nord Pool snapshots | `data/raw/nordpool-snapshot-2026-12-13.tar.gz`, `nordpool-prodcons-snapshot-2026-12-13.tar.gz` | SE4 flows, prices; SE4 production/consumption | as the caches above | – | no SE3 flows or SE3 production |
| SE border flows per neighbour country (energy-charts) | `data/raw/energy-charts/history/cbet_se_*`, `cbpf_se_*` | per country (NO, FI, DK, DE, LT, PL) | Q4 2026 | QH | not per bidding-zone border: SE–NO and SE–FI mix SE1/SE2/SE3; SE–DK mixes SE3–DK1 and SE4–DK2 |
| eSett raw by team 15B | `data/raw/esett/15b/` | EXP15/EXP16 SE3, SE4 | – | – | 15B's own download (2026-12-16 22:58); not used here (15A downloaded its own to `data/raw/esett/15a/`) |

## Column semantics for team 15B (short version)

- `se3_prodcons.pqt` / `se4_prodcons_esett.pqt`: every `*_mw` is the **mean MW over the QH**,
  from **native 15-min** eSett settlement values (MWh/QH × 4). No hourly values repeated over 4
  QH. Nothing interpolated; nulls are nulls (`prod_guard` / `cons_guard` say why).
- `prod_wind_mw` includes offshore. `prod_thermal_other_mw = thermal + other + energyStorage`.
  `prod_total_mw` = sum of all type columns. SE3 has nuclear (mean 3781 MW over the period).
- Means over the published period: SE3 total 7501, wind 1674, hydro 1160, nuclear 3781,
  thermal+other 828, solar 58, consumption 10 224 MW. SE4 total 1184, wind 740, thermal+other
  337, hydro 75, solar 32, consumption 2663 MW.

## Sanity checks (summary)

- Grid: 7492 QH in every file, no gaps, 2026-10-25 has 100 QH.
- SE3 eSett wind equals `se_zones_q4_2026.pqt` `se3_wind_mw` (mean |diff| 0.03 MW, 6916 QH).
- SE3 `prod_total − consumption − net position (JAO)`: mean +62 MW, median +59, sd 335,
  p5/p95 −370/+545, MAE 229 MW (7266 QH). The gap is expected (DA schedule vs metered actuals,
  intraday/balancing, losses). SE4 same check: mean −4, sd 139, MAE 107 MW.
- Nord Pool SE3 total net position = JAO `hub_SE3` within 0.18 MW; border sum = total exactly;
  JAO HVDC hubs = Nord Pool FI/DK1/SWL flows within 0.05 MW; Nord Pool SE3→SE4 = SE4 file's
  SE3→SE4 exactly.
- SE3 price: energy-charts = Nord Pool in all 6148 overlapping QH.
- eSett SE4 vs Nord Pool SE4 (12-06…13): wind +8 % (r 0.973), total production r 0.981.
