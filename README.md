# Sudoku

Ett litet sudoku-spel för webbläsare med tre svårighetsgrader, highscore och mörkt/ljust läge.

![Sudoku på desktop](docs/desktop-light.png)

## Funktioner
- Tre svårighetsgrader: Lätt, Medel, Svår
- Highscore-lista
- Timer
- Poängsystem baserat på tid, fel och svårighetsgrad
- Upp till fyra noteringar per ruta
- Pågående spel sparas automatiskt i webbläsaren
- Mörkt/ljust läge
- Responsivt bräde och kontroller för mobil och desktop
- Tangentbordsstyrning och tydliga fokusmarkeringar
- Installerbar webbapp med offlinestöd

## Demo
Testa spelet direkt här:
[Spela Sudoku](https://systembydesign.se/sudoku/)

## Installation
1. Klona detta repo:
   ```
   git clone https://github.com/hakimsjo/sudoku.git
   ```
2. Starta en lokal webbserver: `python3 -m http.server 8765`.
3. Öppna `http://localhost:8765` i din webbläsare.

Ingen installation av beroenden krävs.

## Användning
Välj svårighetsgrad, fyll i rutorna och försök lösa sudokut så snabbt som möjligt! Växla mellan Värde och Notering för att antingen fylla i en ruta eller lägga till små kandidatsiffror. Du kan byta mellan mörkt och ljust läge samt se highscore.

Använd piltangenter för att flytta mellan tomma/spelbara rutor, 1–9 för att fylla i och Backsteg eller Delete för att radera en ruta. Färdiga siffror markeras manuellt. Rensa spelplanen återställer dina inmatningar efter bekräftelse.

## Verifiering

Kör `node --test` för tester av generering, unika lösningar, sparformat och äldre highscore-format. Ingen paketinstallation eller byggprocess behövs. GitHub Actions kör tester och syntaxkontroller på push och PR.

Med en lokal förhandsvisning i Orcas webbläsare kan hela interaktionsflödet köras med `python3 tests/browser-smoke.py PAGE_ID`. Se [testprotokoll](docs/verification.md) och [publiceringsflöde](docs/deployment.md).

## Licens
MIT
