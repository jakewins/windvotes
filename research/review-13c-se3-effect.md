# Review: step 13c, SE3 scoping effect estimate

Adversarial reviewer, 2026-12-16. Reviewed commit 196fb70. Scratch code is in `$TMPDIR/r13c/`
(`repro.py`, `repro2.py`, `repro3.py`). It has its own loader for the window, prices, eSett wind,
13b capacities, offshore CF and the bill. It uses the sim's functions only for the SE4 build
orders. TLS workarounds were not attempted. The Green Power Sweden PDF was not re-fetched.

**Outcome: ok with fixes.** The arithmetic reproduces. The SE4 conclusion does not hold. The
"lower" bracket is not a lower bound (H1). The "upper" bracket contradicts the page's own premise
(H2). For the page's area (SE4), the defensible central is **−2 to −3 %** (β4 0.016) or about
−1 % (β4 0.011). That is at the TASK rule's 1–2 % line, not "large". SE3 itself is large.

## Reproduced (independent loader)

| item | author | reviewer |
|---|---|---|
| window | 5 860 QH, local 10-12..12-11 | 5 860 of 5 860 expected QH, none missing; first 2026-10-12 00:00+02, last 2026-12-11 23:45+01 (DST handled) |
| SE2 source | prices.pqt | prices.pqt SE2 = se_zones SE2 exactly (max diff 0.0) |
| mean SE2 / SE3 / SE4 | – / 138.1 / 212.0 | 40.65 / 138.08 / 212.02 |
| SE3>SE2 share, mean spread | 95.9 %, €97.4 | 95.85 %, €97.42 |
| SE4–SE3 coupled (≤ €0.5) | 2.2 % | 2.15 % (SE4 < SE3 − 0.5: 1.9 %) |
| SE3 wind mean / max | 1 667 / 3 870 MW | 1 666.7 / 3 869.8 MW |
| capacities on / off | 7 274 / 17 475 (central) | same; low and high same |
| offshore CF | 0.514 | 0.5136 with Taggen, 0.5144 on the sim set (Taggen not in sim `in_scope`); negligible |
| added3 mean, 50 % | 5 825 MW | 5 818 MW (the Taggen difference) |
| SE3 mean, 50 %, uncapped / capped | 84.2 / 112.4 | 84.3 / 112.5 |
| SE4 (SE3 parks only) upper | 158.2 / 186.4 | 158.2 / 186.4 |
| SE4-parks-only page model (window) | 179.8, bill 4 978 kr | 179.8, 4 978 kr |
| comb upper, uncapped / capped | 125.9 / 154.2, 3 530 / 4 318 kr | 126.0 / 154.2, 3 531 / 4 318 kr |
| comb lower, uncapped / capped | 165.3 / 173.6, 4 456 / 4 756 kr | 165.3 / 173.6, 4 456 / 4 756 kr |
| November | 1 665.784 kWh, actual 5 679.878 kr | 2 880 QH, 1 665.784 kWh, 5 679.878 kr |

The cap is implemented as asked: `eff = min(added, max(0, 3870 − actual))`. It caps total SE3 wind
at 3.87 GW per QH, with a mean eff of 1 951 MW at 50 %. The SE3 rule matches 13a. The per-QH-median
SE4p and the per-draw SE4p reproduce `pct_050`/`summary.pqt` (the script's own checks pass). A rerun
leaves `research/13c-se3-effect.csv` byte-identical.

## Findings

### H1. The "lower" SE4 bracket is not a lower bound; a consistent version cuts it to about a third
The lower bracket's logic is that SE3 wind cannot reach SE4 while SE3→SE4 is congested. It tests
coupling *after* the SE4 parks (31–32 % of QH), and in those QH it gives SE4 the full SE3 drop
`d3`. Those QH are coupled only because the SE4 parks pushed SE4 down to the *old* SE3 price. Once
SE3 is cheaper, SE4 − β4·added4 is often above SE3_new, so the link is congested again and SE4
stops at its own price. The bracket's own premise then gives:

- where actual SE4 − SE3 > €0.5: `SE4_new = max(SE3_new, SE4 − β4·added4)`;
- where |SE4 − SE3| ≤ €0.5: follows SE3 (`SE4p − d3`);
- where SE4 < SE3 − 0.5: unchanged.

This is `lower_cons`, added to the script (per draw, T5) and to the 13c doc. The authored
`lower` also gains from the borrowed offshore profile: corr(SE3 eSett, SE4 offshore CF) = 0.60,
and 29 % of d3 falls in post-parks-coupled QH. With a decorrelated SE3-shaped offshore profile,
`lower` drops to −7.1 %.

| SE4 parks 50 % + SE3 parks 50 % (central, β32 0.015) | uncapped | capped |
|---|---|---|
| upper (author) | 125.9 (−30 %), 3 530 kr | 154.2 (−14 %), 4 318 kr |
| lower (author) | 165.3 (−8.1 %), 4 456 kr | 173.6 (−3.5 %), 4 756 kr |
| **lower_cons (review)** | **174.9 (−2.7 %), 4 821 kr** | **176.3 (−1.9 %), 4 861 kr** |
| lower_cons, β4 0.011 (SE4-only 188.0 / 5 141 kr) | 186.0 (−1.1 %), 5 085 kr | 186.4 (−0.9 %), 5 092 kr |

`lower_cons` hardly grows from 50 % to 100 % SE3 built (174.8 uncapped). The only SE4 gain left
is the 2.2 % of QH that were already coupled, plus the lower floor.

### H2. The "upper" bracket is the page model's arithmetic, not a plausible outcome; it should not be central
Under the page model `SE4_new = SE3 + max(0, spread − β4·added4)`, lowering SE3 with the spread
rule unchanged moves SE4 one-for-one. So `upper` is just the page formula with a new SE3. That
formula was fitted with SE3 at its actual level; it treats the spread as SE4-local, and it was
never a claim that SE4 tracks SE3 at a fixed spread. Taking `upper` as physical needs three things:

- the SE4−SE3 congestion rent stays at about €74 while SE3 falls by €54;
- the south-bound flow does not change although SE3 gains 5.8 GW of surplus;
- SE4 is not price-separated from SE3.

The last of these contradicts the page's own explanation: SE4 is expensive because the cut from
SE3 is full (96 % of window QH, mean €74). The only empirical support for `upper` is 13a's
"spread does not respond to SE3 wind" estimate. Review-13a H2 showed that estimate is confounded:
pass-through was larger on congested days than coupled ones, which is the wrong sign for physics.
Indirect paths under flow-based coupling (SE3→DK1/NO1 exports lowering DK/DE, which SE4 is
coupled to) are real but second order. **Use `lower_cons` as central for any page use.** Show the
author's `lower` as an upper sensitivity. Show `upper` only as "if SE3 wind passed fully through
to SE4", and do not show it as a number for the reader.

### M1. Verdict "large" is right for SE3, not for the page's area
- SE3 at 50 %: −19 % capped to −39 % uncapped. This is robust in sign and order (−12 % to −61 %
  over the sweep).
- SE4 under `lower_cons`: −1 % to −3 %. Under the TASK rule that is "small" for SE4 (at the line)
  and "large" for SE3. The rule is ambiguous when the two disagree; the page is about SE4.

### M2. A full SE3 inventory would not reduce the binding uncertainty
- **Capacity.** Low to high (17.9 → 36.2 GW) moves SE3 from −32 % to −47 % uncapped and from
  −17 % to −20 % capped (T3).
- **The cap.** Uncapped against capped is a factor of about 2 at every capacity.
- **SE4.** Under `lower_cons`, SE4 is insensitive even to 50 → 100 % built.

The binding uncertainties are three: the price response beyond 3.9 GW, SE2 held fixed with no
hydro response, and the SE3→SE4 pass-through. An inventory addresses none of them. A two-area
slider would need an SE3 price model, not better MW. Recommendation: no inventory. Add one
caveat sentence (SE3 vetoes matter a lot for SE3 prices but little for SE4, because the same
congestion that makes SE4 expensive blocks SE3 wind), or at most a short SE3 note.

### M3. Capped variant: correct, conservative for the linear rule, not a strict bound on reality
The cap gives zero credit to MW above the observed maximum and discards credit in exactly the
windy QH. The uncapped variant is already bounded by the SE2 floor (SE3 never goes below the
actual SE2). Holding SE2 fixed cuts both ways: SE2 would fall a little, and hydro would
reschedule. "Capped" is a fair conservative SE3 case. "Uncapped" is a fair optimistic case.
Neither should be called central without a SE3 price model.

### M4. Profiles
- **Offshore.** The CF of 0.514 is the sim's central ×1.171 on southern-Baltic parks, which is
  high for Vänern and territorial sites.
  - ×0.8 (CF 0.41): SE3 −35.5 % / −18.0 % (against −39 / −19), comb upper −27 % / −14 %,
    lower −7.6 % / −3.4 %, lower_cons −3.2 % / −2.2 % (the earlier variant that applied d3 in
    SE4<SE3 QH).
  - ×0.7 (CF 0.36): SE3 −33.5 % / −17.6 %.
  - Not decisive.
- **Onshore.** The 4 555 MW figure is end-2025. Using 4 791 or 5 000 MW as the denominator (CF
  0.348 / 0.333) gives SE3 84.6 / 84.9 against 84.2. Capacity growth biases CF up by a
  negligible amount.

### L1. Upper bracket subtracts d3 where SE4 < SE3 (1.9 % of QH)
This pushes SE4 below SE3_new, and below SE2 in 1.9 % of draw-QH (baseline 0 %). The effect on
the mean is small, and `upper` is no longer recommended anyway.

### L2. Lower bracket's €0.5 coupling band lets SE4 go below SE2 by up to €0.5
This happens in 1.7 % of draw-QH. Negligible.

### L3. Taggen (300 MW) is in the parks CSV as counted offshore but not in the sim's in_scope
The offshore CF differs by 0.001. Negligible.

## Changes made
- `tools/se3-scoping/se3_scoping.py`:
  - `se4_added()` (K × T added SE4 MW, checked to reproduce `se4_draws` exactly);
  - the `lower_cons` bracket in the per-draw cross-check;
  - the T5 print filter.
- `research/13c-se3-effect-perdraw.csv`: lower_cons rows added. `13c-se3-effect.csv` is unchanged.
- `research/13c-se3-effect.md`: status, the lower_cons rows in the short answer, the bill and the
  decision table, the method text, T5, and a review note before the author's verdict.

## Recommendation for the lead
1. **SE4 bracket.** `lower_cons` is central. At the page's 50 % plus SE3 parks at 50 %, that is
   −2.7 % uncapped and −1.9 % capped, and the November bill goes from 4 978 kr to about
   4 820–4 860 kr. At β4 0.011 it is about −1 %. The author's `lower` (−8 % / −3.5 %) is a high
   sensitivity. `upper` should not be shown.
2. **SE3 next step.** Do not do a full SE3 inventory. Capacity is not the binding uncertainty.
   Put one caveat sentence on the page. The SE3 effect is large (−19 % to −39 % on SE3 prices at
   50 %), but it barely reaches SE4. If the user still wants a two-area slider, the next step is an
   SE3 price model with an SE2/hydro response, not an inventory.
