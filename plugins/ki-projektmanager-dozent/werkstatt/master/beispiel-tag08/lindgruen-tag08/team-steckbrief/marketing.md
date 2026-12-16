# Team-Steckbrief · Abteilung: Marketing

Ablauf unserer Abteilung (ein Satz): Online-Bewertung lesen, Antwortentwurf schreiben, gegen die Prüfliste prüfen, der Mensch gibt frei.
Gruppe: Bildschirm ______ · Schreiben ______ · Prüfen ______ (eure Namen)

Je Agent die sechs Felder aus Folie 13. Umgesetzt in `teams/marketing/` (Lösung Tag 08).

| Feld | Eingangs-Agent | Macher (Antwort-Agent) | Prüf-Agent |
|---|---|---|---|
| Titel | Eingangs-Agent Marketing | Marketing-Agent (`teams/marketing/.claude/agents/marketing-agent.md`) | Prüf-Agent Marketing |
| Beschreibung (was, wann, was nie – höchstens 200 Zeichen) | Liest neue Online-Bewertungen, gibt JSON nach Feldliste zurück. Antwortet nie. | Schreibt den Antwortentwurf aus dem JSON. Sendet und veröffentlicht nie. | Prüft den Entwurf gegen die Prüfliste, Antwort als JSON. Ändert nichts. |
| Anweisungen (AGENTS.md) | AGENTS.md bzw. `teams/marketing/CLAUDE.md` | `teams/marketing/CLAUDE.md` + Agent-Datei | AGENTS.md bzw. `pruefliste.md` |
| Skills (aus Woche 1 wiederverwenden) | Skill aus Woche 1 | Skill aus Woche 1 | Prüfregeln aus Woche 1 |
| Werkzeuge (nur nötige MCP-Verbindungen) | `bewertungen_lesen` | `antwort_entwurf_speichern` (nur Entwurf) | keine (nur Lesen von Entwurf und Prüfliste) |
| Rechte (darf / darf nicht) | darf: Online-Bewertungen lesen · darf nicht: schreiben, senden, löschen | darf: Entwurf speichern (mit Rückfrage, `ask`) · darf nicht: senden, veröffentlichen, Terminal, Web (`deny`) | darf: lesen · darf nicht: Entwurf ändern, senden |

Übergabe: Feldliste (von Tag 6) → `feldliste-uebergabe.md` (Felder an die Abteilung anpassen)
Prüfliste: `pruefliste.md` – Anliegen, Fakten (nichts erfinden, z. B. kein Name), Ton, Freigabe
Freigabepunkt beim Menschen: vor dem Speichern (`ask` in `teams/marketing/.claude/settings.json`) und vor jedem Senden – Senden hat kein Team.

Drei Schutzebenen: Server (`LINDGRUEN_TEAM=marketing` in `teams/marketing/.mcp.json`) · Ordner (`settings.json`) · Agent (`tools:`).
