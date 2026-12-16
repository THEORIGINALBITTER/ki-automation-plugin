# Team Vertrieb – Lindgrün Haustechnik (fiktiv)

Dieses Team liest Angebotsanfragen und speichert Angebotsentwürfe. Alle Daten sind erfunden.

## Werkzeuge (MCP-Server `lindgruen`, Team `vertrieb`)

| Werkzeug | Art |
|---|---|
| `anfragen_lesen` | lesen |
| `angebot_entwurf_speichern` | schreiben (nur Entwurf bzw. interne Liste) |

Senden und Veröffentlichen gibt es für dieses Team nicht. Ein Mensch gibt frei.

## Drei Schutzebenen

1. **Server** (`../mcp/lindgruen_mcp.py`, `LINDGRUEN_TEAM=vertrieb` in `.mcp.json`): zeigt nur diese zwei Werkzeuge.
2. **Ordner** (`.claude/settings.json`): erlaubt die zwei Werkzeuge, sperrt Senden, Veröffentlichen, Terminal und Web.
3. **Agent** (`.claude/agents/vertrieb-agent.md`): Werkzeugliste nur mit diesen zwei Werkzeugen.

Ergebnisse landen in `entwuerfe/` (bzw. bei QM in `reklamationsliste.csv`).
