# 7b — The minimal argument path

Agent: 7b-argument, 2026-12-13. Written from the plan in TASK.md and the indicative facts in
JOURNAL.md. No data products exist yet, so every number is a placeholder.

## 1. The claim

- **SV:** Om fler av de vindkraftsparker som stoppades i SE4 hade fått byggas, hade SE4 oftare
  fått samma elpris som SE3, och färre kvartar hade blivit dyra.
- **EN:** Had more of the refused wind parks in SE4 been approved and built, SE4 would more often
  have had the SE3 price, and fewer quarter-hours would have been expensive.

The claim is "one way", not "the only way". It is about *the gap to SE3*, not about the price level.

## 2. The chain (6 steps)

Each step adds one idea. The reader can stop after any step and still have learned something true.

### Step 1 — SE4 is often more expensive than its neighbour SE3
- **Evidence:** a strip of all Q4 2026 QHs coloured by `price_se4 - price_se3`, plus one number:
  {pct_expensive_qh} of QHs had a gap > 10 €/MWh. Source: `data/market/*`.
- **Objection:** "Elen är dyr överallt, det är gasen/Europa." **Answer:** SE3 is next door and
  is affected by the same gas price, yet it was cheaper in these QHs. The gap is a local problem.
- **Prior knowledge:** that Sweden has price areas. Avoid it with a small map of SE3/SE4 and
  one line ("Sverige är delat i fyra elområden; du bor i SE4").

### Step 2 — In those QHs, SE4 pays the continental price because it imports
- **Evidence:** one concrete day, {example_day} (candidate 2026-12-12). Four price lines:
  SE4 lies on top of DK2/DE (~{price_se4} €/MWh) and SE3 is far below (~{price_se3}). Next to
  it, a map frame with the SE3→SE4 link marked "full" and SE4 importing {import_gw} GW from the
  south. Source: `data/market/*` (prices, flows).
- **Objection:** "Bygg fler ledningar i stället." **Answer:** That also works, and we say
  so. This page looks at a different lever that was available and was turned down.
- **Prior knowledge:** marginal pricing and coupling. Avoid the terms. Analogy: *"När vägen
  från norr är full får SE4 köpa resten söderifrån, och då gäller priset där."* Use SVT's
  phrase "full kabel".

### Step 3 — When SE4 had a little more of its own power, the price fell back to SE3
- **Evidence:** a scatter or paired bars showing real QHs where SE4 imported less and its
  price equalled SE3. Add one number: on {example_day}, about {X_GW} GW more SE4 production
  would have been enough (`headroom_mw`). Source: `data/market/*`.
- **Objection:** "Hur vet ni att {X_GW} räcker?" **Answer:** It is an estimate from the flows
  and the link capacities, and it is our weakest link. We show what happens if it is 30 %
  off (see guardrails).
- **Prior knowledge:** none beyond step 2. Don't say "headroom" or "flow-based". Use
  "hur mycket mer el SE4 hade behövt".

### Step 4 — That much wind was proposed in SE4 and refused
- **Evidence:** a map plus one count: {N_parks} parks, {N_turbines} turbines, {X_refused_GW} GW
  refused since 2014. This splits into municipal veto ({N_veto_turbines} turbines) and the
  government's offshore refusals off Skåne in Nov 2024 ({X_offshore_GW} GW). Each dot links to
  its source. Source: `data/wind-parks/*.toml`.
- **Objection:** "Det fanns goda skäl: försvaret, landskapet, närboende." **Answer:** Maybe,
  and we don't judge the reasons. This page shows one cost of those decisions that was not
  on the table when they were made.
- **Prior knowledge:** none. Put the size comparison on the page: {X_refused_GW} GW refused vs
  {X_GW} GW needed.

### Step 5 — With this autumn's actual wind, those parks would have produced at the right times
- **Evidence:** the same day as step 2. One bar for "behövdes" ({X_GW}) and stacked bars for
  what the refused parks would have produced each hour with that day's modelled wind at their
  locations. Source: `data/weather/*.pqt` → `data/vetoed-production.pqt`.
- **Objection:** "Det blåser inte när det är kallt och dyrt." **Answer:** That is why we don't
  use averages. We use the wind at each park's location for every quarter-hour of Q4 2026, and
  a quarter-hour only counts if the modelled wind was there.
- **Prior knowledge:** that wind varies. Avoid capacity factor and power curves.

### Step 6 — The slider: how many expensive QHs would have disappeared?
- **Evidence:** "% av de stoppade parkerna som byggts" → reactive sentence, a big number with
  a min–max band, and the QH strip from step 1 recoloured. Source: `data/sim/pct_*.pqt`.
- **Objection:** "Ni har valt parkerna som passar." **Answer:** The parks are random. Each
  % point is many random draws, and we show the worst and best draw.
- **Prior knowledge:** none. Call the Monte Carlo "vi provade {K} slumpade kombinationer".

## 3. Cut from the main path

These are true but not needed. They go in "Invändningar" or "Så räknade vi".

- Merit order, marginal pricing, gas as price-setter, the whole "why is DE expensive" topic.
- Flow-based market coupling, ATC, JAO domains, and how `headroom_mw` is computed.
- LT/PL prices and the per-border flows apart from the one summary map frame.
- Grid reinforcement (SE3→SE4 lines), nuclear (Barsebäck, Ringhals), solar, batteries, demand
  flexibility. Mention them once in Invändningar as "other ways".
- Translating the result into SEK per household or per bill. Bills include network fees, tax
  and fixed contracts, so this invites easy rebuttal.
- Power curves, hub-height shear, losses, capacity factors, weather model choice.
- The onshore/offshore split in the slider (it can be a secondary toggle) and the
  threshold sensitivity (collapsed "Ändra antaganden").
- Partial decoupling (v2), the effect on SE3 and DE prices, re-routed flows.
- Unconfirmed projects (Neptunus), withdrawn-before-veto projects, the 2014–2020 history.
- Who voted how in each kommun. Describe decisions, not motives.

## 4. The aha moment

The flip comes from **step 6 seen through step 5**. The reader has already seen, on one real
day, that the refused parks' bar is taller than the "behövdes" bar. The slider then shows that
this was not a one-day fluke: dragging it turns red quarter-hours grey across the whole autumn.

**Predict-then-reveal, asked just before the slider:**
> *Gissa: om hälften av de stoppade parkerna hade byggts, hur stor andel av de dyra kvartarna
> i SE4 hade försvunnit?* [drag: 0–100 %]

After the reveal, mark the reader's guess on the result: "Du gissade {guess} %. Modellen säger
{pct_removed_at_50_lo}–{pct_removed_at_50_hi} %." The guess is stored locally only.

## 5. Honesty guardrails

**Do not claim:**
1. That SE4 would have been cheaper than SE3, or that "electricity would be cheap". The model's
   best case for any QH is the SE3 price. Say "samma pris som SE3", never "X % billigare el".
2. That this *would* have happened in 2026. Parks approved in 2021–2024 would mostly not be
   running yet. Always say "som om de vore byggda" / "med höstens väder och marknad".
3. Exact numbers. The model is a binary on/off coupling step. It ignores that extra SE4 wind
   would also lower DK2/DE, re-route flows and perhaps raise SE3 slightly. Round to 5 %
   steps and show ranges.
4. Bill savings in SEK, or that a given kommun "cost" households X kr.
5. That the vetoes were wrong. We show one consequence, not a verdict.
6. Measured production. The weather is model data, and the page has to say so.

**Phrasing that survives a ±30 % headroom error:**
- The pipeline should compute the headline with `headroom_mw × 1.3` (pessimistic) as well as
  ×1.0 and ×0.7. Quote the **pessimistic** value as a floor: *"minst {pct_removed_pess} % av
  de dyra kvartarna"*. Show the ×1.0 value as the slider's central line and the rest as a band.
- The qualitative claim is "fewer expensive QHs". It only needs the 100 % pessimistic result
  to be clearly > 0, so check that before publishing.
- Pick {example_day} so that the refused parks' output beats `headroom_mw × 1.3` in most
  daytime QHs, or show it with the band visible. Do not cherry-pick silently: say in Så
  räknade vi why that day was chosen, and offer a date picker.
- Lead with ratios of easy-to-check sizes: "{X_refused_GW} GW stoppades; ungefär {X_GW} GW
  hade behövts". A 30 % error in the second number does not change the story when the first
  is several times larger.

## 6. Draft on-page copy (Swedish)

**Steg 1 — Dyrare än grannen**
> I höstas var elen i SE4 mer än 10 €/MWh dyrare än i SE3 under {pct_expensive_qh} av alla
> kvartar. Både SE3 och SE4 påverkas av samma gaspris i Europa. Skillnaden mellan dem
> uppstår alltså här, i södra Sverige.

**Steg 2 — En vanlig dag: {example_day}**
> Den här dagen kostade elen i SE4 ungefär {price_se4} €/MWh, alltså samma pris som i Danmark
> och Tyskland. I SE3 kostade den {price_se3}. Kabeln norrifrån var full, så SE4 fick köpa
> resten söderifrån. Då gäller priset där.

**Steg 3 — Lite mer egen el räcker**
> Ibland hade SE4 tillräckligt med egen el, och då föll priset tillbaka till SE3-nivå. Den
> {example_day} hade SE4 behövt ungefär {X_GW} GW till. Det är ungefär {X_GW_vs_park}, t.ex. en
> av de havsparker som stoppades (kontrollera mot data).

**Steg 4 — Den elen fanns på ritbordet**
> Sedan 2014 har {N_turbines} vindkraftverk i SE4 stoppats, totalt cirka {X_refused_GW} GW. De
> flesta av verken stoppades av kommunala veton. Regeringen sa nej till {X_offshore_GW} GW till havs
> utanför Skåne i november 2024, av försvarsskäl. Klicka på en prick för att se källan.

**Steg 5 — Hade det blåst?**
> Vi tog vindmodellens värden för varje stoppad parks plats, kvart för kvart under hösten.
> Den {example_day} hade parkerna producerat {park_gw} GW när det som mest behövdes
> {X_GW} GW. Vinden kommer från en vädermodell, inte från uppmätta verk.

**Steg 6 — Gissa, dra sedan**
> Gissa först: om hälften av de stoppade parkerna hade byggts, hur stor andel av de dyra
> kvartarna hade försvunnit? Dra sedan i reglaget. Vi har provat {K} slumpade kombinationer
> av parker för varje läge.

**Reactive sentence under the slider**
> Om **{pct} %** av de stoppade parkerna hade byggts, hade **{pct_removed_lo}–{pct_removed_hi} %**
> av de dyra kvartarna i SE4 fått SE3-pris i stället. Detta gäller som om parkerna vore byggda,
> med höstens väder och marknad.

**Closing line (the claim)**
> Det finns flera sätt att få ner priserna i SE4. Ett av dem hade varit att säga ja till mer
> av den vindkraft som stoppades.
