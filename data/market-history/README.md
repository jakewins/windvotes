# data/market-history — Q4 2021–2025 (+ partial Q4 2026) SE4 market and wind history

Made by `tools/fetch-market-history/fetch_market_history.py`:

```
export UV_CACHE_DIR=$TMPDIR/uv-cache
uv run --package fetch-market-history fetch-market-history [--years 2021 2022 ...] [--no-fetch] [--refetch]
uv run --package fetch-market-history analyze-market-history   # β re-estimate, see research/8-history-notes.md
```

Default years are 2021–2025. Raw downloads are cached and not fetched again, except files
whose period ends within 7 days of the run (recent data are still revised) or with
`--refetch`. The output for a year is rebuilt from the cache each run, so the build is
idempotent. `coverage.json` and `licence_info.json` (the `license_info` string energy-charts
returns with each raw file, verbatim) are written next to the parquet files.

Status: reviewed (`research/review-8-history.md`, ok_with_fixes; H1, L1, L2 and L3 applied 2026-12-14).
Built 2026-12-14.

## Files

`q4_<YYYY>.pqt`: one row per quarter-hour (QH) from `YYYY-10-01T00:00` to
`YYYY+1-01-01T00:00` Europe/Stockholm, so 8836 QH per year (the October DST day has 25 h).
`ts_utc` is the QH start in UTC.

`q4_2026.pqt` is **partial**: it has the same grid, but data exist only up to the run date
(2026-12-14/15). It is there to compare eSett SE4 wind actuals with the step-5 proxy on the
step-5 sample. `data/market/` stays the source of truth for Q4 2026 prices and flows.

| column | unit | source | meaning |
|---|---|---|---|
| `ts_utc` | UTC | – | QH start |
| `q4_year` | – | – | YYYY |
| `regime` | – | – | `"ntc"` before delivery day 2024-10-30 (CET), `"flow_based"` from it (Nordic FB market coupling) |
| `native_resolution_min` | min | energy-charts SE4 price | day-ahead MTU of the source price: 60 before 2025-10-01, 15 from it |
| `price_{se3,se4,dk2,de_lu,lt,pl}_eur_mwh` | EUR/MWh | energy-charts `/price` | day-ahead (SDAC) price |
| `price_se4_minus_se3_eur_mwh` | EUR/MWh | derived | the spread |
| `net_import_sched_{de_lu,lt,pl}_mw` | MW | energy-charts `/cbet?country=se` | scheduled commercial exchange SE↔DE / SE↔LT / SE↔PL, **positive = into SE4**. These borders (Baltic Cable, NordBalt, SwePol) are SE4-only |
| `net_import_phys_{de_lu,lt,pl}_mw` | MW | energy-charts `/cbpf?country=se` | physical flow on the same borders, positive = into SE4 |
| `se4_wind_mw` | MW | eSett EXP16, MBA SE4 | **actual SE4 wind production** (`wind` + `windOffshore`; settlement data) |
| `se4_wind_native_resolution_min` | min | eSett | 60 or 15 (see coverage) |
| `se4_prod_total_mw` | MW | eSett EXP16 | SE4 total metered production |
| `se4_consumption_mw` | MW | eSett EXP15 | SE4 consumption (eSett `total`, sign flipped so consumption is positive) |
| `se_wind_mw`, `se_load_mw` | MW | energy-charts `/public_power?country=se` | Sweden wind (onshore + offshore) and load. Same definition as tools/calibrate-headroom |
| `de_wind_mw`, `de_load_mw` | MW | energy-charts `/public_power?country=de` | Germany wind (onshore + offshore) and load. Same definition |
| `se4_wind_proxy_cf` | 0–1 | Open-Meteo historical-forecast | fleet-average capacity factor: 100 m wind at the 8 tools/calibrate-headroom points through the same generic power curve, hourly, linearly interpolated to QH. Proxy **input**; MW calibration is done in the analysis |

Column names follow `data/market/prices.pqt` and the calibrate-headroom inputs where they
overlap (`price_*_eur_mwh`, `price_se4_minus_se3_eur_mwh`, `se_wind_mw`, `se_load_mw`,
`de_wind_mw`, `de_load_mw`). The flow columns carry `sched`/`phys` because they are not
the same quantity as `data/market/se4_flows.pqt` (Nord Pool DA commercial flows).

## Sources (all free, no auth; accessed 2026-12-14)

| what | endpoint | raw cache | licence / redistribution |
|---|---|---|---|
| day-ahead prices SE3, SE4, DK2, DE-LU, LT, PL | `https://api.energy-charts.info/price?bzn=<Z>&start=..&end=..` (Fraunhofer ISE energy-charts) | `data/raw/energy-charts/history/price_<Z>_<Y>.json` | energy-charts returns a `license_info` string per request, stored verbatim in `licence_info.json`. **SE4, DK2, DE-LU, PL:** "CC BY 4.0 … from Bundesnetzagentur \| SMARD.de". **SE3, LT:** "for private and internal use only. The utilization of any data, whether in its raw or derived form, for external or commercial purposes is expressly prohibited … EPEX SPOT SE". The labels are inconsistent (all are SDAC prices), but taken literally, **SE3 and LT prices (and the spread, which uses SE3) must not be republished from this source.** The project already has this open question for Nord Pool prices (plan M8). |
| SE / DE wind and load | `https://api.energy-charts.info/public_power?country=se\|de` | `…/public_power_<c>_<YYYY-MM>.json` | CC BY 4.0. The API description says: "Unless stated otherwise, the data provided by the Energy-Charts API is licensed under the CC BY 4.0 license. Proper attribution to Energy-Charts.info as the source is required." (`https://api.energy-charts.info/openapi.json`, `info.description`). No other licence is stated for these endpoints |
| SE cross-border exchange per neighbour | `https://api.energy-charts.info/cbet?country=se` (scheduled commercial), `/cbpf?country=se` (physical) | `…/cbet_se_<YYYY-MM>.json`, `…/cbpf_se_<YYYY-MM>.json` | CC BY 4.0, as above. Attribute Energy-Charts.info |
| SE4 actual production per type, consumption | `https://api.opendata.esett.com/EXP16/Volumes?start=..&end=..&mba=10Y1001A1001A47J`, `/EXP15/Consumption?…` (eSett Oy, Nordic imbalance settlement) | `data/raw/esett/exp16_SE4_<YYYY-MM>.json`, `exp15_…` | "All data is provided in accordance with the Creative Commons CC Zero License" (opendata.esett.com main page). Free to redistribute |
| SE4 wind, validation only | `https://mimer.svk.se/ProductionConsumption/DownloadText?PeriodFrom=..&PeriodTo=..&ConstraintAreaId=SN4&ProductionSortId=VI` (Svenska kraftnät Mimer) | `data/raw/mimer/SN4_VI_<Y>.txt` | Mimer states no licence. SvK's Data Service (data.svk.se, which replaces Mimer) is CC BY 4.0 ("Källa: Svenska kraftnät"). Not in the output files |
| 100 m wind at 8 SE4 points (proxy input) | `https://historical-forecast-api.open-meteo.com/v1/forecast` (same points and parameters as tools/calibrate-headroom) | `data/raw/open-meteo/history/se4_proxy_points_100m_<Y>.json` | Open-Meteo: CC BY 4.0, attribution required |

Regime dates:
- Nordic flow-based market coupling went live on trading day 2024-10-29, for delivery day
  **2024-10-30** (Nord Pool, "Successful go-live of the Nordic flow-based market coupling
  project", 2024-11-01; SvK news item of the same title). In Q4 2024, Oct 1–29 is `ntc`
  (2788 QH) and Oct 30–Dec 31 is `flow_based` (6048 QH).
- The 15-min MTU in SDAC went live on trading day 2025-09-30, for delivery day
  **2025-10-01** (Market Coupling Steering Committee confirmation, 2025-09-12; European
  Commission news, 2025-10-01). The build checks that the energy-charts SE4 price step
  switches from 60 to 15 min exactly at that QH. It does, with no mismatches.

Not obtained:
- **SE4–SE3 and SE4–DK2 flows.** energy-charts gives exchange per neighbour country only.
  SE↔DK mixes SE3–DK1 (Konti-Skan) and SE4–DK2 (Øresund), and SE3–SE4 is internal, so
  neither is in the files. Options:
  - ENTSO-E Transparency (needs a free API token, which we do not have; the user could
    register for one);
  - JAO Nordic net positions, flow-based period only;
  - the step-9 agent's DK work.
- **Nord Pool history.** The free data portal API returns 401 for days older than about
  63 days.
- **ENTSO-E Transparency** (per-zone generation, scheduled exchanges per bidding-zone
  border) needs a token. With one, the SE4 border flows could be completed for all years.

## Resampling method

- Every source series is a list of (period start, value). Each value is held for its own
  period (60 or 15 min, taken from the timestamp spacing) and written to every QH it
  covers. Hourly prices therefore appear 4 times. Hourly MW quantities also appear 4 times,
  as the hourly mean MW; they are not divided by 4. A spacing over 60 min is a gap and stays
  null. There were none.
- **eSett values are energy per settlement period (MWh), not MW.** For hourly periods
  (Q4 2021 and Q4 2022 in the data; Q4 2023 onward is already 15-min, after the Nordic 15-min
  imbalance settlement change), MWh/h = MW. For 15-min
  periods the value is MWh per QH, so the build multiplies by 60/15 = 4. Evidence:
  - The unscaled 2023+ values were about ¼ of the 2021–22 levels.
  - After scaling, the hourly means equal SvK Mimer's settled SN4 wind (kWh per hour) to
    within 0.0–1.4 MW MAE in every Q4 2021–2024 (table below).
- `native_resolution_min` is the DA price MTU: 60 for 2021–2024, 15 for 2025 (and 2026).
  `se4_wind_native_resolution_min` is the eSett resolution: 60 for 2021–2022, 15 from 2023.
  **Q4 2023 caveat:** 34% of its hours have four identical QH values, so those are hourly
  data split evenly into QH. ×4 is still correct, because the hourly sums match Mimer
  exactly. But `15` over-states the information content for those hours.
  Of the controls, energy-charts SE public_power is hourly in all years. DE public_power is
  15 min. The cbet/cbpf feeds come at a 15-min step, but the values are hourly repeats in
  the early years. The Open-Meteo CF is hourly and linearly interpolated to QH, as in
  calibrate-headroom.
- For regressions on 2021–2024 the 4 identical QH per hour carry no extra information. A
  day-block bootstrap handles this; QH-level standard errors would not.

## eSett day guard (step 8 review H1)

`build_esett` nulls every eSett column (`se4_wind_mw`, `se4_prod_total_mw`,
`se4_consumption_mw`, `se4_wind_native_resolution_min`) on a local day if any of these holds:

1. the day is in the reviewed list `ESETT_BAD_DAYS` (2026-12-12, 2026-12-13);
2. the day has ≥ 4 QH with total production exactly 0 (there are none in Q4 2021–2025);
3. Nord Pool SE4 actuals (`data/market/se4_prodcons.pqt`) cover ≥ 90 QH of the day, and
   eSett's mean total production or consumption is below 50% of Nord Pool's.

Rules 2 and 3 flag 2026-12-13 and 2026-12-12 respectively on their own, without the list.
The build prints each nulled day. The 2021–2025 files are byte-identical before and after
the guard.

## Coverage (share of non-null QH per column)

2021–2025: **every column is 1.0000** (0 nulls in 8836 QH per year).

| columns | 2026 (partial, built 2026-12-14) |
|---|---|
| prices, spread, `native_resolution_min`, `net_import_sched_*` | 0.8153 (to 2026-12-14 22:45 UTC) |
| `net_import_phys_*` | 0.8072 |
| `se4_wind_mw`, `se4_prod_total_mw`, `se4_consumption_mw`, `se4_wind_native_resolution_min` | 0.7827 (to 2026-12-11 22:45 UTC; 12-12 and 12-13 nulled by the guard) |
| `se_wind_mw` / `se_load_mw` | 0.8069 / 0.8070 |
| `de_wind_mw`, `de_load_mw` | 0.8073 |
| `se4_wind_proxy_cf` | 0.8045 |

The exact figures are in `coverage.json`.

## Validation

| Q4 | hours | r | mean eSett MW | mean Mimer MW | MAE MW | max abs diff MW | latest Mimer publication |
|---|---|---|---|---|---|---|---|
| 2021 | 2209 | 1.0000 | 602.4 | 601.0 | 1.4 | 4.7 | 2022-01-05 |
| 2022 | 2209 | 1.0000 | 648.0 | 648.1 | 0.0 | 4.5 | 2023-03-10 |
| 2023 | 2209 | 1.0000 | 823.7 | 823.7 | 0.0 | 0.0 | 2024-01-05 |
| 2024 | 2209 | 1.0000 | 767.3 | 767.3 | 0.0 | 0.0 | 2025-01-09 |
| 2025 | 505 | 0.9982 | 644.3 | 591.1 | 53.2 | 170.6 | 2025-10-22 |

- **eSett vs Mimer.** eSett and Mimer are the same settled data for 2021–2024. Mimer stops
  at 2025-10-21, and its 2025 values were published within days, so they are preliminary.
  They are 8% below eSett's later values.
- **eSett vs Nord Pool (2026).** The comparison uses Nord Pool SE4 actual wind
  (`data/market/se4_prodcons.pqt`) after the guard, so 576 QH on 2026-12-06…11. eSett gives
  r = 0.977 and a mean of 813 MW against Nord Pool's 755 MW (eSett **8% higher**), with an
  MAE of 91 MW.
  - The earlier "eSett 11% lower" result (768 QH, r 0.842) came entirely from 12-12 and
    12-13. Those days were missing data, not preliminary data, and are now nulled.
- **Prices.** energy-charts prices match `data/market/prices.pqt` (Nord Pool) exactly in
  all 6148 overlapping QH of 2026 and in all six zones (max abs diff < 0.0001 €/MWh).
- **Border flows.** Compared with Nord Pool DA commercial flows (2026):
  - DE-LU: the physical series matches closely (r 0.997, MAE 6 MW). The energy-charts
    scheduled series differs (r 0.841, mean −62 vs +19 MW). It is probably total
    scheduled exchange including intraday, not DA.
  - LT and PL: r 0.92–0.96, MAE 67–81 MW for both the scheduled and physical series.
  - **The flow columns are not Nord Pool DA commercial flows. Use them for context only.**

The analysis script prints all of these checks
(`uv run --package fetch-market-history analyze-market-history`).

## Known caveats

- **Regimes.**
  - Before 2024-10-30, SE4's borders were coupled with NTC capacities. After it, they are
    flow-based and the spread is a sum of CNEC shadow prices
    (research/review-5-market.md B4).
  - Q4 2021 and Q4 2022 are the gas-crisis years, with extreme continental prices (Q4
    2022 mean SE4 €149/MWh).
  - Q4 2022 and Q4 2023 have almost no SE4−SE3 spread (mean €2.1 and €1.9). SE4 is within
    €1 of SE3 in 85–100% of QH in every SE4-wind bin (research/8-history-notes.md).
  - The spread level varies by a factor of ~35 between years (€1.9 to €70 mean).
- **Fleet growth.** Settled SE4 wind max rose from 1576 MW (Q4 2021) to 2154 MW (Q4 2025).
  A fixed MW of extra wind is a different share of the fleet in each year.
- **eSett `wind` vs `windOffshore`.** `windOffshore` is null in 2021–2022 and non-null
  later. `se4_wind_mw` is their sum, so offshore is presumably inside
  `wind` in early years. The exact match with Mimer supports this.
- **Recent eSett days can be missing or incomplete, written as numbers.**
  - 2026-12-13 was 96 QH of exactly 0 for wind, total production and consumption.
  - 2026-12-12 was incomplete: wind 131 MW against Nord Pool's 815 MW, consumption 1153
    against 3063 MW.
  - `build_esett` now nulls all eSett columns on such days (see "eSett day guard" below).
  - Separately, early eSett publications can still be revised: Mimer's preliminary Oct
    2025 values were 8% below the later settled values.
- **Controls are national.** `se_wind_mw` includes SE4. Analyses subtract SE4 to get
  "rest of Sweden", as calibrate-headroom does. DK2 wind is not here (step 9).
- **Licences:** the energy-charts SE2/SE3/LT price licence string forbids external use (see
  Sources and the `se_zones` section). eSett is CC0.

## SE1–SE3 wind and SE2 price: `se_zones_q4_<YYYY>.pqt` (step 13a, 2026-12-16)

Made by the same tool in a separate mode. It does not touch `q4_<YYYY>.pqt`:

```
uv run --package fetch-market-history fetch-market-history --se-zones --years 2021 2022 2023 2024 2025 2026
```

Same grid as `q4_<YYYY>.pqt` (8836 QH, `ts_utc` = QH start). Status: reviewed
(research/review-13a-se3-beta.md: values match the raw eSett JSON; guard L1/L2 noted). Used by
`dk-history-beta` (step 13a rows of `data/market/beta_history.csv`, research/13a-se3-beta.md).

| column | unit | source | meaning |
|---|---|---|---|
| `price_se2_eur_mwh` | EUR/MWh | energy-charts `/price?bzn=SE2` (raw `data/raw/energy-charts/history/price_SE2_<Y>.json`) | SE2 day-ahead price. **Licence string: "for private and internal use only … EPEX SPOT SE"** (as SE3/LT; verbatim in `licence_info.json`). Internal analysis only; do not republish. Equals Nord Pool `data/market/prices.pqt` SE2 in all 6148 QH of 2026 |
| `se{1,2,3}_wind_mw` | MW | eSett EXP16, MBA SE1 `10Y1001A1001A44P`, SE2 `…45N`, SE3 `…46L` (raw `data/raw/esett/exp16_<SEn>_<YYYY-MM>.json`) | actual wind (`wind` + `windOffshore`), CC0. Same MWh-per-period → MW conversion as SE4 |
| `se{1,2,3}_prod_total_mw` | MW | eSett EXP16 | total metered production (used by the guard) |
| `se3_wind_native_resolution_min` | min | eSett | 60 (2021–2022) or 15 |

**Day guard** (`build_se_zones`; nulls a zone's eSett columns for the local day):
1. `ESETT_BAD_DAYS` (2026-12-12, -13), applied to every zone;
2. ≥ 4 QH with the zone's total production exactly 0;
3. SE1+SE2+SE3+SE4 eSett wind (day mean; SE4 from `q4_<Y>.pqt`, 0 where null) < 50 % of
   energy-charts national wind, on days with national > 500 MW. The ratio is 0.62–1.22 per day in
   2021–2026 (median ≈ 1.0), so this rule only fires when a zone is missing.

Hits: none in 2021–2025; 2026-12-12/13 (list), 2026-12-14 (rule 3, SE2 and SE3), 2026-12-15
(rule 2, all zones). Coverage: 1.0 in 2021–2025, 0.78 for the eSett columns in 2026 (to
2026-12-11), 0.84 for the SE2 price (`se_zones_coverage.json`).

**Validation:** the SE1+SE2+SE3+SE4 eSett wind sum against energy-charts national wind gives a
mean ratio of 0.98–1.04 and r 0.986–0.992 in each year. SE3 wind max per Q4: 2833, 2985, 3337,
3514, 3780, 3870 MW (2021…2026).

## DK wind, load and border flows: `dk_q4_<YYYY>.pqt` (step 9, 2026-12-14)

Made by the step 9 agent with `tools/calibrate-headroom/fetch_dk.py`:

```
uv run --package calibrate-headroom fetch-dk --q4 <YYYY> --chunk-days 31 --out data/market-history/dk_q4_<YYYY>.pqt
```

The columns and method are the same as `data/market/dk.pqt`; see the step 9 section of
`data/market/README.md`.

- **Source:** Energinet Energi Data Service, `ElectricityProdex5MinRealtime`. It is public, has
  no key, and its licence is Energinet's open data terms (attribution).
- **Resolution:** 5-min near-real-time measurements, averaged to QH (mean of the 3 values).
- **Columns:** DK1 and DK2 wind (offshore and onshore), solar, production, estimated load
  (production + net import), and **physical** flows per border (+ = into the DK area).
- **Grid:** the same as `q4_<YYYY>.pqt`, 8836 QH from `YYYY-10-01T00:00` to `YYYY+1-01-01T00:00`
  Europe/Stockholm, `ts_utc` = QH start.
- **Raw cache:** `data/raw/energinet/ElectricityProdex5MinRealtime_<from>_<to>.json.gz`.
- **Rate limit:** the API rate-limits hard (HTTP 429, "try again in 60 s"). The script waits as
  long as the server asks, so expect about 1–2 minutes per monthly request.

| Q4 | QH with data | missing (source gaps) |
|---|---|---|
| 2021 | 8832 | 4 QH on the DST night 2021-10-31 |
| 2022 | 8832 | 4 QH on the DST night 2022-10-30 |
| 2023 | 8836 | 0 |
| 2024 | 8836 | 0 |
| 2025 | 8693 | 8 QH on the DST night 2025-10-26; 135 QH on 2025-11-21/22 |

Mean DK2 wind by year is 664 / 624 / 744 / 642 / 674 MW, and mean DK1 wind is
1541 / 1875 / 2002 / 1942 / 2080 MW.

Status: unreviewed. Used by `dk-history-beta` (`data/market/beta_history.csv`).
