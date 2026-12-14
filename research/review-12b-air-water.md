# Review 12b — air-to-water heat pump as central (adversarial)

Reviewer agent, 2026-12-14. Reviewed commit bbc7a4a ("Switch household model to air-to-water
heat pump (step 12b, unreviewed)"). Read: JOURNAL.md (last entries), `git show --stat`,
research/12-household-bill.md (12b), research/review-12-household-bill.md,
data/household/params.toml and README.md, tools/household-bill/household_bill.py,
tools/export-site-data, site/src/strings/sv.json. Energimyndigheten PxWeb was read with
GlobalSign's intermediate CA added to a CA bundle; TLS verification was on throughout.

## Verdict

The author's calibration route (heat from the ground-source statistic, electricity through the
air-source COP) is sound in structure. The house it describes is not "en villa", though. It is
the average **ground-source** house, which is 19 % larger than the average småhus. This was
the main level error, and it inflated the kr. I fixed it by scaling the heat to the average
småhus area. The central November bill falls from 6 444 to 5 680 kr (actual) and from 5 645
to 4 978 kr at 50 %. The % effect is unchanged (−12.4 %).

## Findings

### High

- **H1 (fixed). The model house was the average ground-source house, 186.5 m², not an
  average villa.**
  - EN0102_12 has heated area (incl. biarea) by heating type. Divided by the EN0102_6 house
    counts for 2024:

    | category | m² per house |
    |---|---|
    | all småhus | 157.3 (321.0 Mm² / 2040.8 k) |
    | Enbart Berg/jord/sjöv.pump | 186.5 (45.4 / 243.4) |
    | Berg/jord/sjöv.pump i kombination | 192.7 |
    | Enbart elvärme (v), where air-to-water houses are counted | 148.7 |
    | Enbart fjärrvärme | 145.9 |

  - 186.5 m² matches the author's derived 9 109 / 49.
  - The page says "en villa med luft/vattenvärmepump". Borrowing the heat demand of the
    largest heating category, for a pump type whose own category has smaller houses, is the
    first thing a hostile reader would attack.
  - Fix: `floor_area_m2` (157.3, model villa) and `[model.calibration] floor_area_m2` (186.5).
    The calibrated heat coefficients are multiplied by 157.3 / 186.5 = 0.8434, so heat per m²
    comes from the ground-source houses. The calibration identity check still runs on the
    unscaled coefficients and still reproduces 14 466 kWh.
  - Result: heat 26.6 MWh/yr, air-to-water 14 194 kWh/yr incl. hushållsel, November 2026
    1 666 kWh (was 1 893).
  - **Convergence check.** The independent direct statistic for the category that holds
    air-to-water houses ("Enbart elvärme (v)", 148.7 m²) gives 14 437 kWh/yr and 1 702 kWh in
    November. That category also holds about 17 % boiler-only houses (SPF 1), which push it
    up. Two unrelated routes now agree within 2 %. Before the fix they differed by 10 %.

### Medium

- **M1 (documented). The heat level is still high, and the ground-source SPF behind it is
  probably optimistic. Through the ratio route this does not reach the kWh.**
  - Model heat: 169 kWh/m² (26.6 MWh at 157 m²).
  - District-heated houses: 3887 GWh / 233.0 k = 16.7 MWh, 114 kWh/m² [EM-13, EM-12].
  - VVS Företagen, "genomsnittshuset": 18 000 kWh.
  - VVS Företagen's own ground-source sheet (new source SBUF-BV): a 150 m² villa with
    20 000 kWh heat and hot water, met by 5 500 kWh heat pump + 1 500 kWh spetsvärme, a
    system SPF of 2.9 (price level 2011). The same sheet quotes Energimyndigheten's bergvärme
    tests at 2.1–3.9.
  - So a Swedish ground-source system SPF of about 2.9–3.0 (with elpatron) is better
    supported than the model's 3.46. At 2.9 the ground-source houses' heat would be 26.4 MWh,
    not 31.5.
  - **But** the air-to-water electricity is 9 109 × area scale × (SPF_ground / SPF_air), and
    the heat level cancels. Lowering only the ground-source COP (M4 of review 12) would
    *lower* the air-to-water kWh. Lowering both COPs together, as a Swedish field correction
    would, changes nothing.
  - The heat number (`heat_kwh_year`, 27 000 after rounding) is exported but not shown on the
    page. Keep it off the page.
- **M2 (documented, not changed). The ground/air SPF ratio.**
  - Model: 1.15. Fraunhofer ISE 2025 field: 1.26.
  - The author's "1.27 from Energimyndigheten kWh/m²" (62 vs 49) is **not evidence on the
    pumps**. If the elvärme (v) houses needed the same heat per m² as the ground-source
    houses, their heat pumps would need an SPF above 4 to average 62 kWh/m² alongside the
    17 % boiler houses. So the (v) houses need less heat per m².
  - VVS Företagen's two sheets imply a ratio near 1 (3.0 vs 2.9, both with backup heat).
  - The evidence spans 1.0–1.26. The model's 1.15 sits in the middle. At 1.26 the
    heat-pump kWh would be about 10 % higher (roughly +100 kWh, +350 kr in November).
  - Corrected the README paragraph that said the penalty is "if anything on the low side".

### Low

- **L1 (fixed). "Reproduces step 12 exactly" was not quite true.**
  - The 15 K floor does bind for ground source in warm hours, when the soil is warm: the
    November load moves 1509.5197 → 1509.5164 kWh (0.003 kWh, 0.01 kr).
  - README wording corrected. The new variant `ground_source_186m2_step12` matches the
    author's ground-source row exactly. `house_186m2_step12b` reproduces the author's 12b
    central exactly (1893.4963 kWh, 6443.7626 / 5645.3766 kr).
- **L2 (fixed). The "in combination" sensitivity (15 587 kWh) used houses of 192.7 m²
  without scaling.** It is now a named variant with its own floor area. The sensitivity
  mechanism now accepts any `[sensitivity.<name>]` table, which replaces the hard-coded
  `elvarme_v_direct`.
- **L3. Elpatron.**
  - SBUF's sizing rule says the pump covers 95 % of annual heat (5 % elpatron). The model's
    −6 °C bivalent point gives 99.6 %, plausible for mild SE4 (the 95 % is national).
  - In November 2026 the coldest QH was above −6 °C, so this is zero in the bill. In a cold
    November it would not be.
- **L4. Defrost.**
  - Ruhnau's air regression is fitted to manufacturer data. EN 14511 ratings at +2 °C and
    below are integrated over defrost cycles, so defrost is at least partly in the data, and
    the ×0.85 covers field losses.
  - Air COP check (radiator sink 40 − T, ×0.85): −10 °C → 2.11, 0 °C → 2.79, +10 °C → 3.81,
    hot water at 0 °C → 2.41. These are plausible for a modern inverter unit at a 50 °C flow
    in cold weather. They are a little generous for older on/off units, which would push the
    kWh up a few %.
- **L5. Hushållsel.**
  - The model villa keeps the ground-source houses' 5 357 kWh. The all-småhus figure
    (EN0102_5) is 5 654 kWh.
  - Kept, because changing it would also change the calibration split. The
    `household_5654_kwh` variant gives 1 650 kWh in November (it shifts calibrated heat, not
    just hushållsel). The bill effect is under 1 %.
- **L6. Ruhnau's own when2heat code uses 85 % floor heating and 15 % radiators for
  single-family houses.** Radiators-only is the right choice for a Swedish retrofit villa and
  is the conservative one (more kWh). The floor-heating variant is −8 % in November.

## Verified

- **15 K floor.** when2heat `scripts/cop.py`: `delta_t = delta_t.clip(lower=15)` before the
  polynomial. The tool does the same, then applies 0.85.
- **Classification.** EN0102_12, EN0102_6, EN0102_9 (2024 and 2022: el (v) 62/63, berg
  49/49, fjv 119/119; the 2022 error margins el (v) ±11, berg ±5) and EN0102_13 were read
  live.
  - The table names and the comment "Luft-luft i kombination egen kategori första gången
    2022" are confirmed. No air-to-water category exists in any table.
  - The 2022 quality declaration (kvalitetsdeklaration 2022 v2) does not restate the
    air-to-water → elvärme (v) rule.
  - The 2016 report quote could not be re-checked against a newer report, so it **needs a
    human check** in a post-2016 "Energistatistik för småhus" report or the SCB/Energimyndigheten
    FAQ.
- **Pump swaps keep the heat fixed.** In every pump-swap row the heat equals central's.
- **Tool checks pass:** summary.pqt match (0.0e+00, both rules), pct 0 exact, monotone,
  Riksbank FX.
- **Reproducibility.** `household-bill --no-fetch` on bbc7a4a: byte-identical except the
  README runtime line (cosmetic, review 12 L5). After the fixes, two consecutive runs are
  byte-identical (md5 of bill.csv, bill_draws.pqt, load.pqt, sensitivity.csv, site.json).
- **Site.** `export-site-data --final`: 0 warnings. `npm run build && npm test`: ok (511
  spans, 2 new: `household#floor_area_m2`, `household#calibration_floor_area_m2`), no-js ok,
  client-smoke ok. The hero line says "villa med luft/vattenvärmepump". The method paragraph
  now says the ground-source houses are larger than average (186 vs 157 m²) and that the heat
  is scaled to an average-sized house.

## Changed

- `data/household/params.toml`: `floor_area_m2` (model and calibration). The 15 587 variant
  became `[sensitivity.ground_source_in_combination]` (192.7 m²). `elvarme_v_direct` has its
  own 148.7 m². New variants: `house_186m2_step12b` and `ground_source_186m2_step12`.
- `tools/household-bill/household_bill.py`: area scaling in `calibrate()`, the identity check
  on unscaled coefficients, generic named variants, the floor area in sensitivity.csv /
  site.json / README.
- `tools/export-site-data`: exports `floor_area_m2` and `calibration_floor_area_m2`.
- `site/src/strings/sv.json`: one sentence in `method` on the house size (still in
  `_todo_proofread`).
- `data/household/README.md`: method steps, the ratio paragraph, the floor-effect wording,
  sources EM-12 and SBUF-BV, status.
- research/12: a note at the top of 12b.

## Results after the review (page model, median over 2000 draws, November 2026, 1 666 kWh)

| built | electricity cost (incl. VAT) | saving | whole bill | capped 2.0 GW |
|---|---|---|---|---|
| actual | 5 680 kr | — | 7 852 kr | 5 680 kr |
| 25 % | 5 259 kr | 421 kr (−7.4 %) | 7 431 kr | 5 413 kr |
| 50 % | 4 978 kr | 702 kr (−12.4 %) | 7 150 kr | 5 341 kr |
| 100 % | 4 735 kr | 945 kr (−16.6 %) | 6 907 kr | 5 293 kr |

Page (rounded to 10): 5 680 → 4 980 kr (700 kr less) at 50 %. Whole bill 7 850 → 7 150 kr.

## Calibration routes compared (November 2026 kWh; cost at 0 % → 50 %)

| route | basis | kWh/yr | Nov kWh | kr |
|---|---|---|---|---|
| A. author 12b | ground-source heat at 186.5 m² × air COP | 15 834 | 1 893 | 6 444 → 5 645 |
| **B. central now** | A scaled to the average småhus, 157.3 m² | 14 194 | 1 666 | 5 680 → 4 978 |
| C. direct "Enbart elvärme (v)" | the air-to-water category, 148.7 m², incl. boiler houses | 14 437 | 1 702 | 5 801 → 5 084 |
| D. ground source "i kombination", scaled | 15 587 kWh at 192.7 m² → 157.3 | 14 962 | 1 772 | 6 038 → 5 291 |
| E. 12 000 kWh assumption | a milder SE4 house | 11 802 | 1 334 | 4 566 → 4 005 |
| F. ratio 1.26 (Fraunhofer) instead of 1.15 | not run; estimate | ~15 000 | ~1 770 | ~6 030 → ~5 280 |

**Why B is central.** It keeps the sourced ground-source statistic and the model structure. It
changes only the house size, from a sourced table, to the neutral "average villa". It agrees
with C, the one direct statistic that contains air-to-water houses, to 2 %.

C alone would be a weaker central, because 17 % of its houses are boiler-only. B is the lower
of the two, and the gap is small. It is also not the lowest defensible level: E and an SE4
scaling (review 12 M3, about −3 to −6 %) are lower.

## Open / needs a human

- A post-2016 Energimyndigheten statement that air-to-water pumps are classed as "Enbart
  elvärme (v)" (browser check of a newer "Energistatistik för småhus" report, or the FAQ).
- SE4 scaling (review 12 M3) is still with the user. It would take another ~3–6 % off the
  level.
- E.ON grid prices still need the browser check (from review 12).
- Proofread the `method` sentence about house size.
