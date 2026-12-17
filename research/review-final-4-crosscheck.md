# Final review 4: β vs micro-Euphemia, point by point

Adversarial cross-check, 2026-12-17. Scope: the old page model β (SE4_new = SE3 + max(0, spread −
0.011·added_SE4_MW), SE3 fixed) against the new page model mm (micro-Euphemia, `data/sim-mm/`,
run `central_se4_only` / `central_combined`). Both models are attacked. No code or data changed.
Scratch scripts and outputs: `/tmp/claude-1000/-home-jake-Code-toy-windvotes/eff70ac6-27ca-481d-b5e0-24accc36d2bd/scratchpad/review4/`.

Conventions. EUR/MWh. Times are UTC QH starts. "mm" is the anchored price, actual + (model(x) −
model(0)). "β" is the page rule on the same draw's SE4 MW. Single-QH numbers come from `clear_qh`
at the stated MW. They reproduce the batch outputs, for example 10-22 17:00 at +1 583 MW gives
209.5 in both.

## 0. Evidence from observed data (used by every point below)

**E1. SE4 has never been a net exporter in Q4 2026.** The SE4 net position, from
`supply-curves/observed.pqt`, has a maximum of −41 MW over 6 148 QH. With SE4-only parks at 50 %,
mm makes SE4 a net exporter in 63 % of QH-draws (38 % at 25 %, 83 % at 100 %). Every mm point
with SE4 exporting is therefore outside observed behaviour. That is not the same as wrong. β is
also outside its data there, because it is a linear fit over 0–2.15 GW of actual SE4 wind.

**E2. SE4 below SE3 is rare at every wind level.** The data are Q4 2021–2026, 53 k QH (`market-history`).
The share with SE4 < SE3 − 1 is 1.4–3.5 % in every 250 MW bin of SE4 wind, including the top bin
(1.75–2 GW: 3.5 %). In β's own expensive sample (lag-24 h spread > 30, 9 388 QH), it is 1–3 % in
every 500 MW bin. In the same top-wind bins SE4 ≤ 5 €/MWh in 32–36 % of QH. At high wind the two
zones **fall together**; SE4 does not drop below SE3. This is the pattern mm produces (see P4)
and β cannot produce, because β holds SE3 fixed.

**E3. The level response in β's own sample is about 2× β.** I ran OLS on β's sample (Q4 2021–26, lag-24 spread > 30;
controls SE3, DK1, DK2 and DE wind, SE and DE load; hour FE). Per GW of SE4 wind:

| FE | SE4 level | SE3 level | spread |
|---|---|---|---|
| year | **−22.5** | −11.2 | −11.2 (= β) |
| day | −11.1 | −5.6 | −5.6 |

β reproduces the spread coefficient and then sets SE3's response to zero by construction. In the
same data, SE4 wind also lowers SE3 by about as much as the spread, so the page's β model
understated the SE4 **level** effect by about 2× even inside the observed range. Review-15c-1 M4
found the same split (SE4 −0.027, SE3 −0.022 per MW, day+hour FE, other controls). For comparison,
mm on 300 expensive QH at +1 GW gives SE4 −25.5 and SE3 −9.2 (15C §K2). mm sits on the year-FE
numbers; β sits at about half of them.

A piecewise (spline) version of the same regression is too noisy to show convexity or concavity:
segment slopes swing sign between FE choices. **The data say nothing about the shape above about 1.5 GW.**
mm's acceleration above 2 GW is a model claim, not something the data show.

**E4. A code artefact in mm (new finding).** JAO publishes solver-noise shadow prices (1e-8 to
6e-8) on rows that are nowhere near binding. Over the period, 947 QH have 37 k row-QH with
published μ > 0 and margin > 50 MW (`tinymu.pqt`). The dual fit puts those rows in the binding
set. `model.py` then sets `m[fit.mu > 1e-9] = 0`, which zeroes their margin. In effect the model
freezes flows that have GW of real headroom. Affected rows include `SVK_SNITT_4AC (SE4>SE3)` (327 QH,
median real margin 3.8 GW), `AC_Minimum_SE4_NB` (NordBalt export, 535 QH), `DK2_VE_EXP` (Kontek,
767), `DK1_EO_EXP`, `FI_PTC_FI_FS_EXPORT` and the Hasle (SE3–NO1) corridor rows.

I tested a fix by monkeypatch in scratch only: ignore published μ < 1e-6. It was run on 400
random QH × 2 draws (2 400 SE4-only and 800 combined points):
- 2 % of points move by more than 5 €/MWh;
- the SE4 mean drop changes by −0.7 / −0.9 / −2.6 at 25 / 50 / 100 % (SE4-only) and +0.1
  (combined 50 %);
- the floor share falls from 13.1 % to 12.0 % (50 %).

The artefact is negligible in aggregate. At single QH it is catastrophic: see P3.

## Points

### P1. Aggregate, SE4-only 50 % (2.5 GW mean added): mm 149 vs β 188 (actual 211)

- **Within the validated range** (SE4 ≤ 3.8 GW), mm drops 47.8 and β 18.8 on the same points
  (2.5×). E3 says the data's level response is −11 to −22 per GW against β's −11, so 1–2× β. mm's
  in-range rate is at the top of that band, or slightly above it.
- **39 % of the mm drop sits outside the range, and 25 % in floor QH-draws.** Here neither model has data.
- **Verdict.** In range, mm is closer than β; β's main bias is structural (SE3 fixed), not
  attenuation of the spread coefficient. Out of range, both are guesses: β's linearity has no
  physical basis once links saturate, and mm's floor depth depends on the 15B turndown block.
- **Fair central:** SE4 mean ≈ 160–170 at 50 % (drop 40–50, about 2× β), not 149 and not 188.

### P2. Moderate wind, expensive: 2026-10-22 17:00, +1 583 MW SE4 (25 %, draw 20)

- **Observed:**
  - SE3 129, SE4 265, DK2 282, DE 287; SE4 NP −1 858.
  - SE4 sits between SE3 and the continent. The binding rows are SE3/SE4-internal: RL6
    Hallsberg, CL7 Gustafs, FL1 Hageskruv, FL8 Hall, and SWL at its maximum.
- **mm:**
  - SE4 209.5, SE3 118.4.
  - SE4 NP rises to −404, so 92 % of the added MW displaces imports from SE3.
  - The south-north cut rows relax (Hageskruv dual 342 → 192). RL6 tightens (429 → 782) and
    keeps SE4 above SE3.
- **β:** 247.
- **First principles.** 1.6 GW of extra SE4 output in an import-constrained SE4 mostly replaces
  congested imports. The price falls toward SE3 + whatever SE3-internal congestion remains.
  - The data's unconstrained spread response (review-5: 0.0285/MW) gives about −45 on the spread,
    plus SE3 −5 to −15 (E3), so SE4 ≈ 205–220.
  - mm's −56 lands there; β's −17 does not.
  - The fix (E4) does not move this QH.
- **Verdict:** mm.

### P3. mm takes SE4 to the floor through the artefact: 2026-12-03 07:45, +2.0 GW SE4

- **Observed:**
  - SE3 218, SE4 345, DK2 826, DE 831.
  - SE4 is exporting to the continent at the limit: DK2_SV_IMP binds, SwePol and BC are exporting,
    NordBalt imports 295.
  - SNITT_4AC (SE4>SE3) has a real margin of 5 031 MW, but a published μ of 3e-9.
- **mm as run:** +1 GW gives 290; +2 GW gives **−2** (SE4 NP stuck at −483, SE3 218). With the
  real margin zeroed, SE4 cannot push one extra MW north, so after NordBalt fills it floors.
- **mm with the fix:**
  - +1 GW: 325 / SE3 203.
  - +2 GW: **300 / SE3 189**; SE4 turns exporter (+440) and the energy goes north.
  - +3 GW: 163 / 120.
- **β:** 322.
- **First principles.** The southern links are full. The surplus must go north, which cuts SE3
  imports from the north. SE4 stays above SE3 by the remaining DK2/CL7 congestion. About 300 is right.
- **Verdict:** β is far closer. The mm floor result here comes from the artefact, not from economics.
  A clean mm matches β to 7 %.

### P4. Floors and SE4 below SE3: night QH, e.g. 2026-10-27 23:15, +2.8 GW SE4 (50 %)

- **Observed:** SE3 2, SE4 110 (DK2 similar), SE4 NP −1 037.
- **mm:** SE3 0, SE4 0 (with or without the fix). SE4 exports 1.7 GW, into SE3 and to PL/DK2. The
  binding rows are DK1_NL_IMP, DK2_SV_IMP and the Klæbu/Hasle corridor (an exit from SE3).
- **β:** 80.
- **First principles.** SE4's 110 was a pure congestion premium over a near-zero SE3. Removing
  1.9 GW of imports, and adding net exports, removes that premium. History (E2) shows that in the
  windiest QH SE4 ≤ 5 a third of the time and SE4 ≈ SE3. β's 80 assumes 7 GW would be needed to
  close a 108 spread. That is implausible here.
- In 12 random floor points with the fix, 9 had SE3 already ≤ 105 or near 0, and SE4 went to the
  floor together with SE3. These are believable.
- On "mm puts SE4 below SE3 (β forbids it)": in the 400-QH sample, 73 % of mm's SE4 < SE3 cases
  are both zones at the floor. The median gap is 5.8 €, which is loss and wedge. Most of the rest
  are QHs where SE4 was already below SE3 in the actual data. Real decoupling below SE3 is rare
  in mm too.
- One flaw, but not β's way: the floor is −2 with an assumed turndown block. Nuclear modulation
  and e-boilers would hold prices nearer 0–10. That matters for means by a few €/MWh at most.
- **Verdict:** mm. The "below SE3" criticism is mostly a non-issue.

### P5. 2026-10-29 16:45 (day max 532)

- **Observed:**
  - SE3 253, SE4 532, DK2 552, DE 553; SE4 NP −1 404.
  - SE3→SE4 flow is 3.5 GW. The binding rows include SE3 internal CL26 Skogssäter and SNITT_3 (SE3),
    and FL1 Hageskruv. SE4 is close to the continent.
- **SE4-only:**

  | added | mm SE4 / SE3 | β |
  |---|---|---|
  | +2.18 GW (50 %) | 415 / 194 | 508 |
  | +4.75 GW (100 %) | **22 / 22** (SE4 NP +2.5 GW) | 480 |

- **Combined 50 % (+5.8 SE3, +2.2 SE4):** SE3 −2, SE4 214. FL1 Hageskruv, an SE4 internal line,
  binds with a dual of 1 369 and holds SE4 216 above a floored SE3. Combined 100 % gives a day max of 10.
- **First principles.**
  - β is wrong in kind here. It needs 47 GW to close a 280 spread. Its 480 at +4.75 GW implies SE4
    keeps importing at a continental price while holding 4.75 GW of extra wind. But with the
    southern links full, the wind can only displace the 3.5 GW of SE3 imports and then export north.
    SE4 must decouple from the continent.
  - mm's direction is right. Its level, SE3 collapsing from 253 to 22 on SE4 wind alone, rests on
    SE3 being boxed (Hasle, Klæbu and DK rows binding) and on SE3's 2SLS curve (about 9 MW per €
    with DR). That is extrapolation 2.5 GW past any observed SE4 export.
  - A defensible range at +4.75 GW is SE4 ≈ SE3 ≈ 50–200.
  - The combined 50 % result (SE3 at −2 while SE4 stays at 214 through one internal CNE) shows the
    knife-edge. The SE4 price depends on where the GSK places the new SE3 wind.
- **Verdict:** mm is much closer than β at 50–100 % SE4-only; mm's exact level is overconfident.
  The combined "532 → 10" is not credible as a point estimate.

### P6. Peaks and SE3 wind: 2026-12-04 15:45 (746) and 2026-10-21 03:00

**12-04 15:45.** Observed SE3 408, SE4 746 = DK2 745, SE4 NP −1 987.
- **SE4-only:** both models agree that the peak barely moves.

  | added SE4 | mm | β |
  |---|---|---|
  | +1.05 GW | 716 | 734 |
  | +2.32 GW | 641 | 720 |

  SE4 is coupled to DK2/DE, and the added MW is exported until DK2_SV_IMP and the CL1/SNITT_3
  rows bind. This agreement is the most robust finding of the whole exercise.
- **Combined 100 % (+9.05 GW SE3, +2.32 GW SE4):** mm gives **SE3 10, SE4 16**. The parts alone
  are not additive:

  | added | SE3 | SE4 |
  |---|---|---|
  | +9.05 GW SE3 only | 319 | 579 |
  | +2.32 GW SE4 only | 367 | 641 |
  | both | 10 | 16 |

  That is a cliff. Once both sides of SNITT_3 and cut 4 flood, everything on the Swedish side of
  DK2_SV_IMP / DK1_SV_IMP / Hasle is boxed and floors.
- Is it plausible that 11 GW of extra wind on a still December evening collapses Sweden? Locally,
  yes, if the domain stayed as published. But that domain was computed for a base case with no
  such wind. TSOs would have planned around it (different RAM, redispatch, possibly different
  SE3/SE4 export allocations). The 15B curves also never saw SE3 at +9 GW.
- **Verdict:** mm's combined peak numbers are a model artefact of extrapolation, not a forecast;
  β (720) is wrong in the other direction because it ignores SE3. Honest answer: the SE4-only peak
  barely moves; with SE3 parks it falls by an unknown amount, from tens to hundreds of €/MWh.

**10-21 03:00: SE3 wind raises SE4.**
- Observed SE3 21.7, SE4 22.0.
- With +3.97 GW SE3 and +0.2 GW SE4, mm gives SE3 −2 and **SE4 80**. FL1_S5 Hageskruv binds (dual 550):
  SE3's injection, routed south via SE4 to DK2/PL, takes up an SE4-internal line, and SE4 has to be
  priced up.
- Plain (non-intuitive-allowed) FB permits this. The magnitude depends on the GSK of the
  hypothetical SE3 parks, which nobody knows.
- It occurs in 0.55 % of QH-draws (25 %), and β cannot represent it.
- **Verdict:** sign plausible, size unreliable, aggregate effect immaterial. Leave it as a footnote.

## Conclusions

**Per regime**

| regime | more likely right | why |
|---|---|---|
| low added (≤ 1–1.5 GW SE4, ≤ 25 %) | **mm** | Matches the data's SE4 level response (E3: SE4 wind lowers SE3 too). β is about 2× too small on the level because SE3 is fixed. The two agree within about 40 % below 0.5 GW. |
| high added (≥ 2.5 GW SE4, or SE3 ≥ 5.5 GW) | **neither; mm's direction, a softened level** | β is wrong in kind: it can't decouple SE4 from the continent, so once SE4 exports, a linear spread rule is meaningless. mm's level rests on a fixed observed FB domain, a −2 floor with an assumed turndown block, SE3 curves far below any observed state, and GSK placement. Plus the tiny-μ artefact at some QH. |
| peaks, SE4-only | **both** (they agree) | SE4 is coupled south and the added MW exports. |
| peaks, combined | **neither** | mm's collapse (746 → 16) is a non-additive cliff from the fixed domain; β ignores SE3. |

**Fair central estimate.**
- SE4-only: the mm in-range rate is about 2–2.4× β per MW, with less weight on the floor tail.
  - 25 %: SE4 mean ≈ 178–185 (mm 178, β 198).
  - 50 %: ≈ 160–170 (mm 149, β 188).
  - 100 %: 100–150, a genuinely wide range.
- Combined (the page's current run): the SE4-only figure plus a material, uncertain SE3 increment.
  The in-range share from SE3 parks is about 45–50 % (15D §3), but 68 % of the combined 50 % drop
  sits outside the validated range. Treat mm combined 106 at 50 % as the high-effect edge, not the
  centre. Something like 120–150 is defensible.

**Is β biased, or is mm too elastic?**
- β is biased low. This is mainly structural (SE3 held fixed, about −50 % on the level, E3), then
  linear extrapolation beyond 2 GW. The constrained fit itself is not obviously the culprit, since
  the year-FE spread coefficient equals β.
- mm is not too elastic near the observed point; it matches the year-FE data. It becomes
  over-confident far from it, for these reasons:
  - The domain is fixed and some margins are wrongly zeroed (E4).
  - The floor and turndown block are assumed.
  - SE3 curves are used far below any observed state.
  - Neighbour elasticities matter less than these (the ×0.25–×4 band moves the 50 % SE4-only
    mean by only −11/+4).

**Single change that would most improve the page's honesty.** Show the counterfactual as a
**range, not one line, wherever the slider leaves the validated range**. Use mm in-range as the
estimate up to about 25 % built (≤ 3.8 GW SE4 / 5.5 GW SE3 added). Beyond that, show a band from
"SE4-only, β-like" to "mm combined", labelled as model extrapolation. Say plainly that the peak
days fall only if SE3 parks are built, and by an amount the models cannot pin down. Today's
single mm line at 50–100 % presents an extrapolation as a forecast.

Also, a code fix, not a page change: ignore published μ below about 1e-6 in `dualfit` / `model.py`
(E4). It changes aggregates by only 1–3 €/MWh, but it removes absurd single-QH results such as
12-03 07:45 going to −2.
