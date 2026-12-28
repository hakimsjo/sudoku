# Publicering

Produktionsadress: **https://systembydesign.se/sudoku/**. Adressen med `www` omdirigerar hit. Båda kontrollerades 2026-12-28; produktionssidan svarade HTTP 200.

Det etablerade flödet är Python-skriptet `publish.py` från grenen `agent/installable-pwa`, med samma FTP-inställningar som VS Codes SFTP-tillägg. Trots filnamnet `sftp.json` används **FTP**, passivt läge, port **21**, värd **ftp.egensajt.se**, fjärrkatalog **/systembydesign.se/public_html/sudoku**. Detta är inte GitHub Pages; ingen automatisk publicering sker vid merge.

Konfigurationen läses från den lokala, git-ignorerade `.vscode/sftp.json`. Lösenordet läses från nyckeln `FTP-PASSWORD` eller `FTP_PASSWORD` i `.env`, eller från den fil som `PUBLISH_ENV_FILE` pekar på. Saknas lösenordet frågar skriptet interaktivt. Lägg aldrig in lösenord eller konfiguration i en PR, ett kommandoargument eller en logg.

Efter godkänd granskning och merge:

1. Utgå från den granskade committen. Kör `node --test` och kontrollera att lokala FTP-inställningar finns.
2. Säkerhetskopiera befintliga runtime-filer från samma fjärrkatalog med FTP-klienten innan uppladdningen.
3. Kör `python3 publish.py` från reporoten. Vid separat lösenordsfil: `PUBLISH_ENV_FILE=/absolut/sökväg/till/privat-fil python3 publish.py`.
4. Kontrollera produktionssidans utseende, faktisk spelinteraktion och återställning av ett befintligt sparat spel. Kontrollera också en tidigare installerad webbapp efter uppdatering och omladdning.

Skriptet använder en explicit lista med exakt åtta appfiler: `favicon.svg`, `icon-192.png`, `icon-512.png`, `manifest.webmanifest`, **`sudoku.css`**, `sudoku.js`, `index.html` och `service-worker.js`. Inga andra filer kan laddas upp, även om nya dokument, verktyg eller hemlighetsfiler läggs till i arbetskatalogen. `python3 publish.py --dry-run` visar urvalet utan att läsa inloggningsuppgifter eller ansluta. En saknad appfil stoppar publiceringen innan FTP-anslutning. Skriptet raderar inga serverfiler. Alla runtime-filer måste publiceras tillsammans. Tillgångarna laddas upp före HTML-filen och service worker laddas upp sist, så den nya cachen byggs av de uppdaterade filerna. Cacheuppstädningen är begränsad till Sudokus egna cacher.

Produktionssidan hade redan PWA och en dialog för felaktig lösning från en gren som ännu inte fanns på main. Dessa delar har bevarats här. Service worker-cachen har bytt namn från `sudoku-v3` till `sudoku-v5-design` och inkluderar den nya CSS-filen. Installationen hämtar alla appfiler med cacheläget reload, så tidigare HTTP-cache inte kan återanvända gammal HTML eller JavaScript i den nya offlinecachen. Den kompakta layoutens PR förbereder nästa cacheversion, `sudoku-v6-compact`, för att installerade appar ska få ny HTML, CSS och JavaScript tillsammans. Vid nästa version som ändrar cachade filer behöver cacheversionen ändras igen. Vid återställning av tidigare runtime-filer måste även cacheversionen ändras så gamla installationer uppdateras.

LocalStorage-nycklarna `sudoku_saved_game` och `sudoku_highscores`, deras format och sidans origin/sökväg är bevarade. Inga användardata skickas till servern.

## Status inför publicering

Den etablerade konfigurationen har återställts lokalt från den befintliga PWA-grenen och är git-ignorerad. Vid publiceringsförberedelsen hittades en befintlig privat lösenordsfil i företagets hemsideprojekt. Projektets tidigare FTP-konfiguration verifierades använda exakt samma värd, användarkonto och överordnade webbplatskatalog som Sudoku. Den privata filen används via `PUBLISH_ENV_FILE` utan att kopieras till repot. Själva filen och dess värden ingår aldrig i versionshanteringen. Faktiskt publiceringsresultat rapporteras separat efter verifiering.
