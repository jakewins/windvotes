# Review of step 6 (Monte Carlo, `tools/simulate-parks-built`, `data/sim/`)

Reviewer: agent 6-review, 2026-12-14. Adversarial: the job was to find errors.
Run reviewed: `data/sim/` as committed in 38e7f7a (input hashes in `data/sim/README.md` match
the files at HEAD). Independent code (no imports from the tool) is in the reviewer's temp
folder. It reads the TOMLs, `prices.pqt`, `headroom_alt.pqt` and `vetoed-production.pqt`
directly.

## Verdict

**The arithmetic is right, but the page needs changes before its numbers can be trusted as
written.** Every summary cell I recomputed matches, to the decimal at pct = 100 and within
Monte Carlo error at pct < 100. I found no computational bug. Timestamps, the park set and
the period are correct. The problems are in what the page says the numbers mean:

- the effect is attributed to "the refused parks" as a whole, but it comes almost entirely
  from the government's offshore refusals;
- the "Kontroll" cross-check is not a check;
- the extrapolation statistic shown is the smaller, less relevant one;
- the capped headline depends on a judgement value (2.5 GW) that the page calls "the largest
  amount we have measured";
- the p5–p95 band at K = 500 is noisy at its low end.

The only change I made is to the README text that the tool generates, for stale statements
(L1). After that change I re-ran the tool: `summary.csv` and `site.json` are byte-identical.
I then re-ran the export with `--final`, the site build and the tests, and all pass.

## Recomputed numbers vs the tool (expensive = spread > €10, 5582 of 6148 QH)

| cell | tool: mean [p5–p95] | reviewer: mean [p5–p95] | note |
|---|---|---|---|
| cautious (low, excl, 0.020_cap), 100 % | 23.3 %, €184.9 | 23.31 %, €184.89 | exact |
| cautious uncapped (low, excl, 0.020), 100 % | 62.8 %, €164.9 | 62.83 %, €164.93 | exact |
| central (central, all, 0.0285), 100 % | 83.6 %, €150.7, 8305 MW, 88 % / 90 % beyond | 83.59 %, €150.72, 8305 MW, 88.0 % / 89.8 % | exact |
| central all 0.020 / 0.040 / cap, 100 % | 78.8 / 87.9 / 24.8 % | 78.81 / 87.87 / 24.81 % | exact |
| high, all, 0.0285, 100 % | 84.5 % | 84.52 % | exact |
| cautious cap, 25 % (12 parks) | 11.1 % [1.2–21.1] | 11.4 % [1.3–20.7], median 14.0 % | 2000 independent draws |
| central 0.0285, 25 % (13 parks) | 42.1 % [2.9–75.7] | 41.7 % [3.1–75.5], median 42.6 % | 2000 independent draws |
| cautious cap, 50 % (25 parks) | 18.6 % [6.0–22.7] | 19.0 % [10.7–22.7], median 20.0 % | p5 differs (see M4) |
| central 0.0285, 50 % (26 parks) | 67.1 % [39.8–81.0] | 67.0 % [37.4–81.3], median 71.7 % | |
| central 0.0285, 10 % (5 parks) | 16.0 % [0.5–65.3] | 17.8 % [0.5–65.4], median 5.4 % | mean ≫ median (M3) |

I also rebuilt the tool's own build orders from its seed (`default_rng([20261213, vi])`,
argsort) and got the same numbers exactly: central 16.03 / 42.07 / 67.07 % and cautious
5.20 / 11.06 / 18.64 % at 10 / 25 / 50 %.

## What passed

1. **Rule.** `se4 − min(spread⁺, β·added)` follows TASK.md. In the 159 QHs with spread ≤ 0,
   nothing changes. The cap rule is `0.020·min(added, max(0, 2500 − proxy))`, as specified.
2. **Mean of ratios vs ratio of means.** Per draw the tool computes
   `1 − n_after/n_before`. `n_before` is the same in every draw, so the mean over draws equals
   the ratio of means. The page says "Huvudsiffran är medelvärdet", which is correct.
3. **Timestamps.** All are UTC at QH start, 15-minute steps, 96 per local day and 100 on
   2026-10-25, with no gaps or duplicates. The period is 2026-10-11 22:00Z to 2026-12-14
   23:00Z (exclusive), i.e. 12 Oct to 14 Dec local, 6148 QH. Market, headroom_alt and
   production have identical ts sets over that window. Production runs from 30 Sep to 15 Dec
   and is truncated by the inner join.
   - Against the 768 QH of Nord Pool SE4 actual wind, the summed onshore vetoed production
     correlates best at lag 0 to ±1 QH (r = 0.969 at 0, 0.970 at +1 QH). The SE4 wind proxy
     is also best at lag 0 to −1 QH (0.895 / 0.896). There is no hour or DST shift.
4. **Park set.** 51 counted parks with 17.01 GW (9 offshore = 15.02 GW, 42 onshore =
   2.00 GW). `excl_uncertain_zone` has 49 parks with 10.66 GW. These match `parks.json`
   and my own TOML parse (`in_scope ≠ false` and `overlap.counted`).
   - taggen and liasjon (`in_scope = false`) are out.
   - Each site group has exactly one counted member. These non-counted members are out:
     baltic-offshore-beta, neptunus, skane-havsvindpark, triton, blekinge-offshore-2024,
     bostorp-2025, kronoback and stora-moshult-2015.
   - mortorp, simmarp, skogle and trollestorp are now in, with production rows.
   - TOML nameplates equal the production-run nameplates for all 61 parks. Every TOML says
     `bidding_zone = "SE4"`.
5. **Sampling.** Nested permutations give uniform m-subsets at every pct. My independent
   subsets reproduce the distributions (mean, median, p95) within Monte Carlo error, so the
   p5–p95 band is a valid per-pct description of "which parks". The band is not a joint band
   across pct, and nothing claims it is. The expected GW at pct equals pct × total GW
   (4.27 vs 4.25 GW at 25 %).
6. **Extrapolation statistics.** I reproduced both: added > 2.5 GW in 73.9 % of QHs and
   proxy + added > 2.5 GW in 78.7 % (cautious, 100 %); 88.0 % and 89.8 % (central, 100 %).
7. **In-sample sanity check of the rule.** I moved low-wind QHs (proxy < 500 MW) to 2.4 GW
   with the rule. That predicts 64–72 % still expensive (β 0.0285 / 0.020). The QHs actually
   observed at ≥ 2.25 GW are 36 % expensive. Those QHs are confounded by very high DE wind,
   but the comparison shows that the rule is not more optimistic than the raw co-movement
   inside the observed range.
8. **Floor at SE3.** The floor cannot affect "share of expensive QH removed", because the
   share is decided at spread ≤ 10. For the mean price, holding SE3 fixed is conservative:
   step 5 found that SE3 also falls by about €0.035/MWh per MW. In reality SE4 could go below
   SE3 when it is in surplus, but that would not change the share metric.

## Findings

### High

**H1. Almost all of the effect comes from 7 government-refused offshore parks, and the page
does not say so.** Of the 17.0 GW, 14.1 GW is 7 offshore parks refused by the government
(Nov 2024 etc.). The 34 municipal vetoes total 2.48 GW. These are the share of expensive QHs
removed if each group alone were 100 % built:

| subset | parks | GW | cautious (low, cap) | low, 0.020 | central, 0.0285 |
|---|---|---|---|---|---|
| municipal vetoes only | 34 | 2.48 | 9.2 % | 11.4 % | 18.8 % |
| all onshore | 42 | 2.00 | 6.4 % | 7.3 % | 12.7 % |
| government refusals only | 7 | 14.12 | 24.6 % | 73.3 % | 82.1 % |
| all offshore | 9 | 15.02 | 24.7 % | 74.4 % | 82.5 % |

The count-based slider ("hälften av parkerna") mixes these two groups. A reader who came for
"kommunalt veto" (the lede names kommuner first) will attribute the headline to the
municipalities. That is misleading by omission. **Fix:** add one sentence and number to S3
or the hero, for example: "Det mesta kommer från de havsparker som regeringen sa nej till.
Bara kommunernas nej: ungefär 10 %." The sim could add a `by_refuser` variant cheaply. This
is the same machinery with a park filter.

**H2. "Kontroll" on the page is not a control.** `binary` with `headroom_alt_to_10_mw =
(spread − 10)/0.028477` is algebraically the same rule as β = 0.0285 (|diff| ≤ 0.0005). The
README says so. The page (`cross_check`, S6) presents its near-equal result as a check, so a
reader takes the agreement as validation. **Fix:** drop it, or relabel it ("samma regel
uttryckt som en tröskel, så siffrorna ska vara lika"). The only structural alternative,
`binary_step5`, was rejected.

### Medium

**M1. The page shows the smaller extrapolation statistic.** `reactive_beyond` and
`hero_nocap` use `share_qh_beyond_observed` (the added MW alone above 2.5 GW). β was fitted
on total SE4 wind, so `share_qh_total_beyond_observed` is the relevant one. The 7c review
requested this, and the export already carries it.
- At the default state (low, excl, 50 %) the page says **37 %**; the relevant figure is
  **52 %**.
- At 25 % it says 10 % instead of 26 %.

**Fix:** switch both strings to the total statistic, with wording like "I X % av kvartarna
hade SE4 haft mer vind än vi har sett effekten av".

**M2. The cap is a judgement value, but the page calls it "the largest we have measured".**
2500 MW is roughly the proxy's p99 (2432 MW). The proxy max is 3159 MW. The cautious result
at 100 % moves with the cap level:

| cap level | share removed |
|---|---|
| 2000 MW | 15.9 % |
| 2432 MW (p99) | 22.5 % |
| 2500 MW | 23.3 % |
| 3159 MW (max) | 32.4 % |

`hero_cap` says "om effekten slutar vid den största vindmängd vi har kunnat mäta". That is
not literally true, and the headline is sensitive to this choice. **Fix:** say "nära den
största vindmängd vi har sett (cirka 2,5 GW)", and add this sensitivity to Så räknade vi.

**M3. At low pct the mean is far above the typical draw.** At 10 % (central) the mean is
16 % but the median is 4–5 %: in most draws no big offshore park is built. At 25 % and 50 %,
mean ≈ median (central 42 vs 43 %; cautious at 50 %: 18.6 vs 20 %), so the 50 % headline is
fine. The slider's big number at 5–20 % is not. **Fix:** show the median as the big number,
or add "i hälften av urvalen under X". At minimum, keep the headline at pct ≥ 25.

**M4. With K = 500 the band is noisy.**
- In 20 batches of K = 500 independent draws, the mean share removed varied by
  ±1.5–2 points: central 25 % ranged 39.9–43.3 %; central 10 % ranged 15.2–19.4 %.
- The cautious-cap p5 at 50 % ranged **6.9–11.6 %**, and 10.7 % with 2000 draws. The tool's
  6.0 % is a low-tail sample. With `pct5` rounding, the page shows "5 %–25 %" where "10 %–25 %"
  is the better estimate.

**Fix:** raise K to 2000. Runtime would be about 4× (~11 min), and the pct file size would
not change. Otherwise, state the noise level. The README now states the noise level.

**M5. The uncertain-zone label for Stora Middelgrund is stale.** Its reviewed TOML cites
Vattenfall's 2023 export-cable consultation: SvK gave a connection at Kårarp (Laholm, SE4)
on 2023-04-05. The code comment and the README still gave the old 2020 MKB / Ringhals
rationale, which I have fixed in the README. The page still calls it "osäkert om de hade
anslutits i SE4". Including it in the cautious variant changes the result by < 1 point
(100 %: 23.6 vs 23.3 %; 50 %: 19.5 vs 19.0 %), so keeping it excluded is a harmless
conservative choice. **Fix (lead decision):** either drop it from `UNCERTAIN_ZONE`, or keep
it and reword the toggle: "Aurora (osäker anslutning) och Stora Middelgrund (anslutning
beviljad 2023 men aldrig prövad)".

### Low

- **L1. The README was stale. This is fixed in the generator (`write_readme`) and re-run.**
  - It said "Not yet reviewed".
  - The caveat "Provisional inputs ... until step 2b and step 4 are final" contradicted the
    status line.
  - Method step 1 did not mention `in_scope`.
  - It gave the old uncertain-zone rationale.
  - It claimed that the added-alone extrapolation share "for most pct above ~10 % is the
    majority of QHs". That is false. At cautious 25 % it is 10 %. Added-alone passes 50 %
    only above about 39 % (central) or 63 % (cautious).
  - New caveats: K noise, the cap level, and the p5–p95 band covering park choice only.
- **L2. Shared grid connection.** Aurora (5.5 GW) and Södra Victoria (2.0 GW) both name SvK
  Vackamo, between Emmaboda and Nybro, as their connection point. SvK reserved it for Södra
  Victoria. 7.5 GW at one node would not have been connected in full. This is covered only
  by the general objection 7 ("nätet hade klarat det").
- **L3. The run-log check lines come out in a different order on each run** (polars
  `group_by`), so identical runs produce README diffs. This is cosmetic.
- **L4. The period is 63 of 92 Q4 days.** 1–11 Oct is still unfetched (an open item from
  step 5). The page derives its dates from the data, so it is accurate. A finer point: the
  Q4 framing ("i höstas") covers 12 Oct to 14 Dec only.
- **L5. Scale.** Central at 100 % adds 8.3 GW on average to a zone with about 2.7 GW
  consumption. This is far outside anything a co-movement slope can speak to. The capped
  rule is the only number that does not rest on that, so it should remain the headline.

## What the site's headline should say

Keep the capped cautious figure at 50 % as the hero number, with the range and the
attribution next to it:

> Om hälften av de stoppade parkerna hade byggts, hade ungefär **var femte** dyr kvart i SE4
> (cirka 20 %; 10–25 % beroende på vilka parker) inte varit dyr, räknat med den lägre
> skattningen och bara upp till den vindmängd vi har sett effekten av (cirka 2,5 GW). Om
> sambandet håller även för mer vind: ungefär en tredjedel (35 %). Det mesta kommer från de
> havsparker som regeringen sa nej till. Kommunernas nej ensamt: knappt 10 %.

- Do not lead with the central 84 % at 100 %. It rests on ~90 % of QHs being beyond the
  observed range.
- Show the mean price as €211 → about €190 (cautious, 50 %) and €185 (cautious, 100 %).
  That is the honest scale.

## Changes made by the reviewer

- `tools/simulate-parks-built/simulate_parks_built.py`: changed README template text and the
  `UNCERTAIN_ZONE` comment only. No logic changed.
- Re-ran the sim (170 s). `summary.csv` and `site.json` are byte-identical to before; only
  `data/sim/README.md` changed.
- Re-ran `export-site-data --final` (0 warnings) and `npm run build && npm test` (all pass).
  `site/data/manifest.json` changed only in `git_head` and the committed flags.
- Not committed.
