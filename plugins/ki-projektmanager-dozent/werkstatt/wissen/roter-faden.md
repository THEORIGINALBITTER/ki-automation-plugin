# Roter Faden

| Tag | Baut auf | Brücke zum nächsten Tag |
|---|---|---|
| 05 | – | Schleife Entwurf → Bewertung → Überarbeitung → Abnahme (Human in the Loop) |
| 06 | 05 | JSON als Übergabeformat, `null` statt Erfinden, Feldliste |
| 07 | 06 (JSON, null), 05 (Schleife) | Recherche als JSON mit `geprueft`, MCP-Werkzeuge, Rechte lesen/schreiben, KI-Bilder kennzeichnen |
| 08 | 07 (MCP, Rechte), 06 (JSON, null), 05 (Schleife), 03 (CLAUDE.md = AGENTS.md) | Team aus Eingang, Macher, Prüfer mit Steckbrief, Übergabe-JSON, ok/maengel, max. 3 Runden |
| 09 | 08 (Team-Steckbrief, Feldliste, Prüf-Agent, Testlauf-Protokoll, teams/), 06 (JSON, null), 05 (Abbruch, Freigabe) | Chef-Agent verteilt/führt zusammen, Schwarm mit gleicher Feldliste, sechs Bausteine Chef-Auftrag, Token-Faustformel, Rundenzähler + Protokoll → Freitag Projekttag „Dein Agenten-Team“ |
| 10 | 09 | Projekttag: Agenten-Team fertig bauen, präsentieren, Portfolio, Freitags-Check |

## Im Tagesordner (ab Tag 08)

- **Ab Tag 09 (Wunsch Dozent 2026-12-16): Der neue Tag baut aktiv auf dem Vortag auf.** `python3 master/vortag-uebernehmen.py NN` kopiert Agenten/Skills nach `.claude/` und die Arbeitsdateien an dieselben Pfade in den neuen Tag – sie arbeiten mit, nicht nur als Ablage. `vom-vortag/` enthält nur noch `uebernommen.json` (Liste, Dashboard-Marke „Vom Vortag“) und `LIESMICH.md`.
- Bis Tag 08: `vom-vortag/` war eine passive Kopie (`.claude/` als `vom-vortag/claude/`, nicht aktiv).
- `roter-faden.json`: vortag, vortag_thema, heute, morgen, kette, bruecken (Datei mit echtem Pfad → gestern → heute). `bauen.py` prüft, dass jede Brücken-Datei existiert.
- Dashboard: Lernpfad beginnt mit der Start-Station „Wo stehen wir? Der rote Faden“ (Kette der Tage als Schaubild, Brücken-Tabelle mit klickbaren Dateien, „Und morgen?“).
- Tag 08: `vom-vortag/` aus Tag 07 (`abteilungsmappe`): rechte-steckbrief.md, recherche.json, freigabe-checkliste.md, auftraege/. Bild-Dateien weggelassen.
- Tag 09: Tag 08 aktiv übernommen (42 Dateien): `.claude/agents/` eingangs-, antwort-, pruef-agent, `.claude/skills/macher-pruefer/`, postfach/, uebergabe/, entwuerfe/, pruefung/, protokoll/ (raddatz, testlauf-vorlage), feldliste-uebergabe.md, pruefliste.md, team-steckbrief/, teams/ (mit CLAUDE.md je Team).
- **Vor dem Anlegen fragen (Wunsch Dozent 2026-12-16):** `python3 master/vortag-uebernehmen.py NN --liste` zeigt Datei-Gruppen und Dashboard-Ansichten des Vortags. Der Skill `tag-anlegen` fragt dann, welche Ansichten in den Tab „Vom Vortag“ kommen und ob eine Gruppe wegbleibt (`--ohne`).
- Tag 09: Tab „Vom Vortag“ mit den Tag-08-Ansichten Rollen und Rechte (`rollen`), Schleifen/Loops (`pruefschleife`), MCP und Teams (`mcp`) – Wunsch Dozent.
- Tag 06/07 sind vor dem Master entstanden; tag07 wird vom Skript als `Tag07-Student/abteilungsmappe` gefunden.
