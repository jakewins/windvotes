# Final review 3: implementation, end to end (adversarial)

Date 2026-12-17. Scope: production → supply curves → micro-Euphemia clearing (direct and batch)
→ sim-mm points/aggregate/analyse → sim-mm-site → household bill → export-site-data → page JS.
Brief: find implementation errors that could move the SE4 mean, the daily max or the November bill
by more than about 3 %, or plainly wrong logic. Code was not changed. The outputs are known to be
stale (146 parks, K = 50) until the overnight re-run, so this review does not count that as a bug.
Scratch scripts are in `$TMPDIR/.../scratchpad/review3/`.

## Verdict

**I found no implementation error that moves the headline numbers by more than about 3 %.**
Every probe below came back consistent. What remains are model assumptions, which earlier reviews
and the sensitivity runs already cover. The re-run commands in JOURNAL.md pick up the new
130-park list correctly. I found one stale-data nit that has no effect on the numbers (L1).

## Probes and evidence

1. **Batch engine against direct `clear_qh`** (`p1.py`). I tested random (a3 ≤ 7 GW, a4 ≤ 5 GW)
   points on 2026-12-04 16:00 UTC (the peak), on two QHs of the DST-end night 2026-10-25
   (00:45 and 01:15 UTC) and on 2026-11-20 07:30. The batch price matches the direct price to
   within 1.6e-9 EUR/MWh in every case, with status ok. Prices depend only on the objective C(a)
   at a and a ± 1 MW. C is unique even under a degenerate basis. Region membership tests primal
   feasibility only, and that is enough here: a enters only the bounds, so dual feasibility does
   not change with a. So a stale basis cannot produce a stale price. The engine sends points with
   circulation, or with a non-finite C or X, to a direct solve.
   (2026-10-10 is before the grid, which starts 2026-10-11 22:00 UTC, so it returned
   `no_fb_data` as expected.)
2. **Production units, calibration and timing.**
   - In both pqt files, each park's mean `production_mw` divided by its nameplate matches the CSV
     `cf` to within 5e-5. Production is MW per QH, and its maximum is 0.69 (onshore) and
     0.72 (offshore) of nameplate.
   - sim-mm applies the offshore × 1.171 once. SE3 `cf_case_central` equals `cf × 1.171`, which
     equals `cf_offshore_nrel_loss`, so the factor is not applied twice.
   - Lag correlation of the summed counted onshore parks against actual zone wind: SE4 peaks at
     −2 to 0 QH (r = 0.970). SE3 peaks at +2 QH (0.9639, against 0.9616 at lag 0), and the curve
     is flat. A shift of at most 30 minutes has a negligible effect on means and daily maxima.
3. **Sign and unit checks in `model.py`.** These are all correct:
   - BAL: supply + added − curtailment = demand + NP (JAO sign, + = export).
   - Added wind is modelled as an injection plus a curtailment column costing 2 + eps, which
     equals a bid at −2.
   - EXT rows: more import gives +Δ at the virtual hub.
   - FAR row: X = k·export − import/k. This is the right loss direction for both flow directions.
   - PAIR rows: a→b lowers a's NP and raises b's NP by (1 − ℓ) times the flow.
   - Two-sided neighbour segments: absorbing X MW lowers the neighbour's value by X/e.
   - FB rows use PTDF·Δ ≤ max(RAM − PTDF·NP0, 0), with margin 0 on constraints that bind in the
     dual fit. On three sampled QHs no margin is negative, as expected if NP0 is the market
     result.
   - The price is (C(a − 1) − C(a + 1)) / 2, which is the welfare derivative.
4. **Large drops are physical, not a bug.** The 15B isolated zone curves are very steep: on
   average, SE4 hits −2 after 1 000 MW and SE3 falls to 3.7 EUR/MWh after 2 000 MW
   (`diagnostics.pqt`). So the price response comes from the network.
   - On the big-drop QHs, SE3 falls to the actual SE2 price once the southbound congestion
     clears. Example on 2026-10-29 16:30: SE2 13.6, SE3 actual 200, model at pct 50 about −2.
     Example on 2026-11-20 18:00: SE2 35.3, SE3 actual 154, model 6.8.
   - The FB domain allows about 14 GW of extra SE3 → SE2 shift on 2026-11-20 18:00
     (SVK_SNITT_2).
5. **Monotonicity in pct** (`out_central_combined.pqt`, 6.1 M ok points).
   - Across adjacent pct steps, SE4 rises by more than 1 EUR in 0.66 % of steps and SE3 in 0.49 %.
   - The largest case is 2026-11-01 15:45, draw 49, 75 % vs 80 %: SE4 goes from 97 to 168 while
     SE3 sits at −2. In that case SE4 has decoupled from SE3, so its price follows the
     DE/PL/LT export. This is a coherent flow-based cross effect, which `analysis.md` already
     reports ("SE4 up > 1 EUR"). It is not an engine error.
6. **Aggregation** (`sim_mm.py` lines 407–554, `sim_mm_site.py`).
   - Anchoring is actual + (M − M0). M0 is pct 0, draw 0, broadcast to all draws.
   - Excluded QHs keep the actual price in the bill and are masked to −inf in the daily max.
   - Days are local (Europe/Stockholm) and use `reduceat` on contiguous starts. The grid starts
     2026-10-12 00:00 local, and the 100-QH day 2026-10-25 is handled by construction.
   - Medians and quantiles are taken over draws.
   - The site's `mean_price_se4_median` is the median over draws of the period means.
7. **November bill, re-derived by hand** from `data/sim-mm/pct_050.pqt` and
   `data/household/load.pqt`:
   - 2 880 local November QHs and 1 665.78 kWh.
   - Formula: (Σ load·price / 1000 · 11.10174 + kWh · 0.07) · 1.25.
   - Actual: 5 679.88 kr, equal to site.json `actual_sek`.
   - At the per-QH p50 prices: 3 576 kr. At the per-QH mean prices: 3 579 kr. The site's
     median-of-draw-bills is 3 578 kr.
   - The page's kr/kWh display uses display.json fx × (1 + VAT) and converts at display time
     only. "pct" means the share of all counted parks (SE3 + SE4, rounded half up) everywhere:
     points, summary, site.json, export and the slider text.
8. **Park list and re-run commands** (JOURNAL.md, 2026-12-17).
   - SE4 `counted` comes from the TOMLs through `sim.read_parks`: 49 counted, 48 after dropping
     Aurora, and all have production.
   - SE3 `counted` comes from the regenerated CSV: 82 parks, 19.70 GW. It agrees with the
     TOMLs for every park (0 mismatches). 48 + 82 = 130.
   - Step 3 moves only the `.runtime.json` files. That is enough: `finished()` gates both
     aggregate's default list and analyse, and step 6 names its runs explicitly.
   - `points --k 200 central_combined` and the K = 20 band runs draw from the same
     `default_rng([SEED_MM, 0])` over the same n, so the band's 20 draws are the central run's
     first 20. sim-mm-site checks this through the pct-100 park and GW equality.
   - `beta_check` and `published_beta` need data/sim at 48 parks, which step 1 provides.
   - I found no ordering problem.

## Findings

No High or Medium findings.

**L1 (no effect on the numbers). `data/vetoed-production-parks.csv` has stale SE4 `counted`
flags.** It lists 53 parks as counted. Four of them are not counted in their TOMLs: liasjon,
taggen, bivatrygg and grindtorpet. The model takes `counted` from the TOMLs, and
export-site-data reads only nameplate and mean MW from this CSV, so no output changes.
Regenerate it with `compute-production --no-fetch` (SE4) the next time step 4 runs, so that a
reader of the CSV is not misled.

**Note on assumptions (not implementation errors; already covered by the bands).** These are
the largest levers I saw:
- Hydro neighbour elasticity is scaled by zone *load* (`DEPTH_GW`), not by hydro capacity. This
  gives SE2 about 103 MW per EUR/MWh and FI about 467. The resp × 0.25 / × 4 band brackets it:
  the bill at 50 % moves by −210 / +140 kr.
- The steep 15B zone curves: about 190 MW of flexible supply above the floor in SE4 on average,
  and a demand response of 0.67 MW per EUR/MWh in SE4 and 4.0 in SE3.
- SE3 production level (review-15d-points M4).
