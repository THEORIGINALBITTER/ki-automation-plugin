---
name: tagesdoku
description: Trägt die Tagesdokumentation (Klassenbuch-Entwurf) für einen Unterrichtstag in AZAV OS ein – Entwurf vom Agenten tagesdoku, Vorschau, Speichern erst nach Ja. Verwenden um 17:00 (Routine), bei „Tagesdoku eintragen“, „Klassenbuch für heute“ oder wenn eine Tagesdoku fehlt.
---

# Tagesdoku eintragen

Argument: Datum (Standard: heute). Kurs: `{{KURS_ID}}`.

## Ablauf

1. **Fragen, wie der Tag lief.** Kurz an den Dozenten: „Lief der Tag nach Plan? Was wurde ausgelassen oder zusätzlich gemacht?“ Antwortet er nicht oder „wie geplant“, mit dem Plan weiter.
2. **Entwurf.** Agent `tagesdoku` mit Datum und den Notizen des Dozenten starten. Ist er nicht verfügbar, einen allgemeinen Agenten starten, der `.claude/agents/tagesdoku.md` liest und befolgt.
   - „Schon eingetragen“ oder „Kein Unterrichtstag“: das melden und aufhören.
3. **Prüfen:** 3–5 Stichpunkte, je höchstens 500 Zeichen, keine Namen von Teilnehmenden, modul_id aus `wissen/azav-module.md`, Datum nicht in der Zukunft.
4. **Vorschau.** `dozent_tagesdoku_setzen` mit `kurs_id`, `datum`, `modul_id`, `thema`, `stichpunkte` **ohne** `bestaetigung` aufrufen. Die Vorschau dem Dozenten vollständig zeigen, dazu die Punkte aus `unsicher`.
5. **Ja abwarten.** Änderungswünsche einarbeiten und neue Vorschau holen. Nur bei ausdrücklichem Ja im Chat dasselbe Werkzeug **nur mit `bestaetigung`** (Token aus der Vorschau) aufrufen. Ohne Ja wird nichts gespeichert. Ist der Token abgelaufen, neue Vorschau holen.
6. **Abschluss.** Melden, dass der Klassenbuch-Eintrag als Entwurf gespeichert ist. Bestätigen und unterschreiben macht der Dozent selbst in AZAV OS: https://portal.futureway-akademie.de/lehrkraft/klassenbuch?kurs={{KURS_ID}}
7. Zeile in `wissen/tagesdoku.md` ergänzen (Datum, Tag, Thema, gespeichert ja/nein).

Fehlt für frühere Tage eine Tagesdoku (`dozent_meine_aufgaben` zeigt „Tag ohne vollständige Tagesdoku“), darauf hinweisen und anbieten, sie nachzutragen – je Tag eigene Vorschau und eigenes Ja.
