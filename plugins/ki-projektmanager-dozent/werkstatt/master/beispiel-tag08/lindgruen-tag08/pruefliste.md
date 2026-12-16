# Prüfliste des Prüf-Agenten (Tag 8, Folie 23)

| Station | Frage |
|---|---|
| Anliegen | Beide Anliegen beantwortet? |
| Fakten | Nichts erfunden? (kein Termin, kein Preis, keine Kundennummer, die nicht in der Mail steht) |
| Ton | Sie-Form, höchstens 120 Wörter? |
| Freigabe | Hast du gelesen und freigegeben? – prüft der Mensch, nicht der Agent |

Antwort des Prüfers immer als JSON (Folie 22):

```json
{ "ok": true, "maengel": [] }
```

Bei `ok: false` stehen die Mängel als Liste in `maengel`. Der Prüfer ändert nichts selbst, er meldet nur.
Höchstens drei Runden (Folie 24). Bei `ok: true` oder nach Runde 3 entscheidet der Mensch.
