# 7a — What makes explainer one-pagers work

Agent: 7a-research, 2026-12-13. URLs marked ✓ returned HTTP 200 on 2026-12-13.
Those marked (403) are bot-blocked (NYT, Bloomberg, Electricity Maps). They are
well-known pieces, but the URLs were not machine-verified.

## Examples

**1. SVT Datajournalistik: "Hur kan elen vara billig i norr och dyr i söder – samtidigt?"**
<https://www.svt.se/datajournalistik/elmarknaden/> (read via fetch, published 2026-12-09). This is our closest neighbour.
- **Explains:** price areas, merit order, and how SE4 imports the German price.
- **Structure:** stepper. It walks through one quarter-hour auction, then three named scenarios ("Kall vintermorgon", "Vindstilla", "Dyr gas i Europa"), then a sandbox ("Nu är det din tur") with a map and knobs for demand, production and links. It ends with a "Så fungerar modellen" section of caveats.
- **Heavy lifting:** the reader changes one area's production on the map and watches the prices diverge or converge.
- **Why it works:** it uses one concrete quarter-hour before generalising. Swedish readers already trust SVT. It says up front that the model is "ett räkneexempel, inte en prognos". It closes on the open question "Vad krävs för att priserna ska närma sig varandra igen?", and our site is an answer to exactly that question.
- **Steal:** link to it as the neutral primer. Reuse its vocabulary ("full kabel", "kapacitetsbrist i elöverföringen"; it avoids "flaskhals"). Copy its caveat-section format.

**2. Nicky Case: The Evolution of Trust.** <https://ncase.me/trust/> ✓
- **Explains:** game theory and the conditions under which trust survives.
- **Structure:** a linear stepper of short "slides". Each slide adds one mechanic.
- **Heavy lifting:** a few sliders on the final sandbox, which arrive only after every concept has been earned.
- **Steal:** hold back the full sandbox until the reader has the concepts it needs. Every step has exactly one new idea. Use a friendly, non-scolding voice.

**3. Nicky Case and Vi Hart: Parable of the Polygons.** <https://ncase.me/polygons/> ✓
- **Explains:** how small individual biases produce segregation.
- **Structure:** scrolly prose with small interactive boards inline.
- **Heavy lifting:** a single "bias %" slider that produces a dramatic system-level outcome.
- **Why it works:** a politically loaded topic carried by neutral shapes, a playful tone, and "you try it" framing. It shows that one threshold slider can carry a whole argument.
- **Steal:** one slider, a visible threshold, and the outcome counted in plain units.

**4. NYT Upshot: You Draw It (family income vs. college).** <https://www.nytimes.com/interactive/2015/05/28/upshot/you-draw-it-how-family-income-affects-childrens-college-chances.html> (403)
- **Structure:** predict, then reveal, then compare with other readers' guesses.
- **Heavy lifting:** the reader draws their guess of the curve before seeing the data.
- **Why it works:** committing to a guess makes the reader invested. The gap between guess and data is the lesson, and the reader finds it rather than being told it.
- **Steal:** before the slider appears, ask "Gissa: hur många av de dyra kvartarna hade försvunnit om hälften av parkerna byggts?"

**5. NYT Upshot: Is it better to rent or buy?** <https://www.nytimes.com/interactive/2014/upshot/buy-rent-calculator.html> (403)
- **Structure:** a single calculator. Every input is a slider with a sensible default, and the output is one headline number.
- **Why it works:** the reader can set the assumptions they distrust, such as interest rate or growth, so they cannot blame the author's choices.
- **Steal:** expose our contested assumptions as secondary knobs: the 10 EUR/MWh threshold, and "% built by 2026". Keep the headline number big and single.

**6. Bartosz Ciechanowski: Mechanical Watch / GPS.** <https://ciechanow.ski/mechanical-watch/> ✓
- **Structure:** a long essay with dozens of small, single-purpose interactive figures.
- **Why it works:** each figure isolates one variable. Text and figure sit side by side, and there is no chrome.
- **Steal:** small multiples of tiny, focused widgets beat one dashboard. Don't copy the length, though, because our audience is impatient.

**7. Bret Victor: Explorable Explanations / Ladder of Abstraction.** <https://worrydream.com/ExplorableExplanations/> ✓
- **Explains:** the theory behind "reactive documents".
- **Heavy lifting:** numbers inside the prose can be dragged, and the sentence updates as they change.
- **Steal:** a reactive sentence as the slider output, for example "Om **40 %** av de stoppade parkerna byggts hade **X av Y** dyra kvartar försvunnit." It also suggests moving from a single concrete day (one example) up to the whole quarter (the aggregate).

**8. The Pudding: Film Dialogue by gender.** <https://pudding.cool/2017/03/film-dialogue/> ✓
- **Structure:** scrollytelling. The thesis comes first, then the evidence, then a searchable list of every item.
- **Why it works:** the full dataset is browsable, so skeptics can check their own favourite film.
- **Steal:** a searchable, map-backed list of every refused park, with a source link on each row. "Hitta din kommun."

**9. Our World in Data: Energy.** <https://ourworldindata.org/energy> ✓
- **Structure:** charts with Chart / Map / Table / Sources / Download tabs on every figure.
- **Why it works:** sourcing is visible at the point of use, not buried in a footer. Data can be downloaded, and the tone is deliberately non-partisan.
- **Steal:** a "Källa / Ladda ner data / Så räknade vi" strip under every chart, linking to files in the repo.

**10. Distill: Why Momentum Really Works.** <https://distill.pub/2017/momentum/> ✓
- **Structure:** an article with a hero interactive at the top, where two sliders show the behaviour immediately.
- **Why it works:** the payoff comes in the first viewport. The rest of the piece explains why.
- **Steal:** put the slider above the fold, with the argument below it for readers who want it.

**11. Ember: Electricity Data Explorer.** <https://ember-energy.org/data/electricity-data-explorer/> ✓
- **Explains:** generation mix and prices by country.
- **Steal:** clean, credible energy-data styling and transparent methodology notes. It is a dashboard, not a story, so copy its sourcing rather than its structure.

**12. Carbon Brief Q&A: Why does gas set the price of electricity?** <https://www.carbonbrief.org/qa-why-does-gas-set-the-price-of-electricity-and-is-there-an-alternative/> (found via search)
- **Structure:** a Q&A with a stylised merit-order stack diagram.
- **Why it works:** the headings are the questions readers actually ask, and every factual claim is linked. It openly cites a rebuttal of its own headline statistic (a UCL replication disputing "gas sets the price 97 % of the time").
- **Steal:** a Q&A-style objection section, and naming the strongest counter-argument ourselves.

**13. Electricity Maps (live map).** <https://app.electricitymaps.com/> (403)
- **Steal:** zone-coloured maps with flow arrows on the interconnectors make "SE4 imports the German price" visible at a glance. Use one static frame of this for our coupling step.

**14. Bloomberg: What's Really Warming the World?** <https://www.bloomberg.com/graphics/2015-whats-warming-the-world/> (403)
- **Structure:** scrolly. The reader goes through each suspect cause one at a time (sun, volcanoes, orbit…), and each is ruled out against the observed line until greenhouse gases match.
- **Why it works:** it is aimed at skeptics. It takes the alternative explanations seriously and tests them on screen, so the conclusion feels earned rather than asserted.
- **Steal:** test the alternatives ("är det bara gaspriset?", "hade elnätet räckt?") against the data before showing our claim.

## Cross-cutting patterns

- **Sequencing:** go from concrete to general to "now you try". Start with one real quarter-hour or one day (12 Dec 2026: SE4 ≈ 210 EUR/MWh, SE3 ≈ 140), then the quarter, then the slider. Each step makes one claim the reader can nod at, and the steps chain (Case, SVT, Bloomberg).
- **Time to payoff:** the hook goes in the first viewport, either a striking number or the slider itself (Distill). Total reading time should be 3–5 minutes, with depth available but optional.
- **Predict then reveal:** a cheap way to get the reader invested, and it disarms people who "already know". It works best right before the centerpiece (NYT).
- **One slider:** Polygons and rent-vs-buy show that a single, well-labelled control with a big reactive number beats a dashboard. Put secondary assumptions in a collapsed "Ändra antaganden" panel.
- **Trust and sourcing.** This is the most important pattern here.
  - Put sourcing next to every number, not only in a footer (OWID).
  - Make the raw data searchable, so a reader can find their own kommun (Pudding).
  - Show the method in plain language, then link to code and data.
  - Put caveats on the page, in a plain section, not in fine print (SVT, "Så fungerar modellen").
  - Name and test the counter-arguments (Bloomberg, Carbon Brief).
  - Show the uncertainty band (min/median/max across draws), not just a point estimate.
- **Mobile:** all of these are single-column. Interactives are full-width and touch-sized, with no hover-only information. The slider needs a large thumb and snap points (0, 25, 50, 75, 100 %). Avoid sticky scrolly graphics that need a tall viewport, or degrade them to static images plus a stepper on small screens.

## Anti-patterns (especially for persuading skeptics)

- **Preaching or moralising:** blaming "kommunerna" or naming politicians as villains. Skeptics stop reading. Describe decisions, not motives, and acknowledge that vetoes have legitimate reasons (defence, landscape, local benefit).
- **Overclaiming:** "wind would have made electricity cheap". Our claim is narrow ("fewer expensive quarter-hours in SE4"), so state it narrowly. One overclaim discredits every number on the page.
- **A hidden or cherry-picked threshold:** if the 10 EUR/MWh cut-off or the chosen period looks tuned, critics will say so. Show the sensitivity, ideally with a toggle.
- **A dashboard before the story:** opening with a map full of controls loses lay readers (the Ember explorer is a reference tool, not a persuader).
- **Scrolljacking and heavy animation:** these hurt mobile users and accessibility, and they make the page feel like marketing.
- **Partisan visual coding:** party colours, campaign-style typography, or calls to action like "Rösta…". They signal advocacy and lose trust. Prefer a calm, SVT- or OWID-like palette.
- **Unsourced round numbers, and pseudo-precision** (for example "37.42 %" from a toy model). Round the numbers and show ranges.
- **No way to disagree:** missing the method, data, or contact. Skeptics need an exit that isn't simply "this is propaganda".

## Recommendation for our site

1. **Language:** Swedish first (sv), with a single English toggle or mirror page. Use SVT's vocabulary for concepts and keep the tone calm, factual and second-person ("du").
2. **Hook (first viewport):** one sentence plus the headline number, for example "Under Q4 2026 var elen i SE4 minst 10 €/MWh dyrare än i SE3 under X av Y kvartar." Show a small sparkline of the SE4–SE3 gap.
3. **Steps 1–3, a short stepper** (one idea per step, each with a figure and a source line):
   1. One concrete day: SE4 follows Germany because the cables are full and SE4 imports.
   2. When SE4 produces enough, its price drops back to the SE3 level (show real QHs where this happened).
   3. N parks / X GW in SE4 were refused, with a map and a searchable list linked to the TOMLs.
4. **Predict:** "Gissa hur stor andel av de dyra kvartarna som försvinner om hälften byggts." The reader drags a guess, and it is recorded locally only.
5. **Centerpiece:** a full-width "% av stoppade parker godkända" slider with snap points, a reactive sentence, the outcome as a big number with a min–max band, and the timeline of quarter-hours recoloured (expensive vs. coupled). The reader's guess is marked against the result.
6. **"Ändra antaganden"** (collapsed): the threshold, and onshore vs. offshore only.
7. **Invändningar (Q&A):** gas prices, grid limits, "inte byggda till 2026 ändå", second-order effects. Answer each honestly, conceding where it applies.
8. **Så räknade vi:** the method, caveats, and links to the repo data and code. Link SVT's explainer as the neutral primer.
9. **Format:** total of about 1,200 words of prose. Static and fast. No scrolljacking. Works as the static figures alone if JavaScript is off.
