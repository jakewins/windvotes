# Step 13c: what would building refused SE3 wind do to SE3 and SE4 prices? (scoping)

Agent: step 13c author, 2026-12-16. **Status: reviewed adversarially (research/review-13c-se3-effect.md); the review added the congestion-consistent lower bracket `lower_cons` (T5) and recommends it as the SE4 central.** Part of step 13 (TASK.md). It is an
order-of-magnitude check that feeds the step-13 decision rule. It is not a simulation. No parks are
drawn: the 13b capacity is scaled by a fraction. Code: `tools/se3-scoping/se3_scoping.py`
(`uv run --package se3-scoping se3-scoping`, about 30 s, deterministic). Output:
`research/13c-se3-effect.csv` (the full grid: 3 onshore profiles × 4 capacity cases × 4 fractions
× 3 β32 × capped/uncapped) and `research/13c-se3-effect-perdraw.csv` (the per-draw cross-check).
The page, the sim, the β values and the site are unchanged.

## Short answer

- **SE3: large in every variant.** At the central capacity (24.7 GW), β32 0.015 and 50 % built,
  the mean SE3 price falls from €138.1 to €84.2 (−39 %) uncapped, or to €112.4 (−19 %) if β only
  applies up to the observed 3.87 GW of SE3 wind. Over the full sweep at 50–100 % built (all
  capacities, β32 0.010–0.020) the fall is −12 % to −61 %.
- **SE4, SE3 parks alone.** Upper bracket (SE4 falls by the same € as SE3): −25 % uncapped, −12 %
  capped at 50 %. Lower bracket (SE4 falls only where it is already coupled to SE3): **0 %**,
  because SE4 and SE3 are within €0.5 in only 2.2 % of the window's QH.
- **SE4 at the page's 50 %, plus SE3 parks at 50 %** (central capacity, β32 0.015, page β4 0.016).
  The SE4-parks-only page model gives a mean of €179.8 (median over draws):

  | bracket | uncapped | capped at 3.87 GW |
  |---|---|---|
  | upper | €125.9 (−30 %) | €154.2 (−14 %) |
  | lower | €165.3 (−8 %) | €173.6 (−3 %) |
  | lower_cons (review) | €174.9 (−2.7 %) | €176.3 (−1.9 %) |

  *Review note (H1):* the `lower` bracket is not the lower bound. Where the SE4 parks push SE4 to
  the old SE3 price, `lower` hands SE4 the whole SE3 drop, although SE4 had only reached the old
  SE3 price because of its own parks. With SE3 cheaper, the gap opens again. `lower_cons` keeps the
  congestion logic consistent: SE4_new = max(SE3_new, SE4 − β4·added4) where SE4−SE3 > €0.5.

  With β4 0.011 the relative changes are almost the same: −29 / −14 / −4 / −2 % (per-draw rows
  in T5; per-QH-median rows in T2b).
- **November bill** for the model villa (electricity cost incl. VAT, page statistic = median over
  draws). Actual 5 680 kr. SE4 parks 50 % only: 4 978 kr. Adding SE3 parks at 50 % gives:

  | bracket | uncapped | capped |
  |---|---|---|
  | upper | 3 530 kr (−1 448 kr) | 4 318 kr (−660 kr) |
  | lower | 4 456 kr (−522 kr) | 4 756 kr (−222 kr) |
  | lower_cons (review) | 4 821 kr (−157 kr) | 4 861 kr (−117 kr) |

- **Decision-rule input: large.** The effect on SE3 is far above 1–2 % in every variant. On SE4 at
  50 % it is large in every bracket and cap combination except lower + capped. That case gives −3 %
  (−2 % with β4 0.011 or β32 0.010), close to the 1–2 % line. By the TASK step-13 rule this means
  "propose a full SE3 inventory and a two-area slider to the user". The size, however, comes
  mostly from extrapolation and from the SE2 floor (see "What drives the number"). A reviewer
  should test whether the lower + capped corner is the honest central case. If it is, the answer
  for the page's area is "small to moderate".

## Inputs

**Window.** The step-6 QH grid (prices, headroom and park production present) cut at the end of
the SE3 eSett wind data. eSett SE1–SE3 are nulled on 2026-12-12..15 (13a), and the last valid
local day is 2026-12-11. The window is `2026-10-11 22:00 UTC` to `2026-12-11 23:00 UTC` (end
exclusive), which is local days 2026-10-12 .. 2026-12-11: **5 860 QH, 61 days**. One day has
100 QH (DST end). Prices exist further, but SE3 wind is needed for the cap and the onshore profile.
The SE4-parks counterfactual uses the full step-6 grid (6 148 QH, needed for the checks) and is
then cut to the window. November 2026 (the bill month) lies wholly inside the window.

**Prices.** Nord Pool day-ahead SE2, SE3 and SE4 from `data/market/prices.pqt`, the same file the
sim uses. Window baseline:

| | value |
|---|---|
| mean SE3 | €138.1 |
| mean SE4 | €212.0 |
| mean SE3−SE2 | €97.4; SE3 > SE2 in 95.9 % of QH |
| mean SE4−SE3 | €73.9; within €0.5 in 2.2 % of QH |
| mean daily max SE3 / SE4 | €214.7 / €301.7 |

**Added SE3 capacity** (13b reviewed, summed from the `mw_low/central/high` columns of
`data/se3-refused-rough.csv`; each column is already zero where an item is excluded from that case):

| case | onshore MW | offshore MW | total GW |
|---|---|---|---|
| low | 4 610 | 13 245 | 17.9 |
| central | 7 274 | 17 475 | 24.7 |
| high | 10 962 | 25 275 | 36.2 |
| high without Gävle Öst (review-13b M2) | 10 962 | 20 415 | 31.4 |

**Fractions built: 0 / 25 / 50 / 100 %.** Each is a plain scale of the whole capacity
(`added3 = f · (onshore_MW · CF_on(t) + offshore_MW · CF_off(t))`). There are no random subsets
and no per-park lumpiness. This differs from the SE4 sim, where a 50 % draw may or may not
include a 2.5 GW offshore park.

**Onshore profile** (central): actual SE3 eSett wind (`data/market-history/se_zones_q4_2026.pqt`,
CC0) divided by SE3 installed wind capacity.
- Source: Green Power Sweden (formerly Svensk Vindenergi), *Kvartalsstatistik, Fjärde kvartalet
  2025*, dated 2026-02-19, https://mb.cision.com/Main/155/4309664/3941576.pdf, accessed
  2026-12-16. Chart "Fördelning av vindkraft per elområde, Installerad effekt samt
  vindkraftsprojekt under byggnation, i MW", legend "I drift / Under byggnation". SE3 reads
  **4 555** (I drift) and **236** (Under byggnation). SE1 3 144, SE2 7 957 and SE4 2 687 give
  the total "18 343" shown, so the values check.
- Read as the end-2025 fleet in SE3, land and sea together. The report says the projects under
  construction "förväntas vara klara till år 2027".
- Q4 2026 capacity therefore lies between 4 555 and 4 791 MW. The central uses 4 555, and the
  sensitivity `esett_4791` uses 4 791.
- Result: mean CF 0.366 in the window (0.348 at 4 791). The highest QH is 3 870 / 4 555 = 0.85.
- I found no 2026 per-zone figure. The Energimyndigheten PxWeb table could not be read from this
  sandbox (TLS chain; I did not disable verification).

This profile is the existing fleet: older, lower and smaller turbines than the refused projects
would have had, so its CF is if anything too low for new turbines. The alternative is the CF of
the counted SE4 onshore parks in `data/vetoed-production.pqt` (modelled modern turbines, central
production case). It comes out *lower* here, at 0.308 (profile `se4parks`, T4). The two
profiles change the added MW by 4 % and the prices by under €2.5. The profile is not what
decides the answer.

**Offshore profile:** the summed production of all counted SE4 offshore parks (including
Aurora; central production case, × 1.171 NREL loss as in the sim) divided by their summed
nameplate. Mean CF in the window: **0.514**.
- **Regional difference.** The SE4 set is the southern Baltic (Hanöbukten, south of Öland, the
  Arkona/Bornholm area) plus Kattegat. The SE3 refused sites are elsewhere:
  - the central Baltic north of Gotland (Erik Segersäll, Skidbladner, Delta North, Dyning,
    Pleione);
  - the Sörmland coast (Långgrund, territorial sea);
  - Finngrundet in the southern Bothnian Sea (Olof Skötkonung; high case: Najaderna, Gävle Öst);
  - Skagerrak (Mareld) and the Göteborg coast (Västvind);
  - Simpevarp off Kalmar, and Lake Vänern (Vänerhavet; a lake site, likely a lower CF).
- Using the SE4 profile assumes the same weather timing and the same CF.
  - Timing: the central Baltic sites run a few hours apart from the southern Baltic, and
    Skagerrak and Bothnian sites less so. That makes SE3 additions *more* simultaneous with the
    SE4 parks than in reality, which matters for the combination.
  - CF: probably slightly high for Vänern and the territorial-sea sites.
  - Because the result is dominated by the cap and the SE2 floor (below), the profile's level
    has a second-order effect: the whole onshore-profile spread moves SE3 by under €2.5.

## Method

**SE3 rule (13a, reviewed).** Per QH, where SE3 > SE2:
`SE3_new = SE3 − min(SE3 − SE2, β32 · added3)`, i.e. `SE2 + max(0, (SE3 − SE2) − β32·added3)`.
Where SE3 ≤ SE2 nothing changes (`simulate_parks_built.reduction`). β32 ∈ {0.010, 0.015, 0.020},
central 0.015. SE2 is held fixed.

**Capped variant.** β32 applies only to the MW that keep total SE3 wind (actual eSett + added)
within the observed maximum, 3 870 MW (13a):
`eff = min(added3, max(0, 3870 − actual_SE3_wind))`. MW beyond that get zero effect, the same
logic as the sim's `0.016_cap2000`. Mean actual SE3 wind in the window is 1 667 MW, so on average
about 2.2 GW of room is left.

**SE4 bracket (review-13a H2).** Let `d3 = SE3 − SE3_new`.
- **Upper:** SE4 falls by the same €, `SE4_new = SE4 − d3` (equivalently `SE3_new` plus the
  original spread). This assumes the SE4−SE3 spread does not respond to SE3 wind, which is the
  13a point estimate (−0.000). Review-13a showed that estimate is confounded.
- **Lower:** SE4 falls by `d3` only where |SE4 − SE3| ≤ €0.5 (coupled). Elsewhere SE4 is
  unchanged (the link is congested and SE3 wind stays in SE3).

**Combination with SE4 parks at the page's 50 %.** The SE4-only counterfactual `SE4p` is the
step-6 per-QH median across draws:
- β4 = 0.016: `data/sim/pct_050.pqt`, rows `central × excl_uncertain_zone × 0.016`, the page model.
- β4 = 0.011 and 0.010: the sim has no per-QH output at 0.010 (pct files hold 0.016 and the cap
  rule only), so it cannot serve as a proxy. Instead the script re-draws the same per-QH median
  with the sim's own functions:
  - the same parks, production case, seed and build orders (`sim.build_orders`, variant
    `excl_uncertain_zone`, m = 25 of 50 parks) and `sim.reduction`;
  - only β4 changes.
  - Checks: at 0.016 the re-drawn per-QH median equals `pct_050.pqt` to within €0.005 (the pct
    files are rounded to 0.01). At 0.016 and 0.010 the median over draws of the period-mean SE4
    price equals `summary.pqt` exactly (179.6154, 189.5412).
- Upper: `SE4_comb = SE4p − d3`.
- Lower, congestion-consistent (`lower_cons`, added by the review, per draw only, T5): where the
  actual SE4−SE3 > €0.5, `SE4_comb = max(SE3_new, SE4 − β4·added4)` (SE4's own price is set
  locally while SE3→SE4 is congested, and the floor drops to SE3_new); where |SE4−SE3| ≤ €0.5,
  `SE4p − d3`; where SE4 < SE3 − €0.5, unchanged.
- Lower: `SE4_comb = SE4p − d3` where |SE4p − SE3| ≤ €0.5, else `SE4p`. The coupling test uses
  the post-SE4-parks spread: at 50 % the SE4 parks couple 31 % of QH (per-QH median), against
  2.2 % actually.

**What the combination assumes:**
1. The SE4 parks' effect on the SE4−SE3 spread is unchanged by the SE3 parks. The page rule is
   applied first, and SE3 and SE4 additions do not interact.
2. SE4 parks do not move SE3. This is the page assumption, since step 10's β_SE3 is untrusted.
   Under flow-based coupling they would move it a little.
3. SE2 is fixed. No reaction from hydro, Norway, Finland or the continent.
4. The per-QH median of SE4p is used as one series (as the brief asks). That is not the page
   statistic (median over draws of the bill or period mean). T5 therefore repeats the central
   case per draw: the combined price is computed for each of the K = 2 000 draws, then the median
   is taken. The two agree to within €0.4 on the mean and 13 kr on the bill.
5. The SE3 drop `d3` is deterministic (fraction scaling), so all the SE4-side spread across
   draws comes from the SE4 parks.

**Daily max.** The mean over the 61 local days (Europe/Stockholm) of each day's maximum QH
price. In T1–T4 it is the daily max of the per-QH series. In T5 it is the page statistic: p50
across draws of each draw's daily max.

**Bill.** Step 12's central villa load, `data/household/load.pqt` `load_kwh`, November 2026
local: 1 665.784 kWh. Cost = Σ load × (spot × 11.10174 SEK/EUR + 7.00 öre/kWh) × 1.25, with
`data/household/params.toml [bill]` (all sourced in step 12). Check: actual prices give
5 679.878 kr = `data/household/bill.csv` pct 0. The per-draw page model gives 4 978.049 kr =
bill.csv pct 50.

## Results

All prices are €/MWh. Percentages are against the relevant baseline: actual prices for SE3 and
for SE4 with SE3 parks only; the SE4-parks-50 % series for the combinations.

### T1. SE3 parks only (central 24.7 GW, β32 0.015, onshore profile eSett/4 555 MW)

"Floor binds" is the share of QH with SE3 > SE2 in which β32·added ≥ SE3 − SE2, so SE3 is pushed
all the way to SE2.

| built | cap | added MW mean | total SE3 wind > 3.87 GW | floor binds (of SE3>SE2 QH) | SE3 mean | SE3 daily max | SE4 mean upper | SE4 mean lower | SE4 dmax upper | SE4 dmax lower |
|---|---|---|---|---|---|---|---|---|---|---|
| 0% | uncapped | 0 | 0% | 0% | 138.1 (+0%) | 214.7 (+0%) | 212.0 (+0%) | 212.0 (+0%) | 301.7 (+0%) | 301.7 (+0%) |
| 0% | capped | 0 | 0% | 0% | 138.1 (+0%) | 214.7 (+0%) | 212.0 (+0%) | 212.0 (+0%) | 301.7 (+0%) | 301.7 (+0%) |
| 25% | uncapped | 2913 | 57% | 23% | 104.5 (-24%) | 179.7 (-16%) | 178.5 (-16%) | 212.0 (-0%) | 266.3 (-12%) | 301.7 (+0%) |
| 25% | capped | 2913 | 57% | 13% | 117.1 (-15%) | 192.4 (-10%) | 191.0 (-10%) | 212.0 (-0%) | 279.9 (-7%) | 301.7 (+0%) |
| 50% | uncapped | 5825 | 81% | 48% | 84.2 (-39%) | 156.0 (-27%) | 158.2 (-25%) | 212.0 (-0%) | 242.2 (-20%) | 301.7 (+0%) |
| 50% | capped | 5825 | 81% | 15% | 112.4 (-19%) | 187.8 (-13%) | 186.4 (-12%) | 212.0 (-0%) | 275.6 (-9%) | 301.7 (+0%) |
| 100% | uncapped | 11650 | 93% | 72% | 66.1 (-52%) | 132.1 (-38%) | 140.1 (-34%) | 211.9 (-0%) | 216.8 (-28%) | 301.7 (+0%) |
| 100% | capped | 11650 | 93% | 16% | 110.1 (-20%) | 184.9 (-14%) | 184.0 (-13%) | 211.9 (-0%) | 272.6 (-10%) | 301.7 (+0%) |


### T2a. SE4 parks 50 % (page, β4 0.016) + SE3 parks (central, β32 0.015), per-QH-median SE4p

SE4-parks-only on this series: mean €180.0, mean daily max €268.5, bill 4 981 kr. The page
statistic is 179.8 / 268.7 / 4 978 kr (T5).

| SE3 built | cap | SE4 mean upper | SE4 mean lower | SE4 dmax upper | SE4 dmax lower | bill upper kr | bill lower kr |
|---|---|---|---|---|---|---|---|
| 25% | uncapped | 146.4 (-19%) | 169.0 (-6%) | 234.5 (-13%) | 264.6 (-1%) | 4095 (-18%) | 4605 (-8%) |
| 25% | capped | 159.0 (-12%) | 174.4 (-3%) | 246.8 (-8%) | 265.6 (-1%) | 4446 (-11%) | 4785 (-4%) |
| 50% | uncapped | 126.1 (-30%) | 165.7 (-8%) | 211.1 (-21%) | 264.3 (-2%) | 3533 (-29%) | 4469 (-10%) |
| 50% | capped | 154.3 (-14%) | 173.9 (-3%) | 241.8 (-10%) | 265.6 (-1%) | 4321 (-13%) | 4765 (-4%) |
| 100% | uncapped | 108.0 (-40%) | 163.4 (-9%) | 185.5 (-31%) | 264.3 (-2%) | 3050 (-39%) | 4375 (-12%) |
| 100% | capped | 152.0 (-16%) | 173.8 (-3%) | 238.5 (-11%) | 265.6 (-1%) | 4249 (-15%) | 4763 (-4%) |

### T2b. Same with β4 0.011 (review-13a's recommended alternative, pending the user's decision)

SE4-parks-only at 0.011: mean €188.1, daily max €277.3, bill 5 145 kr.

| SE3 built | cap | SE4 mean upper | SE4 mean lower | SE4 dmax upper | SE4 dmax lower | bill upper kr | bill lower kr |
|---|---|---|---|---|---|---|---|
| 25% | uncapped | 154.6 (-18%) | 181.4 (-4%) | 242.9 (-12%) | 275.2 (-1%) | 4259 (-17%) | 4923 (-4%) |
| 25% | capped | 167.2 (-11%) | 184.9 (-2%) | 255.5 (-8%) | 276.0 (-0%) | 4610 (-10%) | 5030 (-2%) |
| 50% | uncapped | 134.3 (-29%) | 179.7 (-4%) | 219.4 (-21%) | 275.0 (-1%) | 3697 (-28%) | 4852 (-6%) |
| 50% | capped | 162.5 (-14%) | 184.5 (-2%) | 250.7 (-10%) | 276.0 (-0%) | 4485 (-13%) | 5018 (-2%) |
| 100% | uncapped | 116.2 (-38%) | 178.4 (-5%) | 193.9 (-30%) | 275.0 (-1%) | 3214 (-38%) | 4800 (-7%) |
| 100% | capped | 160.2 (-15%) | 184.4 (-2%) | 247.5 (-11%) | 276.0 (-0%) | 4413 (-14%) | 5017 (-2%) |

### T3. Capacity and β32 sweep (onshore profile eSett/4 555; comb = with SE4 parks 50 %, β4 0.016, per-QH median)

The "SE4 lower" column (SE3 parks only) is ≈ 0 throughout. Only the 2.2 % of QH already coupled
respond.

| capacity | beta32 | SE3 built | cap | floor binds | SE3 mean | SE4 upper | SE4 lower | comb upper | comb lower |
|---|---|---|---|---|---|---|---|---|---|
| low (17.9 GW) | 0.01 | 50% | uncapped | 22% | 105.3 (-24%) | 179.3 (-15%) | 212.0 (-0%) | 147.2 (-18%) | 169.1 (-6%) |
| low (17.9 GW) | 0.01 | 50% | capped | 11% | 121.7 (-12%) | 195.7 (-8%) | 212.0 (-0%) | 163.6 (-9%) | 175.8 (-2%) |
| low (17.9 GW) | 0.01 | 100% | uncapped | 48% | 85.1 (-38%) | 159.1 (-25%) | 212.0 (-0%) | 127.0 (-29%) | 165.7 (-8%) |
| low (17.9 GW) | 0.01 | 100% | capped | 12% | 119.5 (-13%) | 193.5 (-9%) | 212.0 (-0%) | 161.4 (-10%) | 175.6 (-2%) |
| low (17.9 GW) | 0.015 | 50% | uncapped | 36% | 93.5 (-32%) | 167.5 (-21%) | 212.0 (-0%) | 135.4 (-25%) | 166.9 (-7%) |
| low (17.9 GW) | 0.015 | 50% | capped | 14% | 114.2 (-17%) | 188.2 (-11%) | 212.0 (-0%) | 156.1 (-13%) | 174.0 (-3%) |
| low (17.9 GW) | 0.015 | 100% | uncapped | 62% | 74.1 (-46%) | 148.0 (-30%) | 211.9 (-0%) | 116.0 (-36%) | 164.2 (-9%) |
| low (17.9 GW) | 0.015 | 100% | capped | 16% | 111.0 (-20%) | 185.0 (-13%) | 211.9 (-0%) | 152.9 (-15%) | 173.8 (-3%) |
| low (17.9 GW) | 0.02 | 50% | uncapped | 48% | 85.1 (-38%) | 159.1 (-25%) | 212.0 (-0%) | 127.0 (-29%) | 165.7 (-8%) |
| low (17.9 GW) | 0.02 | 50% | capped | 19% | 107.2 (-22%) | 181.1 (-15%) | 212.0 (-0%) | 149.1 (-17%) | 172.3 (-4%) |
| low (17.9 GW) | 0.02 | 100% | uncapped | 71% | 67.0 (-51%) | 141.0 (-34%) | 211.9 (-0%) | 108.9 (-39%) | 163.5 (-9%) |
| low (17.9 GW) | 0.02 | 100% | capped | 21% | 103.2 (-25%) | 177.1 (-16%) | 211.9 (-0%) | 145.1 (-19%) | 172.1 (-4%) |
| central (24.7 GW) | 0.01 | 50% | uncapped | 33% | 96.2 (-30%) | 170.1 (-20%) | 212.0 (-0%) | 138.1 (-23%) | 167.3 (-7%) |
| central (24.7 GW) | 0.01 | 50% | capped | 11% | 120.5 (-13%) | 194.5 (-8%) | 212.0 (-0%) | 162.4 (-10%) | 175.7 (-2%) |
| central (24.7 GW) | 0.01 | 100% | uncapped | 59% | 76.2 (-45%) | 150.1 (-29%) | 211.9 (-0%) | 118.1 (-34%) | 164.6 (-9%) |
| central (24.7 GW) | 0.01 | 100% | capped | 12% | 118.9 (-14%) | 192.8 (-9%) | 212.0 (-0%) | 160.8 (-11%) | 175.6 (-2%) |
| central (24.7 GW) | 0.015 | 50% | uncapped | 48% | 84.2 (-39%) | 158.2 (-25%) | 212.0 (-0%) | 126.1 (-30%) | 165.7 (-8%) |
| central (24.7 GW) | 0.015 | 50% | capped | 15% | 112.4 (-19%) | 186.4 (-12%) | 212.0 (-0%) | 154.3 (-14%) | 173.9 (-3%) |
| central (24.7 GW) | 0.015 | 100% | uncapped | 72% | 66.1 (-52%) | 140.1 (-34%) | 211.9 (-0%) | 108.0 (-40%) | 163.4 (-9%) |
| central (24.7 GW) | 0.015 | 100% | capped | 16% | 110.1 (-20%) | 184.0 (-13%) | 211.9 (-0%) | 152.0 (-16%) | 173.8 (-3%) |
| central (24.7 GW) | 0.02 | 50% | uncapped | 59% | 76.2 (-45%) | 150.1 (-29%) | 211.9 (-0%) | 118.1 (-34%) | 164.6 (-9%) |
| central (24.7 GW) | 0.02 | 50% | capped | 20% | 105.0 (-24%) | 178.9 (-16%) | 211.9 (-0%) | 146.9 (-18%) | 172.2 (-4%) |
| central (24.7 GW) | 0.02 | 100% | uncapped | 78% | 60.4 (-56%) | 134.3 (-37%) | 211.9 (-0%) | 102.3 (-43%) | 163.0 (-9%) |
| central (24.7 GW) | 0.02 | 100% | capped | 21% | 102.0 (-26%) | 175.9 (-17%) | 211.9 (-0%) | 143.9 (-20%) | 172.1 (-4%) |
| high (36.2 GW) | 0.01 | 50% | uncapped | 47% | 85.0 (-38%) | 158.9 (-25%) | 212.0 (-0%) | 126.9 (-30%) | 165.8 (-8%) |
| high (36.2 GW) | 0.01 | 50% | capped | 12% | 119.4 (-13%) | 193.4 (-9%) | 212.0 (-0%) | 161.3 (-10%) | 175.6 (-2%) |
| high (36.2 GW) | 0.01 | 100% | uncapped | 71% | 66.6 (-52%) | 140.6 (-34%) | 211.9 (-0%) | 108.6 (-40%) | 163.5 (-9%) |
| high (36.2 GW) | 0.01 | 100% | capped | 12% | 118.4 (-14%) | 192.3 (-9%) | 211.9 (-0%) | 160.3 (-11%) | 175.6 (-2%) |
| high (36.2 GW) | 0.015 | 50% | uncapped | 62% | 73.8 (-47%) | 147.7 (-30%) | 211.9 (-0%) | 115.7 (-36%) | 164.3 (-9%) |
| high (36.2 GW) | 0.015 | 50% | capped | 16% | 110.9 (-20%) | 184.8 (-13%) | 211.9 (-0%) | 152.8 (-15%) | 173.8 (-3%) |
| high (36.2 GW) | 0.015 | 100% | uncapped | 80% | 58.7 (-58%) | 132.6 (-37%) | 211.9 (-0%) | 100.6 (-44%) | 162.9 (-10%) |
| high (36.2 GW) | 0.015 | 100% | capped | 16% | 109.4 (-21%) | 183.3 (-14%) | 211.9 (-0%) | 151.3 (-16%) | 173.8 (-3%) |
| high (36.2 GW) | 0.02 | 50% | uncapped | 71% | 66.6 (-52%) | 140.6 (-34%) | 211.9 (-0%) | 108.6 (-40%) | 163.5 (-9%) |
| high (36.2 GW) | 0.02 | 50% | capped | 21% | 103.0 (-25%) | 177.0 (-17%) | 211.9 (-0%) | 144.9 (-19%) | 172.1 (-4%) |
| high (36.2 GW) | 0.02 | 100% | uncapped | 86% | 54.3 (-61%) | 128.3 (-40%) | 211.9 (-0%) | 96.2 (-47%) | 162.7 (-10%) |
| high (36.2 GW) | 0.02 | 100% | capped | 21% | 101.0 (-27%) | 175.0 (-17%) | 211.9 (-0%) | 142.9 (-21%) | 172.1 (-4%) |
| high_no_gavle (31.4 GW) | 0.01 | 50% | uncapped | 41% | 89.5 (-35%) | 163.4 (-23%) | 212.0 (-0%) | 131.4 (-27%) | 166.4 (-8%) |
| high_no_gavle (31.4 GW) | 0.01 | 50% | capped | 12% | 119.8 (-13%) | 193.7 (-9%) | 212.0 (-0%) | 161.7 (-10%) | 175.6 (-2%) |
| high_no_gavle (31.4 GW) | 0.01 | 100% | uncapped | 65% | 70.1 (-49%) | 144.0 (-32%) | 211.9 (-0%) | 112.0 (-38%) | 163.9 (-9%) |
| high_no_gavle (31.4 GW) | 0.01 | 100% | capped | 12% | 118.5 (-14%) | 192.4 (-9%) | 211.9 (-0%) | 160.4 (-11%) | 175.6 (-2%) |
| high_no_gavle (31.4 GW) | 0.015 | 50% | uncapped | 57% | 77.7 (-44%) | 151.7 (-28%) | 211.9 (-0%) | 119.6 (-34%) | 164.9 (-8%) |
| high_no_gavle (31.4 GW) | 0.015 | 50% | capped | 15% | 111.3 (-19%) | 185.3 (-13%) | 211.9 (-0%) | 153.2 (-15%) | 173.8 (-3%) |
| high_no_gavle (31.4 GW) | 0.015 | 100% | uncapped | 77% | 61.2 (-56%) | 135.1 (-36%) | 211.9 (-0%) | 103.1 (-43%) | 163.1 (-9%) |
| high_no_gavle (31.4 GW) | 0.015 | 100% | capped | 16% | 109.5 (-21%) | 183.5 (-13%) | 211.9 (-0%) | 151.4 (-16%) | 173.8 (-3%) |
| high_no_gavle (31.4 GW) | 0.02 | 50% | uncapped | 65% | 70.1 (-49%) | 144.0 (-32%) | 211.9 (-0%) | 112.0 (-38%) | 163.9 (-9%) |
| high_no_gavle (31.4 GW) | 0.02 | 50% | capped | 20% | 103.6 (-25%) | 177.5 (-16%) | 211.9 (-0%) | 145.5 (-19%) | 172.1 (-4%) |
| high_no_gavle (31.4 GW) | 0.02 | 100% | uncapped | 83% | 56.1 (-59%) | 130.0 (-39%) | 211.9 (-0%) | 98.0 (-46%) | 162.8 (-10%) |
| high_no_gavle (31.4 GW) | 0.02 | 100% | capped | 21% | 101.2 (-27%) | 175.2 (-17%) | 211.9 (-0%) | 143.1 (-20%) | 172.1 (-4%) |

### T4. Onshore profile sensitivity (central capacity, β32 0.015, 50 % SE3 built)

`esett` = SE3 eSett / 4 555 MW. `esett_4791` = / 4 791 MW (with the 236 MW under construction).
`se4parks` = modelled CF of the counted SE4 onshore parks.

| onshore profile | cap | added MW | SE3 mean | SE4 upper | comb upper | comb lower |
|---|---|---|---|---|---|---|
| esett | uncapped | 5825 | 84.2 | 158.2 | 126.1 | 165.7 |
| esett | capped | 5825 | 112.4 | 186.4 | 154.3 | 173.9 |
| esett_4791 | uncapped | 5759 | 84.6 | 158.5 | 126.5 | 165.7 |
| esett_4791 | capped | 5759 | 112.5 | 186.5 | 154.4 | 173.9 |
| se4parks | uncapped | 5613 | 86.4 | 160.3 | 128.3 | 165.7 |
| se4parks | capped | 5613 | 113.4 | 187.3 | 155.3 | 173.9 |

### T5. Per-draw cross-check (page statistic), central capacity, β32 0.015, onshore eSett

The combined price is computed for each of the sim's K = 2 000 draws at SE4 50 %. Columns:
median over draws of the period mean; mean over days of the per-day p50 of the draws' daily max;
median and p5/p95 of the November bill. The 0 % rows are the SE4-parks-only page model.

| beta4 | SE3 built | cap | bracket | SE4 mean (median of draws) | mean daily max p50 | bill median kr [p5, p95] |
|---|---|---|---|---|---|---|
| 0.016 | 0% | uncapped | upper | 179.8 | 268.7 | 4978 [4794, 5348] |
| 0.016 | 50% | uncapped | upper | 125.9 | 211.3 | 3530 [3346, 3900] |
| 0.016 | 50% | uncapped | lower | 165.3 | 264.5 | 4456 [3782, 5266] |
| 0.016 | 50% | uncapped | lower_cons | 174.9 | 266.2 | 4821 [4309, 5341] |
| 0.016 | 50% | capped | upper | 154.2 | 242.0 | 4318 [4134, 4688] |
| 0.016 | 50% | capped | lower | 173.6 | 265.8 | 4756 [4410, 5312] |
| 0.016 | 50% | capped | lower_cons | 176.3 | 266.4 | 4861 [4512, 5342] |
| 0.016 | 100% | uncapped | upper | 107.9 | 185.6 | 3047 [2863, 3417] |
| 0.016 | 100% | uncapped | lower | 163.0 | 264.5 | 4355 [3585, 5251] |
| 0.016 | 100% | uncapped | lower_cons | 174.8 | 266.2 | 4821 [4309, 5341] |
| 0.016 | 100% | capped | upper | 151.8 | 238.7 | 4246 [4062, 4616] |
| 0.016 | 100% | capped | lower | 173.5 | 265.8 | 4754 [4408, 5312] |
| 0.016 | 100% | capped | lower_cons | 176.3 | 266.4 | 4861 [4511, 5342] |
| 0.011 | 0% | uncapped | upper | 188.0 | 277.4 | 5141 [4921, 5449] |
| 0.011 | 50% | uncapped | upper | 134.1 | 219.5 | 3693 [3473, 4000] |
| 0.011 | 50% | uncapped | lower | 179.6 | 275.2 | 4847 [4263, 5430] |
| 0.011 | 50% | uncapped | lower_cons | 186.0 | 276.3 | 5085 [4710, 5446] |
| 0.011 | 50% | capped | upper | 162.4 | 250.8 | 4481 [4261, 4789] |
| 0.011 | 50% | capped | lower | 184.4 | 276.2 | 5012 [4654, 5439] |
| 0.011 | 50% | capped | lower_cons | 186.4 | 276.6 | 5092 [4771, 5447] |
| 0.011 | 100% | uncapped | upper | 116.0 | 194.0 | 3210 [2990, 3517] |
| 0.011 | 100% | uncapped | lower | 178.2 | 275.2 | 4794 [4134, 5419] |
| 0.011 | 100% | uncapped | lower_cons | 185.9 | 276.3 | 5085 [4710, 5446] |
| 0.011 | 100% | capped | upper | 160.0 | 247.6 | 4409 [4189, 4716] |
| 0.011 | 100% | capped | lower | 184.3 | 276.2 | 5011 [4652, 5439] |
| 0.011 | 100% | capped | lower_cons | 186.3 | 276.6 | 5092 [4771, 5447] |

## The bill (central case, SE4 parks at the page's 50 %, November 2026, electricity cost incl. VAT)

| | SE3 parks | per-draw median (page statistic) | per-QH-median series |
|---|---|---|---|
| actual prices | – | 5 680 kr | 5 680 kr |
| SE4 parks 50 % only (page) | – | **4 978 kr** | 4 981 kr |
| + SE3 parks, upper bracket, uncapped | 50 % | **3 530 kr** (−1 448 kr, −29 %) | 3 533 kr |
| + SE3 parks, upper bracket, capped 3.87 GW | 50 % | 4 318 kr (−660 kr, −13 %) | 4 321 kr |
| + SE3 parks, lower bracket, uncapped | 50 % | **4 456 kr** (−522 kr, −10 %) | 4 469 kr |
| + SE3 parks, lower bracket, capped | 50 % | 4 756 kr (−222 kr, −4 %) | 4 765 kr |
| + SE3 parks, lower_cons (review), uncapped / capped | 50 % | **4 821 kr** (−157 kr) / 4 861 kr (−117 kr) | – |
| + SE3 parks 100 %, upper / lower, uncapped | 100 % | 3 047 / 4 355 kr | 3 050 / 4 375 kr |

With β4 0.011 (SE4-only 5 141 kr): upper uncapped 3 693 kr, lower uncapped 4 847 kr, upper capped
4 481 kr, lower capped 5 012 kr at 50 % SE3 built.

## What drives the number

1. **Extrapolation beyond 3.87 GW.** Total SE3 wind (actual + added) exceeds the observed
   maximum in 57 % / 81 % / 93 % of QH at 25 / 50 / 100 % built (central). The mean added
   production at 50 % is 5.8 GW, against a mean of 1.7 GW and a maximum of 3.87 GW actual.
   Capping removes **52 %** of the SE3 price effect at 50 % (mean drop €53.9 → €25.6) and **61 %**
   at 100 % (€71.9 → €28.0). With the cap, the effect hardly grows beyond 25 % built
   (SE3 −15 / −19 / −20 % at 25 / 50 / 100 %). Most of the extra MW land where they get no credit.
2. **The SE2 floor.** Q4 2026 had an unusually wide SE3−SE2 spread: open in 96 % of QH, mean
   €97 (13a: SE3−SE2 > €30 in 75 % of Q4 2026 QH, against 16–55 % in 2021–2025). Uncapped, the
   floor binds in 48 % of open QH at 50 % (central, β32 0.015) and in 72 % at 100 %. Capped, it
   binds in 15–16 %. So the uncapped SE3 result is largely "SE3 gets the SE2 price when it is
   windy", with SE2 held at its actual level. Holding SE2 fixed understates the effect in one
   way: SE2 would also fall a little. It overstates it in another: northern hydro would shift
   output between days and absorb part of a sustained 6 GW addition (13a §9; day FE gives β32
   0.010).
3. **The SE4 bracket.** It is the largest single factor for the page's area. Upper vs lower at
   50 %, uncapped: −30 % vs −8 %. The lower bracket says SE3 wind cannot reach SE4 while the
   SE4−SE3 link is congested. With SE4 parks alone, that is 69 % of QH at the per-QH median. The
   upper bracket treats SE3 wind as if it lowered SE4 as much as SE3. Review-13a H2 showed that
   the data cannot tell these apart (the 0.016 "SE4 response" is confounded by southern weather).
4. **β32 and capacity** matter much less than items 1–3. For the combination at 50 % (upper,
   uncapped), the range across low/central/high and β32 0.010–0.020 is −18 % to −40 %. Capped it
   is −9 % to −19 %, and the lower bracket is −2 % to −9 %.

## Decision-rule input (TASK step 13)

The rule asks whether the effect on SE4 and on SE3 is small (about 1–2 %).

| SE4 at the page's 50 % + SE3 parks 50 % (central, β32 0.015) | β4 0.016 | β4 0.011 | small? |
|---|---|---|---|
| upper bracket, uncapped | −30 % | −29 % | **no, large** |
| upper bracket, capped 3.87 GW | −14 % | −14 % | **no, large** |
| lower bracket, uncapped | −8 % | −4 % | **no, moderate** |
| lower bracket, capped | −3 % | −2 % | borderline |
| lower_cons (review), uncapped / capped | −2.7 % / −1.9 % | −1.1 % / −0.9 % | **small (at the 1–2 % line)** |
| SE3 mean (SE3 parks 50 %), uncapped / capped | −39 % / −19 % | | **no, large** |

*Review (research/review-13c-se3-effect.md):* for the page's area the defensible central is
`lower_cons`: −2 to −3 % at β4 0.016 (bill 4 978 → about 4 820–4 860 kr), about −1 % at β4 0.011.
`upper` is the page model's own arithmetic carried over to a change in SE3. It contradicts the
page's premise that SE4 is expensive because it is cut off from SE3. It is an upper bound only.
SE3 itself: large (−19 % capped to −39 % uncapped at 50 %).

**Author's verdict: large.** Only the most conservative corner (lower bracket and capped) approaches the
1–2 % line for SE4. SE3 itself moves by −12 % to −61 % in every variant. Under the TASK rule,
the next step is to propose a full SE3 inventory and a two-area slider to the user.

That proposal should come with three warnings:
- Most of the size is extrapolation (item 1) plus the SE2 floor (item 2).
- The SE4 side cannot be pinned down from data (item 3).
- An inventory would sharpen the capacity, but capacity is not the main uncertainty.

The open modelling question is how SE3 wind passes into SE4 under flow-based coupling. A
two-area slider needs a defensible answer to it more than it needs better MW.

## Weak points (for the reviewer)

1. **The SE4 bracket is wide and has no central value.** The lower bracket uses the
   post-SE4-parks per-QH *median* spread to decide coupling. Per draw (T5) it gives the same
   answer to within €0.4, but the €0.5 threshold is arbitrary. 13a found the SE4−SE3 spread does
   not respond to SE3 wind on average, which supports the upper bracket. Review-13a H2 found that
   finding confounded.
2. **Extrapolation and the SE2 floor dominate.** The cap at 3.87 GW credits zero effect to MW
   beyond it, which is pessimistic. The uncapped rule credits linear effect to 3× the observed
   range, which is optimistic. The truth lies between, and the two give a factor of about 2 on SE3.
3. **Q4 2026 is atypical for SE3−SE2** (open 96 % of QH, mean €97). The result is specific to
   this autumn and would be smaller in 2022–2023-type years.
4. **SE2 fixed and no hydro response.** A sustained +6 GW mean in SE3 would change northern
   hydro scheduling over weeks. The QH-level β32 (year FE) includes between-day weather states.
   Day FE (0.010) is the more within-day value, and T3 covers it.
5. **Fraction scaling, not draws.** "50 %" is half of every item, smooth in MW. It does not
   reflect that one or two large offshore projects (2–2.5 GW each) dominate the offshore MW.
6. **Profiles.**
   - Onshore uses the existing SE3 fleet's CF. The installed capacity is end-2025 (Green Power
     Sweden Q4 2025), not Q4 2026.
   - Offshore borrows the SE4 parks' modelled profile (central ×1.171, CF 0.51). That is
     probably high for Vänern and the territorial-sea sites, and too simultaneous with SE4
     (combination).
   - T4 shows that the onshore choice moves prices by under €2.5.
7. **Capacity (13b) includes 14.2 GW of government defence refusals** in the Baltic and
   Skagerrak, which may not have been buildable by 2026 even if approved. The SE4 page uses the
   same "as if built" convention.
8. **Licence.** SE2 and SE3 prices here are Nord Pool (`prices.pqt`), the same licence status as
   the page's prices. Nothing from this note is on the site.
9. **Not reviewed:** the Green Power Sweden capacity figure was read from the PDF text layer with
   `pdftotext` and is a chart label, not a table.
