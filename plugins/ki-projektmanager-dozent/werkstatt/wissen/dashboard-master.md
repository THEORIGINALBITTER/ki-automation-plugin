# Dashboard-Master

Ort: `{{KURSORDNER}}/master/tag-vorlage/`

- `dashboard/seite.html` – Design (gleich wie tag06/tag07: Grau/Weiß, Akzent Orange `#c73c00`, Hell/Dunkel automatisch) und feste Ansichten:
  **Tag auf einen Blick** (Agenda, Tagesablauf, Übungen), **Folien** (alle Folien mit Filter nach Typ),
  *tageseigene Ansichten*, **Selbsttest** (Abfragen als Quiz), **Heute gelernt**, **Ordnersystem**.
- `dashboard/bauen.py` – liest `tag.json`, `folien.json`, `dashboard/ansichten/*.html`, schreibt `index.html`.
- `dashboard/start.py` + Startdateien – lokaler Server für Mac und Windows.
- `tag.json` – `"sprechernotizen": false` für das Paket der Teilnehmenden; `true` nur für die eigene Dozenten-Fassung.

## Regeln

- Design nur im Master ändern. Danach fragen, ob die Änderung in bestehende Tage übernommen werden soll.
- Tageseigenes ausschließlich als `dashboard/ansichten/NN-name.html` (Aufbau siehe LIESMICH.md dort).
- Vorbilder für tageseigene Ansichten: tag06 („So funktioniert es“, „Ohne JSON“, „Warum kein Skill?“),
  tag07 („Recherche prüfen“, „Rechte“, „Bilder“, „OpenBot“).
- tag06 und tag07 sind vor dem Master entstanden und bleiben unverändert.

## Änderungen

- 2026-12-15: Selbsttest kann `fehler_finden` und `reihenfolge`; Folienansicht zeigt `visualisierung` als Beschreibung. Erster Einsatz: Tag 08.
- 2026-12-15: `bauen.py` zeigt `folien.json` im Ordnersystem ohne Notizen, wenn `sprechernotizen` false ist (vorher landeten sie im HTML).
- 2026-12-15: **Lernpfad** fest im Master: Ansicht „Lernpfad“ (zweite Ansicht) aus `lernpfad.json` – Stationen mit Worum/Alltag/echten Dateien/Ohne-Mit/Folien/Check, nächste Station erst nach richtigem Check, Fortschritt im Browser (`localStorage`, Schlüssel `lernpfad-tagNN`). `bauen.py` prüft Pflichtfelder, Check und dass jede genannte Datei existiert; ohne Stationen wird die Ansicht ausgeblendet. Anleitung: `master/tag-vorlage/LERNPFAD.md`. Vorbild-Idee: tag06 (Schaubild mit echten Dateien, „Ohne JSON“, Frage mit Check). Erster Einsatz: Tag 08 (6 Stationen).
- 2026-12-15: Lernpfad-Stationen haben ein **Schaubild** (`schaubild`: Kästen mit `art` agent/skill/werkzeug/datei/regel/programm/modell/mensch, `titel`, `datei` oder `code`, `text`). Kästen mit Datei sind klickbar, Legende darunter. `bauen.py` prüft art und Pfade. Tag 08: alle 7 Stationen.
- 2026-12-15: **Roter Faden**: `roter-faden.json` + `vom-vortag/` in der Vorlage; Lernpfad bekommt automatisch die Start-Station „Wo stehen wir?“ (zählt nicht als Station, Nummern 1, 2, 3 …), Schaubild-Arten `tag`/`heute`, Brücken-Tabelle. Skript `master/vortag-uebernehmen.py`.
- 2026-12-15: **Legende im Kopf**: Im Lernpfad steht rechts im Kopf eine farbige Legende (Du, Agent, Skill, Werkzeug, Programm, Modell, Regel, Datei), immer sichtbar beim Scrollen. Jede Art hat eine eigene Farbe (`--art`, hell/dunkel); Kasten-Rahmen, Marke und Legende gleich. Legende unter jedem Schaubild entfällt, nur noch Hinweis „Klick auf einen Kasten …“. Handy: Legende einzeilig zum Wischen.
- 2026-12-15: **Ordnersystem mit Marken** (wie tag06): Jede Datei bekommt eine Art-Marke in den Lernpfad-Farben (Agent, Skill, Werkzeug, Programm, Regel, Datei – Einordnung in `bauen.py` `art_von`) und eine Herkunft (`herkunft_von`): **neu** (grün, mit grünem Streifen) = heute dazugekommen, **Vom Vortag** = aus `vom-vortag/`, ohne Marke = Grundgerüst des Masters. Filterleiste Alles / Neu heute / Vom Vortag / je Art; Nicht-Passendes wird blass. Legende im Kopf auch im Ordnersystem.
- 2026-12-15: **„So legst du das an“** im Ordnersystem: Unter der Dateivorschau eine Anleitung je Dateiart (Agent, Skill, CLAUDE.md, settings.json, .mcp.json, MCP-Server, JSON, Text, vom Vortag) mit Schritten, Beispiel und „Das kannst du Claude sagen“ (Kopier-Knopf). Tageseigene Anleitungen für einzelne Dateien in `anleitungen.json` (`{pfad: {titel, schritte, beispiel?, sag?}}`), `bauen.py` prüft Pfade. Tag 08: Übergabe-, Entwurfs-, Prüfer-Datei und Protokoll.
- 2026-12-15: **Klickbare Begriffe und Pfade** im Ordnersystem: Dateipfade in Anleitungen springen zur Datei. Begriffe aus `begriffe.json` (`{name: {erklaerung, stellen: [{rolle, datei, suche}]}}`) öffnen die Datei, heben die Zeile hervor und zeigen einen Erklärkasten mit allen Stellen (z. B. LINDGRUEN_TEAM: gesetzt in .mcp.json, gelesen in lindgruen_mcp.py). `bauen.py` prüft, dass jede `suche` wirklich in der Datei steht. Beispiele (`pre`) werden nicht verlinkt.
- 2026-12-15: **Startordner** (`start.json`): Teilnehmende bekommen morgens den Ordner ohne die Dateien, die sie heute bauen. `bauen.py` zeigt fehlende Dateien als „fehlt noch“ (mit Anleitung und „Wann“), gebaute als „gebaut ✓“, Fortschritt „Heute gebaut: x von n“ und Filter „Baust du heute“/„Fehlt noch“. Marke „Baust du“ schwarz. `veroeffentlichen.py` baut den Startordner (`start_machen`, leere Zielordner mit `.gitkeep`, `ziel`-Liste in start.json); Lösung nur mit `--loesung` (Markierung `projekttage/tagNN/loesung-frei`, zurück mit `--ohne-loesung`). Nebenbei CSS-Fehler behoben (Anleitungs-Abstand, Chip-Rahmen nur in markierter Zeile).
- 2026-12-15: **Richtigstellungen** (`korrekturen.json`): roter Kasten unter einer Folie, mit „Was trotzdem stimmt“, Pfade klickbar; `bauen.py` prüft die Foliennummer. `folien.json` bleibt wortgetreu.
- 2026-12-15: Eigene Ansichten können `data-legende="mensch werkzeug …"` (Kopf-Legende) und `data-verlinken` (Pfade und Begriffe klickbar, Sprung ins Ordnersystem) setzen.
- 2026-12-15: Anleitung „Rechte (settings.json)“ erklärt jetzt alle drei Stufen allow/ask/deny und den Unterschied zu `tools:`.
- 2026-12-15: **Abstände** großzügiger: h2 56px Abstand (auch in `[data-verlinken]`-Blöcken), Absätze 12px, Raster/Paare 16px, Merksatz 32px, Karten innen 10px. **Begriff-Links ruhiger:** nur gepunktete Linie, nicht in Überschriften/Codeblöcken/Tabellenköpfen/Formularen, jeder Begriff nur einmal je Bereich.
- 2026-12-15: Muster **Praxis-Tab** (Tag 08, `ansichten/05-praxis.html`): Arbeitsblätter je Übung, Druck-CSS, `?druck=<blatt>` für PDF per Chrome headless.
- 2026-12-15: korrekturen.json kennt `"art": "hinweis"` → Kasten „So ist es gemeint“ (Akzentfarbe) statt roter Richtigstellung, für unklare, aber nicht falsche Folienbegriffe (Tag 08: „Rollen schneiden“).
- 2026-12-15: Ordnersystem – Ordner klappbar (Klick = auf/zu, ▾/▸), Ordner-Detail listet Inhalt klickbar mit Marken; Ordner-Erklärungen im Master (`ORDNER_INFO`: .claude, agents, skills, Skill-Ordner) und je Tag per Ordnerpfad in anleitungen.json (bauen.py erlaubt jetzt Ordnerpfade).
- 2026-12-15: „Heute gelernt“ erweitert (Master): Einschub per `<section class="ansicht" data-in="gelernt">` (kein eigener Tab, z. B. Gesamtbild), Tabelle „Das hast du heute gebaut“ aus start.json (nach wann, klickbar), „Dein Lernpfad im Überblick“ (Kernsatz je Station = check.erklaerung, Stand aus localStorage, Öffnen-Knopf).
- 2026-12-15: Selbsttest (Master): eigene Fragen je Tag in `selbsttest.json` (`fragen`: thema, frage, optionen+richtig | zeilen+fehler | schritte, erklaerung, datei → „Nachsehen“-Link), Zähler „x von y beantwortet · z richtig“ (erster Klick zählt), Richtigstellung bei Folienfragen; Sortieren interaktiv (der Reihe nach anklicken, Fehlklick wackelt, „↻ Neu starten“, „Lösung zeigen“).
- 2026-12-15: Selbsttest-Kopf („Teste dich“ + Punkte + „↻ Alles neu starten“) bleibt beim Scrollen stehen (sticky unter #titel, Höhe per --kopf-h).
- 2026-12-15: Lernpfad-Feld `vertiefung` (Blöcke mit titel, text, karten, tabelle; Pfade klickbar) – für Genaueres, das sonst einen eigenen Tab bräuchte. Doku in LERNPFAD.md.
- 2026-12-15: Tab „Folien“ steht hinten neben dem Ordnersystem (Nachschlagen); vorne der Weg durch den Tag.
- 2026-12-15: Folien-Tab filtert nach Abschnitten (aus Kapitel-Folien typ „aussage“; davor Start, Übungen = Praxis, Zusammenfassung = Abschluss; Umbenennen per tag.json `abschnitte`) und nach Art (Fragen, Übungen). Keine technischen Folientypen mehr sichtbar.
- 2026-12-16: **Vortag aktiv übernehmen**: `master/vortag-uebernehmen.py` kopiert Agenten/Skills nach `.claude/` und Arbeitsdateien an dieselben Pfade (nichts überschreiben), Liste `vom-vortag/uebernommen.json`. `bauen.py` (`vom_vortag_liste`, `herkunft_von`) markiert diese Pfade als „Vom Vortag“. Grund: Der neue Tag soll auf dem Team von gestern aufbauen, nicht nur eine Ablage haben (Dozent). tag08 bleibt beim alten Verfahren.
- 2026-12-16: **Tab „Vom Vortag“**: Ansichten des Vortags liegen in `dashboard/vom-vortag/` (`vortag-uebernehmen.py NN --ansichten ids|alle`). `bauen.py` (`vortag_tab`) fasst sie in einem Tab mit Unter-Knöpfen zusammen, dazu Links zu Tag NN-1 (Kursseite `#tagNN`, Student-Repo). Ein Tab, egal wie viele Ansichten. Prüft: id nicht doppelt, keine Einschübe (data-in). „heute“ im Text auf „Tag NN“ umschreiben. Grund: Dozent will vom neuen Tag zum Vortag kommen und vorher wählen, was mitkommt.
- 2026-12-16: **Freies Projekt für Profis** (Wunsch Dozent): `bauen.py` (`freies_projekt`) hängt an jeden Praxis-Tab ein Blatt „Profi · Freies Projekt“ – Ziel, Spielregeln (erfundene Daten, nichts senden, eigener Ordner), Vortags-Agenten/Skills, Ideen aus `tag.json` → `freies_projekt.ideen`, Bausteine = Merksätze `gelernt` zum Ankreuzen, Schritte, Felder, Testlauf-Tabelle. Stil und Druck (`?druck=frei`) im Master.
