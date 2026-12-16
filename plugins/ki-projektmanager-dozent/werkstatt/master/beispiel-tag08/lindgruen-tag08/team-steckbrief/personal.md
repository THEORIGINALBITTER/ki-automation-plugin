# Team-Steckbrief · Abteilung: Personal

Ablauf unserer Abteilung (ein Satz): Offene Stelle lesen, Entwurf der Stellenanzeige schreiben, gegen die Prüfliste prüfen, der Mensch gibt frei.
Gruppe: Bildschirm ______ · Schreiben ______ · Prüfen ______ (eure Namen)

Je Agent die sechs Felder aus Folie 13. Umgesetzt in `teams/personal/` (Lösung Tag 08).

| Feld | Eingangs-Agent | Macher (Antwort-Agent) | Prüf-Agent |
|---|---|---|---|
| Titel | Eingangs-Agent Personal | Personal-Agent (`teams/personal/.claude/agents/personal-agent.md`) | Prüf-Agent Personal |
| Beschreibung (was, wann, was nie – höchstens 200 Zeichen) | Liest neue offene Stellen, gibt JSON nach Feldliste zurück. Antwortet nie. | Schreibt den Anzeigenentwurf aus dem JSON. Sendet und veröffentlicht nie. | Prüft den Entwurf gegen die Prüfliste, Antwort als JSON. Ändert nichts. |
| Anweisungen (AGENTS.md) | AGENTS.md bzw. `teams/personal/CLAUDE.md` | `teams/personal/CLAUDE.md` + Agent-Datei | AGENTS.md bzw. `pruefliste.md` |
| Skills (aus Woche 1 wiederverwenden) | Skill aus Woche 1 | Skill aus Woche 1 | Prüfregeln aus Woche 1 |
| Werkzeuge (nur nötige MCP-Verbindungen) | `stellen_lesen` | `anzeige_entwurf_speichern` (nur Entwurf) | keine (nur Lesen von Entwurf und Prüfliste) |
| Rechte (darf / darf nicht) | darf: offene Stellen lesen · darf nicht: schreiben, senden, löschen | darf: Entwurf speichern (mit Rückfrage, `ask`) · darf nicht: senden, veröffentlichen, Terminal, Web (`deny`) | darf: lesen · darf nicht: Entwurf ändern, senden |

Übergabe: Feldliste (von Tag 6) → `feldliste-uebergabe.md` (Felder an die Abteilung anpassen)
Prüfliste: `pruefliste.md` – Anliegen, Fakten (nichts erfinden, z. B. kein Gehalt), Ton, Freigabe
Freigabepunkt beim Menschen: vor dem Speichern (`ask` in `teams/personal/.claude/settings.json`) und vor jedem Senden – Senden hat kein Team.

Drei Schutzebenen: Server (`LINDGRUEN_TEAM=personal` in `teams/personal/.mcp.json`) · Ordner (`settings.json`) · Agent (`tools:`).
