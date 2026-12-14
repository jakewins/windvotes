# Review 12 — household November bill (adversarial)

Reviewer agent, 2026-12-14, on commit 9a01c0e. Verdict: the arithmetic, the counterfactual and
the statistic are right and reproducible. The fixes are copy and guardrail fixes plus one wrong
sensitivity input; none changes a page number.

## What I verified

- **Reproducibility.** `household-bill --no-fetch` reproduces `load.pqt`, `bill_draws.pqt`,
  `bill.csv`, `sensitivity.csv` and `site.json` byte for byte. In the README only the runtime in
  "Last run" differs. `export-site-data --final` gives 0 warnings. `npm run build && npm test`
  passes. The manifest diff is only git_head and committed flags.
- **Actual bill, recomputed independently** from `data/market/prices.pqt` and `load.pqt`:
  - The Europe/Stockholm month is 2026-10-31 23:00Z to 2026-11-30 22:45Z: 2 880 QH, all at
    900 s spacing, no null prices, no missing load.
  - 1 509.52 kWh. Load-weighted price 239.535 €/MWh, plain mean 238.158 €/MWh.
  - Cost (Σ l·p/1000 × 11.10174 + kWh × 0.07) × 1.25 = **5 149.83 kr**, the same as the tool.
  - Taking the UTC month by mistake would give 5 148.04 kr, so the boundary matters little
    here, but the tool gets it right.
- **Bill per draw, then the median.** For page and capped at pct 0/25/50/100, I recomputed the
  cost from `bill_draws.pqt`'s Σ load×price per draw and took the median. The results match
  `bill.csv` exactly (4 768.02 / 4 512.96 / 4 293.77; capped 4 907.36 / 4 841.95 / 4 799.04).
  The code computes Σ w·price_new per draw in `draws()`, then the cost, then
  `np.median(cost)`. It does not compute median price × load.
- **Re-drawn sim matches `data/sim/summary.pqt`** (max diff 0). pct 0 is exact and every draw
  is monotone; the tool checks both and I re-ran it.
- **Other costs.** 1 509.5 × (0.36 + 0.2584) × 1.25 + (668 + 39.2) × 1.25 = 2 050.86 kr. The
  incl-VAT sources (E.ON 835 kr and 32.30 öre; Tibber 49 kr) are de-VATed once in params and
  re-VATed once. The energy tax is excl. VAT and gets VAT. Nothing is counted twice.
- **EUR/SEK.** The live Riksbank SWEA API gives SEKEURPMI 2026-11 average 11.10174 over 21
  observations. Matches.
- **Energy tax.** Skatteverket (2025-12-11): "Från den 1 januari 2026 sänks skatten på el från
  43,9 öre per kilowattimme till 36,0 öre". This is the excl. VAT rate. The 9.6 öre deduction
  applies only to northern kommuner. Correct.
- **Energimyndigheten** (PxWeb API; the server omits its intermediate certificate, so I
  fetched GlobalSign's CA from the AIA URL rather than disable verification):
  - EN0102_13 "Enbart Berg/jord/sjöv.pump": El inkl. 3521, exkl. 2217 GWh. Confirmed.
  - EN0102_6 2024: 243.4 thousand houses. Confirmed.
  - EN0102_5: 5 654 kWh for 2022–2024, all three years the same value (a model estimate).
  - The series is the right one. It is electricity incl. household electricity for houses
    whose **only** heating is a ground/rock/lake heat pump. The "i kombination" category is
    separate (wood stove etc.).
- **Ruhnau et al. 2019** (read at pmc.ncbi.nlm.nih.gov). All quoted formulas and values are
  confirmed: COP regressions, sinks, 50 °C hot water, 5 K ground offset at soil level
  1.00–2.89 m, 0.85 correction, ~15 °C threshold, ~20 % water heating.
- **Vattenfall.** "fast spotpåslag 7,00 öre/kWh (8,75 öre inklusive moms)" is confirmed, but
  see L3.
- **E.ON via elpris24.** 835 kr/month and 32,30 öre/kWh for a 20 A villa, "Priser 2026
  inklusive moms, utan energiskatt", from 1 Oct 2026. Confirmed on the secondary site.
- **Towns and weights.** The SCB kommun codes are correct (0780 Växjö, 0880 Kalmar, 1080
  Karlskrona, 1280 Malmö, 1281 Lund, 1283 Helsingborg, 1290 Kristianstad, 1380 Halmstad).
  The populations are plausible.
- **Load plausibility.**
  - November is 1 510 kWh, about 10 % of 14 466. The daily load runs from 33 kWh (9 °C)
    to 69 kWh (−1 °C).
  - The calibrated SPF is 3.46, plausible for Swedish GSHP.
  - Load and price have almost no correlation (r = 0.066). That explains why the
    load-weighted price is only 1.3 €/MWh above the plain mean.
- **Site.** The bill line is prerendered at 50 % (no-JS). It follows {P}, which client-smoke
  checks. The 2 GW caveat (`hero_assume`) is the paragraph directly under the bill line. The
  method paragraph covers the exclusions, fixed price, månadspris and the whole bill. The
  saving uses rounded values: at most 5.1 kr from the unrounded saving, within kr_step.

## Findings

### Medium

- **M1 (fixed). The hero line said "om parkerna hade byggts" at every slider position.**
  - At 25 % this reads as "if the parks had been built", i.e. all of them.
  - Now it reads "om [[sim#pct/{P}|pctpt]] av parkerna hade byggts".
- **M2 (fixed). "Novemberräkningen … 5 150 kr … Det är elkostnaden med moms".** A reader whose
  real November bill was ~7 200 kr would not know that grid and energy tax are left out
  ("elkostnad" commonly includes energy tax).
  - Now: "Det är elpriset och elhandlarens påslag med moms, utan elnät och energiskatt, för
    den som har kvartspris." `hero_bill` is still in `_todo_proofread`.
- **M3 (judgement, not changed). The national annual figure overstates SE4.**
  - EM-14 by län ÷ EN0102_11 house counts (all heating systems, excl. hushållsel): Skåne
    13.3 MWh/house vs Riket 14.2 (−6 %); Blekinge 9.9, Halland 11.5; Kronoberg 14.8 and
    Kalmar 15.7 are higher.
  - An SE4 GSHP villa probably uses ~13 500–14 000 kWh, not 14 466. The level is ~3–5 % high.
    The % change is unaffected.
  - The 12 000 sensitivity is a generous lower bound. I noted this in the README.
  - Recommendation: keep the national figure (sourced, and the page says "i södra Sverige är
    det troligen något mindre"). Optionally scale the heat part by Skåne/Riket (−6 %).
- **M4 (judgement). The ground-source temperature is too warm in autumn.**
  - ERA5 soil at 1–2.5 m is 13.5 °C on 1 Nov and 10 °C on 30 Nov, so the source is 8.5→5 °C.
    A real borehole brine is ~0–5 °C, so November COPs of 4–5 are optimistic. The paper's
    method has the same bias.
  - Calibration fixes the annual kWh, so the effect is only on the November share. That share
    is probably slightly understated: the model gives 9.0 %, SCB's range is 8.3–10.2 %.
  - Recommendation: accept. Mention it if anyone questions the 1 510 kWh. A source fixed at
    ~0–2 °C would raise November by a few %.

### Low

- **L1 (fixed). The "GSHP in combination" sensitivity used the 2023 house count** (234.9 k)
  with 2024 GWh. Correct (2024): 237.7 k, so 15 587 kWh, not 15 770. Fixed in params.toml, the
  README source table and research/12. Re-run: November 1 641 kWh, 5 591 → 4 898 kr (−12.4 %).
- **L2 (fixed). The check-numbers kr guard was looser than it looked.**
  - `(^|\s)kr[\s.]` missed "kr:", "kr,", "kr)" at the end of a phrase, and "krona/kronan".
  - New: `(^|[^\p{L}\p{N}])kr(?![\p{L}])`, plus `\d\s*kr(?!\p{L})` and
    `\bkron(a|an|or|orna)\b`.
  - Mutation-tested by injecting into the built page: "500 kr,", "500kr.", "(500 kr)",
    "i kronan", "i kr:" and "SEK 5" are all caught; the old guard missed "kr:" and "kronan".
  - The whitelist `krRe` still allows kr only right after a `household#…_kr|eur_sek` span.
- **L3 (documented).**
  - Vattenfall's 7.00 öre is for its *månadspris* product. Vattenfall adds a profile cost,
    an elcertifikat fee and an annual fee, so the all-in markup is higher.
  - The supplier fee (Tibber 49 kr) comes from a different supplier than the markup.
  - Both affect only the level and the whole-bill line, not the kr saving. README note added.
- **L4.** No household-electricity seasonality (lighting). November household 439 kWh is
  probably ~10–15 % low. That is ~50 kWh, ~1 % of the bill level. Accept.
- **L5.** The README says "Deterministic", but its "Last run" line has the date and runtime.
  Cosmetic.
- **L6. Raw inputs are not committed** (`data/raw/` is gitignored): the 2024 and 2026 ERA5
  temperatures, SCB and Riksbank.
  - The study-period ERA5 is ERA5T (preliminary) and can be revised, so a fresh fetch may not
    reproduce `load.pqt` bit for bit.
  - Recommendation: commit the population-weighted hourly temperature for 2024 and the study
    period (a small parquet) next to `load.pqt`.
- **L7.** "elnätsavgiften (E.ON i Skåne)": many SE4 villas are on other networks (Kraftringen,
  Öresundskraft, Ellevio etc.). Wording is OK as an example. E.ON prices still need the human
  check (eon.se).
- **L8.** The ~25 lines copied from `simulate_parks_built.main()` (`sim_inputs`) are guarded by
  the exact summary.pqt check, so drift would stop the tool. Accept; a shared helper in sim
  would be cleaner.

## Needs a human browser check

- eon.se: E.ON Energidistribution Syd 20 A, from 1 Oct 2026, 835 kr/mån and 32,30 öre/kWh
  incl. VAT.
- boio.se Tibber figures (secondary), hurbra.se, elnatskollen.
- Öresundskraft 2.55 öre and the SCB typkund page. Not re-fetched; they are sensitivity and
  context only.

## Results after the fixes (unchanged headline)

| built | electricity cost incl. VAT (p50) | saving | whole bill | capped 2.0 GW |
|---|---|---|---|---|
| actual | 5 150 kr | – | 7 200 kr | 5 150 kr |
| 25 % | 4 770 kr | 380 kr (−7.4 %) | 6 820 kr | 4 910 kr |
| 50 % | 4 510 kr | 640 kr (−12.4 %) | 6 560 kr | 4 840 kr |
| 100 % | 4 290 kr | 860 kr (−16.6 %) | 6 340 kr | 4 800 kr |

November 2026: 1 510 kWh.
