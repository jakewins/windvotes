# Review 15D: aggregation (`sim_mm.py` load_cube / cmd_aggregate / tables / published_beta / cmd_analyse)

Reviewer: adversarial review, 2026-12-17. Scope: `tools/sim-mm/sim_mm.py` (aggregate and analyse
paths) and `data/sim-mm/{summary.csv, pct_NNN.pqt, daily_max.pqt, tables.md, analysis.md,
checks.txt, README.md}`, as generated at 08:05–08:07 from `work/out_central_{combined,se4_only}.pqt`.
I also read `research/15d-comparison.md` (draft) where it quotes these numbers.

**Verdict: no High findings.** I rebuilt the cube with my own code: sort by (pct, draw, ts), reshape,
broadcast pct 0. Every headline number reproduces to the printed precision. Three Medium findings
change wording and one number, but no conclusion: the SE3 add-on share, the "expensive removed"
comparison, and two of the floor/validated-range claims. The Low findings are documentation errors
and cosmetic issues.

Scripts (not committed): scratchpad `chk.py` (independent cube, headline numbers, β, bill, daily
max, floor and outside shares), `match.py` (matched SE3 add-on), `exp.py` (expensive definitions).

## Independent reproduction

My cube: the pct-0 rows sorted by ts, and the pct > 0 rows sorted by (pct, draw, ts_utc) and
reshaped to (20, 50, 6148). I asserted that the reshaped ts equals the grid at every position, so
the reshape does not depend on the batch's QH-grouped write order. Anchoring, β and the bill are
my own code; only `electricity_cost_sek` is reused.

| quantity | claimed | mine |
|---|---|---|
| se4_only 50 %: SE4 mean mm / β | 149.2 / 188.3 | 149.20 / 188.28 |
| se4_only 50 %: mean daily max p50 mm / β | 246 / 278 | 246.0 / 278.2 |
| se4_only 50 %: Nov bill mm / β | 4 530 / 5 169 | 4 530 / 5 169 |
| se4_only 100 %: SE4 mean mm / β | 97.4 / 171.6 | 97.44 / 171.61 |
| combined 50 %: SE4 / SE3 mean, bill | 106.1 / 66.4 / 3 578 | 106.12 / 66.35 / 3 578 |
| floor share of mm drop, se4_only 25/50/100 | 13/25/63 % | 13.5/24.9/63.4 % |
| floor share, combined 25/50/100 | 27/44/65 % | 27.3/43.9/64.7 % |
| outside share, se4_only 25/50/100 | 18/39/86 % | 17.8/39.1/86.2 % |
| outside share, combined 25/50/100 | 21/68/96 % | 20.9/67.6/96.3 % |

Alignment (brief item 1) is sound:
- `load_cube` scatters by (pct index, draw, t) with t from a join on ts_utc. It stops unless
  there is exactly one point per (pct, draw, QH), with pct 0 holding draw 0 only.
- It then checks that every point's passed-through `added_mw_se3/se4` equals the MW re-derived
  from the build orders (`np.array_equal`). Since added MW differ between draws, this check would
  catch any row mix-up.
- The pct 0 broadcast (`a[0, 1:] = a[0, 0]`) is correct.
- `status` is uniform within each QH: all 1 001 points of a QH are `ok`, or all are `no_fb_data`.
  So excluding whole QHs loses nothing. The 32 excluded QHs are all on 2026-11-06, local hours
  1, 2, 5, 6, 9, 10, 12 and 14 (not contiguous). That gives status counts 32 × 1 001 = 32 032 ✓.
- The β side uses the same `ok` mask for the means, daily max and expensive shares. The bill is
  the exception (L1).

Anchoring (item 2): `actual + (M(pct) − M(0))` per QH and zone is correct and sensible.
- Unanchored prices barely differ: SE4 means 0.10–0.13 €/MWh higher, SE3 0.09–0.10 higher, the
  bill 2–3 kr higher.
- It changes no headline (L3 has one side effect).

p50 conventions (item 3) match data/sim and data/household:
- Daily max: per draw, the max over the local day, then the median over draws.
  `simulate_parks_built` lines 562–570 do the same.
- The "max of medians" alternative would give 244.8 instead of 246.0 at se4_only 50 %, so
  either way the difference is small.
- Bill: per-draw cost, then the median; the same for data/household's `draws()`.
- Period mean: the mean over draws of per-draw means.
- Local days: 64 days. 2026-10-25 (DST) has 100 QH and is handled by `reduceat` on local-date
  changes. 2026-11-06 has 64 valid QH. Its actual max (418.28) lies in the valid hours, so the
  actual-side daily max is unchanged.

β and published columns (item 4):
- `published_beta` filters `data/sim/summary.pqt` to exactly 1 row per pct (central,
  excl_uncertain_zone, "0.011", threshold 10).
- `data/sim/daily_max.pqt` holds a single setup (64 rows per pct), so its unfiltered
  `group_by("pct")` is safe today. It is fragile, though; see L5.
- `bill.csv` with `setup == "page"` has one row per pct.
- `beta_check` reproduces data/sim's mean at every pct with a difference of exactly 0.

Bill (item 5):
- November weights: 2 880 QH, 1 665.78 kWh, from `data/household/load.pqt`.
- `[bill]` parameters: eur_sek 11.10174, markup 7 öre/kWh, VAT 0.25.
- pct 0 gives 5 680 kr, equal to the published value.
- I recomputed the medians at 25 / 50 / 100 % for both runs and they match.
- The excluded QHs carry 17.03 kWh (1.0 %) of the month's load.

Units and float32 (item 8): `pct_NNN.pqt` prices are float32, rounded to 0.01 €/MWh. Below 1 000
the float32 resolution is about 6e-5, so the rounding has no effect.

## Medium

### M1. The SE3 add-on share (41 % at 50 %) is partly extra SE4 MW, and its order-dependence is not stated

`tables()` "SE3 add-on" divides (drop combined − drop se4_only) by drop combined at the same pct.
At the same pct the two runs build different SE4 parks:
- combined 50 % adds 2.70 GW SE4 on average;
- se4_only 50 % adds 2.52 GW (+7 %).

The mm response is strongly convex in added SE4 MW (analysis.md per-GW table), so 7 % more SE4
MW buys well over 7 % more drop.

A paired correction is cheap and exact for this model. With A3 = 0 the mm SE4 price at a QH is a
function of that QH's added SE4 MW only. The se4_only cube gives 1 001 points of that function
per QH. Interpolating it at each combined (QH, draw)'s own A4 gives the SE4-alone drop for the
combined draws. Extrapolation was needed in 0 % of cases.

| pct | combined drop | se4_only run drop | SE4-alone drop at the combined draws' SE4 MW | SE3 increment share (table) | SE3 increment share (matched) |
|---|---|---|---|---|---|
| 25 | 63.3 | 32.9 | 35.6 | 48.0 % | **43.8 %** |
| 50 | 105.1 | 62.0 | 65.1 | 41.0 % | **38.1 %** |
| 100 | 154.3 | 113.8 | 113.8 | 26.2 % | 26.2 % |

The matched number is also only one ordering of the decomposition: SE3 is added *after* SE4.
With floor saturation, SE3 and SE4 wind substitute for each other (both push SE4 to −2), so the
"SE3 second" increment understates what SE3 parks alone would do. A Shapley split would be
½ (increment after SE4) + ½ (SE3 alone).

The planned `se3_only` run does not give a paired SE3-alone term: it uses different build orders,
`default_rng([SEED_MM, 1])`, and K = 20.

**Fixes:**
- (a) Report the matched increment (interpolation on the se4_only cube; a few lines in `tables()`
  or `analyse`).
- (b) If a symmetric attribution is wanted, clear one extra point set: the combined draws' A3 with
  A4 = 0 at the 6 band pcts (6.1 M × 6/21 points, or a QH sample). Report the Shapley share.
- (c) Reword "SE3 parks contribute ~41 %" as "adding the SE3 parks to the same SE4 build lowers
  SE4 by a further ~38 % of the total (order: SE4 first)".
- (d) In 15d-comparison §3, "mean added SE4 MW is about the same" should say +7 % at 50 % and
  +7 % at 25 %.

The 2–3 % vs ~38–41 % contrast with step 13 survives any of these choices.

(I tried a sample check of the SE3-alone term: 1 500 points, 300 QH × 5 combined draws at 50 %,
A4 = 0, `-j 2`. The batch stalled at 210 of 300 QH. It was apparently paused together with the
background batch, and after 53 min it ended without writing a valid parquet. So there is no
Shapley number here.)

### M2. "Expensive removed" mm vs β is not like for like, even in the "apples to apples" se4_only table

The tables put "expensive removed mm" next to "expensive removed beta". The two use different
SE3 prices:
- mm uses the model SE3 (`(P4 − P3) > 10`);
- β uses the actual SE3.

SE3 is not fixed in mm even in **se4_only**: the SE3 mean falls 28 €/MWh at 50 %, because SE4
wind reaches SE3. So the mm share is conservative relative to β's definition.

| run, pct | mm, SE3 moving (published) | mm, gross (only QH expensive before) | mm, SE3 held at actual (β's definition) | β same draws |
|---|---|---|---|---|
| se4_only 25 | 18.8 % | 18.8 % | **28.6 %** | 11.2 % |
| se4_only 50 | 36.9 % | 36.9 % | **51.3 %** | 22.9 % |
| se4_only 100 | 64.2 % | 64.2 % | **74.2 %** | 50.6 % |
| combined 50 | 55.2 % | 56.4 % | **70.2 %** | 24.7 % |
| combined 100 | 79.1 % | 80.3 % | **87.5 %** | 50.6 % |

The definition itself is sane and matches data/sim's own `se3_moves` (step 10, line 640:
`(p4 − p3) > thr`, net of newly expensive QH). It is documented in README method 7. But:
- (a) The tables header and 15d-comparison present the mm and β columns as directly comparable.
- (b) For se4_only, the README frames the run as "apples to apples" while this column is not.

**Fix:** add an mm column "SE3 at actual" (β's definition) to the se4_only table, or footnote that
the mm share uses moving SE3 and would be ~14 points higher on β's definition at 50 %.

The net-vs-gross difference (newly expensive QH: 48–66 per draw in combined, ≤ 1 in se4_only) is
small. It is defined like data/sim's, so it is fine.

### M3. Two of the brief's floor / validated-range claims are wrong as worded

- "25–65 % of the mm SE4 drop sits in QH-draws at the −2 floor": true for combined at 25–100 % and
  for se4_only at 50–100 %. **se4_only at 25 % is 13 %.** State the range per run, or "13–65 %".
- "Most of it at 50–100 % in points outside the validated range": **false for se4_only at 50 %**,
  where 39 % of the drop is outside. It is true for combined at 50 % (68 %) and for both runs at
  100 % (86 % / 96 %). 15d-comparison §1 has the right numbers, so this is only a summary-wording
  risk.

Two more points for the comparison text, both on how these shares are read:
- The "floor" share counts the *whole* drop of a QH-draw that ends within 0.5 of −2. It is not the
  part of the drop caused by the floor. Say "sits in", not "comes from".
- The floor and outside sets overlap heavily. At se4_only 50 %, 18 % of the drop is in both. At
  100 %, 62.5 % of 63.4 % is in both. So the two caveats are largely the same caveat and should not
  be read as additive.

## Low

**L1. The β-same-draws bill does not hold the excluded QHs at actual.** README method 4 says "In
the November bill they keep the actual price under both models", and the tables preamble says the
same. In the code, `billb = cost(pb @ w)` with `pb` unmasked, so β is applied in the 32 QH of
2026-11-06.
- Effect: the β bill is 2–6 kr lower than with those QH held at actual. se4_only 50 %: 5 169 vs
  5 172; 100 %: 4 840 vs 4 846. combined 50 %: 5 152 vs 5 154.
- This makes the β bill and the mm bill differ in treatment.
- Fix: `pb_ok = np.where(ok, pb, se4)` for `billb`, or change the text. (The published bill is
  over all QH by design; that is fine.)

**L2. `pct_NNN.pqt` README: "qh_ok (false = excluded QH; its prices are the actual)".** That holds
for the mm columns but not for `price_se4_beta_p50_eur_mwh`, which is up to 18.7 €/MWh below
actual in those QH. `share_draws_expensive_beta` and `share_draws_outside_validated` (0.38) are
also non-trivial there. Mask them, or document it.

**L3. Anchored prices go below the −2 floor.**
- How: where the model baseline sits above actual (baseline error up to 0.77) and the
  counterfactual model price is at −2, the anchored price is < −2.
- How often: 11 % of QH-draws at se4_only 50 %, 43 % at se4_only 100 %, 25 % / 50 % at combined
  50 / 100 %. The minimum is −2.66 (SE3 −2.78).
- Effect on means: none that matters (≤ 0.13 €/MWh). It does make published per-QH p5/p50 values
  show "−2.6" where the text says "the −2 floor".
- Fix: a one-line note in README method 5 (or clip at −2 for display only).

**L4. 2026-11-06 is a 64-QH day on the mm/β-same-draws side and a 96-QH day in the published daily
max.** This is documented by `n_qh` in `daily_max.pqt`. The effect is nil at pct 0 (301.0 = 301.0)
and negligible otherwise. It is fine; the tables preamble could say "daily max over valid QH".

**L5. `published_beta` reads `data/sim/daily_max.pqt` without filtering** on production_case /
variant / beta. This is correct today, because the file holds one setup. It would silently average
setups if data/sim ever wrote more. Add the same filter as for the summary, or assert a single
setup.

**L6. `tables()` dead code:** `a = c_["actual_mean"] if "actual_mean" in c_ else None` is unused.
The section loop has `PCTS_MAIN if run.startswith("central") else pcts`, but only central runs
reach it.

**L7. README "## Runs: See tables.md and the run table appended below"**: there is no run table
(runtimes are only in `work/*.runtime.json`). Append it, or drop the sentence.

**L8. 15d-comparison §1 headline:** "4 530 kr instead of the page's 5 140 kr". The published
median at 50 % is 5 141 (5 140 may be the page's rounding; if so, say it). As written, 5 140 also
collides with mm's 25 % value.

**L9. Statistical precision is unstated for K = 50.**
- At 50 %, the SE4-mean spread across draws is p5–p95 123.6–169.4 (se4_only) and 79.8–138.8
  (combined).
- The standard error of the 50-draw mean is roughly (p95 − p5)/(2·1.645·√50) ≈ 2 €/MWh (se4_only).
- That is well below the 39 €/MWh mm–β gap, so the conclusions hold. One sentence in the README
  would pre-empt the question.

## Checked and fine

- No row mix-up: the MW equality check, plus my independent sort-and-reshape.
- Exclusions are applied identically to mm and β for the means, daily max and expensive shares.
- The pct 0 bill equals the actual bill; the β pct 0 price equals actual bit-exactly.
- The published comparison columns pull the right rows (one per pct).
- `beta_check` gives a difference of exactly 0.
- Daily max uses per-draw max, then the median, over local days (DST and the partial day
  handled).
- The bill uses data/household's function, weights and parameters, with a per-draw cost and then
  the median.
- The nesting check is non-decreasing in pct.
- `n_qh` / `n_qh_excluded` / status counts are consistent (6 116 + 32).
- The SE3 add-on table's baseline is the se4_only pct-0 mean, identical in both runs (same pct-0
  points).

## Lieutenant response (fix round, 2026-12-17)

- M1: fixed. `sim-mm analyse` now computes the SE3 add-on at matched SE4 MW (interpolating the
  SE4-only cube at each combined draw's SE4 MW): 48 / 44 / 38 / 31 / 26 % at 10 / 25 / 50 / 75 / 100 %
  (reproduces the reviewer's 44 / 38 / 26). Order dependence is stated; no Shapley split (the
  SE3-alone sample was stopped when the machine was paused).
- M2: fixed. New summary column `share_expensive_qh_removed_vs_actual_se3` (β's definition), shown
  next to mm's own in tables.md and the report (se4_only 50 %: 51.3 % vs 36.9 %).
- M3: fixed in the report wording (floor share 13–63 %, outside-range share 18–96 %, one caveat).
- L1/L2: fixed (β keeps the actual price in excluded QH; se4_only 50 % β bill 5 172 kr).
- L3, L4, L7, L9: documented (README, report). L5: filter added. L6: dead code removed. L8: 5 141.
