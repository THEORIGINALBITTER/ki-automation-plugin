# Lernpfad – so wird `lernpfad.json` geschrieben

Jeder Tag bekommt einen Lernpfad: 4–7 Stationen, die die Grundlagen des Tages Schritt für Schritt erklären.
Das Dashboard zeigt ihn als Ansicht „Lernpfad“ mit Fortschritt; die nächste Station wird erst nach dem Check frei.

## Aufbau einer Station (Vorbild: Tag 06)

| Feld | Pflicht | Inhalt |
|---|---|---|
| `titel` | ja | Kurz, Fachbegriff als `*Akzentwort*` |
| `worum` | ja | 2–3 einfache Sätze (Text oder Liste von Sätzen) |
| `schaubild` | ja (empfohlen) | 3–5 Kästen von links nach rechts: wer macht was. Je Kasten `art` (agent, skill, werkzeug, datei, regel, programm, modell, mensch), `titel`, optional `datei` (echter Pfad, klickbar) oder `code`, `text` (ein kurzer Satz) |
| `alltag` | nein | Vergleich aus dem Alltag (Handwerksbetrieb, Büro) – **in eigenen Worten, nie aus den Sprechernotizen kopiert** |
| `dateien` | nein | Pfade echter Dateien im Tagesordner – Klick zeigt den Inhalt. Muss es geben, sonst bricht `bauen.py` ab |
| `vertiefung` | nein | Liste von Blöcken `{titel, text?, karten?: [{titel, text}], tabelle?: {kopf: [], zeilen: [[]]}}` – für Genaueres, das sonst einen eigenen Tab bräuchte. Pfade darin werden klickbar |
| `ohne` / `mit` | nein | Gegenentwurf: was ohne schiefgeht, was mit besser ist |
| `folien` | nein | Foliennummern zum Nachlesen |
| `check` | ja (empfohlen) | `frage`, `optionen` (2–4), `richtig` (Nummer ab 0), `erklaerung` |

## Regeln

- Farben und Legende kommen aus dem Master (Legende rechts im Kopf). Nur die acht Arten verwenden.
- Jede Station bekommt ein Schaubild. Es zeigt, welche Agenten, Skills, Werkzeuge und Dateien in diesem Schritt zusammenspielen – nur was es im Ordner wirklich gibt.

- Inhalte nur aus den Folien des Tages und den Dateien im Ordner. Nichts erfinden.
- Sprechernotizen gehören nicht in den Lernpfad (das Student-Paket wird darauf geprüft).
- Reihenfolge: vom Warum über das Wie zur eigenen Verantwortung („Du gibst frei“).
- Checks prüfen Verständnis, nicht Auswendiglernen; die falschen Antworten sind typische Denkfehler.
- Beispiel: `master/beispiel-tag08/lindgruen-tag08/lernpfad.json`.
