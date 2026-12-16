# data/market — SE4 prices, flows and injection headroom

Made by `tools/fetch-market/fetch_market.py`, which you run with
`uv run --package fetch-market fetch-market`. Add `--no-fetch` to rebuild from the
cache only. Status: **unreviewed** (step 5, see JOURNAL.md).

## Period covered

- **2026-10-12 00:00 CET → 2026-12-14 24:00 CET**: 6148 QH, UTC
  `2026-10-11T22:00Z … 2026-12-14T22:45Z`. This includes the 25-hour day on 2026-10-25.
- **2026-10-01 … 2026-10-11 are missing.** The free Nord Pool data portal API returns
  HTTP 401 for delivery days more than about 63 days back, so it is a rolling window.
  We had no other free, no-auth source of zonal prices. ENTSO-E needs a token, and
  energy-charts was not reachable from the sandbox. JAO does still publish those days.
- All days were 15-min MTU. The script expands any hourly entry to 4 QH and logs it,
  but this did not happen.
- **Re-running extends the period.** Cached days are not downloaded again. A Nord Pool
  day that was not yet `Final` is fetched again. **Back up `data/raw/nordpool/`
  (4.6 MB).** Days that drop out of the 63-day window cannot be fetched again for
  free.

## Sources (free, no auth)

| what | endpoint | cache |
|---|---|---|
| day-ahead prices, EUR/MWh | `dataportal-api.nordpoolgroup.com/api/DayAheadPrices?date=D&market=DayAhead&deliveryArea=SE2,SE3,SE4,DK1,DK2,GER,LT,PL&currency=EUR` | `data/raw/nordpool/prices_D.json` |
| SE4 commercial flows per connection area, MW | `…/api/DayAheadFlow?date=D&deliveryArea=SE4` | `data/raw/nordpool/flows_D.json` |
| Nordic flow-based (FB) domain used in the DA auction: non-redundant CNECs and allocation constraints, with RAM and zone-to-slack PTDFs for 12 bidding zones and 19 virtual HVDC hubs | `publicationtool.jao.eu/nordic/api/data/finalComputation?FromUtc&ToUtc&Skip=0&Take=100000&Filter={"NonRedundant":true}` | `data/raw/jao/fb_nonredundant_D.json.gz` (about 1.6 MB/day) |
| market-clearing net positions per hub, MW (positive = injection into the Nordic grid) | `…/nordic/api/data/netPos?FromUtc&ToUtc&Skip=0&Take=100000` | `data/raw/jao/netpos_D.json.gz` |

`D` is the CET delivery day. Nord Pool `deliveryStart` is UTC and is the start of the
QH. JAO `dateTimeUtc` is also the QH start.

## Files

### `prices.pqt`
`ts_utc` and `price_<zone>_eur_mwh` for `se2, se3, se4, dk1, dk2, de_lu` (Nord Pool
"GER"), `lt`, `pl`.

### `se4_flows.pqt`
`ts_utc` and `net_import_<area>_mw`. **Sign: positive = into SE4 (import), negative =
export from SE4.** These are commercial (scheduled) DA flows. The columns are:
`se3_ac` (Nord Pool "SE3"), `se3_swl` ("SE3 (SWL)", the South-West Link HVDC),
`se3_total` (the sum of the two), `dk2`, `de_lu` (Baltic Cable), `lt` (NordBalt),
`pl` (SwePol), and `total` (Nord Pool `totalNetPosition`, the SE4 net import).

### `headroom.pqt`
`headroom_mw` is the estimated additional SE4 injection (MW, price-taking, for example
wind) needed for SE4 to reach the SE3 price in that QH. It is 0 where SE4 is already
within €1 of SE3 or below it.

| column | meaning |
|---|---|
| `headroom_mw` | `export_headroom_mw + local_slack_mw` (0 if `method = se4_at_or_below_se3`) |
| `method` | `jao_fb_lp` (5790 QH), `empirical_atc` (32 QH on 2026-11-06 where JAO published no net positions), `se4_at_or_below_se3` (326 QH) |
| `export_headroom_mw` | the export part used in `headroom_mw` (FB if available, else empirical) |
| `local_slack_mw` | the constant assumption, 300 (see below). Step 6 can swap it out: `headroom_mw - local_slack_mw + X` |
| `export_headroom_fb_mw` | FB LP result with price-gated sinks (method below) |
| `export_headroom_fb_ungated_mw` | the same LP with all 4 sinks open whatever the prices. This is an upper bound and is diagnostic only |
| `export_headroom_empirical_mw` | ATC proxy: Σ over open sinks of (p99 observed SE4 export on that border − current export) |
| `fb_binding_cnec` | the CNEC / allocation constraint that limits the gated LP |
| `fb_base_min_margin_mw` | min over CNECs of RAM − PTDF·NP at the market point. It should be ≥ 0 and is ≥ −3e-5 |
| `open_sinks` | the JAO hubs treated as able to absorb more SE4 export in that QH |
| `price_se4_minus_se3_eur_mwh` | the spread |
| `coupled_to_continent` | \|SE4 − X\| ≤ €1 for X in {DK2, DE_LU, LT} (PL is not included) |
| `coupled_to_se3` | \|SE4 − SE3\| ≤ €1 |
| `expensive` | SE4 − SE3 > €10 (TASK.md) |
| `net_import_total_mw` | the SE4 net import |

## Method

### The model (stepwise, as in TASK.md step 6)
Take a QH where SE4 is above SE3 and add Δ MW of zero-marginal-cost injection in SE4.
1. **Export step.** While SE4 can still export to a continental neighbour that prices at
   SE4's level, the extra power flows out at about the continental price and SE4's
   price hardly moves. This lasts until a grid constraint binds:
   `export_headroom_mw`.
2. **Local step.** After that, SE4 (perhaps with DK2) is cut off from the continent. More
   injection displaces whatever SE4-side supply or demand sets the price between the
   continental and SE3 levels: `local_slack_mw`.
3. When SE4 reaches the SE3 price, the SE3→SE4 constraints stop binding and SE4 gets
   the SE3 price. Further injection only reduces imports from SE3.

So `headroom_mw = export_headroom_mw + local_slack_mw`.

### Export step: flow-based LP (primary, `jao_fb_lp`)
The DA auction respects `PTDF · NP ≤ RAM` for every CNEC and allocation constraint.
NP covers the 12 Nordic zones and the 19 virtual HVDC hubs. We take the published
market-clearing net positions NP0 and get each constraint's margin `RAM − PTDF·NP0`.
Every QH has a feasible base point: the minimum margin is −3e-5 MW, and negative
rounding is clipped to 0.

The sinks are the HVDC hubs that lead to the continent from SE4/DK2:
`SE4_BC` (Baltic Cable → DE), `SE4_NB` (NordBalt → LT), `SE4_SP` (SwePol → PL) and
`DK2_KO` (Kontek + Kriegers Flak CGS → DE, reached via Øresund). The LP:

```
max Σ_h s_h   s.t.   Σ_h s_h · (PTDF_SE4,k − PTDF_h,k) ≤ margin_k  ∀k,   s_h ≥ 0
```
where ΔNP_SE4 = +Σs and ΔNP_h = −s_h. Every other zone's NP is held fixed.

**Sink gating.** A sink is open only if the price of its continental zone is within
**€5** of SE4. For `DK2_KO`, both DK2 and DE must be within €5. The reasons:
- If the neighbour is cheaper, it does not pull more SE4 power.
- If it is more than €5 dearer, the link is already congested. This holds even when
  the Nordic domain still has room, because the limit is on the other side: Core FB
  (DE/PL) or the Baltic NTC. JAO Nordic data cannot see those constraints.

  The ungated LP shows this directly. In expensive QHs it finds a median of about 2 GW
  of Nordic-side room, yet the observed exports stay below their offered limits. For
  example, Baltic Cable rarely exports more than about 216–430 MW against the 600/615
  MW hub limit.
- The tolerance is €5, not €1, because FB clearing leaves small, non-intuitive price
  gaps of €1–3 between zones that are effectively coupled.

**PTDF threshold.** |PTDF_SE4 − PTDF_h| < 0.05 is treated as 0. Without this,
constraints with rounding-level sensitivities (around 1e-5) at 0 margin, such as
`FI_PTC_RAC_SE1-FI`, block every export. Holding all other NPs fixed is too rigid
anyway: the real market would re-dispatch around such tiny loadings. 5% is the usual
zone-to-zone significance threshold in CNEC selection.

The limiting constraints in expensive QHs are physically sensible: `DK2_SV_IMP`
(Øresund SE4→DK2), `AC_Minimum_SE4_NB` (NordBalt 700 MW), `DK2_VE_EXP` (Kontek), and
SE4 internal lines FL1/FL6.

### Export step: empirical ATC proxy (fallback and cross-check)
The capacity per sink is the p99 of observed SE4 exports over the period: BC 431,
NB 700, SP 490, Øresund 1282 MW. The proxy uses the same gating. In expensive QHs it
correlates with the FB LP at r = 0.94, with a mean of 582 MW against 529 MW for FB.
At the 2026-12-12 09:00 CET reference QH, FB gives 1063 MW and the proxy 981 MW. The
lead's earlier rough estimate was 1–1.8 GW.

### Local step: `local_slack_mw = 300` (ASSUMPTION, not estimated from data)
Public data does not identify how much supply or demand in SE4 (and DK2, when coupled)
responds between the continental and SE3 prices. We would need zonal bid curves.
Candidates are CHP flexibility, electric boilers, industrial demand response and oil
peakers. **300 MW is a round central guess. Step 6 must run a sensitivity with 0 and
1000 MW.**

This term dominates the result. In 4229 of the 5582 expensive QHs (76%), SE4 is not
price-coupled to the continent and the export headroom is mostly 0. So those QHs'
headroom is 300 MW purely because of the assumption.

## Results (6148 QH)

| class | QH | share |
|---|---|---|
| expensive (SE4 − SE3 > 10) | 5582 | 90.8% |
| coupled_to_continent | 1692 | 27.5% |
| coupled_to_se3 | 214 | 3.5% |
| expensive & coupled_to_continent | 1353 | 22.0% |
| expensive & not coupled to continent ("island") | 4229 | 68.8% |

Spread sensitivity (QH with SE4 − SE3 > X): X = 0 gives 5989, 10 gives 5582, 20 gives
5320 and 50 gives 3882.

`headroom_mw` in expensive QHs: mean 829, quantiles p0/10/25/50/75/90/100 =
300/300/300/300/1280/2097/4814 MW. In 41.6% of them the FB export headroom is > 0.
- Coupled to the continent: FB export mean 1220 and median 1205 MW.
- Island: FB export mean 307, median 0.

By month, the expensive QH counts and mean headroom are: Oct 1636 QH and 599 MW,
Nov 2717 and 913, Dec 1229 and 949.

Sensitivity of the FB export term (mean over expensive QH):

| setting | mean (MW) | share > 0 |
|---|---|---|
| gate €1 | 115 | 13% |
| gate €5 (used) | 529 | 42% |
| gate €10 | 815 | 57% |
| PTDF threshold 0.02 | 471 | — |
| PTDF threshold 0.10 | 563 | — |

## Assumptions and failure modes (for the reviewer)

1. **The local slack is a guess** and it dominates most expensive QHs (see above).
   This is the biggest risk. Too low makes wind look too effective.
2. **The gate tolerance is a judgment call.** €1, €5 and €10 change the mean export
   headroom by a factor of 7. The sink-open test also uses the *observed* prices.
   After injection the continent's price would fall slightly, which is ignored.
3. **The FB LP holds all other zones' NPs fixed.** In reality the market re-optimises
   the whole Nordic and Core system. The LP can be too tight, because re-dispatch
   could free capacity, or too loose, because it ignores Core/Baltic constraints
   beyond the gating.
4. **Constraints outside the Nordic domain are not modelled.** These are Core FB on
   BC, Kontek and SwePol, and the Baltic NTC on NordBalt. The price gate covers them
   only as a proxy.
5. **Sinks exclude other routes.** Routes via DK2→Great Belt→DK1 and SE3→other
   interconnectors are left out, which biases the export term low. DK2 local
   absorption is part of "local slack", not the export term.
6. **In FB clearing, "SE4 sits between SE3 and the continent" need not mean SE4's own
   bids set the price.** Zonal prices are PTDF-weighted combinations of the CNEC
   shadow prices. The stepwise model is a simplification, and we have no data to
   check whether the local step is linear.
7. **One injection is applied uniformly to SE4.** Real parks sit at specific nodes and
   have their own PTDFs, which the zonal PTDF ignores.
8. **The data gaps are:**
   - 2026-10-01…11, with no prices or flows.
   - 32 QH on 2026-11-06, with no JAO net positions; these use the empirical method.
   - A day can be re-published after we cache it. JAO files are never fetched again.
9. **The day-ahead result only.** Intraday and balancing are ignored, which is
   consistent with the TASK.md definition of price.

## Review additions (agent 5-review, 2026-12-13): `headroom_alt.pqt`, `se4_prodcons.pqt`

Made by `tools/calibrate-headroom/calibrate_headroom.py`, which you run with
`uv run --package calibrate-headroom calibrate-headroom` (add `--no-fetch` to use the cache
only). The full findings are in `research/review-5-market.md`. **Status: proposed, not yet
adopted.**

### `se4_prodcons.pqt`
Actual SE4 production per type and consumption per QH, from the Nord Pool data portal
(`/api/ProductionData?deliveryArea=SE4` and `/api/Consumption?deliveryAreas=SE4`). It has the
columns `prod_wind_mw`, `prod_solar_mw`, `prod_hydro_mw`, `prod_thermal_other_mw` (gas +
"Other"), `prod_total_mw` and `consumption_mw`. **Only about the last 8 days are free**, so the
file currently covers 2026-12-06 … 12-13 (768 QH). The cache is in
`data/raw/nordpool/{production,consumption}_SE4_*.json`. **Back it up**, because the window
rolls. Svenska kraftnät Mimer has the same series only up to about 2025-10.

### `headroom_alt.pqt`
| column | meaning |
|---|---|
| `headroom_alt_mw` | `spread / β` if the spread is > €1, else 0. This is the SE4 wind (MW) needed to bring SE4 to the SE3 price, assuming the spread falls linearly in SE4 wind |
| `headroom_alt_low_mw`, `headroom_alt_high_mw` | the same, using the steep and shallow ends of the β 95% CI |
| `headroom_alt_to_10_mw` | `(spread − 10) / β`, clipped at 0. This is the MW needed for the QH to stop being "expensive" |
| `headroom_mw` | the step 5 value, for comparison |
| `se4_wind_proxy_mw` | the SE4 wind proxy (see below) |
| `spread_beta_*_eur_mwh_per_mw` | β (central, lo = shallow, hi = steep) |

β = −d(spread)/d(SE4 wind) = **0.0285 €/MWh per MW (95% CI 0.020–0.040)**. It comes from an
OLS over 63 days (6038 QH) of the SE4−SE3 spread on an SE4 wind proxy, with rest-of-Sweden
wind, DE wind, DE load, SE load and hour-of-day as controls. The CI is from a day-block
bootstrap. The **SE4 wind proxy** is Open-Meteo historical-forecast 100 m wind at 8 points
over the SE4 fleet, passed through a generic power curve and then a linear fit to the 768 QH of
Nord Pool SE4 wind actuals (r = 0.90, RMSE 189 MW). The controls come from energy-charts.info
`public_power` for SE and DE.

In expensive QH, the median `headroom_alt_mw` is 2.6 GW (1.9–3.8 GW), against 300 MW for
`headroom_mw`. The main caveats are that DK2 wind and south-SE3 wind are not controlled
directly, that the proxy is calibrated on December only, that a linear extrapolation beyond
about 2.5 GW is needed, and that this is co-movement, not a structural market model.
**Suggested step 6 rule:** `spread_new = max(0, spread − β·added_MW)`, swept over β ∈ {0.020,
0.0285, 0.040}.

Other raw caches: `data/raw/energy-charts/` (SE/DE public power, and SE4/SE3/DK2/DE-LU prices
for Oct 1–11, which match Nord Pool exactly on the overlap) and `data/raw/open-meteo/`.

## Step 9 additions (2026-12-14): `dk.pqt`, `beta_specs.csv`

Status: **unreviewed**. Analysis and recommendation: `research/9-dk-controls.md`.

### `dk.pqt`
Made by `tools/calibrate-headroom/fetch_dk.py`:
`uv run --package calibrate-headroom fetch-dk [--start 2026-10-01] [--end 2027-01-01] [--out …] [--no-fetch]`.
`--end` is exclusive (UTC dates), so the same command can be re-run for earlier quarters, e.g.
`--start 2021-10-01 --end 2022-01-01 --out <path>`. The source has data back to at least 2021-10-01.

- **Source:** Energinet Energi Data Service, dataset `ElectricityProdex5MinRealtime`
  (`https://api.energidataservice.dk/dataset/ElectricityProdex5MinRealtime`, public, no key).
  It is 5-min per price area (DK1, DK2), and it is the finest public dataset that has wind split
  by area and the flow on each border. `PowerSystemRightNow` is 1-min, but it has wind only for
  DK as a whole.
  - The values are near-real-time SCADA measurements, not settlement data.
  - The exchanges are **physical** flows, not Nord Pool commercial schedules.
  - The API rate limit is strict: most requests got HTTP 429 first. The script backs off
    exponentially. One 7-day chunk takes about 1 minute.
- **Cache:** `data/raw/energinet/ElectricityProdex5MinRealtime_<from>_<to>.json.gz`, in 7-day
  chunks. A chunk is fetched again only if it ended less than 3 days ago.
- **QH:** the mean of the three 5-min values whose `Minutes5UTC` falls in the QH. `ts_utc` is the
  QH start. A QH with fewer than 2 values is null.
  - The source has gaps on the DST day: 2026-10-25 00:00–00:45 UTC and 22:00–22:45 UTC (8 QH).
  - At lag 0, the physical Øresund flow correlates −0.94 with Nord Pool's commercial SE4←DK2
    flow. The lag ±1 QH correlation is lower, so the timestamps are aligned.
- **Coverage now:** 2026-10-01 00:00 → 2026-12-14 07:00 UTC, 7125 QH with data.
- **Columns** (`a` = `dk1` or `dk2`, all in MW):

| column | meaning |
|---|---|
| `a_wind_mw` | offshore + onshore wind |
| `a_wind_offshore_mw`, `a_wind_onshore_mw` | the two parts |
| `a_solar_mw` | solar |
| `a_production_mw` | wind + solar + `ProductionGe100MW` + `ProductionLt100MW` |
| `a_net_import_total_mw` | sum of the area's exchanges |
| `a_load_est_mw` | `production + net import`. An estimate: it includes grid losses and ignores storage and own use |
| `dk1_net_import_{greatbelt,de,nl,gb,no,se}_mw` | DK1 per-border exchange |
| `dk2_net_import_greatbelt_mw` | Great Belt (DK1↔DK2) |
| `dk2_net_import_de_mw` | Kontek + Kriegers Flak CGS (DK2↔DE) |
| `dk2_net_import_se_mw` | Øresund (DK2↔SE4) |
| `dk2_net_import_bornholm_se4_mw` | Bornholm↔SE4 cable |
| `dk1_n5`, `dk2_n5` | number of 5-min values in the QH |

**Sign:** positive means import into the Danish area (Energinet's convention). This is the
opposite of `se4_flows.pqt`'s SE4 view: there, `dk2_net_import_se_mw ≈ −net_import_dk2_mw`.
The mean is 412 MW physical into DK2 against 509 MW commercial out of SE4.

DK1 and DK2 day-ahead prices are already in `prices.pqt`, so they are not repeated here.

### `beta_specs.csv`
Written by `calibrate-headroom` whenever `dk.pqt` exists. `headroom_alt.pqt` and the baseline β are
unchanged: the md5 is identical, and the baseline still uses 300 draws.

There is one row per specification or sub-sample:
- β (positive, €/MWh per MW) with 95 % CIs from a block bootstrap: **2000 draws, seed 0, blocks
  of 1 and of 3 local days** (`*_3day` columns).
- `vif_se4`.
- The paired CI of the change against (a), with 1-day and 3-day blocks.
- The coefficients on the DK controls.
- For the month and day sub-samples (`__oct`, `__nov`, `__dec`, `__drop_oct`,
  `__drop_2026-10-25`): `partial_corr_se4_dk2`.

All rows use one common sample of 6030 QH, 8 fewer than the baseline's 6038 because of the DK
gaps. Two extra inputs:
- `dk2_wind_wx_proxy_mw`: a DK2 wind proxy built exactly like the SE4 one. Open-Meteo 100 m wind at
  6 weighted DK2 points goes through the same generic power curve and a linear fit to the
  Energinet DK2 wind (r = 0.95, RMSE 139 MW). Unlike measured DK2 wind, it is not affected by
  curtailment.
- Its cache: `data/raw/open-meteo/dk2_proxy_points_100m.json`. It is fetched only if missing.

**2026-10-25 DK values are unvalidated.** On that storm day DK2 offshore was curtailed, and the
Øresund timing check is weak at every lag.

### `beta_history.csv`
Written by `uv run --package calibrate-headroom dk-history-beta`.

It holds spec (a) and spec (c) (+ DK1 + DK2 wind) using **actual eSett SE4 wind**, from
`data/market-history/q4_<YYYY>.pqt` and `dk_q4_<YYYY>.pqt`. There are rows for:
- each year, 2021–2025 plus partial 2026;
- pooled 2021–2025 and pooled 2021–2026, with year FE.

Each is run on all QH, and on QH whose previous-QH (`prev_qh_spread_gt0`) or previous-hour
(`prev_hour_spread_gt0`) spread is > €0. Those filters are a floor check only, because they
select on a lag of the outcome.

CIs use 2000 draws with blocks of 1 and of 3 local days. See `research/9-dk-controls.md`
§ History.

**Step 11 (2026-12-14): the page's β.** Filter `lag24_spread_gt30` keeps QH whose spread in
the same QH 24 h earlier (UTC) was > €30. That state is known before the auction, so it does
not select on the outcome (research/review-8-history.md Q3). Row
`pooled_2021_2026 / lag24_spread_gt30 / c` was the simulation's central β from step 11 to step 14
(user decision 2026-12-14: central 0.016, sweep {0.010, 0.016, 0.022}; since step 14 it is the
named sensitivity 0.016 and the central is `c13_cons:se4_wind`, below): **0.0164 [0.0043, 0.0279]** with
1-day blocks, [0.0017, 0.0299] with 3-day blocks; 9536 QH on 202 days; actual SE4 wind on
that sample max 2058 MW, p99 1812 MW. 2026 is 57 % of the QH but 36 % of the days (the
bootstrap resamples days); leave-one-year-out β is 0.0146–0.0179 (review-11 I2).

**Step 10 review (2026-12-14, research/review-10-se3-and-dayfe.md Part B): day FE.** Three more
spread rows on the same sample (`pooled_2021_2026 / lag24_spread_gt30`, 2000 draws, 1- and
3-day blocks):
- `c_dayfe` (spec c, day FE): 0.0019 [−0.0116, 0.0162], 3-day [−0.0140, 0.0201]. Within a day
  SE4 wind and DK2 wind cannot be separated (corr 0.55); the SE4 + DK2 sum is stable.
- `c_eqdk2` (β_SE4 = β_DK2 imposed, one regressor SE4 + DK2 wind, year FE): 0.0137
  [0.0071, 0.0204].
- `c_eqdk2_dayfe` (the same, day FE): **0.0111 [0.0044, 0.0183]**, 3-day [0.0045, 0.0182].
  This backed the step-11 sweep's low value 0.010 (it was a judgment floor before). Since
  step 14 the sweep is {0.005, 0.011, 0.016, 0.022} and this row is context only.

SE4 wind for 2026: eSett is nulled on 2026-12-12..13 (market-history day guard). Those days
now use Nord Pool SE4 actual wind (`se4_prodcons.pqt` `prod_wind_mw`); column
`n_qh_nordpool_wind` counts them per row (149 QH in the central row). Before step 11 those days
held eSett's zeros, so the 2026 and pooled 2021–2026 rows of the other filters moved slightly
(e.g. 2026 all (c) 0.0199 → 0.0202). New columns: `n_qh_nordpool_wind`, `max_se4_wind_mw`,
`p99_se4_wind_mw` (actual SE4 wind on the row's sample).

The β above (0.0285, step 5) is the previous estimate. It used the proxy and no DK controls;
the simulation keeps it only as a sensitivity rule next to the binary cross-check.

**Step 10 (2026-12-14): price levels (exploratory, keep/revert test).** New column `outcome`:
`spread` (every row above; numbers unchanged), `se3` and `se4` (the SE3 and SE4 day-ahead
price levels on the same regressors). New column `mean_outcome_eur_mwh`. Sign as for the
spread: β > 0 means more SE4 wind lowers that price. The three outcomes share the design and
the bootstrap draws, so β_SE4 = β_SE3 + β_spread exactly (checked per draw). The level rows
cover each year and both pools, filters `lag24_spread_gt30` and `all`, and three specs: `c`
(year FE), `c_weekfe` (year-week FE instead of year FE) and `c_de` (+ DE-LU price, a partial
mediator, so a lower-bound check). The `spread` rows of `c_weekfe` and `c_de` are new too.
Central SE3 row (`pooled_2021_2026 / lag24_spread_gt30 / c / se3`): **0.0322 [0.0157, 0.0482]**
(3-day blocks [0.0122, 0.0495]); pooled 2021–2025 alone it is 0.0043 [−0.019, 0.028]. See
research/10-se3-response.md. Readers of the spread β (data/sim, export-site-data) now filter
`outcome == "spread"`.

**SE2 prices (the SE3 floor in step 10).** `prices.pqt` already holds `price_se2_eur_mwh` from
the same Nord Pool request (all 6148 QH, no nulls). Step 10 checked it against energy-charts
`/price?bzn=SE2`: identical in every QH (max abs diff 0.0). energy-charts labels SE2 "for
private and internal use only" (as SE3 and LT); Nord Pool redistribution is the open M8 question.
SE2 is used only as a floor inside the simulation and is not published. SE3 is below SE2 by
more than €0.001 in 213 QH and equal (±€0.001) in 33 QH; on average SE3 is €95 above SE2.

**Step 13a (2026-12-16, reviewed in research/review-13a-se3-beta.md): SE3 wind as its own regressor.** 415 more rows are appended
after the rows above, which are byte-identical (checked with `cmp`). Inputs:
`data/market-history/se_zones_q4_<YYYY>.pqt` (eSett SE1–SE3 wind, energy-charts SE2 price).
- **Spec `c13`:** SE4, SE3 and SE1+SE2 wind (eSett), DK1, DK2, DE wind, DE load, SE load, hour FE
  and year FE. Each row is one coefficient: spec `c13:<regressor>`, β = minus that coefficient.
- **Outcomes:** `se2`, `se3`, `se4`, `spread`, `se3_minus_se2`.
- **Filters:** `lag24_se3se2_gt30`, `lag24_se3se2_gt10`, `all`, `lag24_spread_gt30`.
- **Variants:** `c13_weekfe:`, `c13_dayfe:`, `c13_restpooled:se4_wind`, `c13_nose3:se4_wind`,
  `c_13asample` (spec c on the same sample), and `c13:se3_minus_se4_wind` (a paired difference).
- **Samples:** pooled, leave-one-year-out (`pooled_2021_2026_excl_<Y>`) and single years.
- **Column meanings:** `n_qh_nordpool_wind` is 0, because SE1–SE3 are null where SE4 used Nord
  Pool. `max_se4_wind_mw`, `mean_spread_eur_mwh` and `corr_se4_dk2_wind` keep their SE4
  meanings.

Key rows:
- `pooled_2021_2026 / lag24_se3se2_gt30 / c13:se3_wind / se3_minus_se2`: **0.0151
  [0.0077, 0.0229]**.
- With SE3 wind controlled, the step-6 sample's SE4-wind spread β is **0.0033 [−0.011, 0.018]**,
  against 0.016 for spec (c). This is flagged in research/13a-se3-beta.md §5. The page and the sim
  are unchanged.
- Readers of the page β filtered on spec `c` until step 14, so they were not affected.
- Review: with SE3 separate, the SE4 coefficient is only identified with a physical constraint.
  With β_SE4 ≥ β_DK2 ≥ 0 and β_SE3 ≤ 0 on the spread, it is 0.0105 [0.005, 0.020]. Since step 14
  these constrained fits are rows of this CSV (below).

**Step 14 (2026-12-16, user decision after review-13a H1): the page's β is the constrained
spec `c13_cons`.** 9 rows are appended after the step-13a rows; the 610 earlier lines are
byte-identical (checked with `cmp` on the old file's length).
- **Estimator.** The `c13` regression of the SE4−SE3 spread (SE4, SE3, SE1+SE2 wind, DK1, DK2,
  DE wind, DE load, SE load, hour FE, year FE) on the step-6 sample
  (`pooled_2021_2026 / lag24_spread_gt30`, 9387 QH / 200 days), fitted by least squares
  **subject to β_SE4 ≥ β_DK2 ≥ 0 and β_SE3 ≤ 0** (β = minus the coefficient). In words: an MW
  of SE4 wind narrows the SE4−SE3 spread at least as much as an MW of DK2 wind, DK2 wind does not
  widen it, and SE3 wind does not narrow it (under congestion it lowers SE3 and so widens the
  spread). The problem is a small convex QP; `history_beta.py` solves it exactly by enumerating
  the active sets of the three inequalities (each an equality-constrained least-squares solve via
  its KKT system, standardised columns) and keeping the feasible solution with the lowest SSR.
- **CI.** The same day-block bootstrap as every other row (2000 draws, seed 0, 1- and 3-day
  blocks, per-block X'X/X'y sums), with the constrained problem re-solved in every draw. With
  the estimate on a constraint boundary (β_SE4 = β_DK2 and β_SE3 = 0 bind at the point estimate;
  a constraint binds in 93 % of the year-FE draws) the percentile bootstrap is **approximate**
  (review-13a L4): read the CI as indicative, not exact coverage.
- **Rows:** `c13_cons:<se4_wind|se3_wind|dk2_wind>` (year FE), `c13_cons_weekfe:` (year-week FE),
  `c13_cons_dayfe:` (day FE, within transform), outcome `spread`.

| spec | β_SE4 [95 % CI, 1-day] | 3-day blocks | β_SE3 | β_DK2 |
|---|---|---|---|---|
| `c13_cons` (year FE; **the page's β**) | **0.0105 [0.0049, 0.0204]** | [0.0038, 0.0223] | 0 | 0.0105 |
| `c13_cons_weekfe` | 0.0113 [0.0051, 0.0220] | [0.0036, 0.0232] | −0.0027 | 0.0113 |
| `c13_cons_dayfe` | 0.0120 [0.0048, 0.0200] | [0.0054, 0.0208] | −0.0071 | 0.0120 |

The year-FE row reproduces the review's scratch numbers exactly. The week- and day-FE CIs differ
from the review's in the fourth decimal (review: [0.0051, 0.0224] and [0.0050, 0.0197]); the
review's solver fell back to the least-violating candidate when no active set was numerically
feasible, this one rescales the KKT system and always finds the feasible optimum.

`data/sim` (central β 0.011) checks that its central β is within 0.001 of
`pooled_2021_2026 / lag24_spread_gt30 / c13_cons:se4_wind`. The old page row
(`pooled_2021_2026 / lag24_spread_gt30 / c`, 0.0164) is the named sensitivity 0.016 ("SE3
pooled with the rest of Sweden"); it is unchanged.
