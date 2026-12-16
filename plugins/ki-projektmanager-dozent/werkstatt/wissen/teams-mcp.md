# Teams mit eigenem MCP-Zugang (ab Tag 08)

Entscheidung 2026-12-15: Teams (Vertrieb, Marketing, Personal, QM) bekommen über EINEN MCP-Server nur die Werkzeuge ihrer Rolle. Sehr wichtig für den Dozenten.

- Baustein (Vorlage): `master/bausteine/team-mcp/` – beim Anlegen eines Tages, der Agenten/Teams/MCP behandelt, in den Tagesordner als `teams/` kopieren und Werkzeuge/Daten an die Folien anpassen.
- Erster Einsatz: `master/beispiel-tag08/lindgruen-tag08/teams/`.
- Drei Schutzebenen:
  1. **Server** `teams/mcp/lindgruen_mcp.py`: `LINDGRUEN_TEAM` aus `.mcp.json` entscheidet, welche Werkzeuge `tools/list` zeigt; fremde Aufrufe werden abgelehnt. `mail_senden`/`veroeffentlichen` hat kein Team.
  2. **Ordner** `teams/<team>/.claude/settings.json`: `allow` die zwei Werkzeuge, `deny` Senden, Veröffentlichen, Bash, WebFetch; `enableAllProjectMcpServers`.
  3. **Agent** `teams/<team>/.claude/agents/<team>-agent.md`: `tools:` nur die zwei Werkzeuge.
- Getestet 2026-12-15: Protokolltest je Team; `claude mcp list` → Connected; `claude -p` im QM-Ordner sieht nur `reklamationen_lesen`, `reklamation_eintragen`, kein `mail_senden`.
- Windows: `python` statt `python3` in `.mcp.json`, falls nötig.

## OpenBot

Entscheidung bis dahin: **parallel**. OpenBot-Folien in AZAV OS bleiben unverändert und sichtbar; im Dashboard steht daneben der Weg in Claude Code (Desktop-App, Bereich Code).
- Tag 08: Tabelle OpenBot ↔ Claude Code (Folie 25) jetzt im Lernpfad, Station 3 (Vertiefung); Basis- und Plus-Übung im Tab „Praxis“; Teams und Schutzebenen im Tab „MCP und Teams“ (seit 2026-12-15).
- Zuordnung: Teammate per Nachricht = Agent aus `.claude/agents/` mit eigenem Kontextfenster; Gruppen-Chat = Hauptchat/Skill steuert; Freigabe = `tools:` + `settings.json` + Ja im Chat; `AGENTS.md` = `CLAUDE.md` (`@AGENTS.md` einbinden).
- Schnittstelle für Teilnehmende: Modell denkt, Programm (OpenBot/Claude Code) greift zu – nur im Arbeitsbereich. Quelle OpenBot-Details: Tag-07-Dashboard (Zugriffsstufen, eigener Ordner je Agent).

## Stufen (seit 2026-12-15)

Lesen → `allow`, Schreiben → `ask`, Senden/Veröffentlichen/Bash/WebFetch → `deny` (wie Tag 07: Immer erlauben / Immer fragen / Blockiert). `tools:` im Agenten sagt nur, **welche** Werkzeuge er hat – die Stufe steht in `settings.json`.
