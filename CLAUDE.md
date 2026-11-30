# ATLAS (vormals GIEAG Lagekarten) – Projektnotiz für Claude Code

## Was das ist
Ein eigenes Browser-Tool von Julius (Projektentwickler/Architekt, GIEAG München) zum Erzeugen von
Übersichtskarten und Lageplänen für Präsentationen (Expo Real, Projektsteckbriefe).
Eine einzige HTML-Datei, kein Build. Läuft über GitHub Pages (siehe unten), funktioniert aber auch lokal per Doppelklick.

## Arbeitsweise (GitHub Pages, Live + Entwurf)
- Live:    `index.html`          → https://jhaas-cmd.github.io/lagekarten/
- Entwurf: `entwurf/index.html`  → https://jhaas-cmd.github.io/lagekarten/entwurf/
- Julius äußert Änderungswünsche im Chat. Änderungen **nur im Entwurf**, gezielt an der betroffenen Stelle,
  nie die Datei neu aufbauen. Commit + Push auf `main`; Julius lädt den Entwurf nach ~1 Min. mit F5 neu.
- „Übernehmen“: Entwurf nach `index.html` kopieren, dabei die rote ENTWURF-Kennung im Kopf entfernen.
- „Verwerfen“: `entwurf/index.html` wieder aus `index.html` herstellen (ENTWURF-Kennung wieder einsetzen).
- Live und Entwurf liegen auf derselben Domain und teilen sich die gespeicherten Projekte (localStorage).
- Git-Historie ersetzt Versionsnummern; keine Dateien wie `_27`, `_28` anlegen.
- Sprache der Oberfläche und der Kommentare: Deutsch.
- Julius ist Architekt, kein Programmierer: Rückfragen und Erklärungen fachlich, nicht technisch formulieren.

## Aufbau der Datei
- Zeile ~8–10: MapLibre-GL-CSS (Version 4.7.1, eingebettet)
- Zeile ~11–72: MapLibre GL JS 4.7.1, minifiziert eingebettet – **nicht anfassen**
- danach: eigenes CSS der App
- `<body>`: Seitenleiste (`<aside>`, feste Breite 320 px); rechts Reiterleiste (Registerlaschen) + Bühne mit je einer Karte
  - Seitenleiste per Ziehgriff (`#resizer`) 260–560 px breit, gespeichert unter `sidebarW`
  - 01 Projekt: *Übersicht* (Projekt verwalten mit automatischem Speichern, Ort finden, Lagekennzahlen) · *Stil* (Gestaltung für alle Karten)
  - 02 Landkarte (`ov`), 03 Makrolage (`mi`), 04 Mikrolage (`mk`): je Karte aus der Vorlage `mapUI(kind)` erzeugt,
    mit Unterreitern (Registerlaschen-Optik) *Übersicht* (Ausgabegröße, Maßstab, Markierung, Projektpunkt/-titel) ·
    *Stil* (Preset + kompakte Ebenenliste `LAYERS` + Attribut-Board `.inspector` mit `boardOf()`: je Ebene immer Farbe/Deckkraft · Strich · Darstellung · Beschriftung;
    gegliedert nach `GRP`: Kartendarstellung – Schrift, Fokus, Nordpfeil (Typen kreis/pfeil/nadel/kompass), Maßstabsleiste, Raster, Grenzen ·
    Verkehr – Autobahnen, Straßen (Darstellung Linie/Fläche/Kontur/beides, Straßennamen mit eigener Schrift), Bahn ·
    Stadt und Landschaft – Orte, Siedlung, Gebäude (Schatten), Gewässer (Flussnamen), Wald, Wiesen & Felder, Grün aus Luftbild, Luftbild · Topographie – Schummerung, Höhenlinien, Höhenstufen)
    · *Mapping* (Fahrzeiten, Funktionen, Hervorheben, POIs, freie Texte).
    Hervorheben (`#sec_hl`, `P.hl`, `drawHl`, `pickHl`, `loadLine`): Klick wählt Straße (ganze Straße gleichen Namens, zusammenhängend, per Overpass),
    Gleis (Auswahl der dort fahrenden Linien → Linienverlauf aus Route-Relationen) oder Gebäude (Kachelgeometrie); Bahnlinie auch per Name (z. B. S7) im Ausschnitt.
    Je Element Farbe, Strich, Deckkraft, weißer Rand, gestrichelt, Beschriftung als Schild/Text (verschiebbar), Sichtbarkeit je Karte. Bäume sind vorerst ausgeblendet (OSM-Daten zu lückenhaft).
  - Abschnitte als Akkordeon (nur einer offen je Bereich); statische Hinweise hinter (i)
  - Nur die Gruppe der aktiven Karte ist sichtbar. Gemeinsame Abschnitte (`#sec_mark`, `#sec_funk`, `#sec_poi`, `#sec_note`)
    (+ `#sec_hl`) liegen in `#shared` und werden von `setTab` in die Platzhalter (`.slot[data-slot]`) der aktiven Karte gehängt.
  - Maßstäbe: Landkarte 1:500.000–1:10 Mio. (500.000er), Makrolage 1:25.000–1:100.000 (25.000er), Mikrolage 1:5.000–1:25.000 (5.000er)
- Kartenebenen außerhalb des Vektorstils (Overlay-Canvas bzw. Grundfläche `${kind}Sc` unter der Karte):
  `drawBase` (Weiß, Höhenstufen, Siedlungsflächen der Landkarte), `drawContours`/`drawHypso` aus `DEMS` (Terrarium-Kacheln, `ensureDem`),
  `drawGrid` (Meterraster und Blattraster achsparallel zur Blattkante, Gradnetz), `drawCities` (Landkarte: CITIES; Makrolage: `PLACES` per Overpass, ab 500 EW), `drawTrees` (`TREES`, Mikrolage ≤ 1:15.000),
  `drawLineLabels` (Fluss-/Straßennamen), `drawRoadRefs`, `drawStations`. Fokus: im Preset (`st.focus`), Vorschau per CSS (`.focus`), Export per Canvas-Filter.
- Webschriften (Inter, Source Sans 3, IBM Plex Sans) über Google Fonts; `loadFonts()` vor dem Zeichnen/Export. Strichstärken in Stufen `WSTEPS`.
- Presets: `S.presets[id] = { name, base, st }`, `S.use[kind]` = Preset der Karte; `ST(kind)` liefert den wirksamen Stil.
  Änderungen in der Ebenenliste wirken in allen Karten mit demselben Preset. (`S.st` nur noch Altbestand.)
- Weitere Einstellungen je Karte: `S.ppk[kind]` (Projektpunkt),
  `S.zone[kind]` (Fahrzeiten: mode drive/bike/walk), `S.mapIn[kind]` (Nutzungsmapping). Alte Schlüssel (S.walk, S.drive, S.hill …)
  dienen nur noch der einmaligen Übernahme.
- Ansichts-Zoom (`vzoom`): Mausrad vergrößert sofort per CSS (`previewZoom`), scharf neu gezeichnet nach 260 ms Ruhe (`commitZoom`);
  Knöpfe −/100 %/+ (`setZoom`); Leertaste + Ziehen verschiebt das Blatt. Maßstab bleibt fix.
- `relayout` arbeitet nur auf der aktiven Karte und setzt `v.relayouting`, damit Größenänderungen den gespeicherten Ausschnitt nicht überschreiben.
- Rückgängig/Wiederholen (`hist`, `snap`, `undo`, `redo`): Momentaufnahmen von `{S, P}` nach jeder Änderung (`saveS`, `repaint`);
  `syncAllUI()` setzt danach alle Bedienelemente neu. `snap` speichert das Projekt zugleich automatisch (`autosave`).
- Export-Dialog (`#expDlg`): alle drei Karten vorgewählt, dpi, transparent, Dateinamen-Vorschau; mehrere Karten als ZIP (`#expZip`, `makeZip` ohne Kompression, `saveBlob`, `zipName`); `exportPng(kind, collect)` sammelt Blobs statt Download. PDF/SVG noch nicht gebaut (ausgeblendet).
- Reiterleiste: Format/Maßstab der aktiven Karte (`syncBar`), „⌖ Projekt“ (`centerBtn`, zentriert die aktive Karte), Rückgängig/Wiederholen, Zoom; Tasten 1/2/3, 0, +/−, Strg+Z/Y.
- Luftbild (`st.photo`, `photoLayers` in `styleFor`): Rasterebene unter allem; Quelle auto = amtliches DOP20 des Bundeslands (`DOP.BY`/`DOP.BW`, WMS mit {bbox-epsg-3857}),
  sonst Sentinel-2 cloudless 2016 (`SAT`); Bundesland per Nominatim-Reverse in `P.region`/`P.regionAt`; Ebenennamen aus GetCapabilities in `store 'photoL'`.
  Grün aus Luftbild (`st.green`, `ensureGreen`, `greenMask`, `drawGreen` in `drawBase`): Vegetationsindex aus Bayern-CIR, Maske unter der Karte; Export lädt Maske in Druckauflösung (`GREEN_EXP`). Quellenvermerk über `photoLic`.
- Projekt-Sektion „Luftbild & Satellit · Test“ (`SRC_TESTS`, `testSource`): prüft im Browser Bayern DOP20 (RGB/CIR), BW DOP20, ESA WorldCover, Sentinel-2 cloudless 2016 auf Erreichbarkeit und Export-Freigabe (CORS). Vorstufe für eine Ebene „Luftbild“ und „Grün aus Infrarot“.
- Projekt-Sektion: „Sichern (Export)“ / „Einlesen (Import)“ – alle Projekte, Presets, Einstellungen als JSON
- Letztes `<script>`: die eigentliche App-Logik (ca. 1.700 Zeilen)

## Wichtige Stellen im App-Script
- `DPI = { ov: 192, mi: 384, mk: 384 }` – interne Render-dpi (Makro/Mikro 384 → Zoom 14 mit Einzelgebäuden)
- `scaleOf(kind)`, `centerOf(kind)`, `KNAME` – Maßstab, Ausschnittsmitte und Name je Karte
- `PRESETS` – Ausgabeformate in cm, abgestimmt auf die GIEAG-Folienlayouts (A1, A2, B1–B3, K1 …)
- `store` / `S` / `saveS()` – Einstellungen; gespeichert im localStorage mit Präfix `gieag-lk-`
- `styleFor(kind, k)` / `styleBase` – Kartenstil (OpenFreeMap-Vektorkacheln)
- `drawOverlay`, `drawSettlements`, `drawZones`, `drawPois`, `drawNotes`, `scaleBar` – Canvas-Zeichnungen über der Karte
- `computeKpi`, `matrix` – Lagekennzahlen (Entfernungen/Fahrzeiten)
- `fetchIso`, `isoWait` – Erreichbarkeitszonen
- `overpassQ`, `loadMapping`, `loadCities` – OSM-Daten
- `exportPng(kind)` – PNG-Export: rendert die Karte unsichtbar in Druckauflösung neu, zeichnet Overlays darüber,
  Dateiname automatisch (`…_Lageplan_M25000_…cm_300dpi.png`); fehlende Kacheln → nach 60 s wird exportiert, was da ist

## Externe Dienste (alle ohne API-Key)
- Kacheln: https://tiles.openfreemap.org/planet
- Ortssuche: Nominatim (nominatim.openstreetmap.org)
- POIs/Städte/Mapping: Overpass-API mit Ausweichservern (overpass-api.de, kumi.systems, private.coffee, mail.ru)
- Routing/Isochronen/Matrix: Valhalla (valhalla1.openstreetmap.de)
- Gelände: AWS Terrarium-Höhenkacheln

## Gestaltung
GIEAG-Akzentfarbe #255AA8. Haltung: schlicht, wenig Text, präzise – die Karten landen in Präsentationen.

## Beim Ändern beachten
- Gespeicherte Projekte und Vorlagen der Nutzer nicht brechen: neue Einstellungen mit Standardwert ergänzen,
  bestehende localStorage-Schlüssel nicht umbenennen.
- Nach einer Änderung kurz prüfen, dass das Script fehlerfrei bleibt (z. B. `node --check` auf den extrahierten Script-Block).

## Stand Etappe 1 (umgesetzt)
- Luftbild unter Kartendarstellung. Straßen: `mw` Autobahnen · `road` Haupt-/Nebenstraßen (sec/pri) · `minor` Wohn-/Anliegerstraßen (min; Migration aus road).
- Vegetation (`veg` + `wood`, `park`, `green` (Gärten, Bayern-CIR, sonst Wohngebiets-Tönung `garden`), `field`, `crowns`): Stimmungen `VEG_PRESETS` (baeume, halbton, flaeche, schwarzplan); Bäume ohne Stamm/Kontur mit Dichte `crowns.dens`, Größe `crowns.size`, Varianz `crowns.vari`, Bündeln zu Baumgruppen `crowns.grp` (`groupTrees`: Zufallsfeld ~75 m, nur in größeren Grünflächen); Landwirtschaft folgt öffentlichem Grün (`field.link`); Kronendach im Wald `crowns.forest` (`woodPolys`, ortsfestes Raster ~5 m), Tonvariation je Krone; Palette mit Sand · Braun; Farbpalette `PALROWS` (Blau, Grün, Signal) + Grau;
  Halbtonmuster `half-s/m/l`; Baumkronen `drawCrowns` aus CIR (`findCrowns`, experimentell) oder OSM (`loadTrees`).
- Hervorheben und POIs je Karte (`inK`, `hidK`, `takeOver`, `dropK`): Liste zeigt nur Elemente der aktiven Karte; „Aus anderen Karten übernehmen“.

## Etappen 2–4 (umgesetzt)
- Reiter **05 Kennzahlen** (`kzOn`, `showKz`, Gruppe `data-tab="kz"`, Panel `#kzRep`; nicht Teil von `KINDS`, die zuletzt aktive Karte bleibt `active`):
  Zensus-Kacheln `daten/zensus/{tx}_{ty}.json` (EPSG:3035, 10-km-Kacheln, Spalten siehe LIESMICH), `index.json`, `de.json` (Bundeswerte);
  `laea()` (ETRS89-LAEA), `zTile`, `zAgg` (Radius, gewichtete Mittel), Definitionen `KZK`/`KZG`/`KZORDER` je Assetklasse (wohnen/buero/light/logistik),
  Ergebnis in `P.kz` (res, umland 15 km, r25, ra, traffic), Text kopieren, PNG-Kachel. Einstellungen `S.kz`.
- Regionalatlas (`RA_URL`, `RA_IND`, `raQuery`, `loadRA`): Einkommen (Kreis), Einkünfte/Steuerpflichtige, Fertigstellungen, Bevölkerungsentwicklung (Gemeinde), Arbeitslosenquote, Arbeitsplatzdichte (Kreis); Landeswert zum Vergleich.
- Verkehr auf Knopfdruck (`loadTraffic`): Bayern über BAYSIS ArcGIS REST (DTV-Zählstellen im Umkreis); BW nur Hinweis (Verkehrsmonitoring als PDF).
- **Zensus-Raster als Kartenebene** (Mapping, `#sec_zg`, `S.zg[kind]`, `ensureZg`, `drawZg` in `drawBase`, `zgLegend`): 10 Merkmale (`ZATTR`), Halbtonraster/Farbstufen, 5 Quantilstufen, Legende oben links.
- Nicht frei verfügbar / offen: Pendler (BA), Baulandpreise, Bodenrichtwerte als Dienst (BW nur Portal, Bayern kostenpflichtig), Kaufkraft (GfK). CORS der externen Dienste im Browser von Julius prüfen.

## Bedienung und Kennzahlen (Überarbeitung Nov. 2026)
- Projektzeile oben (`#projLine`, `syncProjLine`, `foldProject`): 01 Projekt klappt beim Kartenwechsel zu. Geführter Start (`#startCard`, `showStart`).
- Klick-Modi mit Leiste und Esc (`setMode`, `modeBar`, `endModes`); Rechtsklick-Menü (`openCtx`/`closeCtx`); Hilfe `#helpDlg` (Taste ?); `status()` blendet nach 7 s aus.
- Hintergrund-Aktivität oben rechts (`BUSY`, `paintBusy`, `track(label, fn)` um die Lade-/Rechenfunktionen); `paintBusy` aktualisiert auch die Berechnungsliste.
- Vorlagen: GIEAG-Vorlagen je Zielgruppe (`FAMS`, `FAM_VER`, `ensureFamilies`, Presets `gieag_<fam>_<kind>`, `fixed:true`), Schutz per `guardFixed` (Kopie vor erster Änderung), „Speichern unter …“, „Für alle Karten übernehmen“. Inaktive Ebenen: `LAYERS[].inact`.
- Gemeinsame Gestaltung `#sec_glob` hängt oben im Stil-Reiter jeder Karte.
- 01 Projekt → „Lagekennzahlen · Berechnungen“ (`#calcList`, `renderCalc`, `#calcAll`): Entfernungen/Fahrzeiten (`computeKpi`, Ort in `P.kpiAt`), Zensus im Radius, Stadtvergleich, Regionalatlas, Verkehr (optional); Status ✓ / veraltet / läuft.
- 05 Kennzahlen: rechnet beim Öffnen automatisch (`kzStale`, `runKz`); Spalten Radius | Stadt | Deutschland | Einschätzung.
  Stadt = Gemeindegrenze aus Overpass (`cityArea`: admin_level 8, sonst 6; gerade/ungerade-Regel je 100-m-Rasterzeile), Auswertung `zSum(bb, test, km2)` (allgemeine Form von `zAgg`), Ergebnis `P.kz.city = {name, kind, s, at}` bzw. `{err}`; `loadCity`.
  Bewertung: `KZPOL` (Richtung und Gewicht je Assetklasse), `devOf`, `evCell`, Lageindex `kzScore` (Stadt = 100; Regionalatlaswerte gegen Land), Kernwerte `KZKEY`. Nicht verfügbare Kennzahlen eingeklappt (`S.kz.showExt`).
  Radius in Makro-/Mikrolage per `S.kz.showR` (in `drawOverlay`, auch im Export).

## ATLAS (Nov. 2026)
- Name ATLAS, Untertitel „axperon site information“, Logo nach Julius' Skizze, ausgearbeitet: Kreis (1,5) mit kräftigem A (Schenkel 3, Winkel 210°/150°, am Kreis beschnitten, Spitze an der Kreislinie) und oranger Diagonale vom rechten Fußpunkt (Kreis bei 150°) zur Mitte des linken Schenkels – Pfeil im Kreis, als A lesbar, SVG inline in `.brand`; dieselbe Geometrie als Nordpfeil-Typ `atlas` (`drawAtlasMark`, Standard in `stDef`, `FAM_VER = 5`) und in der Dossier-Karte. Farben: Dunkelblau #14284B, Kontrast Orange #F0642D (keine Pinktöne). Schrift Archivo (Wortmarke/Überschriften, 800/900), sonst Inter. Backup-Kennung `app: 'gieag-lagekarten'` bleibt (Kompatibilität).
- Zentrieren-Knopf `#centerBtn` nur Fadenkreuz; `.zoom button` einheitlich 34 px hoch.
- Ladezeiten: `overpassQ` = Zwischenspeicher (20 min) + Zusammenlegen gleicher Anfragen + `overpassRace` (Server gestaffelt parallel, 2,5 s Versatz, schnellster zuerst, `ovBest`);
  `relayout` setzt den Stil nur neu, wenn sich `JSON.stringify(styleFor(...))` geändert hat (`v.sig`); Preconnect zu Kacheln/Overpass/Valhalla.
- `computeKpi`: Flughäfen nur aus Liste `AIRPORTS` (Verkehrsflughäfen, Drehkreuze markiert → Ziel `fhx`), Messen aus `MESSEN`; strukturiert in `P.kpiList` ({key,label,km,min,mode,luft}), Ort in `P.kpiAt`.
- Infrastruktur im Umgriff (`INFRA`, `loadInfra`, Ergebnis `P.kz.infra.items[id] = {n, d, nm}`): Lebensmittelmärkte, Einzelhandel gesamt (nur Anzahl), Ärzte, Apotheken, Kitas, Schulen, U-/Stadtbahn (nur städtisch, `urban`), S-Bahn/Bahnhalte. Eine Overpass-Abfrage mit `out count` als Trenner, zweite Abfrage im weiten Umkreis für fehlende.
- Kennzahlen-Gruppen `infra` und `anb` (Verkehrsanbindung aus `P.kpiList`), Bewertung nach Entfernung (`distEv`, Schwellen in `INFRA`/`ANB`, Gewichte je Assetklasse, ÖPNV über `ADW`), fließt in `kzScore`.
- Dossier: Kopf mit Logo (`.dhead`), Kartenausschnitt Mikrolage mit Radius (`mapShot`, `SHOT`, `shotPlan`: Maßstab so, dass der Radius passt), „Dossier drucken / als PDF“ (`#kzPrint`, `#printArea`, Druck-CSS A4).
- Dossier im Stil der GIEAG-Teaser (Hochformat): Kicker-Zeile, Logo rechts, große Versal-Überschrift „Standort / <Assetklasse in Orange> / <Stadt>“, Kernwerte mit Linie, Karte, Lageindex, Tabellen mit Gruppennamen im Tabellenkopf (`th.g`) und Quelle darunter (`.tsrc`); Bewertung als Ampel (Pillen `.ev.pos/.mid/.neg` = grün/gelb/rot, grau neutral); Orange nur als Markenakzent (Überschrift, Projektpunkt). Weiche Flächen (Kernwerte-Karten, Lageindex-Feld). Kurzbezeichnungen `SHORT`/`short()` und `KZGS` gegen Zeilenumbrüche; Kernwerte mit Ersatzliste `KEYFILL`.
- Dossier-Karte: Grundkarte einmal gerendert (`renderBase`, `BASE`, Vorlage `gieag_atlas_mk`, zusätzlich Graustufenfilter), darüber `composeShot` (Radius + halber Radius, Einrichtungen aus `infra.items[id].pts`, Projektpunkt orange, Legende, Maßstab, Nordpfeil); `dosProj` = Mercator ohne Karte.
- Neue GIEAG-Vorlage `atlas` („ATLAS · Graustufen“, Vegetation `grau` mit Schraffuren), `FAM_VER = 4`.
- Gastronomie (`gastro`, Wohnen/Büro) und Hotels (`hotel`, Büro) in `INFRA`; `infraStale()` erkennt alte Ergebnisse ohne neue Kategorien.
- Große Arbeitgeber (`loadEmployers`, Gruppe `arbg`, `P.kz.emp`): Wikidata-SPARQL (`wikibase:around`, P625 + P1128 ≥ 500) im Umkreis 10 km; Beschäftigte = Unternehmen gesamt, nur Organisationen mit eigener Koordinate.
- Projekteinstieg (Assistent `#startCard.wiz`, `showStart`, `WZ`, `wzShow`, `wzPlan`, `wzSummary`, `wzFinish`): 1 Ort (Nominatim, Titel aus Straße) · 2 Nutzung · 3 Zweck (Expo/Steckbrief/Dossier) + Kartenstil · 4 Zusammenfassung, optional „Alles berechnen“.
  Vorgaben zentral in `START_DEF` (Radius je Nutzung Stadt/Land, Vorlage je Nutzung, Maßstäbe, Formate je Zweck); Stadt/Land über `isUrban()` (Großstadt ≥ 100.000 EW in 8 bzw. 14 km). Nutzung/Zweck je Projekt in `P.asset`/`P.use`.
- Dossierkopf: ASSETKLASSE (orange) / PROJEKTTITEL / Straße (kleiner, `.hs2`, entfällt wenn gleich dem Titel); rechts Anschrift (fett), Stadtteil · Stadt, Hinweistext. Anschrift aus `P.addr` (`addrOf`, Nominatim mit addressdetails), sonst `addrLines()` aus `P.place`.
- Vorlagen nach Julius' Beispielkarten (`FAM_VER = 6`): `kontrast` (Dunkelblau/Orange), `gelb` (Dunkelblau/Gelb), `signal` (Grau + Signal, Wasser schwarz), `akzent` (Schwarzplan · Akzent), `pastell` (Vegetation `pastell`), `landschaft` (Vegetation `landschaft`). Keine Papierstruktur, keine Lage-Kaskade (abgelehnt).
- Signalfarbe je Vorlage `st.hi` (Projektpunkt, Baufeld, markierte Gebäude, Radius, solange keine eigene Farbe gesetzt; sonst `S.accent`).
- Gewässer: Schatten nach innen `water.inner` (0–80) in `drawWaterShadow` (Wassermaske aus `querySourceFeatures`, Land versetzt + weichgezeichnet, nur im Wasser; im Overlay, auch im Export). Gebäude: feine Kontur `bldg.line`/`bldg.lineCol`.
- Kartenstil unter 01 Projekt (`#famGrid`, `renderFamGrid`): Kacheln je sichtbarer GIEAG-Vorlage, setzt alle drei Karten. Ältere Vorlagen (`atlas`, `schwarz`, `investor`, `buero`, `wohnen`) mit `hide: true` ausgeblendet (bleiben erhalten, `gieag_atlas_mk` weiter für die Dossier-Karte). `FAM_VER = 7`. Assistent empfiehlt: Wohnen → pastell, Büro → kontrast, Light/Logistik → signal.
- Landschaft auf der Landkarte: keine Grünflächen, dafür Höhenstufen grün → ocker → braun (`hypso.ramp: 'gruenbraun'`, `HYPSO_GB`) und warme Schummerung (`hill.tone: 'braun'`).
- Ebenen neu gegliedert (`GRP`): Kartendarstellung (inkl. Luftbild) · Verkehr · Stadt (Orte, Stadtteile, Siedlung, Gebäude) · Landschaft (Gewässer, Vegetation) · Schummerung und Gelände (Schummerung, Höhenlinien); Gruppen einklappbar (`.lgrp`/`.lgb`, `LGC`, store `lgClosed`).
- Höhenstufen entfallen (kein Zeichnen, keine Ebene; `hypso`-Werte bleiben nur als Altbestand). Schummerung mit Farbton `hill.tone` grau/braun/grün (`HTONE`).
- Städte-/Ortsnamen je Kategorie (`ct.big/mid/small`: col, w, caps; Größen weiter in `ts`), leere Farbe = aus Schriftfarbe abgeleitet; `tierRows`.
- Stadtteile (`dist`, `drawDistricts`): place suburb/quarter/borough aus den Kacheln, nur nahe Großstädten ≥ 100.000 EW, Makro/Mikro ab 1:50.000.
- Straßennamen: Hintergrund als Rechteck (`box`), zu lange Namen zuerst bis 70 % kleiner (`fit`, `fontAt`), dann zweizeilig an Leerzeichen/Bindestrich, sonst weggelassen. `FAM_VER = 8`.
- Namen zentral: Ebene „Städtenamen“ (Stadt, `names`; ersetzt Ortsnamen- und Stadtteil-Zeile) mit Kategorien Groß-/Mittel-/Kleinstadt (`ct.*.on`, Stil) und Stadtteile (`dist`); Ebene „Straßennamen“ (Verkehr, `rn`): Schilder Autobahn (`rn.mwRef`) und Bundesstraße (`rn.bRef`) mit Größe/Schildfarbe in allen Karten, Straßennamen (`road.lbl*`, Makro/Mikro).
- Hintergrund hinter Namen (`bgRow`): an/aus, Farbe, Deckung voll/50 % (`names.bg/bgCol/bgA`, `nameBg`; Straßen `road.lblBg/lblBgCol` + `rn.bgA`). `FAM_VER = 9`.
- Regionalatlas: Sonderwerte (|v| ≥ 1e7, z. B. 5555555555) werden übersprungen. Neue Kennzahl „Wohnfläche je Haushalt“ (Zensus s × h, abgeleitet).
- Bodenrichtwert: manueller Eintrag in 05 Kennzahlen (`P.brw` = {v, d, art, src}, Felder `#brwV/#brwD/#brwA`, „BORIS öffnen“ → bodenrichtwerte-boris.de). Kein automatischer Abruf: BORIS-BW-Endpunkt nicht bekannt (Nutzungsbedingungen: keine kommerzielle Nutzung), Bayern meist kostenpflichtig (WMS geoservices.bayern.de/wms/v1/ogc_bodenrichtwerte.cgi ungeprüft).
- Auswahl und Schrift getrennt: „Städte“ (`cities`, Landkarte/Makro: Schwellenwert, welche Kategorien `ct.*.on`, Stadtteile `dist.on`; Mikro: Zeile „Stadtteile“ `distsel`) wählt, „Städtenamen“ (`names`) nur Schrift + Hintergrund. Straßen: Autobahnen „Nummern zeigen“ (`rn.mwRef.on`), Haupt-/Nebenstraßen „Nummern“ (`rn.bRef.on`) + „Straßennamen zeigen“ (`road.lbl`), Wohnstraßen „Straßennamen zeigen“ (`rn.minor`); „Straßennamen“ (`rnames`) nur Schrift, Schilder, Hintergrund. `FAM_VER = 10`.
- Kartendarstellung: Ebenen „Projekttitel“ (`ptitle.on`, zusätzlich zu S.ovTitle/miTitle/mkTitle) und „Projektpunkt“ (`ppoint.on`). Gewässer: „Seen und Weiher beschriften“ (`water.lake`, `drawLakeNames` aus water_name, Schrift wie Flussnamen).
- Assetklasse `fue` (Forschung & Entwicklung): INFRA-Listenkategorien `uni` (Hochschulen) und `forsch` (Forschungseinrichtungen) mit `list` (je Name nur nächster Eintrag, `items[id].list`), Gruppe `wiss` (`thW`), Gewichte in KZPOL/ANB/ADW, `START_DEF` (Radius 3/5 km, Vorlage kontrast), Assistent-Kachel. `FAM_VER = 11`.
- Dossier-Karte: Einrichtungen als Kreise (statt Quadrate), auch in der Legende. Bodenrichtwert auch als Freitext (`P.brw.t`, Feld `#brwT`, Knopf `#brwNA` „nicht frei verfügbar – muss eingeholt werden“); ohne Zahl erscheint der Text in Tabelle, Dossier und Kopiertext.
- Stadtvergleich robuster: `cityArea` probiert nacheinander `cityNominatim` (Reverse zoom=10 mit Umriss), `cityOverpass` (is_in; `overpassQ(q, ok)` – leere Antwort eines Servers ohne Flächendaten gilt als Fehler, nächster Server), `cityRA` (Regionalatlas, amtliche Gemeindegrenze typ 5 mit Geometrie). Quelle in `P.kz.city.src`.
## Vorlagen nach Anlass (Nov. 2026, `FAM_VER = 12`)
- Vier sichtbare GIEAG-Vorlagen: `praesent` (Präsentation · Investor, Basis kontrast), `staedtebau` (Städtebau · Schwarzplan, Basis akzent), `vermarktung` (Wohnen · Vermarktung, Basis pastell + braune Schummerung auf der Landkarte), `gewerbe` (Gewerbe · Logistik · Region, Basis signal). Die sechs bisherigen sind `hide: true` (bleiben für bestehende Projekte).
- Feintuning durch Julius: erste Änderung an einer GIEAG-Vorlage legt die „Anpassung“ für alle drei Karten an (`mein_<fam>_<karte>`, `myId`, `famId`, `isTuned`, `guardFixed`); Kachel zeigt „angepasst“ und nutzt die Anpassung. Aktionen unter den Kacheln (`#famAct`, `famAction`): Original ansehen / Zu meiner Anpassung / Anpassung verwerfen / „Angepasste Vorlagen exportieren“ (JSON `atlas-vorlagen` mit `stDiff` je Karte).
- Fester Einbau: exportierte Unterschiede als `FAMS[fam].tuned = {ov, mi, mk}` eintragen (wird in `ensureFamilies` zuletzt angewendet), `FAM_VER` erhöhen. Danach kann Julius seine Anpassung verwerfen.
- Signalfarbe der Vorlage (`st.hi`) einstellbar an der Ebene „Projektpunkt · Signalfarbe“.
- Assistent empfiehlt: Wohnen → vermarktung, Büro/F&E → praesent, Light/Logistik → gewerbe.
- Geplant (Schritt 3): projektspezifische Optik – Stil je Projekt statt je Browser, Vorlage nur als Ausgangspunkt.
- Maßstäbe nach Lage (`START_DEF.scale`, `scalesByLage`, `autoScale` bei jedem gesuchten Ort und im Assistenten): städtisch Landkarte 1:500.000 · Makro 1:50.000 · Mikro 1:15.000 (in Großstadt ab 500.000 EW, 8 km: 1:10.000); ländlich 1:1 Mio. · 1:100.000 · 1:25.000. `isUrban`: Großstadt ≥ 500.000 in 18 km, ≥ 100.000 in 8 km, oder Stadt ≥ 40.000 in 3 km.
- Seen-Namen (`drawLakeNames`): nur Seen/Stauseen, keine Kneippanlagen, Denkmäler, Becken usw. (Namensfilter `NOT`), und nur Wasserflächen ab ca. 25 mm² auf dem Blatt (Fläche aus Kachelebene `water`).
- Zwei Zooms: Bildzoom (`vzoom`, Mausrad, − / 100 % / +, Maßstab bleibt) und Maßstabszoom (`stepScale`, Lupen `#sOut`/`#sIn` um `#barScale`, Umschalt + Mausrad; nächster Wert der Maßstabsauswahl der aktiven Karte).
- Projekttitel: ein Schalter = Ebene `ptitle.on` der Vorlage (Häkchen im Reiter Übersicht schaltet dieselbe Ebene; `S.*Title` nur noch mitgeführt). Zeilen `ptitle.lines` eine/zwei (ausgewogen)/auto (Umbruch bei `ptitle.maxw` mm); ohne Projektname erscheint die Straße aus `P.place`.
- Gewässerbeschriftung: Hauptschalter `water.lbl`, Arten `water.lRiver`/`lCanal`/`lStream` (Bäche) und `water.lake` (Seen ≥ 9 mm² Blattfläche) / `water.pond` (Weiher und Teiche ≥ 1 mm²); Gewässer ohne Fläche in der Kachel (kleine Maßstäbe) zählen als See.
## Drei Vorlagen als Reihe (Nov. 2026, `FAM_VER = 13`)
- Sichtbar nur noch `abstrakt` (1 · Abstrakt: Netzplan-Schema, Hauptachsen dunkelblau in einer Farbe, keine Vegetation, Wasser blass, kaum Schrift), `diagramm` (2 · Diagrammatisch: Gebäude dunkel, Straßen hell mit grauer Kontur, Grün als Punktraster `schwarzplan`, Bahn klassisch), `karto` (3 · Kartografisch: Vegetation `karte` – Wald grün auch auf der Landkarte, Wiesen, Felder warm, Bäume in der Mikrolage; Straßen farbig mit Kontur orange/gelb/weiß, Wasser blau mit Schatten, Schummerung braun, reich beschriftet).
- `praesent`, `staedtebau`, `vermarktung`, `gewerbe` jetzt `hide: true`. Assistent: Wohnen → karto, Büro/F&E/Light/Logistik → abstrakt.
- Feintuning eingebaut (`FAM_VER = 14`): `abstrakt.tuned` aus Julius' Export vom 27.11.2026. Im selben Export lagen nur noch Anpassungen der ausgeblendeten `praesent`/`vermarktung` – nicht eingebaut; `diagramm` fehlte.
- `karto` (3 · Kartografisch) basiert jetzt auf `pastell` (Vegetation `pastell`), `FAM_VER = 15`; Feintuning durch Julius folgt.
- „Aktuellen Kartenstil speichern als …“ (`#famSaveAs`, `famAction('saveas', fam)`): kopiert den Stil, den die drei Karten gerade zeigen, als `mein_<fam>_*` (Anpassung) – danach exportieren.
- `FAM_VER = 16`: `abstrakt.tuned` durch die spätere Fassung (Export 15:21) ersetzt (u. a. Mikrolage: Gebäude mit Schatten, Raster 250 m, Wasser dunkelblau, Grün als Punktraster; Landkarte mit Wald und Schummerung), `diagramm.tuned` neu (Makro: Siedlung dunkelgrau, ohne Gebäude, Schummerung 80 %, Raster 1 km).
## Aufgeräumt (27.11.2026)
- `FAMS` enthält nur noch `abstrakt`, `diagramm`, `karto` (+ `atlas` ausgeblendet für die Dossier-Karte); alle übrigen Familien werden nach der Definition gelöscht (`karto.st` = früheres `pastell.st`).
- Einmaliges Aufräumen beim Laden (`S.presetClean1`): Sicherung aller Presets in store `presetsBackup1`, Karten mit entfallendem Stil vorher als `mein_karto_*` gesichert, danach bleiben nur `gieag_*`/`mein_*` der verbliebenen Familien.
## Schonender Umgang mit OSM-Diensten, Mieten nach Assetklasse (27.11.2026)
- `DBC` = Zwischenspeicher in IndexedDB (`atlas-cache`, Einträge {t, v}, `prune(90)` beim Start). `nomJson(url, days)`: alle Nominatim-Abfragen über eine Warteschlange (≥ 1,1 s Abstand), Ergebnis gemerkt (Suche 30 Tage, Bundesland 365, Gemeindegrenze 180); bei 429/403/509 zehn Minuten Pause mit Hinweis. `overpassQ`: zusätzlich 24 h dauerhaft gemerkt (`'ovp:' + q`); `overpassRace` fragt den nächsten Server erst nach 7 s (vorher 2,5 s).
- Mieten: Zensus-Zeile nur noch bei Wohnen (Anzeige „Wohnmiete Bestand“, Quelle „alle laufenden Mietverträge – keine Marktmiete“). Neue Zeile „Marktmiete <Assetklasse>“ (`KZK` mit `mm: true`) aus manueller Eingabe je Assetklasse `P.mm[asset] = {v, v2, art, d, src, t}` (`MMART`, `mmSync`, `mmSet`, Felder `#mmV/#mmV2/#mmA/#mmD/#mmS/#mmT`); Gruppe `miete` jetzt auch bei Light Industrial und Logistik.
- Angebotsmieten Wohnen je Kreis (BBSR, über INKAR): Zeile „Angebotsmiete Wohnen (Kreis)“ (`KZK` mit `bbsr: true`, nur Wohnen), Daten aus `daten/mieten/bbsr_angebotsmieten.json` ({quelle, def, stand, de, kreise: {AGS5: {n, v, j}}}, `MBASE`, `bbsrData`), Kreis am Projektpunkt per Regionalatlas `typ = 3` (`kreisAt`, gemerkt), Ergebnis `P.kz.bbsr`; Quelle wird in der Zeile und im Kopiertext ausgewiesen. Datei fehlt noch → Zeile „BBSR-Daten noch nicht eingebaut“. Umwandlung des INKAR-Exports: `python3 tools/inkar_bbsr.py <export.csv|xlsx> [Jahr]` (aus dem Repo-Stamm).
- Zensuszeile heißt jetzt „Wohnmiete Bestand (Zensus 2022)“.
- Bodenrichtwert-Portal je Bundesland (`borisPortal`, `brwLabel`, `utm32`): Bayern → BayernAtlas am Projektort (UTM32-Koordinate `c=E,N`, `z=13`, Ebenen `BAYATLAS_L`/`BAYATLAS_LV` aus Julius' Link); BW → BORIS-BW, sonst BORIS-D, jeweils Adresse (`addrLines().line`) in die Zwischenablage. Nur Weiterleitung, kein automatisches Auslesen.
- Entwicklermodus (`?dev` in der Adresse oder Strg+Alt+D, store `devMode`): Kennung „DEV“ im Kopf (`#devB`), Hinweisfeld `#devNote` (`devCheck`) zum Datenstand: INKAR-Jahrgänge aus `daten/inkar/meta.json` ({jahrgaenge, geladen}; fehlt → Hinweis; jüngster Jahrgang < laufendes Jahr → „Jahrgang prüfen“), BBSR-Mietstand, Zensus-Fortschreibung ab 2028; „Gesehen“ blendet 30 Tage aus (store `devAck`). Beim Einbau neuer INKAR-Daten meta.json mitschreiben.
- „INKAR-Datei verkleinern“ (Dialog `#inkDlg`, `openInk`; im Entwicklermodus über die DEV-Kennung oder den Hinweis): liest die INKAR-Gesamt-CSV (~600 MB) lokal im Browser zeilenweise (UTF-8, sonst Windows-1252), behält Kopfzeile + Zeilen mit Suchbegriffen (`INK_KEYS`, store `inkKeys`, Umlaute vereinheitlicht), optional nur Zeilen mit einem Muss-Begriff (`#inkMust`), speichert `INKAR_Auswahl.csv` (UTF-8).
## INKAR-Kreiswerte (28.11.2026)
- Datei `daten/inkar/kreise.json` ({quelle, abruf, ind: {id: {n, u, d, j, jahre}}, n: {AGS5: Name}, v: {id: {AGS5: Wert | {Jahr: Wert}}}}) + `daten/inkar/meta.json` ({abruf, datenjahre, indikatoren}), erzeugt aus Julius' INKAR-Tabellenexport (breit: Zeile 1 Indikator, Zeile 2 Jahr, nur „Kreise“) mit `python3 tools/inkar_kreise.py <export1.csv> [<export2.csv> …]` (Auswahl `SEL`; 0 bei Preisen/Einkommen = fehlt). Schreibt auch `daten/mieten/bbsr_angebotsmieten.json` (Indikator „Angebotsmietpreise“, in Teil 1 nur ganze Euro, 2024).
- App: `inkData`, `inkRaw(id)` (liefert {v, land, where, jahr} für die vorhandene Regionalatlas-Darstellung `raw`), `inkLandMed` (Vergleich „Land“ = Median der Kreise im Bundesland), `loadInkar` (Kreis per `kreisAt`, `P.kz.ink`). Zeilen in `KZK` mit `ink: '<id>'` (Kaufkraft, Haushaltseinkommen, Medianeinkommen, Baulandpreise, Baugenehmigungen, Prognosen 2030/2045, Wanderungssaldo, Einpersonenhaushalte, Durchschnittsalter, Gewerbesteuer, Bruttoverdienst Prod. Gewerbe, Studierende), Gewichte in `KZPOL`; Quellenzeile „INKAR (BBSR), Kreise“.
- Entwicklerhinweis: INKAR-Abruf älter als 300 Tage → „neuen Jahrgang prüfen“.
- Teil 1 hat je Indikator nur ein Jahr (keine Zeitreihe); Pendler, Beschäftigte, Hochqualifizierte fehlen noch (Teil 2).
- INKAR-Werkzeug: breiter Suchbegriff-Vorschlag `INK_KEYS` (Knopf `#inkDef`), Ergebnis wahlweise gepackt (`#inkGz`, CompressionStream gzip → `INKAR_Auswahl.csv.gz`, ca. 1/10 der Größe); Dialog scrollbar.
- INKAR-Werkzeug speicherschonend: Treffer werden laufend (alle 4 MB) in einen gzip-Strom geschrieben statt gesammelt, Anzeige alle 0,3 s mit Pause für den Browser, Knopf „Abbrechen“ (`#inkStop`), Dateianfang wird sofort in der Vorschau gezeigt. Test: 212 MB in ~11 s.
- INKAR-Werkzeug läuft jetzt in einem Web Worker (`INK_WORKER`, Blob-URL, `inkW`): Seite bleibt bedienbar; erkennt den Aufbau – „breit“ (> 60 Spalten, Indikatoren im Kopf, 2. Zeile Jahre) → behält nur passende Spalten (+ erste 3), Zeilenfilter „muss enthalten“ auf den ersten 3 Spalten; „lang“ → Zeilenfilter wie bisher. Lange Zeilen ohne quadratisches Zusammensetzen (`pend`). Test: 180 MB breit in 2 s, 212 MB lang in ~11 s.
- INKAR-Dialog zeigt Kennung „Stand 28.11. · läuft im Hintergrund“ (Kontrolle, ob die Worker-Fassung geladen ist; alte Fassung im Browser-Zwischenspeicher → Strg+Umschalt+R). Test 600 MB lang: 16 s, Seite blockiert max. 8 ms.
## INKAR-Gesamtdatenbank mit Zeitreihen und Gemeinden (28.11.2026)
- Quelle: Julius' INKAR-Gesamtdatei (lange Form `Bereich;ID;Kuerzel;Indikator;Raumbezug;Kennziffer;Name;Zeitbezug;Wert`, 3,7 GB entpackt, gepackt 230 MB; nicht im Repo).
  Umwandlung: `python3 -I tools/inkar_gesamt.py <INKAR_Auswahl.csv.gz>` (Auswahl `SEL` nach Kürzel, 39 Indikatoren; Kreise ab 2005, Gemeinden ab 2013; Land/Bund direkt aus INKAR).
- Ausgabe: `daten/inkar/kreise.json` (v[id][AGS5] = {Jahr: Wert}, `land[id][LL]`, `de[id]`, `ind[id].gem`), `daten/inkar/gemeinden/<LL>.json` (n, v[id][AGS8]), `meta.json` (+ gemeinden, jahrgang), `daten/mieten/bbsr_angebotsmieten.json` (mit `reihe`, `de`).
- App: `admAt(lon, lat, typ)` (Regionalatlas typ 3 Kreis / 5 Gemeinde, `kreisAt` = typ 3), `inkGem(land)` lädt Gemeindedatei bei Bedarf (`INKG`), `inkRaw` nimmt Gemeinde, wo vorhanden, sonst Kreis (`lvl`), Land im selben Jahr aus `INK.land`, `inkTrend` (Entwicklung ~10 Jahre), Anzeige „+29 % seit 2013“ bei `KZK.tr`. `P.kz.ink.gem` (AGS8, 12-stelliger Regionalschlüssel wird umgerechnet).
- Neue Zeilen: Steuerkraft, Pendlersaldo, Arbeitsplatzzentralität (ersetzt Pendler-Platzhalter), Neubau MFH, Haushalte mit Kindern, Beschäftigte am Arbeitsort (Summe, ohne Vergleich), Akademiker-, Unternehmensdienste-, IT-, wissensintensive Industrie-Anteile, BIP je Erwerbstätigen, Gigabit-Anschluss. Platzhalter „Mietentwicklung“ und „Kaufpreise Bauland“ entfallen (Angebotsmiete zeigt jetzt die Entwicklung).
- Angebotsmieten in INKAR nur in ganzen Euro.
## Fahrplan (Julius, 28.11.2026) – nächste Sessions
1. **Planungsrecht als Kennwerte** (neue Gruppe im Dossier): Flächennutzungsplan/Widmung, B-Plan an der Adresse (ja/nein, Nr., Link), Milieuschutz/Erhaltungssatzung (Aufteilungsverbot), kommunale Satzungen (Stellplatz-, Gestaltungs-, Baumschutzsatzung …).
   Quellen prüfen: BayernAtlas / Geoportal Bayern (Bauleitplanung, XPlanung – Abdeckung lückenhaft), Geodatenservice München (Bebauungspläne, Erhaltungssatzungsgebiete, FNP – WMS/WFS, Open Data), BW: Geoportal BW/XPlanung. Nur Abfrage am Punkt (WMS GetFeatureInfo / WFS) bzw. Weiterleitung, Nutzungsbedingungen je Dienst prüfen.
   Satzungen ohne Geodienst: je Gemeinde Liste mit Link + manueller Eintrag (wie Bodenrichtwert), Status „geprüft am …“.
2. **Oberfläche aufräumen**: Bestandsaufnahme aller Bereiche, Häufiges nach vorn, Selteneres hinter „Mehr“, einheitliche Begriffe, Entwicklerfunktionen nur im Entwicklermodus.
3. **Siedlungsflächen mit Schraffur und Halbton** (wie Vegetation: `half-s/m/l`, Schraffuren), je Nutzungsart (Wohnen, Gewerbe, Industrie) unterscheidbar.
4. **Vorlagen stark verbessern** (abstrakt / diagrammatisch / kartografisch): Karto-Feintuning von Julius steht noch aus; Vorher-Nachher-Vergleich je Maßstab.
5. **Dossier entschlacken**: geführtes Intro („Welche Daten zeigen?“ – Themenblöcke je Assetklasse an/aus, Kurz/Standard/Ausführlich), Diagramme statt Tabellenzeilen (Zeitreihen INKAR als kleine Linien, Vergleich Gemeinde/Land/Bund als Balken, Altersstruktur, Lageindex), Auswahl im Projekt speichern.
## Schummerung und Höhenlinien im Hintergrund (28.11.2026)
- Höhenlinien sind jetzt eine Kartenebene im Stil (`contourGeo(kind)` → GeoJSON-Quelle `contours`, Ebene `contour`, Hauptlinien über Eigenschaft `i`), nicht mehr auf dem Overlay (`drawContours` ungenutzt).
- Schummerung (`hill`) und Höhenlinien werden in `styleFor` über `bgAt()` vor der ersten Wasser-/Linienebene eingefügt: über Siedlungs- und Vegetationsflächen, unter Wasser, Straßen, Bahn, Gebäuden, Beschriftungen. Gilt auch im Export.
- Stil-Vergleich `styleSig` vergleicht die Höhenliniendaten nur über ihren Schlüssel (`_k`); nach dem Laden neuer Höhendaten `setData` statt neuem Stil.
## Siedlungsflächen mit Muster, Stil-Export je Karte (29.11.2026)
- Siedlungsflächen: neue Einstellung `settle.fill` (Standard `green` = Fläche; `dots`, `hatch`, `green-dots`, `green-hatch`, `half-s/m/l`), Auswahl „Darstellung“ an der Ebene Siedlungsflächen in allen Karten.
  Makro/Mikro über `lc('settle', …)` (Quelle `landuse`, Musterebene `settle-pat`); reine Muster in voller Farbe, Fläche aufgehellt wie bisher bei Einzelgebäuden.
  Landkarte (`drawSettlements`, Canvas): Flächen auf Hilfsblatt, dann mit `patImage` gefüllt (mm-Maß aus `W / fmt('ov').w`).
- Vorübergehend: Knopf „⇩ Stil dieser Karte exportieren“ (`[data-p=exp]` im Stil-Reiter) → `ATLAS_Stil_<Karte>_<Vorlage>_<Datum>.json` ({app: 'atlas-kartenstil', karte, vorlage, name, fam, massstab, st (vollständig)}). Julius sammelt die Dateien aller Karten; Claude baut sie als Satz fest ein (`FAMS[fam].tuned` bzw. neue Familie), danach Knopf wieder entfernen.
## Entscheidungen Markt- und Standortanalyse (29.11.2026)
- Dossier gliedern nach Makro · Mikro · Grundstück/Planungsrecht · Markt · Fazit. Scoreboard bewertet nur flächendeckend objektiv Messbares (Makro, Mikro, später Risiken) gegen feste Bezugswerte (Deutschland bzw. feste Entfernungsschwellen), je Assetklasse immer gleiche Faktoren; Markt/Grundstück/Wettbewerb erscheinen, zählen aber nicht.
- Zielbild: internes Tool, Ergebnisse aber extern vorzeigbar (z. B. drei Grundstücke für Mixed Use Wohnen/Einzelhandel/Büro einem externen IC vorlegen) → mehrere Nutzungen je Standort und Vergleich mehrerer Standorte vorsehen; Assetklasse Einzelhandel fehlt noch.
- Kein RIWIS bei GIEAG; Anschaffung, sobald ATLAS es nötig macht – Schnittstelle im Hinterkopf behalten.
- Reihenfolge: 1. Planungsrecht · 2. OSM-Abgleich stabilisieren (läuft laut Julius nicht stabil genug) · danach Scoreboard/Dossier · später Lärm, Hochwasser, ÖPNV-Takt.
- Julius 29.11. abends: Bayern-Landesportal Bauleitplanung (abgelöst durch DiPlanung, 1.11.2026) NICHT einbauen. Grundsatz: alles Manuelle ist ein Kann, kein Muss – eine erste Analyse muss allein mit automatisch bezogenen Werten auskommen, danach geführte manuelle Verfeinerung.
- Gewichtung Wohnen (Vorschlag nach Julius' Reihenfolge): Nachfrage & Demografie inkl. Haushalts-/Wohnungsgrößen 25 % · Mikrolage 25 % (Punktesystem Erreichbarkeiten, urban/ländlich unterschiedlich) · Markt 25 % · Erreichbarkeit 12,5 % · Kaufkraft 12,5 %.
- Julius 29.11. (2): Luftlinie reicht. Haushaltsgrößen/Demografie = kein Lagekriterium, sondern Indikator für das Produkt (zeigen, nicht bewerten). Markt gegen die Region bewerten (Deutschland nur informativ); steile Mietentwicklung positiv; wenig Leerstand positiv (v. a. Büro, bei Wohnen kaum relevant); Bauland gegen Region; Angebotslücke (Bevölkerung/Haushalte vs. Fertigstellungen) berechnen, wenn möglich. Die drei Stärken/drei Schwächen im Dossier beibehalten.
- „Region“: INKAR-Gesamtdatei enthält auch Raumordnungsregionen, BBSR-Mittelbereiche, Arbeitsmarkt-, Großstadt-, Metropolregionen – Zuordnung Kreis/Gemeinde → Region fehlt noch (BBSR-Referenztabelle Raumabgrenzungen).
- Planungsrecht-Test (`PR_TESTS`, `prProbe`, `#prTestGo/#prTestUrl/#prTestOut/#prTestCopy` in „Hilfe & Diagnose“): GetCapabilities + GetFeatureInfo am Projektpunkt je abfragbarer Ebene (max. 25), Bericht zum Kopieren. Dienste: München plan-WMS, Bayern Denkmal-WMS, altes Bayern-Umringe-WMS (nur zur Kontrolle), eigener Dienst per Adresse. DiPlanung: kein landesweiter Abfragedienst gefunden (Pläne nur je Verfahren als WMS/WFS über DiPlanCockpit).
- Planungsrecht-Test: Zeitlimit 12 s je Abruf (`fetchT`), Ebenen parallel mit Fortschritt, Hinweis ohne Projektpunkt.
- Julius hat einen RIWIS-Testzugang (Markt-Baustein: Import von RIWIS-Exporten prüfen, Lizenz für externe Weitergabe beachten).
- Zensus 2022 im 100-m-Raster hat Wohnungen nach Fläche (`dwelling_space`), nach Raumzahl (`dwelling_rooms`), Haushaltsgrößen-Gruppen (`household_size_group`) – in z22data (github.com/jslth/z22data, Ordner z22_data_100m) vorhanden, noch nicht in unseren Kacheln.
- Bautätigkeit: nicht „wenig Neubau = gut“ an sich, sondern Angebotslücke (Bedarf aus Bevölkerungs-/Haushaltswachstum minus Fertigstellungen) bewerten.
## Wohnlagequalität als Kartenebene (29.11.2026, Version 1)
- Idee nach RIWIS-„Wohnlagequalitäten“: Zensus-Raster-Merkmal `wl` („Wohnlagequalität (Index)“, `ZATTR.wl` mit `comp`/`cls`) im Mapping → Zensus-Raster.
- `WL_PARTS` (Nettokaltmiete ×3, Wohnfläche je EW ×1,5, Eigentümerquote ×1, Einwohnerentwicklung ×1, Leerstand ×0,5 negativ); je Merkmal Rang unter den Zellen im Ausschnitt (Zellen ab 3 EW), gewichtetes Mittel (mind. Gewicht 2,5), Glättung über 8 Nachbarn (`wlCells`); fünf Klassen nach Quantilen: einfach · mittel · gut · sehr gut · Spitzenlage; Legende „Wohnlage“, Fuß „Zensus 2022 · relativ zum Ausschnitt“.
- Test München (9 Kacheln, 26.000 Zellen, 160 ms): Ø Bestandsmiete steigt mit der Klasse von 7,4 auf 19 €/m².
- Version 2 geplant: OSM-Faktoren je Zelle (Nähe Grün/Wasser, Nahversorgung, ÖPNV; Abstand zu Hauptverkehrsstraßen, Bahn, Gewerbe/Industrie als Lärm-/Störungsersatz), Bezug wahlweise Gemeinde statt Ausschnitt.
## Dossier neu: A4-Seiten, Scoreboard, Diagramme (29.11.2026)
- Immer die ausführliche Fassung. `paginate(box, blocks, foot)`: Blöcke (`{h, brk, cls}`) werden in einem unsichtbaren Messblatt (`#dosMeasure`, `.dosm`) auf A4-Seiten (`.dpage` 210×297 mm, Inhalt `.dpin` 263 mm, Fußzeile `.dpno` mit „Seite x von y“) verteilt; kein Block wird geteilt. Druck: `@page margin 0`, `.dpage` = eine Druckseite (Browser-Druck auf 100 %/„Standard“, Ränder „Keine“).
- Seitenfolge: 1 Kopf + Kernwerte + Karte (`kzmap` 78 mm fest) + Scoreboard (`scoreHtml`) · 02 Makrolage (Indexlinien Bevölkerung/Kaufkraft/Beschäftigte, Prognosebalken) · 03 Mikrolage (`distChart` Entfernungen mit Schwellen, Fahrzeiten) · 04 Grundstück/Planungsrecht (Steckbrief `PR_ITEMS` aus `P.pr[key] = {t, src, d}`, Bodenrichtwert) · 05 Markt (Angebotsmiete, Bauland, Angebotslücke `supplyGap`) · 06 Produkthinweis (Altersstruktur, Haushalte; Wohnungsgrößen folgen) · 07 Fazit (`fazitAuto`, editierbar, gespeichert in `P.fazit`) · 08 Anhang Bewertung je Faktor (`scoreTable`) · 09 Anhang Detailtabellen (bisherige Tabellen, je Tabelle ein Block).
- Scoreboard: `SCORE[asset]` = Themen (Gewicht %) mit Faktoren (`SF`: ink rel/diff gegen Land, trend gegen Landestrend, rent/rentTr (BBSR), zen gegen Deutschland, mik (Luftlinie, `MIK` Schwellen Stadt/Land), anb (Straßen-km, `ANB`), gap). 0–100 Punkte, 50 = Vergleichsraum; Thema = gewichtetes Mittel, Gesamt = Themengewichte; Datenabdeckung; drei Stärken (≥ 65) / drei Schwächen (≤ 35). `SCORE_FINAL`: nur Wohnen abgestimmt, übrige „vorläufig“. Vergleichsraum vorerst Bundesland (Raumordnungsregion folgt).
- Diagramme als SVG (`lineChart`, `barChart`, `distChart`, `stackChart`), Kürzel `landK()` gegen abgeschnittene Beschriftung, `cut()`.
- Alte Lageindex-Darstellung (`kzScore`, `lageHtml`) nur noch Rückfall, wenn kein Scoreboard berechenbar.
## Dossier: Ampelregler, Erreichbarkeit, Wohnungsgrößen (29.11.2026, abends)
- Scoreboard: Gesamtwert als großer Ampelregler (rot–gelb–grün, `ampel(p, 'sbs0')`), darunter je Bewertungskriterium ein kleiner Regler (`sbs1`); Gesamt = gewichtetes Mittel. Stärken/Schwächen rechts.
- 03 Mikrolage ohne Diagramm: Tabellen `accRows`/`accTable` (Nahversorgung und Infrastruktur · Verkehrsanbindung) mit Entfernung, bestem Verkehrsmittel (`bestMode`: zu Fuß ≤ 12 min (auch bei gerouteten Fußwegen), sonst Rad ≤ 15 min, sonst ÖPNV (geschätzt, nur mit Halt ≤ 1,2 km) oder Auto (Routing)) und Ampel `RATE` (optimal ≥ 80 · sehr gut ≥ 55 grün · gut ≥ 30 gelb · verbesserungsfähig rot) aus denselben Punkten wie das Scoreboard.
- Zensus-Kacheln ergänzt (`tools/zensus_wohnungen.py <parquet-Ordner>`, Daten aus z22data): w1..w5 Wohnungen nach Räumen (1–2, 3, 4, 5, 6+; Räume inkl. Küche), g1..g5 Haushalte nach Größe (1–5+), f Ø Wohnungsgröße m² ×10; `de.json` mit `w`, `g`, `f`. `zSum` liefert `wr`, `hg`, `f`; `P.kz.zv = 2` (ältere Ergebnisse werden neu berechnet).
- 06 Produkthinweis: Ringdiagramme `pieChart` (Wohnungen nach Räumen mit Ø m², Haushalte nach Größe), je Klasse Radius und Deutschland.
## Dossier neu gegliedert, Wohnlage am Standort, Gebäudebestand (29.11.2026, spät)
- Reihenfolge (Julius): 01 Übersicht (Kopf, Kernwerte, Karte, Scoreboard) · Grundstück und Planungsrecht (nur wenn Angaben in `P.pr`/`P.brw`) · Markt (mit Unterabschnitten `.dsub` Produkt und Gebäudebestand) · Mikrolage · Makrolage · Fazit · Anhang. `dossierSections` sammelt in `SEC.{pr,mkt,prod,mik,mak,fz}`; Nummern fortlaufend in `renderKz`.
- Wohnlage am Standort (`wohnlageAt(cx, cy)`, `P.kz.wl`, `wlHtml`): Wohnlage-Index (`wlCells`) für alle Zellen im Umkreis 15 km, Standort = Zellen im Umkreis 300 m, Rang nach Einwohnern → Klassen einfach · mittel · gut · sehr gut · Spitzenlage (Quintile), dazu Rang je Merkmal. Ersatz für die Raumordnungsregion, bis die Zuordnung vorliegt.
- Zensus-Kacheln zusätzlich: y1..y9 Einwohner nach Alter (10er-Gruppen), t1..t8 Wohngebäude nach Typ (EFH frei/DHH/Reihenhaus, ZFH, MFH 3–6/7–12/13+, andere), k1..k7 Heizenergie (Gas, Öl, Fernwärme, Wärmepumpe/Solar, Holz/Biomasse, Strom, Kohle/keine); `de.json` mit `y`, `t`, `k`. `zSum` liefert `ag`, `gt`, `he`; `P.kz.zv = 4`. Zensus-Ordner jetzt ~540 MB (GitHub-Pages-Grenze 1 GB beachten).
- Diagramme: `ageChart` (Altersverteilung als Glockenkurve, Radius vs. Deutschland), `shareBars` (Anteile mit Deutschland-Strich: Gebäudetyp, Baujahr), `pieChart` für Heizenergie (bis 8 Klassen).
- Dossier-Karte mit eigenem Stil `DOS_ST` (Julius' Export „2 · Diagrammatisch · Makrolage (eigene)“, 29.11.2026), als nicht gespeicherte Vorlage `S.presets.__dossier` (nicht aufzählbar, erscheint in keiner Liste); kein Graustufenfilter mehr, Wasserschatten und Raster (1 km, beschriftet) werden mitgezeichnet. Maßstab weiter nach Radius (`shotPlan`). `gieag_atlas_mk` wird dafür nicht mehr gebraucht.
- Seite 1 (Übersicht) = ein Block aus Kopf, Kernwerten, Karte (74 mm) und Scoreboard – bleibt immer zusammen; Gliederung erst danach. Dossier-Karte bei 1 km Radius 1:30.000 (shotPlan).
- `loadInfra`: Treffer außerhalb des abgefragten Umkreises (×1,15) werden verworfen (`bad`, Zwischenspeicher der Abfrage geleert); fehlt danach eine Einrichtung, zeigt die Erreichbarkeit „über <far>“ in Rot statt unsinniger Entfernungen. Ursache der 200-km-Werte (Friedrichshafen) noch offen.
- `DOS_ST` ersetzt durch Julius' Feintuning (22:37, Raster aus). Diagnose „Einrichtungen am Projektort prüfen“ (`#infTestGo`, `#infTestOut`, in „Hilfe & Diagnose“ über dem Planungsrecht-Test): fragt Supermärkte in 1,5 km bei allen Overpass-Servern einzeln ab (ohne Zwischenspeicher) und listet das gespeicherte Infrastruktur-Ergebnis; Bericht in die Zwischenablage.
## OSM-Abfragen stabiler (29.11.2026, nachts)
- Befund Julius (Friedrichshafen): alle Overpass-Server gleichzeitig unbrauchbar – overpass-api.de 429 (zu viele Anfragen), mail.ru HTML-Fehlerseite, private.coffee und kumi ohne Antwort in 30 s.
- `overpassQ`: Abfragen laufen nacheinander (`ovChain`); Server mit 429/5xx/Fehlerseite 3 min gesperrt (`OVCOOL`) und übersprungen.
- `loadInfra`: fällt Overpass aus → `infraFromTiles(Z, R)`: unsichtbare Karte (Zoom 14, Umkreis bis 2,5 km), POIs der OpenFreeMap-Kacheln über Unterklassen (`TILE_INF`), Ergebnis `P.kz.infra.src = 'tiles'` (ohne Einzelhandels-Anzahl).
- `computeKpi`: ohne Overpass weiter mit festen Zielen (Flughafen, Messe, Zentren); Bahnhof/Autobahn fehlen dann.
- Einrichtungen jetzt zuerst aus den Kartenkacheln (`infraFromTiles` liefert `out`), Overpass nur noch für Kategorien, die im Umkreis 2,5 km fehlen (eine Abfrage im weiten Umkreis), und als Rückfall, wenn die Kacheln nichts liefern. Stadtvergleich-Wiederholung nach Fehler erst nach 10 min (vorher 1 min).
## Planungsrecht automatisch, Bayern und München (29.11.2026, nachts)
- `loadPR` (beim Rechnen der Kennzahlen, `prStale`): Bayern (`P.kz.ink.ags` 09… bzw. `P.region`) → Denkmalliste BLfD (`einzeldenkmalO`, `bauensembleO`, `bodendenkmalO`, Textausgabe „schluessel = 'wert'“); München (Kreis 09162) → Geoportal München plan-WMS (JSON): B-Plan in Kraft / in Aufstellung (`vagrund_baug_umgriff_veredelt_in_kraft/_in_aufstellung`, kein Treffer → „voraussichtlich § 34 BauGB“), Erhaltungssatzung `satz_erhalt_poly`, Sanierungsgebiet `satz_sanierung_poly`, Baumschutz `unb_baumsch_poly_2025_gesamt`, Umlegung, Stellplatzsatzung (stadtweit). Ergebnis `P.prAuto = {v: 2, lon, lat, at, items}`; manuelle `P.pr` haben Vorrang. FNP im München-Dienst nicht abfragbar (`g_fnp` ohne Sachauskunft). Attribute der München-Ebenen noch ungeprüft (`prTxt` nimmt Name/Nummer/Datum-Felder).
- Einrichtungen aus Kacheln ohne Treffer: `unk` → „nicht ermittelt“ (grau, ohne Bewertung); erst Overpass bestätigt `far` („über … km“, rot).
- `computeKpi`: Kleinstadtzentrum (`zt`, ≥ 20.000 EW) nur noch, wenn der Standort nicht in der Großstadt selbst liegt (Ort aus `P.place`/`P.addr`/`P.kz.city`) und die Kleinstadt näher ist als die Großstadt (Julius: Solln → nicht Unterhaching). `P.kpiAt.v = 2`, ältere Ergebnisse werden neu berechnet.
- Flächennutzungsplan München: `prLayers(wms, re, not)` sucht abfragbare Ebenen im Ebenenverzeichnis des gesamten Geoportals (`https://geoportal.muenchen.de/geoserver/wms`, 30 Tage in `DBC` gemerkt) nach „Flächennutzung/fnp“ (ohne Änderungs-/Erklärungsebenen) und fragt bis zu 6 davon am Punkt ab → `prAuto.items.fnp`. `P.prAuto.v = 3`.
- Berechnungsliste 01 Projekt: Zeile „Planungsrecht“ (`#ci_pr`, Knopf `#calcPr` = neu abfragen, Status ✓ / „noch keine Dienste angebunden“).
- Fehler behoben: nächste Messe wurde mit der Flughafen-Sortierung (`byD`, anderes Listenformat) bestimmt → immer Messe München. Jetzt eigene Sortierung für `MESSEN` ([Name, Breite, Länge]); `P.kpiAt.v = 3`. Ampelbegriff Rot heißt jetzt „ungünstig“ statt „verbesserungsfähig“ (`RATE`).
- FNP München: zuerst Sachauskunft direkt auf der Gruppe `g_fnp` (plan-WMS), sonst Suche im Ebenenverzeichnis. `P.prAuto.v = 4`. Planungsrecht-Test hat einen eigenen Block „München · Flächennutzungsplan suchen“ (g_fnp als JSON und Text, passende Ebenen im gesamten Geoportal mit Abfrage, gespeicherter Stand); München-Ebenenliste im Bericht gekürzt. Julius' Prüfpunkt: Edelweißstraße 3, München – erwartet WA.
## Dossier-Karten und Mietniveau (29.11.2026, spät)
- Übersichtskarte (Seite 1) ohne Diagrammelemente: `composeShot(B, mode)` – `ov` = nur Grundkarte, Projektpunkt mit Name, Maßstab, Nordpfeil (Radius/Einrichtungen nur noch in Modus `radius`, derzeit ungenutzt). Bildunterschrift „Projektstandort“.
- Erreichbarkeitskarte (`mapShot2`, `SHOT2`, `DOS2` 84 × 98 mm, `shot2Plan`: Maßstab so, dass die nächsten Einrichtungen bis 2,5 km passen, 1:5.000–1:25.000): `renderBase(opt)` jetzt mit Parametern ({sc, wmm, hmm, key, bld, ret}) und Gebäudeumrissen aus den Kacheln; `composeShot(B, 'mik', mikMarks())` färbt das Gebäude der nächsten Einrichtung je Kategorie (`ACOL`) ein, keine Punkte, Legende mit Farbfeldern. Einrichtungen speichern dafür `at` (Koordinate der nächsten).
- 03 Mikrolage: links schmale Tabelle Nahversorgung (Farbfelder wie Karte, `.dacc.narrow`), rechts Karte (`.dmik`); darunter Wohnlage und Verkehrsanbindung.
- Markt (Wohnen): `rentChart` = Mietentwicklung als Verlauf bis 15 Jahre (Angebotsmiete Kreis/Land/DE aus INKAR, Fläche unter der Kreislinie, Fortschreibung bis zum laufenden Jahr gestrichelt mit Ø-Steigerung der letzten ≤ 10 Jahre), Bestandsmiete Zensus 2022 als Rauten (Radius/Stadt/DE), Mietspiegel als Quadrate (aus `P.mm.wohnen` mit Art `spiegel`, Jahr aus `d`); rechts Kästchen (`.rbox`): Mietsteigerung p. a. (Prognose = Trend), Angebotsmiete laufendes Jahr (fortgeschrieben), Mietspiegel, Bestandsmiete Radius (% der Stadt). Nur Dunkelblau mit Deckkraftstufen (keine SVG-Verläufe: doppelte IDs im Druck). `zSum` liefert zusätzlich `rq` (Mietspanne), `P.kz.zv = 5`.
- Erreichbarkeitskarte jetzt über die ganze Seitenbreite (`DOS2` 170 × 100 mm), Tabelle Nahversorgung darunter (volle Breite, Farbfelder). Häufungen: ab 3 Einrichtungen einer Art im Kartenausschnitt (`infra.items[id].pts`) wird um jede ein weicher Fleck (90 m, Deckkraft 16 %, weichgezeichnet) in der Kategoriefarbe gelegt – dichte Bereiche erscheinen leicht schattiert; eingefärbte Gebäude der nächsten Einrichtung darüber.
## Raumordnungsregionen (30.11.2026)
- Zuordnung Kreis → Raumordnungsregion aus Julius' BBSR-Datei „raumgliederungen-referenzen-2023.xlsx“ (Blatt Kreisreferenz, `KRS2023`, `KRO2023`, `KRO_NAME`; 96 Regionen; ROR-Kennziffer 4-stellig wie in INKAR, z. B. München 0910).
- `tools/inkar_gesamt.py <INKAR.csv.gz> <referenz.xlsx>`: `kreise.json` jetzt zusätzlich mit `kro` {AGS5: ROR}, `rorN` {ROR: Name}, `ror[id][ROR]` = Zeitreihe direkt aus INKAR (Raumbezug „Raumordnungsregionen“); Angebotsmiete gibt es in INKAR nicht je Region → Mittel der Kreise, gewichtet mit Einwohnern (`ind.amiete.rorCalc`).
- `tools/zensus_regionen.py <kreise.geo.json> <referenz.xlsx>` → `daten/zensus/regionen.json` (180 KB): Zensus-Werte je Kreis und je Region (p, d, r, rq, ag, wr, hg, gt, b, he, f), Zellen per Punkt-in-Fläche den Kreisen zugeordnet (Kreisgrenzen BKG VG250 aus npm-Paket `german-administrative-areas`, EPSG:25832 → 3035; Summe 82,6 Mio. EW). Laufzeit ~4 min.
- Noch nicht in der App verwendet – folgt mit dem Umbau Seite 2 (Markt) nach Julius' Designhinweisen; danach Vergleichsraum im Scoreboard und Wohnlage auf die Region umstellen.
## Markt-Seite neu (30.11.2026, Julius' Designvorgabe)
- Seite 2 = nur Markt (Wohnen, `marketBlocks()`), direkt nach der Übersicht; danach Planungsrecht, Mikro, Makro, Fazit. Inhalt: `rentChart2` (Angebotsmiete Kreis/Region/DE als Linien, Kreis mit Fläche und Schatten, Fortschreibung bis heute; Bestandsmiete 2022 Radius/Region/DE als Punkte; Mietspiegel als Quadrat) + drei Kacheln `.mbox` (Angebotsmiete laufendes Jahr, Mietsteigerung p. a., Mietspiegel – ohne Eintrag leere weiße Fläche) · `donut` Wohnungen nach Räumen (Mitte Ø m² fett) und Haushaltsgrößen (Mitte Ø Personen) · `capsBars` Gebäudetyp und Baujahr (Radius dunkle Kapsel mit Schatten, Region helle Kapsel dahinter, Deutschland Punkt) · `ageChart2` Demografie (Radius Fläche, Region Linie, DE gestrichelt) · `donut` Heizenergie. „Weitere Marktkennzahlen“ (Bauland, Angebotslücke, Marktmiete) danach.
- Gestaltung: Blau-Welt `BLUES`, Schlagschatten per SVG-Filter `fxDef()` (eindeutige IDs `fxN`; Druckkopie benennt sie in `pfxN` um, sonst greift der Filter der ausgeblendeten Bildschirmfassung), Transparenzen, Ring mit Beschriftungslinien (große % in Segmentfarbe, Bezeichnung + DE darunter).
- Mietentwicklung nach Julius' zweiter Vorlage: vertikales Raster je Jahr (alle zwei Jahre kräftiger und beschriftet), horizontales Raster nur noch hauchdünn, weicher tiefer Schlagschatten unter Kreis- und Regionslinie (eigener Filter dy 7, Weichzeichnung 4,5), Messpunkte auf der Kreislinie weiß umrandet.
- Diagrammköpfe einheitlich (`cHead(t, sub, k)`): Titel 10,5 dunkelblau fett, darunter eine Zeile Erklärung · Zahlenbasis · Quelle; `k` gleicht unterschiedliche Diagrammbreiten aus (Bezug 330 Einheiten auf halber Seitenbreite), damit alle Titel auf dem Blatt gleich groß sind.
- Ringdiagramme ohne weiße Trennlinien; Schichtung über eigenen Schatten je Segment (größerer Anteil = „höher“, weiterer/weicherer Schatten, wird zuletzt gezeichnet).
- Region: `regionOf()` (ROR aus `INK.kro`, Zensuswerte aus `ZC.reg` = `daten/zensus/regionen.json`, INKAR-Reihen aus `INK.ror`). Alte Funktionen `rentChart`, `pieChart`, `shareBars`, `ageChart` nur noch Rückfall.
- Gebäudetyp/Baujahr (`capsBars`) jetzt als Säulen nach Julius' Vorlage (30.11.): je Klasse Radius dunkelblau + Region hellblau (#A9C1E4) dicht nebeneinander, Schlagschatten seitlich nach rechts (eigener Filter dx 3,2), Deutschland als weißer Punkt, größter Radiuswert groß (12 + kleines %), Kurzbeschriftungen zweizeilig über `o.short` (`|` = Umbruch). Größe unverändert (330 breit).
## Markt-Seite, zweite Runde (30.11.2026, mittags)
- Blautöne aus Julius' Säulenvorlage: `IMGB` (hell → dunkel #78C1EC … #062A4B), `BLUES` daraus neu (Ringe), `BLIGHT` = helle Töne (Beschriftung dann #1888BF). Linien: Kreis #0B3C6B, Region #1888BF, DE grau gestrichelt.
- `capsBars` wieder waagerecht (Julius: „von links nach rechts“): Radius als bündige Balken in IMGB-Abstufung je Zeile mit Schlagschatten (dx 2,2/dy 2,4), Region hellblau (#A9D8F3) als Stufenfläche dahinter, bei kleinerem Regionswert als hellblaue Marke im Balken; Deutschland weißer Punkt; größter Wert groß.
- `donut(…, { cmp })`: dünner Vergleichsring außen (R+6 … R+11, Deckkraft 55 %) mit Region, sonst Deutschland; Beschriftung „Region x %“; Untertitel „· Außenring: Region“.
- `vGrid`: senkrechtes Raster aller Liniendiagramme gestrichelt, alle zwei Jahre (Miete, Bauland; Demografie je Altersgruppe).
- `baulChart()`: Baulandpreise als Verlauf (INKAR `baul`, Gemeinde/Kreis, Region `INK.ror.baul`, DE; bis 2022), Bodenrichtwert aus `P.brw` als oranges Quadrat im Stichtagsjahr; Kacheln Baulandpreis letztes Jahr · Preissteigerung p. a. · Bodenrichtwert (leer ohne Eintrag). Steht am Ende der Markt-Seite; Bauland- und Angebotsmieten-Kleindiagramme unter „Weitere Marktkennzahlen“ bei Wohnen entfallen.
- Abgestimmt (30.11., nachmittags): eine gemeinsame Legende oben auf der Markt-Seite (`mLegend`: Radius dunkel · Region hellblau · Deutschland Punkt/gestrichelt), Einzellegenden in Balken und Demografie entfallen. Farbcodes zentral `MC` (rad #0B3C6B, reg #62AEE3, regF #C4E5F8, de #8A97AB) in allen Markt-Diagrammen. Ringe: Vergleichsring mit gleichem Innenradius wie der Hauptring, reicht 8 Einheiten weiter, liegt blass (28 %) dahinter – kein abgesetzter Außenring. Balken nur noch in den dunklen Vorlagentönen, ohne Regionsmarke im Balken.
- Ring-Beschriftungslinien: vom Text waagerecht bis zum Knick (R+18), dann schräg auf den mittleren Radius des Segments ((R+r)/2), Endpunkt als kleiner weißer Punkt.
- Ring-Linien ohne Endpunkt. Markt-Seite: Baulandpreise (`baulChart`) jetzt vor der Mietentwicklung, direkt unter der Legende.
## Makrolage neu (30.11.2026)
- `makroBlocks()` (ersetzt die alten Kleindiagramme, die nur noch Rückfall sind): eigene Seite (Block mit `brk`; `dossierSections` übernimmt `brk` jetzt auch für spätere Abschnitte), Legende `mLegend(rg, locN)` (Standort = Gemeinde, sonst Kreis), vier Kacheln `.mtiles` (Einwohner + Entwicklung · Prognose bis 2045 Kreis/Region/DE · Kaufkraft €/EW + Index DE · Beschäftigte am AO + Entwicklung + Pendlersaldo).
- `tsChart(title, sub, loc, reg, de, o)`: Zeitreihe im Markt-Stil (Standort dunkel mit Fläche/Schatten, Region hellblau, DE gestrichelt, Raster `vGrid`), `o.idx` Index erstes gemeinsames Jahr = 100, `o.proj` gestrichelte Prognose ab 2022 (Faktoren aus `prog30`/`prog45` je Ebene, Kreiswert auf die Standortlinie übertragen) mit hinterlegter Fläche „Prognose (Kreis)“.
- Diagramme: Bevölkerung (Index + Prognose), Beschäftigte am AO (Index), Kaufkraft (€/EW), Wirtschaftsstruktur `valBars` (Akademiker, IT, Unternehmensdienste, wissensintensive Industrie; Standort/Region/DE).
## Mikrolage-Seite, Naherholung (30.11.2026, nachmittags)
- Markt: Bauland- und Mietblock getrennt (`.mrent + .mrent` mit Abstand und Linie), Kacheln beginnen auf Höhe der Diagrammfläche (`.mboxes` padding-top 9 mm).
- Mikrolage auf eigener Seite (`brk`): Karte (`DOS2` jetzt 170 × 84 mm) · Wohnlage-Board · Tabellen Nahversorgung und Verkehrsanbindung kompakt untereinander (`.dmikt`) – passt auf eine Seite.
- Naherholung (`INFRA` id `erhol`, `tile: true`, nur Wohnen): `naherholung(map, RR)` in `infraFromTiles` – Kachelebenen park, landcover (wood, grass, farmland, wetland), water (river, lake); Flächen je Kachelstück ≥ 1 ha (Fluss ≥ 0,3 ha), Entfernung zur Flächenkante, 0 innerhalb; Ergebnis {d, nm: 'Park · Name' / 'Fluss' / 'Wald' …, at}. Schwellen `MIK.erhol` (Stadt voll ≤ 300 m, null ab 1,2 km; Land 400 m / 2 km), Gewicht 15 im Mikrolage-Thema Wohnen, Farbe `ACOL.erhol` grün. Ohne Kacheln (nur Overpass) „nicht ermittelt“. Alte Ergebnisse ohne `erhol` werden über `infraStale` neu gerechnet.
## Geführte Ergänzung im Projekteinstieg (30.11.2026)
- Assistent hat jetzt 8 Schritte: nach „Projekt anlegen“ (Schritt 4, `wzFinish` startet die Berechnung) folgt Schritt 5 „Während ATLAS rechnet …“ mit Hintergrund-Anzeige (`wzTick`/`wzBusyTxt` aus `BUSY`, `.wz-busy`) und Wahl `#wzMode`: geführt ergänzen oder überspringen (`wzClose` → Zielreiter je Zweck).
- Geführt (alles freiwillig, Felder speichern sofort und spiegeln die Felder unter 05 Kennzahlen): 6 Bodenrichtwert (`#wzBrwOpen` = Portal je Bundesland über `brwOpen`, Wert/Stichtag/Nutzung, „nicht frei verfügbar“) · 7 Mietspiegel (Wohnen, `P.mm.wohnen` mit Art `spiegel`) bzw. Marktmiete (übrige Assetklassen) mit Google-Suche „Mietspiegel <Ort> <Jahr>“ bzw. „<Markt> <Ort> Marktbericht“ · 8 Planungsrecht: automatisch Gefundenes (`P.prAuto`) als Liste, Suche „Bebauungsplan <Ort> Geoportal“, Felder FNP/Widmung und Bebauungsplan → `P.pr.fnp`/`P.pr.bplan` ({t, src: 'manuell', d}).
- Ort für Suchen: `wzOrt()` = `addrLines().ort`, sonst Stadtvergleich. × im Kopf schließt ab Schritt 5 wie „Überspringen“.
## Planungsrecht über den Geodatenkatalog GDI-DE (30.11.2026)
- `catFind(lon, lat)`: CSW-GetRecords (POST, `CSW` = https://gdk.gdi-de.org/gdi-de/srv/ger/csw, ISO-Ausgabe) mit Filter AnyText wie Bebauungsplan/Bauleitpl/Flächennutzungsplan/„BPL “, Type = service und BBOX um den Punkt (beide Achsreihenfolgen, da unklar); `cswParse` liest Titel und WMS-Adressen (WFS/WMTS verworfen, `cleanWms` entfernt Standardparameter). 30 Tage in `DBC` (`cat:<lon>,<lat>`).
- `catCaps(wms)`: abfragbare Ebenen + bestes Sachauskunftsformat (JSON, GML, XML, HTML, Text), 30 Tage gemerkt (`wmscap2:`). `catQuery`: bis 10 Dienste, je bis 4 Ebenen (Baugebiet/Nutzung/Zoning zuerst, `catRank`) per `gfi` am Punkt. `gfi` versteht jetzt auch GML/XML und HTML-Tabellen und Adressen mit „?“.
- `loadPR`: überall außer München (dort Geoportal der Stadt) Katalogsuche → `prAuto.items.bplan` (Treffer: „Bebauungsplan: <Titel> (<Attribute>)“; kein Treffer trotz Diensten: „kein Bebauungsplan … ggf. § 34“; Dienste nicht abfragbar: Titel der Pläne im Umfeld) und `fnp` aus FNP-Diensten. Bayern-Denkmalliste weiter zusätzlich. `P.prAuto.v = 5`.
- Diagnose im Planungsrecht-Test: Block „Geodatenkatalog GDI-DE · Bauleitpläne am Punkt“ (ohne Zwischenspeicher, Protokoll je Dienst). Erreichbarkeit/CORS des Katalogs im Browser noch ungeprüft.
## Dossier-Umbau nach Julius' Sammlung (30.11.2026) – umgesetzt am 30.11. abends (Details im nächsten Abschnitt)
- Stil: `daten/vorlagen/dossier_makrolage_2026-11-30.json` („2 · Diagrammatisch · Makrolage (eigene)“, Maßstab 1:75.000, Raster 1 km, Schummerung 80 %, Siedlung dunkelgrau, keine Gebäude).
- Zusätzlich gewünscht: Städte- und Stadtteilnamen sichtbar (im Export steht die Auswahl `cities.on: false` – deshalb fehlen sie; beim Einbau `cities.on: true`, Stadtteile `dist.on`), Radien 1 km und 3 km um den Projektpunkt, grau gestrichelt (Julius korrigiert: 3 km statt 5 km).
- Offen dazu: Kartenbilder im Dossier in Endgröße rendern (Übersicht 182 × 74 mm, Mikrolage 182 × 84 mm; bisher 170 × 84 gestreckt → Maßstab ~7 % ungenau).
- Mikrolage-Karte im Dossier: Stil `daten/vorlagen/dossier_mikrolage_2026-11-30.json` („2 · Diagrammatisch · Mikrolage (eigene)“, Wunschmaßstab 1:15.000, Gebäude dunkelgrau mit Schatten, Straßen „beides“ weiß mit grauer Kontur, Straßennamen, Wald als Punkte, Grün aus Luftbild als Halbton, kein Raster).
- ATLAS gesamt: Färbungen von Gebieten (Häufungsflächen in der Erreichbarkeitskarte, sinngemäß auch andere eingefärbte Flächen) dürfen Straßen überdecken, aber die Straßenkontur (Outline) soll darüber liegen.
- Alles Vorgemerkte erst auf Julius' gemeinsamen Befehl umsetzen.
- Maßstabskreise 250 m und 500 m um den Projektpunkt (Julius schrieb „Makrolage“ – vermutlich Mikrolage gemeint, da die Makrolage schon 1 km/3 km hat; vor dem Einbau klären).
- Titelkarte (Übersicht Seite 1): Stil `daten/vorlagen/dossier_titelkarte_2026-11-30.json` (Mikrolage-Stil, Siedlung blau #255AA8, Gebäude mittelgrau ohne Schatten, Wald grün-gepunktet, Wasser mit Innenschatten), Maßstab fest 1:30.000, Radien 500 m und 1 km dunkelblau gepunktet.
- Danach folgen weitere Anpassungswünsche fürs Dossier – sammeln, nicht bauen.
- Dossier-Aufbau (Julius, 30.11. 17:57, noch nicht gebaut):
  1. Titelseite wie gehabt; Anschrift mit Zeilenumbruch zwischen Hausnummer und „PLZ Stadt“; Lagetext (Fazit vom Ende) unter das Scoreboard auf Seite 1.
  2. Makrolage: Karte wie vorgemerkt (1:75.000, Städte/Stadtteile, Radien 1/3 km) + bisherige Diagramme + Tabelle Verkehrsanbindung (aus der Mikrolage hierher).
  3. Mikrolage: Karte wie vorgemerkt (1:15.000), sonst wie gehabt (ohne Verkehrsanbindung).
  4. Markt: Bauland, Mietentwicklung, Ringdiagramme je 1/3 der Nutzhöhe (inkl. Abstände/Trennlinien); Abstand Bauland↔Miete kleiner, Trennstrich bleibt; Kacheln rechts so hoch wie das Diagramm; Werte, die nicht in die Kachel passen (z. B. Mietspiegel-Spanne), kleiner setzen.
  5. Marktkennzahlen: Inhalte/Aufteilung bleiben, Balken etwas größer (großer Spitzenwert bleibt); Planungsrecht („Baurechtsabfrage“) höchstens 1/4 der Nutzhöhe, freien Platz für größere Diagramme nutzen.
## Dossier-Umbau umgesetzt (30.11.2026, abends)
- Drei Dossier-Karten mit festen Stilen (`DST_TITEL`, `DST_MAKRO` mit `cities.on`/`dist.on`, `DST_MIKRO`, aus `daten/vorlagen/dossier_*.json`), Konfiguration `DOSM` {kind, st, sc, w, h, rings, rc}: Titel 1:30.000 · 182 × 74 mm · Radien 500 m/1 km dunkelblau gepunktet; Makrolage (Kartentyp mi) 1:75.000 · 182 × 72 mm · 1/3 km grau gestrichelt · Städte (`dosPlaces` aus der Kachelebene place, über `drawCities`) und Stadtteile; Mikrolage 1:15.000 · 182 × 84 mm · 250/500 m grau gestrichelt. `DOS_ST`, `SHOT`, `SHOT2`, `shotPlan`, `capShot`, `mapShot2`, `renderBase` entfallen.
- `renderDos(id)`: unsichtbare Karte mit eigener Vorlage `__dos_<id>` (`dosSid`, nicht aufzählbar); `dosWith` setzt während des Zeichnens Vorlage UND Maßstab (S.scale/S.mkScale) der Arbeitskarte vorübergehend um (Strichbreiten stimmen). Beschriftung (`dosLabels`) auf eigener Ebene `B.lbl`; Mikrolage zusätzlich Straßenkonturen allein (`B.roads`: nur Ebenen `c-*`/`r-*` sichtbar, weiße Füllung freigestellt) → `composeShot(B, id, marks)`: Grundkarte · Häufungen · Straßenkonturen · eingefärbte Gebäude · Beschriftung · Maßstabskreise · Projektpunkt. Grün aus Luftbild nur in Bayern für genau den Ausschnitt (`GREEN_EXP`), sonst ohne. Fehlen Kacheln, wird nach 30 s gezeichnet, was da ist.
- Zwischenspeicher `DSH[id]` (Schlüssel `dosKey`), Grundkarte `DBASE[id]` (`dosBaseKey`), Warteschlange `dosChain` (nacheinander); `dosFigHtml(id)` / `dosFig(id)` (Figuren `kzMap`, `kzMap3`, `kzMap2`); `mapShot()` rendert alle drei.
- Seitenfolge: 1 Übersicht (Anschrift mit Umbruch nach der Hausnummer, „Lage in Kürze“ = Fazit `P.fazit`/`fazitAuto` unter dem Scoreboard, `.dfz1`) · 2 Makrolage (Karte, Legende, Kacheln, Diagramme h 140, Verkehrsanbindung `.dmak`) · 3 Mikrolage (Karte, Wohnlage, Nahversorgung) · 4 Markt (`.mp4`, feste Höhe 262 mm, drei gleiche Drittel: Bauland · Miete · Ringe; Kacheln so hoch wie das Diagramm, zu lange Werte `.mv.sm`) · 5 Marktkennzahlen (`.mp5`: Gebäudetyp/Baujahr größer (`capsBars` o.rowH), Demografie (`ageChart2` h), Heizenergie, Weitere Marktkennzahlen, Planungsrecht kompakt zweispaltig `.dpr2` ≤ ¼ Seite) · Anhang. Fazit-Abschnitt am Ende entfällt. Bei anderen Assetklassen: Markt wie bisher, Planungsrecht eigener Abschnitt (kompakt).
- `marketBlocks({wt, pr})` baut beide Markt-Seiten; `makroBlocks(mapH)`; Diagrammhöhen: `rentChart2(h)`, `baulChart(h)`, `donut(o.knee)`.
- Kartenstil einlesen: „Einlesen (Import)“ (01 Projekt) nimmt auch eine einzelne Stil-Datei (`app: 'atlas-kartenstil'`) an → neue Vorlage `p<Zeit><karte>` „… (importiert)“, wird auf die Karte gelegt, Maßstab aus `massstab`.
## Mapping in der Dossier-Mikrolage, Häufungen unter den Straßen (30.11.2026, nachts)
- Arbeitskarte: Ebene `mapgeo-area` (Häufungen und Areale des Mappings) liegt jetzt vor den Straßen in `styleFor` – Straßen samt Kontur laufen über die getönten Flächen (Gebäude weiterhin darüber).
- Dossier-Karten übernehmen nie das Mapping der Arbeitskarte (`renderDos` leert die Quelle `mapgeo`; Titelkarte und Makrolage ohne Mapping, nur Julius' Stil).
- Dossier-Mikrolage (`DOSM.mik.map`): eigenes Mapping `dosMapping(map)` wie „Funktionen“ – Kategorien je Assetklasse `DOS_CATS` (Wohnen: Handel & Nahversorgung, Bildung, Gesundheit, Gastronomie), Farben aus `S.map`, Punkte aus den Kacheln + `P.kz.infra.items[].pts` (`INF2CAT`), Gebäude eingefärbt, Häufungen ab 3 Standorten (`clusterShapes`, `S.cluster.r`) getönt. Nächstgelegene Einrichtung je Kategorie weiß umrandet (`composeShot`), ÖPNV nur die nächste Haltestelle aus den Kennzahlen als Quadrat mit Namen. Legende: Kategorien + „nächstgelegene: weiß umrandet“ + ÖPNV. Blobs/Straßen-Freistellung der ersten Fassung entfallen.
- Makrolage-Seite: Tabelle Verkehrsanbindung kompakter (`.dmak`, 9,5 px, enge Zeilen), damit sie mit Karte, Kacheln und Diagrammen auf eine Seite passt.
