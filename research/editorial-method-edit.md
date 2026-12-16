# Editorial pass 6: the method section ("Så räknade vi")

Rendered text of `<section id="method">` (headings, paragraphs, table, caveats), words split on whitespace: **1150 before, 883 after (-23 %).**

Commit: see JOURNAL.md. Keys changed: `method_repo_pre`, `method`, `thr_note`, `caveats`; template `s6-method.njk` (thr_note above the table, rendered with `tx`); test `check-numbers.mjs` (€/MWh allowance 3 → 1, see below).

## Paragraph by paragraph

### Repo line (`method_repo_pre`)

**Before:** Hela modellen, med data och källor, är öppen på GitHub.

**After:** Modell, data och källor finns på GitHub.

**Why:** "Hela … med … är öppen på" → "Modell, data och källor finns på": same claim, fewer words.

### Priser (`method[0]`)

**Before:** Priser. Nord Pool day-ahead, kvart för kvart, 12 oktober–14 december 2026 (6 148 kvartar, svensk tid). En kvart räknas som dyr när SE4 är mer än cirka 14 öre/kWh dyrare än SE3.

**After:** Priser. Spotpriser från Nord Pool, kvart för kvart, 12 oktober–14 december 2026. Sidan visar priserna i kr/kWh med 25 % moms, omräknade med Riksbankens kurs den 16 december 2026, 11,37 kr per euro. Novemberräkningen använder Riksbankens snitt för november, 11,10 kr per euro. Filerna att ladda ner har priserna i €/MWh, utan moms.

**Why:** "Nord Pool day-ahead" is jargon → "Spotpriser från Nord Pool". QH count and "svensk tid" cut (no reader value). The "dyr kvart" definition moved to the threshold table, the only place that uses it. The units paragraph is merged in here (see next row).

### Priser i kr/kWh (`method[1]` before; merged into `method[0]`)

**Before:** Priser i kr/kWh. Modellen räknar i €/MWh. På sidan visar vi priserna i kr/kWh med 25 % moms, omräknade med Riksbankens kurs den 16 december 2026: en euro kostade då 11,37 kr. Filerna att ladda ner har priserna i €/MWh, utan moms. Novemberräkningen räknar vi i stället om med Riksbankens snitt för november, 11,10 kr per euro.

**After:** (merged, see above)

**Why:** Merged into Priser. Cut "Modellen räknar i €/MWh." (the downloads sentence already says €/MWh); "en euro kostade då X kr" → "X kr per euro"; "räknar vi i stället om med" → "använder". The November-rate mention in Elräkningen was a duplicate and is gone there. All guarded wording (VAT span, dated rate, downloads sentence, "snitt för november") kept verbatim.

### Parkerna (`method[1]`)

**Before:** Parkerna. Varje stoppad park har en datafil med källor. Produktionen räknas fram kvart för kvart ur vindprognoser vid parkens plats, med effektkurvor och förluster. Vinden kommer från en vädermodell, inte från mätningar.

**After:** Parkerna. Varje stoppad park har en datafil med källor. Vi räknar ut parkens produktion kvart för kvart ur vinden på platsen.

**Why:** "räknas fram … med effektkurvor och förluster" → active voice, technical detail left to the repo. The "vädermodell" sentence duplicated caveat 3 and is cut here; the caveat keeps it.

### Effekten (`method[2]`)

**Before:** Effekten. För varje kvart minskar skillnaden mellan SE4 och SE3 med den skattade effekten gånger den tillförda vindkraften, men aldrig under noll. SE4 kan alltså som bäst få samma pris som SE3. Vi räknar med att vindkraft i SE4 minskar skillnaden med ungefär 1,6 öre/kWh per 100 MW (i modellen 0,011 €/MWh per MW). Effekten är en regression på höstarna 2021–2026: skillnaden mot uppmätt vindkraft i SE4, med hänsyn till vinden i SE3, i resten av Sverige, i Danmark och i Tyskland, förbrukningen, timmen och året. Den bygger bara på kvartar då skillnaden samma kvart dygnet innan var mer än cirka 43 öre/kWh. Under de kvartarna hade SE4 som mest 2,1 GW vind. Beräkningen förlänger sambandet även när SE4 får mer än cirka 2,0 GW vind. Det är ett antagande: tidigare höstar avtog effekten när det blåste mycket, och den kan avta till exempel om ledningarna söderut också blir fulla.

**After:** Effekten. Vi räknar med att vindkraft i SE4 minskar prisskillnaden mot SE3 med ungefär 1,6 öre/kWh per 100 MW, varje kvart. SE4 kan som bäst få samma pris som SE3. Siffran är skattad ur höstarna 2021–2026: hur skillnaden följde den uppmätta vindkraften i SE4, med hänsyn till vinden i SE3, övriga Sverige, Danmark och Tyskland, förbrukningen, tid på dygnet och år. Vi använde bara kvartar då SE4 hade varit mer än cirka 43 öre/kWh dyrare än SE3 samma tid dygnet innan.

**Why:** First two sentences were the mechanism twice; now one sentence with the number. Dropped "(i modellen 0,011 €/MWh per MW)" (model unit, no lay value; it is in the repo). "regression" → "skattad". Controls kept, shorter. Lag filter kept in plain words. The 2 GW part moved to its own paragraph; the 2,1 GW sample maximum is cut (a second, nearly equal GW figure confused more than it told).

### Varför just den siffran (`method[4]` before, `method[3]` after)

**Before:** Varför just den siffran. Det blåser ofta samtidigt i SE4, SE3 och Östdanmark, så data kan inte ensamma säga hur mycket av effekten som kommer från vinden i SE4. Därför kräver vi två saker som följer av hur elnätet fungerar: en MW vind i SE4 minskar skillnaden lika mycket som en MW vind i Östdanmark eller mer, och vind i SE3 minskar den inte. Vind i SE3 sänker priset i SE3, så skillnaden blir snarare större. Utan de kraven blir resultatet orimligt: då ser det ut som om vind i SE3 minskar skillnaden, och vinden i SE4 får en mycket mindre och mycket osäker egen effekt. Med kraven hamnar skattningen precis på gränsen för båda: en MW vind i SE4 får samma effekt som en MW vind i Östdanmark, och vind i SE3 ingen effekt alls. Siffran vilar alltså på de två kraven, inte bara på data. Osäkerheten är stor, ungefär 0,7–2,9 öre/kWh per 100 MW; det spannet är en grov uppskattning, eftersom skattningen ligger på gränsen. Tar vi hänsyn till säsongen vecka för vecka eller dag för dag i stället för år för år blir effekten nästan densamma (1,6 och 1,7 öre/kWh per 100 MW). En enklare skattning räknar ihop vinden i SE3 med vinden i resten av Sverige: ungefär 2,3 öre/kWh per 100 MW. Den förutsätter i praktiken att vind i SE3 påverkar skillnaden lika mycket som vind i norra Sverige, och det talar data emot. Den ger större sänkningar: om hälften av parkerna hade byggts hade dygnets högsta pris i snitt varit 3,81 kr/kWh i stället för 3,94 kr/kWh, medelpriset 2,55 kr/kWh i stället för 2,67 kr/kWh och novemberräkningen 4 980 kr i stället för 5 140 kr.

**After:** Varför just den siffran. Det blåser ofta samtidigt i SE4, SE3 och Östdanmark, så data ensamma kan inte skilja vindens effekt i SE4 från de andras. Därför ställer vi två krav som följer av hur elnätet fungerar: en MW vind i SE4 minskar skillnaden lika mycket som en MW i Östdanmark eller mer, och vind i SE3 minskar den inte (den sänker priset i SE3, så skillnaden växer snarare). Utan kraven blir resultatet orimligt: vind i SE3 tycks minska skillnaden, och vind i SE4 får en mycket mindre och osäkrare effekt. Med kraven landar skattningen precis på gränsen för båda, så siffran vilar på kraven, inte bara på data. Osäkerheten är stor, ungefär 0,7–2,9 öre/kWh per 100 MW, och även det spannet är grovt. En enklare skattning, som behandlar vind i SE3 som vind i norra Sverige, ger 2,3 öre/kWh per 100 MW. Data talar emot den, och den ger större sänkningar: med hälften av parkerna byggda hade novemberräkningen blivit 4 980 kr i stället för 5 140 kr.

**Why:** Kept both physical constraints, the "utan kraven" result, "vilar på kraven" and the CI. Cut: the week/day-FE robustness sentence (lay readers cannot use it), and the daily-max and mean-price pairs of the simpler estimate (the bill pair alone shows the direction). Merged the boundary sentence and the "vilar alltså" sentence.

### Mycket vind (new `method[4]`, from Effekten + Antagandena)

**Before:** (new paragraph; its sentences came from Effekten and Antagandena, shown above)

**After:** Mycket vind. Mer än cirka 2,0 GW vind i SE4 har nästan aldrig förekommit. Vi antar att effekten håller även där. Det är osäkert: tidigare höstar avtog effekten när det blåste mycket, och den kan avta om till exempel ledningarna söderut också blir fulla. Räknar vi ingen effekt när vindkraften i SE4, gamla verk och nya parker tillsammans, går över 2,0 GW, blir medelpriset med 50 % av parkerna byggda 2,86 kr/kWh i stället för 2,67 kr/kWh (i verkligheten 3,01 kr/kWh). Med alla parker byggda blir det 2,84 kr/kWh i stället för 2,44 kr/kWh. Det mesta av den sänkningen vilar alltså på antagandet.

**Why:** The 2 GW assumption and its capped comparison were split over two paragraphs; now one, in order: claim, why uncertain, what happens without it. All capped tokens kept (no-js guards the all-parks pair). "nästan aldrig förekommit" is accurate: actual SE4 wind > 2000 MW in 0.0 % of this autumn's QH, max 2154 MW over six Q4s (data/sim/README.md).

### Slumpen (`method[5]`)

**Before:** Slumpen. För varje andel byggda parker drar vi 2 000 slumpade urval av parker. För varje urval och dag tar vi dygnets högsta pris i SE4. Stapeln är medianen av de högsta priserna i alla urval: hälften av urvalen gav ett högre och hälften ett lägre högsta pris. När få parker byggs beror mycket på om en stor havspark kommer med. Medelpriset under reglaget är på samma sätt medianen av urvalens medelpriser.

**After:** Slumpen. Det spelar stor roll vilka parker som byggs, särskilt om en stor havspark kommer med. För varje andel byggda parker lottar vi därför fram 2 000 urval av parker. Staplarna, medelpriset och elräkningen visar medianen: hälften av urvalen gav ett högre värde, hälften ett lägre.

**Why:** Leads with why (which parks, a big offshore park), then what. One sentence now covers bars, mean price and bill, which removes the matching sentence in Elräkningen.

### Antagandena (`method[6]`)

**Before:** Antagandena. Sidan visar en enda beräkning: den centrala skattningen av effekten, central produktion och utan Aurora, den havspark där det är osäkert om den hade anslutits i SE4. Om effekten i stället bara räknas tills SE4 har cirka 2,0 GW vind (vindkraften som fanns plus parkerna), och inte alls över det, hade medelpriset vid 50 % byggda blivit 2,86 kr/kWh i stället för 2,67 kr/kWh (i verkligheten 3,01 kr/kWh). Med alla parker byggda hade det blivit 2,84 kr/kWh i stället för 2,44 kr/kWh: där bygger det mesta av sänkningen på att effekten håller över cirka 2,0 GW. Modellen håller priset i SE3 fast, så den är försiktig: i data går mer vind i SE4 också ihop med lägre pris i SE3, men den skattningen är för osäker för att använda.

**After:** Antagandena. Sidan visar en enda beräkning, med mittvärden för effekten och för parkernas produktion. Havsparken Aurora är inte med, eftersom det är osäkert om den hade anslutits i SE4. Priset i SE3 hålls fast. Det gör beräkningen försiktig: i data går mer vind i SE4 också ihop med lägre pris i SE3, men det sambandet är för osäkert att räkna med.

**Why:** "central skattning … central produktion" → "mittvärden". Capped comparison moved to Mycket vind. SE3-fixed caveat kept, shorter.

### Elräkningen (`method[7]`)

**Before:** Elräkningen. Exemplet är en villa i SE4 med luft/vattenvärmepump och vattenburna element, vanlig isolering och ingen elbil. Energimyndigheten har ingen egen siffra för hus med luft/vattenvärmepump, så husets värmebehov utgår från deras snitt för småhus med enbart bergvärme i hela landet (2024): 14 500 kWh el om året, varav 5 400 kWh hushållsel. De husen är större än snittet (186 m² uppvärmd yta mot 157 m² för alla småhus), så värmebehovet räknas om till ett hus av genomsnittlig storlek. En luft/vattenvärmepump ger mindre värme per kWh el än en bergvärmepump, särskilt när det är kallt ute, så vårt hus använder 14 200 kWh el om året. I södra Sverige är det troligen något mindre. Värmepumpens el räknas kvart för kvart ur utetemperaturen i SE4: värmebehovet när det är kallare än 15 °C, plus varmvatten, delat med en verkningsgrad som sjunker när det blir kallare. I november blir det 1 670 kWh. Elkostnaden är spotpriset i SE4 kvart för kvart, plus elhandlarens påslag på 7,0 öre/kWh och 25 % moms, med euron till 11,10 kr (Riksbankens snitt för november). Precis som för priserna är det medianen av de slumpade urvalen. Med fast pris ändras räkningen inte på kort sikt; med rörligt månadspris blir skillnaden ungefär densamma som med kvartspris. Energiskatten, elnätsavgiften (E.ON i Skåne) och elhandlarens fasta avgift ändras inte av fler vindkraftsparker. Med dem blir hela novemberräkningen 7 850 kr i verkligheten och 7 310 kr om hälften av parkerna hade byggts.

**After:** Elräkningen. Exemplet är en villa i SE4 med luft/vattenvärmepump och vattenburen värme, vanlig isolering och ingen elbil. Energimyndigheten saknar siffror för sådana hus, så vi utgår från deras snitt för småhus med enbart bergvärme i hela landet (2024): 14 500 kWh el om året, varav 5 400 kWh hushållsel. De husen är större än snittet (186 m² mot 157 m²), så vi räknar om värmebehovet till ett hus av vanlig storlek. En luft/vattenvärmepump ger mindre värme per kWh el än en bergvärmepump, särskilt i kyla, så vårt hus använder 14 200 kWh el om året, troligen något mindre i södra Sverige. Värmepumpens el räknar vi kvart för kvart ur temperaturen i SE4. I november använder huset 1 670 kWh. Elkostnaden är spotpriset kvart för kvart plus elhandlarens påslag på 7,0 öre/kWh, med moms. Med fast pris ändras räkningen inte på kort sikt; med rörligt månadspris blir skillnaden ungefär densamma. Energiskatt, elnätsavgift (E.ON i Skåne) och elhandlarens fasta avgift påverkas inte av parkerna. Med dem blir hela novemberräkningen 7 850 kr i verkligheten och 7 310 kr med hälften av parkerna byggda.

**Why:** Kept the house, the Energimyndigheten calibration, the size and COP adjustments, the markup, fixed/monthly price and the excluded costs with the whole bill. Cut: the 15 °C balance temperature and the COP mechanics ("värmebehovet … delat med en verkningsgrad"), the duplicated rate/median sentences and the 25 % moms token (stated once in Priser).

### Threshold table note (`thr_note`, now an intro above the table)

**Before:** Central skattning av effekten, central produktion, utan Aurora.

**After:** En kvart räknas som dyr när SE4 är mer än cirka 14 öre/kWh dyrare än SE3. Tabellen visar hur stor del av de dyra kvartarna som inte hade varit dyra om hälften eller alla parker byggts, med tre olika gränser.

**Why:** Was a label of assumptions already stated in Antagandena. Now it defines "dyr kvart" (moved from Priser) and says what the table shows. Template renders it with `tx` above the table.

### Caveat 1

**Before:** Mer vindkraft i SE4 hade troligen sänkt priset lite även i Danmark och Tyskland, flödena hade gått andra vägar och elnätet kunde ha byggts ut. Modellen håller allt det fast.

**After:** Mer vindkraft i SE4 hade troligen sänkt priset lite även i Danmark och Tyskland, flödena hade gått andra vägar och elnätet kunde ha byggts ut.

**Why:** "Modellen håller allt det fast." repeats the heading "Det här räknar modellen inte med".

### Caveat 2

**Before:** Parkerna hade inte alla funnits i år även om de fått ja. Vi räknar som om de vore byggda, med höstens väder och marknad.

**After:** Alla parker hade inte stått klara i år även med ett ja. Vi räknar som om de fanns, med höstens väder och elmarknad.

**Why:** Plainer word order; "marknad" → "elmarknad".

### Caveats 3 + 4 (merged)

**Before:** Vinden kommer från en vädermodell, inte från mätningar vid verk. / Vinden för det sista dygnet kommer från den senaste väderprognosen, eftersom det ännu inte finns något utfall.

**After:** Vinden kommer från en vädermodell, inte från mätningar vid verken. För det sista dygnet är det en prognos.

**Why:** Two bullets about wind data in one; "eftersom det ännu inte finns något utfall" cut (obvious).

## Test change

`check-numbers.mjs` allowed exactly three €/MWh mentions: "Modellen räknar i €/MWh.", the downloads sentence and "(i modellen … €/MWh per MW)". The first and third were wording I cut; the guard is now exactly one (the downloads sentence), and the unused "en euro"/"euron" allowances are gone, so the test is stricter. Every no-js guard on the method (dated rate, VAT span, downloads in €/MWh without VAT, "Varför just den siffran.", capped all-parks pair, November rate) passes unchanged.

## Recommendations not applied

1. **Remove the threshold table and the "dyr kvart" definition.** No other part of the page uses "dyr kvart": the headline numbers are daily maximum, mean price and the bill. The table is a sensitivity check of a measure the reader never sees. It costs an h3, a table and two sentences. If it goes, `sim#expensive_threshold_eur_mwh` leaves the page.
2. **Drop the lag-24 sentence** ("Vi använde bara kvartar då SE4 hade varit mer än cirka 43 öre/kWh dyrare … dygnet innan"). It is a real sample choice: β is estimated in congested hours. I kept it for honesty, but a lay reader cannot judge it, and it could move to the repo.
3. **Drop the simpler-estimate sentence** in "Varför just den siffran" (2,3 öre, bill 4 980 vs 5 140 kr). It shows a larger effect, so cutting it hides nothing that flatters the result. It is 40 words of lay-irrelevant detail.
4. **Fold "Antagandena" into the caveats list.** "Mittvärden, utan Aurora, SE3 fast" are assumptions of the kind the caveat list already holds; the list heading "Det här räknar modellen inte med" would need to become e.g. "Antaganden och begränsningar".
5. **Shorten the Elräkningen calibration chain** (Energimyndigheten ground-source average → size → COP) to one sentence with the result (14 200 kWh a year) and a pointer to the repo. It is the longest paragraph; most readers want only the house and what the bill includes. This cuts disclosure (4), so it is the lead's call.
6. **Bold lead-ins.** "Mycket vind." is new; the lead may prefer another label. A numeric label ("Över 2 GW") fails the bare-digit test.
7. **Threshold table column headers** ("Inte dyra vid hälften byggda") stay cryptic; the new intro sentence explains them. If the table stays, consider "Inte längre dyra, hälften byggda".
