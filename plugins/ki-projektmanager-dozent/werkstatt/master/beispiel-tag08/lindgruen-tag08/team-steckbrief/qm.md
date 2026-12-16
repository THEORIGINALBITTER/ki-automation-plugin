# Team-Steckbrief · Abteilung: QM

Ablauf unserer Abteilung (ein Satz): Reklamation lesen, Eintrag für die QM-Liste vorbereiten, gegen die Prüfliste prüfen, der Mensch gibt frei.
Gruppe: Bildschirm ______ · Schreiben ______ · Prüfen ______ (eure Namen)

Je Agent die sechs Felder aus Folie 13. Umgesetzt in `teams/qm/` (Lösung Tag 08).

| Feld | Eingangs-Agent | Macher (Antwort-Agent) | Prüf-Agent |
|---|---|---|---|
| Titel | Eingangs-Agent QM | QM-Agent (`teams/qm/.claude/agents/qm-agent.md`) | Prüf-Agent QM |
| Beschreibung (was, wann, was nie – höchstens 200 Zeichen) | Liest neue Reklamationen, gibt JSON nach Feldliste zurück. Antwortet nie. | Schreibt den Eintrag in reklamationsliste.csv aus dem JSON. Sendet und veröffentlicht nie. | Prüft den Entwurf gegen die Prüfliste, Antwort als JSON. Ändert nichts. |
| Anweisungen (AGENTS.md) | AGENTS.md bzw. `teams/qm/CLAUDE.md` | `teams/qm/CLAUDE.md` + Agent-Datei | AGENTS.md bzw. `pruefliste.md` |
| Skills (aus Woche 1 wiederverwenden) | Skill aus Woche 1 | Skill aus Woche 1 | Prüfregeln aus Woche 1 |
| Werkzeuge (nur nötige MCP-Verbindungen) | `reklamationen_lesen` | `reklamation_eintragen` (nur Entwurf) | keine (nur Lesen von Entwurf und Prüfliste) |
| Rechte (darf / darf nicht) | darf: Reklamationen lesen · darf nicht: schreiben, senden, löschen | darf: Entwurf speichern (mit Rückfrage, `ask`) · darf nicht: senden, veröffentlichen, Terminal, Web (`deny`) | darf: lesen · darf nicht: Entwurf ändern, senden |

Übergabe: Feldliste (von Tag 6) → `feldliste-uebergabe.md` (Felder an die Abteilung anpassen)
Prüfliste: `pruefliste.md` – Anliegen, Fakten (nichts erfinden, z. B. kein Termin), Ton, Freigabe
Freigabepunkt beim Menschen: vor dem Speichern (`ask` in `teams/qm/.claude/settings.json`) und vor jedem Senden – Senden hat kein Team.

Drei Schutzebenen: Server (`LINDGRUEN_TEAM=qm` in `teams/qm/.mcp.json`) · Ordner (`settings.json`) · Agent (`tools:`).
