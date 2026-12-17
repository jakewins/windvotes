# Review 15C, round 3 (adversarial): micro-Euphemia after the round-2 fixes

Reviewer: adversarial reviewer, round 3, 2026-12-17. Reviewed commit 8eb8853 (central = `ModelParams()`
defaults: KS/SP free per QH, `ext_gap="stuck"`, `link_caps="realised"`, depth-scaled elasticities).
Scripts are in `$TMPDIR/r15c3/` (not committed). They were run with
`UV_CACHE_DIR=$TMPDIR/uv-cache uv run --no-sync --package micro-euphemia python <script>`.
Variants were built by post-processing `LPMatrices` or by monkeypatching `_e_zone` inside the scripts.
No package or data file was changed. `pytest tools/micro-euphemia/tests`: 82 passed.

## Verdict

**Fit for 15D. Prices are the deliverable, and they are reproducible, exact in the batch engine and
monotone in own wind. None of the round-2 rules is badly wrong.** The "stuck" rule and the outage
detector do what they claim, and the stuck rule does not block exports that become profitable as SE4
gets cheaper. Two round-2 side effects each bias the SE4 price drop upward by about 10–13 % (both
within the stated elasticity band). They should be fixed or added to the reported range, and
§"Current model" should say so:

1. **M1: "free" Konti-Skan/SwePol is still gated per QH by within-hour QPRE noise.** The HVDC gate
   (KS) and the stuck rule (SP) read the within-hour KKT gain of an hourly block as an external cap.
   The relevant export direction is then closed in 61 % (KS) and 45 % (SP) of QHs. Within the same
   hour, some QHs are open and others closed.
2. **M2: depth scaling of the "small" group makes LT and EE almost rigid.** PL (20 GW) sits in the
   group, so e_LT = 2.8 and e_EE = 1.9 MW per €/MWh. Cutting NordBalt imports by 400 MW crashes LT by
   143 €, which in practice locks a 700 MW outlet.

Together these move the headline mean dSE4 at +1 GW from −30.7 to about −26 €/MWh and at +3 GW from
−102 to about −90 (300 expensive QHs). Neither changes a conclusion. The remaining findings are about
documentation and usability for 15D. The biggest is that the recommended ×0.25/×4 elasticity band
cannot be run from the CLI.

## Findings

| # | sev | finding | evidence | fix |
|---|---|---|---|---|
| M1 | **medium** | **KS/SP "free" is only partly free.** For an hourly block, the per-QH KKT gain at NP0 is the QPRE coupling dual. Within the hour it is zero on average and has either sign per QH. The internal HVDC gate (`hvdc_gate_tol` 0.1 €) and the external stuck rule (gap > 2 €) treat that gain as an external cap and close the direction. So whether KS/SP can absorb added wind depends on the sign of the QH's price wobble inside its hour. Fenno-Skan shows the same signature (flow constant within the hour and an hour-mean gain of 0 in 39 of 77 constant-flow hours), although it is not listed as QPRE. | 440 QHs (110 whole hours, `q5_gates.py`, `q5b.py`, `q5c.py`, `q5d.py`). KS: the SE3→DK1 side is closed in **61 %** of QHs. In 37 of 102 hours, some QHs close export and others close import. In 37 of 84 hours with an export closure, other QHs of the same hour are open. 54 of 268 closures fall in hours whose mean gain is ≤ 0.1. SP: export side closed in 45 %; mixed hours 15; partial 33 of 67. NP0 of KS and SP is constant within 100 % of hours (`q6_qpre.py`). Effect, 300 expensive QHs (`q7_var.py`, seed 2, same sample as J3): central dSE4 at +0.5/1/2/3 GW = −15.3/−30.7/−65.0/−102.0. With the KS+SP closures replaced by a wedge equal to the QH gain: −13.2/**−26.8**/−57.7/−94.4. Adding FS gives −12.7/−26.1/−56.7/−93.1. Removed at +1/+3 GW: 13/46 % → 11/44 %. | For KS and SP (and probably FS), decide the gate on the **hour**. Close a direction only if all 4 QHs of the hour show the same-signed gain above the tolerance (a real cap or ramp). Otherwise keep the QH gain as a wedge (the first-order QPRE dual), so that NP0 stays optimal. Doing this per hour needs the 4 QHs' P̂. It is cheap and fits the 2-parameter engine. Until then, add "KS/SP wedge" as a named sensitivity next to "fixed". |
| M2 | **medium** | **LT and EE far nodes are near-rigid after depth scaling.** `_e_zone` scales e_small = 13.96 by depth / group mean. The group mean is (1.5 + 1.0 + 20)/3 = 7.5 GW because PL is in "small", so **e_LT = 2.8, e_EE = 1.9, e_PL = 37** MW per €/MWh. LT is not an island: it clears with LV/EE (and Kruonis pumped storage), at 640 = PL at the peak QHs. | 12-04 15:45 +3 GW SE4: NordBalt import −400 MW, **LT −143 €**; with +2 GW SE3 as well, −700 MW and **LT −251 €**. 11-15 01:00 (SE4 at −2, LT 19): NB import falls by only 50 MW (LT −18 €) while 15B's SE4 wind backs down 850 MW. Effect with e_LT = e_EE = 14 (round-1 value), 300 expensive QHs: dSE4 −12.5/**−27.3**/−54.8/−89.8 (vs central −15.3/−30.7/−65.0/−102.0). | Do not depth-scale across a group that mixes a 20 GW market with 1–1.5 GW ones. Move PL to "cont" (Core-coupled), or treat LT+LV+EE as one Baltic node of about 3–4 GW. Report the resulting e values per zone, not only group means, in §"Current model". |
| M3 | medium (15D usability) | **The ×0.25/×4 elasticity band (the recommended 15D neighbour band) cannot be run via the CLI, and the CLI hides errors.** `--param` sets scalar `ModelParams` fields only. `resp_e` is a dict. `--param 'resp_e={"hydro":43.7}'` gives `status = "error:TypeError:string indices…"` on every row, with exit code 0 and NaN prices. | `cli_e.parquet` (15 rows, all errors). `--param hourly_blocks=fixed --param cap_mw=250` works (KS NP stays at NP0 exactly; far absorption capped at 250). | Add a scalar `resp_scale` (multiplying all e_g), or parse JSON values in `_params`. Exit non-zero (or print a summary) when rows fail. Say in §"Current model" how to run the band. |
| M4 | medium (doc) | **§"Current model" is accurate but not sufficient for 15D.** See "Doc check" below. The most important gaps: the KS/SP gating (M1) is not mentioned; per-zone e values are missing (M2); the HVDC gate is missing; the status/flag columns, the 11-06 rule and the validated ranges are not stated; the CLI cannot run the band (M3); `curtailed_mw` semantics (L1). | | Add an "Inputs, outputs, flags, limits" block (5–10 lines). |
| L1 | low (doc) | **`curtailed_mw_*` is only the added wind curtailed after 15B's own ≤ −2 €/MWh supply has fully backed down.** At the floor, added wind first displaces existing price-taking supply, which is not reported. | 11-15 01:00, +1 GW SE4: SE4 at −2.00, `curtailed_mw_se4` = 0, but ΔNP_SE4 = +133 MW. 850 MW of 15B's −2 block backs down. At +3 GW: curtailed 1 137 MW plus all 1 713 MW of the existing block displaced (`q11_curt.py`). | State it. For "MW of added wind actually used", 15D should use ΔNP (+ ΔDR) or the `near_floor_*` flags, not `a − curtailed`. Optionally add a `displaced_floor_supply_mw_*` column (affine, cheap). |
| L2 | low | **Realised caps are period maxima, and Baltic Cable's limit moves week to week.** Leakage of future QHs is harmless for a same-period counterfactual. The problem is the loose weeks. | ±7-day max of BC export is < 0.8 × 431 in **37 %** of windows (216 MW in weeks 43–44); BC import < 0.8 × 420 in 59 %. DK1–DE 36 %/45 % (2 500 vs 3 500). NB, SP, KO, NK, COBRA ≈ period max (`q10_caps.py`, `q2_caps.py`). | Use a ±7-day realised max per direction for BC (and DK1–DE). Or report a BC-at-216 sensitivity. |
| L3 | low | **Outage detector:** COBRA, NorNed and SwePol are real outages (the price gap exceeds the loss band + 1 € in 91 / 87 / 99 % of their outage QHs). **Storebælt 10-30 14:00 – 11-01 12:30 (187 QH) is not identifiable.** DK1–DK2 stayed within 0.26 € (median) and never exceeded the 1.8 % loss band + 1 €, so zero flow was economic. The opposite hole: idle runs shorter than 24 h. SwePol has 816 QHs in idle runs of 2–24 h; in 234 of them PL was > 5 € cheaper. The stuck rule then closes only the import side, and the export side (up to 490 MW) opens once SE4 falls below PL, on a link that was probably out. | `q1_links.py`, `q10_caps.py`, `q12_runs.py`. KS has 788 such QHs, but DK1 was dearer in 765, so its gate closes the relevant direction. | Count a run as an outage only if the gap exceeds the loss band in part of it (drops SB). Treat idle runs ≥ 8 QH *with* a gap beyond the band as out in both directions. |
| L4 | low | `max_fb_dual` from the batch differs from `clear_qh` by up to 11.4 €/MWh (dual degeneracy; the region stores one basis's duals). `dual_flag` agrees everywhere. | `q8_batch.py`: 840 points. | Document "indicative" for `max_fb_dual`. |
| L5 | low (FB, known) | Cross-price effects are as in round 2. Large SE3 additions can push SE4 back up by tens of € (FB complements). The end-to-end rate is small. | 240 QHs, grid a3 0…5 500 × a4 0…3 500 (`q9_mono.py`): SE4 rises > 1 € per +500 MW SE3 somewhere in 135 QHs (> 5 € in 112; max +78 €, 10-14 23:00 at a4 = 500, where SE4 returns from 37 to 135 while SE3 falls to 13). +2 GW SE3 on +1/+2 GW SE4 raises SE4 > 1 € in **3.8 / 2.1 %** (J3: 5.3 / 2.3 %). SE3 rises > 1 € at +1 GW SE4 in 5.4 %. | As round 2: report, do not fix. 15D's SE3-park scenarios at > 3 GW should carry the flag. |

## Round-2 fixes, verified

**Stuck rule (`ext_gap="stuck"`).** Correct in direction. It closes only a direction that was already
profitable at NP0 (gain > 2 € at the dual hub price P̂, which already contains every Nordic row
dual) while the hub's allocation rows had > 10 MW slack. Adding SE4 wind only increases that gain,
so under a "fixed external cap" reading closing is right. It is not too aggressive in the case asked
about. When the far side is cheaper, it closes the *import* side (and "less export"), and the export
side stays open. Examples:
- 12-04 15:45: SwePol at NP0 imports 316 MW with "more import" closed. At +3 GW SE4 (SE4 526 < PL
  716) it swings to −490 export.
- 11-10 07:30: Baltic Cable imports 340 MW. It stays put at +1 GW (SE4 570 > DE/(1−ℓ) = 509) and
  swings to 431 MW export at +3 GW.

So exports that become profitable later are *not* blocked. Closures are consistent across the four
QHs of an hour for BC (2 mixed hours of 76), KO (1/70) and DK1–DE (0/39), so these are real caps. The
exception is SwePol, where the "cap" is QPRE (M1).

**Realised caps.** BC 420/431, SP 490/490, ND 599/619, EL 267 import, as documented. Caps apply to
external links only. Internal pairs use FB rows plus the outage rule. Using whole-period maxima
(future QHs included) is acceptable for a same-period counterfactual (see L2).

**Outages.** These are real: NorNed 10-16 – 11-18 and 12-01 – 12-04, COBRA 10-26 – 10-30, SwePol
11-14/15 and 11-20 – 11-22. Storebælt is doubtful (L3). The rule treats rows as consecutive across
the missing 11-06 rows, which is harmless.

**KS/SP free.** No numerical artefact: no circulation, KS stays within 733/715, SP within ±490. The
gating issue is M1.

## End-to-end QHs (central; `q4_e2e.py`, output `q4.out`)

SE3 / SE4 in €/MWh. Δ is MW of extra absorption (+) by neighbour or link. The far-zone price move is
−X/e.

| QH (obs SE3/SE4) | +1 GW SE4 | +3 GW SE4 | +2 GW SE3 | where the MW go; binding rows |
|---|---|---|---|---|
| 12-04 15:45 (408/746) | 393/714 | 322/526 | 393/721 | +1 GW: BC +431 (to cap), KO +209, SP −109 import, Nordic hydro ~+200 (≤ 0.7 €), DK2 +50 (DK2_SV_IMP binds). DE −0.9 €, PL −2.9. +3 GW: SP flips to export 490, NB −400 import (**LT −143 €**, M2), FI→SE3 +653 via FS and SWL +1 198 (AHC relief of CL1 Kättbo, μ 1 430). |
| 11-09 16:15 (434/681) | 429/672 | 381/596 | 421/662 | BC import 341 → 0 at +1 GW, then export 431 at +3 GW. SP 240 import → 410 export at +3 GW. NO2 absorbs 492/1 424 MW at −2.5/−7.3 € (CL7/CL3 relief). DK2 150/350 (−9/−22 €). CL7/CL3 μ ≈ 1 300–1 500 stay binding, so SE4 stays high. |
| 11-10 07:30 (384/596) | 368/570 | 285/449 | 210/573 | +1 GW: no external move (all far prices < hub values), NO2 +700, DK2 +370 (−23 €), DK1 +231, KS +194 SE3→DK1. +3 GW: BC 340 import → 431 export, DK2 +821 (−51 €; Kontek import pinned at 600). +2 GW SE3 alone drops SE3 by 174 € (SNITT_3/4 bind). |
| 10-25 01:30 (−0.9/−0.8, negative) | −1.7/−1.6 | −2.0/−1.9 | −2.0/−1.9 | BC exports +473/+635 to DE at 0 €, FI +350/+500. At +3 GW, SE3's own −2 supply backs down 1 667 MW. Added wind not curtailed. |
| 11-15 01:00 (12/18, DE 158) | 0.7/−2.0 | 0.7/−2.0 | −0.9/−2.0 | SE4 is boxed in: BC at its cap, SP genuinely out, KO stuck (gap 3 €, DK2_SV_IMP binds), NB only −50 (M2). At +1 GW, 15B's −2 block backs down 850 MW; at +3 GW, 1 137 MW of added wind is curtailed (L1). |
| 10-14 02:30 (21/21, DE 128) | 19.7/19.7 | 16.3/16.4 | 17.9/18.0 | Every continental outlet is stuck-closed (gaps 95–107 €, BC 329 < 431, SP idle). Power goes north: FI +623/+2 066 MW at −1.3/−4.4 € (e_FI = 467), SE1/SE2. Whether FI can take 2 GW for 4 € at night is an assumption (e-boilers make it plausible). |

Magnitudes are sane: no FB dual > 2 100, DE moves ≤ 1.1 €, Nordic hydro ≤ 8 €, and the large moves
are in DK2 (congested, e = 16) and LT (M2). Own prices fall monotonically along every path.

## Batch engine and CLI

- **Exactness** (`q8_batch.py`): 42 QHs (40 random plus 2 fact QHs) × 20 points (a3 ≤ 5.5 GW,
  a4 ≤ 3.8 GW, including 0/1/3 GW SE4) gives 840 comparisons with `clear_qh`.
  - Prices max 4.2e-8, left derivatives 1.2e-7.
  - NP 2e-10, hub NPs 1.8e-9, `curtailed_mw` 5e-11, far absorption 1.2e-9, Nordic absorption total
    9e-10.
  - 0 status and 0 `dual_flag` mismatches; 7 direct-path points.
  - `max_fb_dual` differs by up to 11.4 (L4).
- **CLI** (`cli_in.parquet`: 3 QHs × 5 points, `-j 2` spawn and `-j 1`): 47 columns. Input columns
  (`draw`, `pct`) are passed through. All of the following are present: `curtailed_mw_se3/se4`,
  `far_absorbed_{de_lu,nl,lt,pl,ee}_mw`, `nordic_absorbed_total_mw`, `max_fb_dual`, `dual_flag`,
  `near_floor_*`, `spill_*`, `lol_*`, `direct_solve`, `status`, `curve_source`.
  - The values equal `clear_qh` (12-04 +1 GW: 392.61/713.51).
  - `--param hourly_blocks=fixed` and `--param cap_mw=250` take effect.
  - `--param resp_e=…` fails silently (M3).

## Monotonicity and cross effects (`q9_mono.py`, 240 random QHs, 12 × 15 grid through the batch engine)

- Own price never rises: 0/240 for SE3 and 0/240 for SE4. No failed solves, no dual flags.
- Cross effects: see L5.

## Doc check: §"Current model" (research/15c-micro-euphemia.md)

Accurate:
- API (`clear_qh(ts, {"SE3","SE4"})`; batch = same prices);
- exact baseline;
- areas;
- −2 € curtailment bid;
- losses;
- stuck rule wording;
- realised caps / 24 h outage rule;
- midpoint price;
- group-mean elasticities and the ×0.25/×4 band.

J3/J4 numbers reproduce: central dSE4 −15.3/−30.7/−65.0/−102.0 and removed 13/28/46 % on the same
300 QHs.

Inaccurate or missing:
1. "Konti-Skan and SwePol re-clear per QH". They do so only where the per-QH gate/stuck rule leaves
   the direction open, which is 39 % (KS) and 55 % (SP) of QHs for the export side (M1).
2. "small 14 MW per €/MWh" is a group mean. The per-zone values are LT 2.8, EE 1.9, PL 37, DE 728,
   NL 164, FI 467, NO5 98 MW/€ (M2). Give per-zone e.
3. "Per-direction caps are the realised maxima": external links only. Internal HVDC pairs have no
   realised caps. The internal **HVDC gate** (`hvdc_gate_tol` 0.1 €: a direction closes if its NP0
   gain exceeds 0.1) is not mentioned, yet it is what holds KS/FS/SK.
4. Not stated for 15D:
   - the status values (`no_fb_data` for the 32 QHs of 2026-11-06; rule: exclude and report, §G L3);
   - the flag columns and their thresholds (`near_floor` = lowest step + 0.5, spill/lol > 1 MW,
     `dual_flag` > 1e4, `direct_solve`);
   - the validated range (a3 ≤ 5.5 GW, a4 ≤ 3.8 GW);
   - that flows at degenerate points are one optimum of several (per-link flows indicative only, J2/J5);
   - that `curtailed_mw` excludes displaced 15B floor supply (L1);
   - that the elasticity band needs the Python API (M3).
5. "Links idle ≥ 24 h are out": Storebælt's run is not shown to be an outage (L3).

## Recommended before 15D's production run

1. M3: add `resp_scale` to the CLI and make row errors visible. Without this, 15D cannot run its
   headline band from the CLI.
2. M2: fix the small-group depth scaling (PL out of "small", or a Baltic node), or add it to the band.
3. M1: hour-level gate for KS/SP (wedge otherwise), or report "KS/SP wedge" next to "fixed".
4. M4/L1: extend §"Current model" with the I/O, flags, limits and the 11-06 rule.

## Reproduction (`$TMPDIR/r15c3/`)

| script | check |
|---|---|
| `q1_links.py`, `q2_caps.py`, `q10_caps.py`, `q12_runs.py` | link table, caps by week and ±7 d, outage evidence, short idle runs |
| `q4_e2e.py` (`q4.out`) | 6 QHs end to end |
| `q5_gates.py`, `q5b.py`, `q5c.py`, `q5d.py`, `q6_qpre.py` | gate/stuck closures per link and within-hour patterns |
| `q7_var.py {central,kssp,kssfs,ltfix} 300` | 15D headline under the M1/M2 variants |
| `q8_batch.py` | batch vs `clear_qh` |
| `mkin.py`, `rd.py` | CLI schema and `--param` |
| `q9_mono.py`, `q9b.py` | 2-D monotonicity, cross effects |
| `q11_curt.py` | curtailment vs displaced 15B floor supply |
