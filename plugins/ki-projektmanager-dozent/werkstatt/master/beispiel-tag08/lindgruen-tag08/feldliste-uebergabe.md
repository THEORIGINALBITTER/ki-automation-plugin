# Feldliste Übergabe Eingangs-Agent → Antwort-Agent (Tag 8)

Alle Daten sind erfunden. Der Eingangs-Agent gibt nur JSON mit genau diesen Feldern aus (Folie 21).

| Feld | Art | Regel |
|---|---|---|
| kategorie | Text | Termin, Reklamation, Angebot, Rechnung, Sonstiges |
| kunde_name | Text oder null | wie in der Mail |
| kundennummer | Text oder null | nur wenn sie in der Mail steht |
| anliegen_kurz | Text | höchstens 15 Wörter |
| zweites_anliegen | Text oder null | weiteres Anliegen in derselben Mail, sonst null |
| dringlichkeit | Text | hoch, normal, niedrig (wie Tag 6) |
| fehlende_angaben | Liste | was für die Bearbeitung fehlt; nichts fehlt = [] |

Regel von Montag: Was fehlt, ist null. Nichts erfinden.
