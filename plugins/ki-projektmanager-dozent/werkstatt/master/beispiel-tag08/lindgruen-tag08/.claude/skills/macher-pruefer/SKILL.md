---
name: macher-pruefer
description: Lässt eine Kundenmail durch das Team Eingangs-Agent → Antwort-Agent → Prüf-Agent laufen, höchstens drei Runden, und legt den Entwurf zur Freigabe vor. Verwenden, wenn eine Mail in postfach/ beantwortet oder das Macher-Prüfer-Muster gezeigt werden soll.
---

# Macher und Prüfer

Argument: ein Fall, z. B. `raddatz` (Datei `postfach/raddatz.txt`).

## Ablauf

1. **Eingang.** Agent `eingangs-agent` mit dem Fall starten. Das JSON mit `feldliste-uebergabe.md` vergleichen und als `uebergabe/<fall>.json` speichern (nicht überschreiben, wenn es schon existiert – dann fragen).
2. **Macher.** Agent `antwort-agent` starten. Entwurf als `entwuerfe/<fall>-runde<n>.txt` speichern, Zeile `An:` mit der Adresse aus `Von:` der Quellmail ergänzen.
3. **Prüfer.** Agent `pruef-agent` mit Fall und Entwurf starten. Antwort als `pruefung/<fall>-runde<n>.json` speichern.
4. **Schleife.** Bei `ok: false` die `maengel` an den Antwort-Agenten zurückgeben und Schritt 2–3 wiederholen. **Höchstens drei Runden.**
5. **Du entscheidest.** Bei `ok: true` oder nach Runde 3: letzten Entwurf vollständig zeigen, dazu das Prüfer-JSON, und fragen, ob genau diese Mail gesendet werden soll. Gesendet wird nur nach ausdrücklichem Ja im Chat. Adressen mit `example.org/.net/.com` sind erfunden: nie senden, nur Entwurf.
6. **Protokoll.** Runden in `protokoll/<fall>.md` nach `protokoll/testlauf-vorlage.md` eintragen.
7. `python3 dashboard/bauen.py` ausführen.

Sind die Agenten nicht verfügbar, einen allgemeinen Agenten starten, der die passende Datei in `.claude/agents/` liest und befolgt.
