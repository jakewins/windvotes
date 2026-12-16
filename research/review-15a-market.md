# Review 15A: SE3 market inputs (adversarial)

Reviewed 2026-12-17 (local clock 2026-12-16). Scope: `data/market/se3_prodcons.pqt`,
`se4_prodcons_esett.pqt`, `se3_flows.pqt`, `se3_prices.pqt`, the "Step 15A additions" section of
`data/market/README.md`, `data/wind-parks-se3/MARKET-INPUTS.md`, `tools/fetch-market-se3/`.

**Verdict: accept with the fixes below.** The files are correct in units, timing, sign and
type mapping. I found one data error the guard missed (SE4 consumption spike, fixed) and some
small doc issues (fixed). No high-severity findings.

## Findings

### H
None.

### M
- **M1 (fixed). SE4 consumption spike not nulled.** `se4_prodcons_esett.pqt` 2026-12-10 23:00Z:
  `consumption_mw` 5804 MW, `consumption_profiled_mw` 3264 vs ≈ 515 MW in the QH around it. The
  total is only 1.86× the 9-QH rolling median, so the 2× rule missed it. It is the QH right after
  the SE3 `profiled` spike (22:45Z) that was nulled, so it is the same eSett error. Above any SE4
  consumption in the period (next highest ≈ 4.5 GW). Fix: the tool now runs the spike test on
  the `metered` and `profiled` parts as well as the total. Result: this QH is nulled
  (`cons_guard` = spike); nothing else changes (SE3 file hash unchanged).

### L
- **L1 (kept, documented).** SE4 2026-12-14 07:00Z `profiled` 1219 vs ≈ 640 MW (total 4527 vs
  ≈ 3975 MW). Probably also an error, but below the 2× test. I left it and noted it in the README.
  The SE3 2026-12-14 09:00Z metered −976 / profiled +1116 shift leaves the total smooth, so it is
  harmless.
- **L2 (fixed).** `se3_flows.pqt` had 19 062 `-0.0` values from the sign flip. Numerically equal to
  0, but they print as "-0" in exports. The tool now writes `0.0 - x`.
- **L3 (fixed, wording).** The README explained the SE3 balance residual (mean +62 MW) partly by
  "grid losses that are not in eSett consumption". That was not checked. Reworded as possible and
  unchecked. I added a check that the residual is smallest at lag 0 (sd 335 vs 344/347 at ±1 QH),
  so the timestamps are aligned.
- **L4 (fixed, doc).** The README said "SE4 nuclear is 0". It is ≤ 0.0001 MW in 97 QH. Reworded.
- **L5 (fixed, doc).** Added for 15B: in the QH where SE2/NO1 (and SE4 AC before 10-12) are
  missing, their sum still equals `net_position_jao_mw` minus the non-null borders. The split
  between them does not. Also corrected "2026-10-14 only" to 10-12 … 10-14 for status
  `nordpool_se4+jao_hvdc`.
- **L6 (not changed).** The guard tests only totals (and now the consumption parts), not single
  production types. My per-type check (deviation > 8 robust sd from the 9-QH median) found only
  real wind ramps and a nuclear step on 2026-10-06. No production errors in this download.
  Re-runs could pick up type-level errors that the guard does not test for.
- **L7 (open, not fixable here).** SE3–SE2 / SE3–NO1 for 10-01 … 10-14 and SE3–SE4 AC for 10-01 …
  10-11 are missing. I confirmed the Nord Pool 401: on 2026-12-16, `DayAheadFlow` returned 401 for
  2026-10-14 and 200 for 10-16. JAO Nordic has no `scheduledExchanges` endpoint (404). The README
  states the gap correctly.

## What I verified (own scripts, raw files read with `python -I`)

- **eSett units and grid.** I rebuilt both zones from `data/raw/esett/15a/*.json`. Oct 2980 / Nov
  2880 / Dec 1440 rows per zone, all 15-min (local `timestamp` = UTC `timestampUTC` + offset in
  every row). No duplicates or gaps. 2026-10-25 has 100 QH. MWh/QH × 4 = the file's MW values:
  max diff 0 for wind, hydro, nuclear, solar, total and consumption. `ts_utc` = period start (the
  first row is 2026-09-30T22:00Z = 10-01 00:00 CET). No hourly data: 0 of 1825 hours repeat a
  value over 4 QH.
- **Type mapping.** The eSett keys are exactly hydro, nuclear, solar, thermal, wind,
  windOffshore, energyStorage, other, total. `prod_total_mw` = wind + solar + hydro + nuclear +
  thermal_other to 1e-12. Offshore is included in `prod_wind_mw`: SE4 differs from raw `wind` by
  up to 145 MW, which equals `windOffshore`. In SE3, `windOffshore` is null and becomes 0.
  Consumption = −EXP15 `total` (= metered + profiled; flex null).
- **Magnitudes (SE3).** Consumption is 6.6–13.7 GW, daily means 7.5 GW in early October rising to
  12.6 GW in late November. Nuclear daily means are 2.3–5.4 GW and follow outages (e.g. a drop on
  10-06 … 10-09 and 11-14 … 11-18), max 5.55 GW, below the ≈ 6.9 GW installed. Wind mean is
  1.67 GW (max 3.87 GW), hydro 1.16 GW, solar max 1.2 GW. All plausible. The two nulled SE3 spikes
  (145 547 and 93 929 MW) are 10× and 8× errors in `profiled` and `metered`; nulling them is
  justified.
- **SE3 wind vs `se_zones_q4_2026.pqt`:** 6916 QH, mean |diff| 0.03 MW, max 1.9 MW.
- **Flows sign.** In the raw Nord Pool SE3 file, `byConnectionArea.SE4` {export 962.1,
  netPosition −962.1}. The SE4 file has SE3 {import 962.1, netPosition +962.1}. So Nord Pool's
  `netPosition` is + for import, and SE3 export = −netPosition is right. SE3→SE4 AC, SWL and total
  equal `se4_flows.pqt` `net_import_se3_*` exactly (6148 QH). The border sum equals the total
  (1e-12). Nord Pool's total equals JAO `hub_SE3` within 0.18 MW (6116 QH). The JAO HVDC hubs with
  the sign flipped equal Nord Pool FI/DK1/SWL within 0.05 MW. Border list: Nord Pool's SE3
  `connectionAreas` = DK1, FI, NO1, SE2, SE4, SE4 (SWL); the tool raises an error on any unknown
  area. Means: SE3 imports 5.7 GW from SE2 and exports to FI (0.44 GW), DK1 and SE4. Plausible.
- **Prices.** Equal to `prices.pqt` in 6148 QH and to `market-history/q4_2026.pqt` in 7204 QH
  (max |diff| 0). The 12-15 … 12-17 Nord Pool files are `Final`, 96 QH each. The energy-charts raw
  data is 15-min (900 s steps). Its licence string ("private and internal use only") is recorded
  in `price_se3_source` and in the README.
- **Balance and alignment.** I reproduced the README numbers (SE3 mean +62, sd 335, MAE 229). The
  time-lag scan is minimal at 0.
- **Re-run.** `uv run --package fetch-market-se3 fetch-market-se3 --no-fetch` reproduced all four
  files byte-identically before my changes. After my changes, two runs give identical hashes.
- **Inventory claims** (coverage of `se_zones_q4_2026`, `q4_2026`, `se4_prodcons`, `se4_flows`)
  match the files.
- The README diff is additions only (the new section). The tool is a workspace member (in
  `uv.lock`).

## Changes made

1. `tools/fetch-market-se3/fetch_market_se3.py`: the consumption spike guard also tests the
   `metered` and `profiled` parts (M1). Flow sign flips use `0.0 - x`, so no `-0.0` is written
   (L2).
2. Re-ran with `--no-fetch`. `se4_prodcons_esett.pqt` changed: 1 QH of consumption nulled.
   `se3_flows.pqt` changed: −0.0 → 0.0 only. `se3_prodcons.pqt` and `se3_prices.pqt` are unchanged.
3. `data/market/README.md` (15A section only): status → reviewed; guard rule 3 text; SE4 spike hit
   and the kept suspect QH; SE4 coverage 7299; SE4 vs Nord Pool consumption 3109 vs 3047 (r 0.76,
   MAE 116); SE4 balance n 6147, mean −4, sd 139, MAE 107; balance wording and lag check; SE4
   nuclear ≈ 0; missing-border sum hint; 10-12 … 10-14 wording; no −0.0 note.
4. `data/wind-parks-se3/MARKET-INPUTS.md`: SE4 consumption coverage 7299, SE4 consumption mean
   2663, SE4 balance numbers.
