# Team Marketing – Lindgrün Haustechnik (fiktiv)

Dieses Team liest Online-Bewertungen und speichert Antwortentwürfe. Alle Daten sind erfunden.

## Werkzeuge (MCP-Server `lindgruen`, Team `marketing`)

| Werkzeug | Art |
|---|---|
| `bewertungen_lesen` | lesen |
| `antwort_entwurf_speichern` | schreiben (nur Entwurf bzw. interne Liste) |

Senden und Veröffentlichen gibt es für dieses Team nicht. Ein Mensch gibt frei.

## Drei Schutzebenen

1. **Server** (`../mcp/lindgruen_mcp.py`, `LINDGRUEN_TEAM=marketing` in `.mcp.json`): zeigt nur diese zwei Werkzeuge.
2. **Ordner** (`.claude/settings.json`): erlaubt die zwei Werkzeuge, sperrt Senden, Veröffentlichen, Terminal und Web.
3. **Agent** (`.claude/agents/marketing-agent.md`): Werkzeugliste nur mit diesen zwei Werkzeugen.

Ergebnisse landen in `entwuerfe/` (bzw. bei QM in `reklamationsliste.csv`).
