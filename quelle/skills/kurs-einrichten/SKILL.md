---
name: kurs-einrichten
description: Richtet für eine Dozentin oder einen Dozenten des Kurses KI-Projektmanager den Kursordner ein – derselbe Ablauf wie im Original (tag-anlegen, tag-pdf, link-heute, tagesdoku, Dashboard, Veröffentlichen auf das eigene GitHub). Auch zum Aktualisieren der Werkstatt. Verwenden bei „/kurs-einrichten“, „Kurs einrichten“, „Werkstatt einrichten“, „Werkstatt aktualisieren“.
---

# Kurs einrichten (Dozenten-Werkstatt)

Gleicher Kurs, gleiche Folien, gleicher Ablauf. Anders sind nur: **eigene Kohorte (kurs_id), eigenes GitHub, eigener Ordner.**
Das Skript `einrichten.py` liegt im Ordner dieses Skills (Basisverzeichnis des Skills).

## 0. Neu oder aktualisieren?

Fragen: „Neuen Kursordner einrichten oder bestehenden aktualisieren?“
Aktualisieren → Schritt 5.

## 1. Voraussetzungen prüfen

1. **Python 3:** `python3 --version`. Fehlt es: Mac – `xcode-select --install` oder python.org; Windows – python.org.
2. **Git** (verbindet den Kursordner mit GitHub): `git --version`. Fehlt es: Mac – `xcode-select --install`; Windows – https://git-scm.com/download/win.
3. **GitHub:** `gh auth status`. Fehlt `gh`: https://cli.github.com installieren. Nicht angemeldet: Die Person führt `gh auth login` **selbst** aus (Anmeldung macht nie Claude). Konto merken: `gh api user -q .login`.
4. **AZAV OS:** Gibt es bei dir ein Werkzeug, dessen Name auf `__folien_mein_tag` endet? Die Kennung ist der Teil zwischen `mcp__` und `__folien_mein_tag` (eine UUID). Fehlt es: Die Person verbindet in Claude unter *Einstellungen → Konnektoren* den Konnektor **AZAV OS** (Futureway) und startet eine neue Sitzung.

## 2. Werte holen (nur lesen)

1. `dozent_meine_aufgaben` (AZAV OS): Kurse der Person mit `kurs_id` und Name. Gibt es mehrere Kohorten des Kurses KI-Projektmanager, fragen, welche.
2. **Kursstart** (erster Unterrichtstag): aus den Kursdaten, sonst `wochenplan_lesen` oder fragen. Format JJJJ-MM-TT.
3. **Ordner:** fragen, wo der Kursordner liegen soll (neuer, leerer Ordner, z. B. `~/Kurs-KI-Projektmanager`).

## 3. Vorschau und Ja

Zeigen: Ordner, Kursname, kurs_id, Kursstart, GitHub-Konto, AZAV-Kennung. Dazu:
„Je Tag entstehen auf deinem GitHub zwei Repos: `ki-automation-tagNN-student` (öffentlich) und `ki-automation-tagNN-dozent` (privat), dazu die Kursseite `ki-automation-kurs` (öffentlich, GitHub Pages). Angelegt wird erst beim Veröffentlichen eines Tages.“
Erst mit `--probe` laufen lassen, dann nur nach ausdrücklichem **Ja**:

```bash
python3 "<Basisverzeichnis dieses Skills>/einrichten.py" --ordner "<ordner>" --kurs-id <kurs_id> \
  --kursname "<kursname>" --kursstart <JJJJ-MM-TT> --github <konto> --azav <kennung>
```

## 4. Danach

0. **Cockpit:** `python3 "<ordner>/master/status.py" --oeffnen` – zeigt, ob Python, GitHub und Kohorte stimmen, und später für jeden Tag den nächsten Schritt. Die Kurzfassung zeigen; steht irgendwo ✗, die genannte Hilfe geben.
1. Sagen: „Öffne den Ordner `<ordner>` in Claude Code als **neue Sitzung**. Dort gelten `CLAUDE.md`, die Skills `tag-anlegen`, `tag-pdf`, `link-heute`, `tagesdoku` und die Agenten.“
2. Erster Schritt dort: eine Tagesnummer nennen, z. B. „Tag 1“ → Skill `tag-anlegen`. Vorbild für einen fertigen Tag: `master/beispiel-tag08/`. Notizen des Original-Dozenten zu jedem Tag: `wissen/referenz-tage/`.
3. **Routinen anbieten** (nur auf Wunsch, in der neuen Sitzung anlegen):
   - abends: „Projekttag anlegen – frag mich, welcher Tag angelegt werden soll“
   - 8:45: „Link für Teams: /link-heute“
   - 17:00: „Tagesdoku: frag mich, wie der Tag lief, dann Skill tagesdoku“
4. Hinweis: Das Logo fehlt im Dashboard (nicht öffentlich im Plugin). Eigene Dateien nach `master/tag-vorlage/dashboard/marke/` legen.

## 5. Aktualisieren

1. Ordner erfragen (enthält `kurs.json`).
2. `python3 "<Basisverzeichnis>/einrichten.py" --ordner "<ordner>" --aktualisieren --probe` – Liste zeigen.
3. Nach **Ja** ohne `--probe` ausführen. Erneuert werden nur Werkstatt-Dateien (`master/`, Skills, Agenten, Wissens-Referenz). Eigene Tage, `CLAUDE.md`, `kurs.json` und eigenes Wissen bleiben.
4. Danach `python3 "<ordner>/master/status.py"` – Kurzfassung zeigen.

## Regeln

- In AZAV OS nur lesen. Speichern, Freigeben, Senden nur nach Ja – das gilt später auch im Kursordner.
- Anmeldungen (GitHub, AZAV OS) macht die Person selbst.
- Nichts überschreiben: neuer Ordner nur, wenn er leer ist.
- Kurze Sätze, Deutsch.
