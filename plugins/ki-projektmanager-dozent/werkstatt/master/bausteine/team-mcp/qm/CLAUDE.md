# Team QM – Lindgrün Haustechnik (fiktiv)

Dieses Team liest Reklamationen und trägt sie in die QM-Liste ein. Alle Daten sind erfunden.

## Werkzeuge (MCP-Server `lindgruen`, Team `qm`)

| Werkzeug | Art |
|---|---|
| `reklamationen_lesen` | lesen |
| `reklamation_eintragen` | schreiben (nur Entwurf bzw. interne Liste) |

Senden und Veröffentlichen gibt es für dieses Team nicht. Ein Mensch gibt frei.

## Drei Schutzebenen

1. **Server** (`../mcp/lindgruen_mcp.py`, `LINDGRUEN_TEAM=qm` in `.mcp.json`): zeigt nur diese zwei Werkzeuge.
2. **Ordner** (`.claude/settings.json`): erlaubt die zwei Werkzeuge, sperrt Senden, Veröffentlichen, Terminal und Web.
3. **Agent** (`.claude/agents/qm-agent.md`): Werkzeugliste nur mit diesen zwei Werkzeugen.

Ergebnisse landen in `entwuerfe/` (bzw. bei QM in `reklamationsliste.csv`).
