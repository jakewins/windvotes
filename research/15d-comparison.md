# 15D — β model vs micro-Euphemia: SE3 + SE4 prices if refused wind had been built

Step 15D (TASK.md). Lieutenant report, 2026-12-17. Data: `data/sim-mm/` (README there for every
convention), tool `tools/sim-mm/`. Generated tables: `data/sim-mm/tables.md`,
`data/sim-mm/analysis.md`. Reviews: `research/review-15d-points.md`,
`research/review-15d-aggregate.md`. **Research track: the page and `data/sim/` are unchanged.**

> **Update 2026-12-17 (overnight re-run, commit e0bc06e).** Since step 15E the page uses this
> model (`central_combined`, via `data/sim-mm-site/`), and the data now differ from the report
> below: **126 parks** (47 SE4 + 79 SE3, 29.29 GW, rule A; was 146), micro-Euphemia **after the
> shadow-price noise fix** (15C "Current model"), **K = 100** for `central_combined` and the new
> `central_combined_barseback` (Barsebäck 1+2, 1 200 MW in SE4, step 16), neighbour bands
> `resp_x0.25/x4_combined` at K = 20. The SE4-only, SE3-only, SE3-fitted and KS/SP-fixed runs
> were not re-run; everything below is the historical K = 50, 146-park, pre-fix analysis and is
> not rewritten. Current figures (`data/sim-mm/summary.csv`, `tables.md`), 0 / 25 / 50 / 100 %
> built:
>
> | | 0 % | 25 % | 50 % | 100 % |
> |---|---|---|---|---|
> | built GW SE3 / SE4 (mean) | 0 / 0 | 4.2 / 3.0 | 9.2 / 5.9 | 18.2 / 11.1 |
> | SE4 mean mm, EUR/MWh | 211.2 | 154.4 | 106.9 | 59.2 |
> | SE3 mean mm | 139.3 | 101.3 | 68.8 | 37.3 |
> | SE4 daily max mm (mean of p50) | 301.0 | 254.1 | 191.7 | 128.4 |
> | expensive QH removed (mm SE3) | 0 % | 28.9 % | 55.3 % | 78.3 % |
> | Nov bill kr, median (p5–p95) | 5 680 | 4 557 (3 802–5 423) | 3 536 (3 047–4 127) | 2 448 |
> | Nov bill kr, β same draws | 5 680 | 5 380 | 5 109 | 4 854 |
> | with Barsebäck: SE4 mean | 188.1 | 124.2 | 81.5 | 42.5 |
> | with Barsebäck: Nov bill kr | 5 309 | 3 997 | 2 955 | 1 909 |
>
> Neighbour band (K = 20, bill vs the central run on the same 20 draws, `site.json`
> `neighbour_band`): elasticities × 0.25 −222 / −207 / −253 kr, × 4 +125 / +132 / +159 kr at
> 25 / 50 / 100 %. Validity at 50 %: 48.0 % of points outside 15C's validated range, SE4 near the
> floor in 28.1 % of QH-draws (`tables.md` flags). Against the K = 50 pre-fix run (table 2 below)
> the bill moved 4 359 → 4 557 (25 %), 3 578 → 3 536 (50 %), 2 424 → 2 448 kr (100 %).

## What was run

| run | build | draws K | % grid | points | runtime |
|---|---|---|---|---|---|
| `central_combined` | SE3 + SE4, one nested order over 146 parks | 50 | 0, 5, …, 100 | 6.15 M | 92 min |
| `central_se4_only` | SE4 only, data/sim's own first 50 orders | 50 | 0, 5, …, 100 | 6.15 M | 48 min |
| `se3_only` | SE3 only | 20 | 0, 10, 25, 50, 75, 100 | 0.62 M | 14 min |
| `se3fit_combined` | combined, SE3 production at the SE3-fitted level (× 1.257) | 20 | same | 0.62 M | 12 min |
| `resp_x0.25_*`, `resp_x4_*` | combined and SE4-only, neighbour elasticities × 0.25 / × 4 | 20 | same | 0.62 M each | 12–18 min each |
| `ksfixed_*` | combined and SE4-only, Konti-Skan + SwePol fixed at observed | 20 | same | 0.62 M each | 12–13 min each |

Fewer draws than data/sim's K = 2000, as allowed by the brief: p50 over 50 draws for the central
runs, over 20 for the bands. To make the comparison fair, the β rule (0.011, uncapped, SE3 fixed)
is re-applied **to the same draws and the same 6116 QH** (the 32 `no_fb_data` QH of 2026-11-06
excluded on both sides, 0.5 % of the period). The 50-draw β numbers match the published 2000-draw
ones to ≤ 1.1 EUR/MWh in the mean and ≤ 28 kr in the bill (table 1), so K = 50 is enough for the
central comparison; the K = 20 bands are rough. Machine: 16 workers, ~1 100 (combined) to
~2 100 (SE4-only) points/s.

Production: central case (onshore × 1, offshore × 1.171) in both zones, SE3 at the SE4 calibration
(15A central, conservative: −22 % vs the built SE3 fleet). Aurora excluded (page central). Sylen
and Gävle Öst out (15A, pending sign-off). Market model: 15C round-3 defaults (15B curves with
price-responsive demand, Konti-Skan/SwePol free).

## 1. Apples to apples: SE4 parks only, same draws (`central_se4_only`)

EUR/MWh; bill = November electricity cost for the model villa (data/household), median over draws.

| % built | added SE4 GW (mean) | SE4 mean mm | SE4 mean β | β published | daily max mm | daily max β | β published | Nov bill mm | Nov bill β | β published |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 211.2 | 211.2 | 211.5* | 301.0 | 301.0 | 301.0 | 5 680 | 5 680 | 5 680 |
| 25 | 1.4 | **178.3** | 198.2 | 198.7 | **278.6** | 288.4 | 288.3 | **5 140** | 5 391 | 5 382 |
| 50 | 2.5 | **149.2** | 188.3 | 188.1 | **246.0** | 278.2 | 277.1 | **4 530** | 5 172 | 5 141 |
| 100 | 5.3 | **97.4** | 171.6 | 171.9 | **185.9** | 258.9 | 258.9 | **3 434** | 4 846 | 4 840 |

\* published means are over all 6148 QH (incl. 2026-11-06); daily max = mean over the 64 local
days of the p50 (over draws) of each draw's daily maximum.

**Headline:** with the same parks in the same order, micro-Euphemia lowers the SE4 mean about
twice as much as β at 25 % (−33 vs −13 EUR/MWh), 2.7× at 50 % (−62 vs −23) and 2.9× at 100 %
(−114 vs −40). The daily-max chart would move less: −55 vs −23 EUR/MWh at 50 %. The November bill
at 50 % would be 4 530 kr instead of the page's 5 141 kr (β on the same 50 draws: 5 172 kr; the
32 excluded QH are held at the actual price on both sides).

Precision: with K = 50 the standard error of the period-mean SE4 price is about 2 EUR/MWh at
50 % (draw spread p5–p95 123.6–169.4), far below the 39 EUR/MWh gap between the models.

"Expensive QH removed" (SE4 − SE3 > 10) is model-dependent once SE3 moves: on β's definition
(actual SE3) mm removes 28.6 / 51.3 / 74.2 % at 25 / 50 / 100 % (β 11.2 / 22.9 / 50.6 %); with
mm's own, lower SE3 it removes 18.8 / 36.9 / 64.2 % (the spread partly re-opens because SE3 falls
too). Both are in `summary.csv` (`share_expensive_qh_removed_vs_actual_se3`, `share_expensive_qh_removed`).

**But the divergence is concentrated where the structural model is least reliable** (analysis.md):

| % | SE4 drop mm | SE4 drop β | share of the mm drop in QH-draws that end at the −2 floor | share outside 15C's validated range (SE4 > 3.8 GW added) | mm drop, in-range points only | β drop, same in-range points |
|---|---|---|---|---|---|---|
| 25 | 32.9 | 13.1 | 13 % | 18 % | 28.5 | 11.7 |
| 50 | 62.0 | 23.0 | 25 % | 39 % | 47.8 | 18.8 |
| 100 | 113.8 | 39.6 | 63 % | 86 % | 46.1 | 19.9 |

Per added MW (all pct pooled): at 0–0.5 GW added mm and β agree within ~40 % (2.8 vs 2.0 EUR/MWh);
at 1–2 GW mm is 2× β (29.6 vs 14.9); above 2 GW the mm drop accelerates (65 → 146 EUR/MWh) while
β stays linear (24 → 50). The acceleration is SE4 hitting its export limits and dropping to the
−2 floor: SE4 is at the floor in 4 % (25 %), 13 % (50 %) and 46 % (100 %) of QH-draws, against
0 % of actual QH. In those QH the price rests on 15B's price-taking floor and turndown block, and
on 15C's network/neighbour assumptions far beyond anything observed (actual SE4 wind never
exceeded ~2.15 GW). Within the validated range the ratio mm/β is ~2.4 (47.8 vs 18.8 at 50 %),
consistent with 15C's own finding (median 3.5 GW to close an expensive spread vs β 6.4 GW;
implied β ≈ 0.022, the top of the page's sweep).

## 2. The user's question: SE3 + SE4 built together (`central_combined`)

| % built (of 146 parks) | built GW SE3 / SE4 | added GW SE3 / SE4 (mean) | SE4 mean | SE3 mean | SE4 daily max | SE3 daily max | expensive QH removed | Nov bill kr |
|---|---|---|---|---|---|---|---|---|
| 0 | 0 / 0 | 0 / 0 | 211.2 | 139.3 | 301.0 | 215.7 | 0 % | 5 680 |
| 25 | 5.3 / 3.2 | 2.6 / 1.5 | 147.9 | 95.1 | 241.6 | 166.4 | 32.0 % | 4 359 |
| 50 | 10.3 / 5.9 | 5.0 / 2.7 | 106.1 | 66.4 | 193.3 | 134.5 | 55.2 % | 3 578 |
| 100 | 20.9 / 11.5 | 10.1 / 5.3 | 56.9 | 34.9 | 126.1 | 81.3 | 79.1 % | 2 424 |

"Expensive removed" here uses mm's own SE3; on β's definition (actual SE3) it is 47.3 / 70.2 /
87.5 %.

β on the same draws (SE4 MW only, SE3 fixed): 197.3 / 187.3 / 171.6 SE4 mean, bill 5 346 / 5 152 /
4 840 kr. Spread of the SE4 mean across draws at 50 %: p5–p95 79.8–138.8 (which parks are built
matters a lot: offshore-heavy draws flood the zones).

Validity: at 50 % built, **50 % of the combined points are outside 15C's validated range**
(SE3 > 5.5 GW or SE4 > 3.8 GW added), 68 % of the SE4 drop sits in them, and 44 % sits in QH-draws
where SE4 ends at the floor (SE4 near floor in 30 % of QH-draws, SE3 in 28 %). At 100 %: 89 % of
points outside, 65 % of the drop at the floor. The combined 50–100 % numbers are therefore
"the model's answer far outside its data", not a forecast.

## 3. How much do SE3 parks add to the SE4 effect?

Decomposition at **matched SE4 MW** (review-15d-aggregate M1): for each combined draw, the SE4 drop
from that draw's own SE4 parks alone is read off the SE4-only clearing of the same QH
(interpolated at the draw's SE4 MW; with no SE3 wind the SE4 price at a QH depends only on the SE4
MW). The rest of the combined drop is the SE3 parks' contribution, counted *after* the SE4 parks
(order-dependent; a symmetric split would need the combined draws' SE3 MW cleared with SE4 at 0).

| % | SE4 drop, draw's SE4 parks alone | SE4 drop, combined | share from SE3 parks | points in validated range | share from SE3 parks, in-range points only |
|---|---|---|---|---|---|
| 10 | 11.7 | 22.4 | 48 % | 99 % | 49 % |
| 25 | 35.6 | 63.3 | 44 % | 89 % | 45 % |
| 50 | 65.1 | 105.1 | **38 %** | 50 % | 51 % |
| 75 | 92.8 | 135.2 | 31 % | 23 % | 54 % |
| 100 | 113.8 | 154.3 | 26 % | 11 % | 60 % |

Same-% comparison (unmatched; the combined draws add ~7 % more SE4 MW at 50 %): 48 / 41 / 26 % at
25 / 50 / 100 %. November bill saving at 50 %: 1 150 kr (SE4-only) vs 2 102 kr (combined).

**This contradicts step 13's "~2–3 %"** (13c `lower_cons`, β model). Under β, SE3 wind reaches SE4
only where SE4 is already coupled to SE3 (2 % of QH), so it barely matters. In micro-Euphemia SE3
is SE4's import source in the expensive hours: cheaper SE3 supply lowers the price SE4 imports at,
and both zones' flow-based rows are shared, so SE3 wind moves SE4 directly. The share is *not* an
artefact of the floor regime: in-range points alone give 45–51 % at 10–50 %. The share falls with
% built only because the SE4 parks alone already take SE4 to the floor at high build.

## 4. Where and why the models diverge

- **Peak days barely move under either model with SE4 parks only.** The six highest actual daily
  maxima (p50 daily max at 50 %, mm / β): 11-09 680 → 678 / 677; 11-10 595 → 589 / 592; 12-04
  746 → 716 / 734; 11-27 448 → 416 / 415. These are the congested-link days: SE4 is coupled to
  DK2/DE in the evening peak and the SE3→SE4 rows bind, so extra SE4 wind exports instead of
  setting the SE4 price. Exception: 10-29 (532 → 423 / 508), a windy day where the structural model
  lets SE4 decouple downward.
- **With SE3 parks the peaks fall more** (combined 50 %: 12-04 746 → 657, 11-09 680 → 630; 100 %:
  12-04 → 234). On these days the SE4 peak price is set south (DK2/DE coupling) and extra SE4 wind
  mostly flows out; what lowers it in the model is cheaper supply on the Swedish side of the
  binding rows, i.e. SE3. (Not traced row by row here; 15C §K2 shows the same 12-04 pattern with
  SE4 wind only: 746 → 717 → 616 at +0/1/3 GW.)
- **Mean prices diverge for a different reason:** mm's response is convex in added MW (floor
  saturation above ~2 GW), β is linear and stops at SE3. mm also lets SE4 fall **below** SE3 (23 %
  of QH-draws at 50 % SE4-only, 30 % combined), which β forbids by construction (SE4 ≥ SE3 when
  spread > 0). That is legitimate under flow-based coupling when the SE3→SE4 direction is not the
  binding one, but it is also where the floor results sit.
- **SE3 prices.** β holds SE3 fixed. mm: SE3 falls 14 / 28 / 52 EUR/MWh with SE4 parks only at
  25 / 50 / 100 % (SE4 wind relieves SE3), and 44 / 73 / 104 EUR/MWh with SE3 parks too.
- **SE3 wind raising SE4 (the 15C "8/300"-type cases).** In the combined run SE4 ends more than
  1 EUR/MWh *above* actual in 0.55 / 0.24 / 0.07 % of QH-draws at 25 / 50 / 100 % (4.2 / 1.8 /
  0.1 % of QH in at least one draw; largest rise +57.5 EUR/MWh at 25 %); never with SE4 parks only.
  These are FB-legitimate (SE3 injections load a flow-based row that SE4's imports also use) and
  are washed out as % rises and SE4 wind is added. With elasticities × 0.25: 0.72 / 0.30 / 0.13 %,
  max +81.6. With SE3 parks only: 3.3–3.8 %, max +77 (§5).
- **Curtailment.** Added SE4 wind is curtailed (> 1 MW) in 1 % (25 %), 4 % (50 %) and 38 % (100 %)
  of SE4-only QH-draws; combined 5 / 18 / 47 %. Existing floor-price supply is displaced first
  (15B turndown block) in 4 / 12 / 46 % (SE4-only).

## 5. Sensitivities (K = 20)

All bands ran (the first 20 of the same build orders; 12–18 min each, every run exit 0, after the
machine pause). β on the same 20 draws is in the last column; it differs from the K = 50 β by
≤ 3 EUR/MWh, so compare each band with its own β column. EUR/MWh; bill kr; 25 / 50 / 100 %.

| run | SE4 mean | SE3 mean | SE4 daily max | Nov bill kr | β same draws SE4 |
|---|---|---|---|---|---|
| **central_se4_only** (K 50) | 178.3 / 149.2 / 97.4 | 125.3 / 111.0 / 87.2 | 278.6 / 246.0 / 185.9 | 5 140 / 4 530 / 3 434 | 198.2 / 188.3 / 171.6 |
| resp × 0.25, SE4-only | 167.5 / 138.0 / 90.8 | 119.5 / 103.9 / 80.0 | 267.0 / 233.3 / 173.8 | 4 882 / 4 346 / 3 266 | 197.5 / 188.0 / 171.6 |
| resp × 4, SE4-only | 181.7 / 153.6 / 100.6 | 127.4 / 114.2 / 91.3 | 282.6 / 257.6 / 191.2 | 5 233 / 4 688 / 3 517 | 197.5 / 188.0 / 171.6 |
| KS/SP fixed, SE4-only | 167.8 / 137.4 / 87.2 | 120.7 / 104.8 / 80.5 | 267.5 / 234.2 / 174.1 | 4 907 / 4 324 / 3 109 | 197.5 / 188.0 / 171.6 |
| **central_combined** (K 50) | 147.9 / 106.1 / 56.9 | 95.1 / 66.4 / 34.9 | 241.6 / 193.3 / 126.1 | 4 359 / 3 578 / 2 424 | 197.3 / 187.3 / 171.6 |
| resp × 0.25, combined | 140.7 / 101.3 / 48.1 | 86.1 / 58.1 / 23.1 | 233.9 / 180.3 / 109.9 | 4 183 / 3 483 / 2 153 | 199.0 / 190.3 / 171.6 |
| resp × 4, combined | 157.7 / 120.8 / 62.7 | 101.2 / 76.4 / 42.1 | 254.9 / 212.4 / 134.4 | 4 521 / 3 834 / 2 589 | 199.0 / 190.3 / 171.6 |
| KS/SP fixed, combined | 140.0 / 99.7 / 48.7 | 89.8 / 62.7 / 31.3 | 232.9 / 188.0 / 113.6 | 4 166 / 3 393 / 2 184 | 199.0 / 190.3 / 171.6 |
| SE3 production SE3-fitted (× 1.257), combined | 145.5 / 107.1 / 53.6 | 88.9 / 62.1 / 29.8 | 238.6 / 193.6 / 119.4 | 4 273 / 3 551 / 2 344 | 199.0 / 190.3 / 171.6 |
| SE3 parks only | 191.4 / 167.1 / 144.8 | 113.6 / 82.6 / 49.0 | 287.7 / 267.1 / 234.8 | 5 202 / 4 860 / 4 611 | 211.2 (no SE4 MW) |

- **The conservative edge is elasticities × 4** (more neighbour absorption): it shrinks the
  SE4-only drop at 50 % from 62 to 58 EUR/MWh (SE4 153.6 vs 149.2) and the combined drop from 105
  to 90 (120.8 vs 106.1). Even there mm is far below β: 153.6 vs 188.0 (SE4-only, 50 %), bill
  4 688 vs 5 172 kr. This replaces the earlier inference from 15C; the run confirms it.
- **× 0.25 and KS/SP fixed both push the other way** (SE4-only 50 %: 138.0 and 137.4). The full
  SE4-only band at 50 % is 137–154 EUR/MWh (central 149), daily max 233–258 (β 278), bill
  4 324–4 688 kr (β 5 172). Combined at 50 %: 100–121 EUR/MWh, bill 3 393–3 834 kr.
- **SE3 production level** (15A sign-off 1): the SE3-fitted level barely moves SE4 (107.1 vs
  106.1 at 50 %, within K = 20 noise; 53.6 vs 56.9 at 100 %) but lowers SE3 by ~4–6 EUR/MWh. SE4 is
  already near the floor in many of the QH where extra SE3 MW would matter.
- **SE3 parks alone** lower SE4 by 20 / 44 / 66 EUR/MWh at 25 / 50 / 100 % (SE3 by 26 / 57 / 90).
  This is an unpaired, order-independent check on §3: the SE3 parks have a large SE4 effect on
  their own, not only after the SE4 parks are in. They also raise SE4 by more than 1 EUR/MWh in
  3.3–3.8 % of QH-draws (3.6–6.9 % of QH in at least one draw, max +77 EUR/MWh): this is the 15C
  "8/300" effect, and it is larger without SE4 wind to offset it. Note 71 % (50 %) and 96 % (100 %)
  of the SE3-only drop sits outside the validated range (SE3 added > 5.5 GW).
- None of the bands closes the gap to β: the smallest SE4-only effect in the band (× 4) is still
  about 2.5× β's drop at 50 % (58 vs 23 EUR/MWh).

## 6. Bottom line for the lead

- **Apples to apples (SE4 parks only, same draws):** micro-Euphemia gives a much larger SE4 effect
  than β: mean 211 → 178 / 149 / 97 EUR/MWh at 25 / 50 / 100 % (β 198 / 188 / 172); daily max
  301 → 279 / 246 / 186 (β 288 / 278 / 259); November bill 5 680 → 5 140 / 4 530 / 3 434 kr (β
  5 391 / 5 172 / 4 846). At small additions (< 1 GW) the two agree within ~40 %; the gap grows
  with MW because mm saturates SE4 to the −2 floor.
- **The β page is conservative relative to the structural model**, not the other way round. But
  mm's extra effect at ≥ 50 % rests heavily on QHs at the floor and points beyond the model's
  validated range (SE4 > 3.8 GW added), the same extrapolation weakness the page already admits.
  Inside the validated range mm is still ~2.4× β per MW (≈ β 0.022–0.027, the top of the page sweep).
- **SE3 parks matter for SE4 under mm** (38 % of the combined SE4 drop at 50 %, ~50 % in-range),
  unlike step 13's 2–3 % under β. Step 13's "SE3 doesn't matter much for SE4" was a property of the
  β model, not of the network. Combined at 50 %: SE4 106, SE3 66 EUR/MWh, bill 3 578 kr.
- **Peaks:** the highest-price days (11-09, 11-10, 12-04) barely move with SE4 parks alone under
  either model (congested link / continental coupling); they fall only with SE3 parks.
- **Bands (§5):** no sensitivity closes the gap; the conservative edge (elasticities × 4) still
  gives SE4 153.6 vs β 188.0 at 50 % (SE4-only).
- **Not recommended for the page as is** (research view, written before step 15E moved the site to central_combined): the result is dominated by
  floor/extrapolation at high build, and the combined set rests on pending 15A/15B/15C sign-offs.
