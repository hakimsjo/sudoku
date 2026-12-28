# Verifiering 2026-12-28

## Automatiska kontroller

`node --test`: **8 av 8 godkända**. Testerna täcker alla tre svårighetsgradernas giltighet, att givna siffror matchar lösningen, förväntat antal tomma rutor och exakt en lösning. De täcker även återläsning av befintligt sparformat, äldre sparningar utan siffermarkeringar, trasig JSON och gamla/tidbaserade respektive nya highscore-poster. Offline-installationen inkluderar CSS och cacheuppstädningen bevarar andra appars cacher.

`node --check sudoku.js`, `node --check service-worker.js`, `python3 -m py_compile publish.py` och `git diff --check`: godkända. Det finns inget byggsteg och inga paketberoenden att installera. Dessa kontroller körs också i GitHub Actions på PR:n.

Publiceringsförberedelsen kompletterades med två Python-tester: endast de åtta namngivna appfilerna väljs, HTML/service worker kommer sist och en saknad appfil stoppar publiceringen. Båda passerar med `python3 -m unittest discover -s tests -p 'test_*.py'`. `python3 publish.py --dry-run` visar endast appfiler och ingår också i CI.

## Faktisk spelinteraktion

Testat i Orcas inbyggda Chromium-webbläsare mot lokal HTTP-server. Det körbara protokollet finns i `tests/browser-smoke.py`. Klick och tangenttryckningar skickas via riktiga webbläsarhändelser, och resultaten läses från appens faktiska tillstånd och DOM.

- Val av spelbar ruta, inmatning från sifferknappar och tangentbord samt radering med knapp och Backsteg.
- Piltangenter flyttar mellan spelbara rutor och hoppar över givna siffror.
- Noteringar kan läggas till och tas bort; gränsen fyra kandidater bevaras.
- Omladdning återställer bräde, kandidater, vald ruta, inmatningsläge, färdiga siffror och mörkt läge.
- Rätta visar rätt/fel och räknar fel. Fel har även ett synligt utropstecken och en tillgänglig textbeskrivning.
- Rensa öppnar bekräftelse; Avbryt bevarar spelet, bekräftelse återställer egna siffror, kandidater, färdiga siffror och fel.
- Medel och Svår skapar förväntade spel, och Nytt spel skapar ett nytt bräde.
- Highscore visar både äldre tidsposter och nya poängposter.
- Dialoger tar fokus, håller Tab-fokus, stänger med Escape och lämnar tillbaka fokus. Bakgrunden är inert medan en dialog visas.
- Vinst sparar highscore och tar bort aktiv sparning. Visa highscore från vinstdialogen fungerar.
- Fullt men felaktigt bräde visar den befintliga produktionsdialogen och felmarkeringarna. Fortsätt lösa återgår till spel.

För vinst- och feltillstånden förbereddes ett bräde med en ruta kvar genom testkod, varefter det sista draget gjordes via sifferknappen. Vanlig inmatning och alla övriga kontroller kördes direkt genom gränssnittet.

## Responsivitet och utseende

**320, 390, 700, 768, 1024 och 1440 CSS-pixlar** kontrollerades: inget horisontellt överflöde, kvadratiskt bräde med alla 81 rutor och sifferknappar på minst 44 × 44 px. Mobiltesterna använde touch-emulering. Vid 390 × 844 ryms bräde, färdigmarkeringar, svårighetsgrad/poäng, sifferknappar med lägesknapp och rätta/radera tillsammans i vyn. Introduktionen är borttagen. Färdiga siffror ligger direkt efter brädet och före övriga kontroller på mobil. Desktop behåller färdigmarkeringarna direkt under brädet.

Ljust och mörkt läge har inspekterats visuellt. Textens grundfärger ger kontrast 10,87:1 respektive 14,03:1; sekundär text på sidbakgrunden ger 4,71:1 respektive 8,42:1. Valda rutors siffror och noteringar använder grundtextens färg för tydlig kontrast även i små mobilrutor. Fokusmarkeringar är synliga och felindikering bygger även på symbol/text.

Skärmbilder:

- [Desktop ljust](desktop-light.png)
- [Desktop mörkt](desktop-dark.png)
- [Mobil ljust, 390 × 844](mobile-light.png)
- [Mobil mörkt, 390 × 844](mobile-dark.png)
- [Mobil, hela sidan](mobile-full.png)

Webbläsarkonsolen var tom efter flödet. Service worker var aktiv, cache `sudoku-v6-compact` fanns och den nya `sudoku.css` återfanns i cachen. Verifieringen omfattar inte en fysisk telefon, Safari, en skärmläsarsession eller en fullständig extern tillgänglighetsrevision. Befintlig Bootstrap-CSS från CDN används fortfarande för dialogernas hjälplayout; dubbelladdningen och oanvänd Bootstrap-JavaScript har tagits bort.

Ingen merge eller produktionspublicering har gjorts. Produktionsadressen och FTP-flödet dokumenteras i [deployment.md](deployment.md).

## Kompakt layout inför granskning

Det fullständiga webbläsarflödet passerade **53 kontroller** mot den kompakta layouten.

Lägesknappen är den tionde knappen, direkt efter 9, i samma femkolumners rutnät på mobil och desktop. Värde/Notering visas med text och Notering får fylld accentbakgrund. Knappen har ett tillgängligt namn och `aria-pressed` för noteringsläget. Alla tio knappar har samma bredd och höjd; knapptexten ryms även vid 320 och 768 px. Nummerinmatning binds endast till knappar med `data-num`, så lägesknappen kan inte råka fylla i en nolla.

Webbläsarprotokollet kontrollerar även visuell layoutordning, lägesknappens placering och lika mått vid samtliga sex bredder. Vid 320, 390 och 1440 px provas riktig inmatning av både notering och värde samt omladdning efter båda lägena. Markerad ruta, kandidater, värde och läge ska återställas exakt. Separat kontroll av knappens text och tillgängliga state sker efter omladdning. Befintliga sparnycklar och format ändras inte.

Den lokala webbläsaren hade en befintlig service worker och cache från tidigare version. Första sidvisningen använde äldre layout; efter uppdatering och omladdning syntes den kompakta layouten och det sparade spelet återställdes. Cacheversionen är höjd till `sudoku-v6-compact`. Detta är lokal webbläsarverifiering; fysisk installerad PWA och produktionsmiljön kontrolleras först vid publiceringen efter granskning.
