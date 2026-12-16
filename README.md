# KI-Projektmanager – Kurs-Plugin für Claude Code (Prototyp)

Der Kurs **KI-Projektmanager** (Futureway KI Akademie) als Plugin für Claude Code.
Ein MCP-Server `kurs` bringt die Kurstage direkt in dein Claude: Lernpfad, Folientexte, Begriffe, Startordner – und am Abend die Lösung.

Fallfirma ist die **Lindgrün Haustechnik GmbH – fiktiv, alle Daten erfunden.**

## Was du brauchst

- **Claude Code** – Desktop-App (Bereich *Code*) oder Terminal. Im normalen Claude-Chat auf claude.ai läuft das Plugin nicht.
- **Python 3** – Mac: meist schon da. Windows: von [python.org](https://www.python.org/downloads/) installieren.

## Installieren

Im Terminal (oder in Claude Code mit `/plugin …` statt `claude plugin …`):

```bash
claude plugin marketplace add THEORIGINALBITTER/ki-automation-plugin
```

**Mac / Linux:**
```bash
claude plugin install ki-projektmanager@ki-automation-kurs
```

**Windows:**
```bash
claude plugin install ki-projektmanager-windows@ki-automation-kurs
```

Dann eine **neue** Sitzung in Claude Code öffnen. Prüfen: `claude mcp list` zeigt `plugin:ki-projektmanager:kurs … ✓ Connected`.

## Ausprobieren

- „Was ist heute im Kurs dran?“
- „Erklär mir MCP so, wie es im Kurs kam.“
- „Hol mir den Startordner von Tag 8 nach ~/Desktop/kurs/tag08“
- „Zeig mir die Lösung von Tag 8“
- oder den Skill: `/ki-projektmanager:kurstag 8`

Bei der ersten Nutzung fragt Claude, ob es das Werkzeug benutzen darf – „Erlauben“ klicken.

## Werkzeuge

| Werkzeug | Was es tut |
|---|---|
| `kurs_uebersicht` | Alle veröffentlichten Tage mit Thema, Datum, Lernpfad |
| `tag_lesen` | Ein Tag: Überblick, Lernpfad, Folien (mit Richtigstellungen), Begriffe, roter Faden, was du heute baust |
| `suchen` | Ein Wort in allen Tagen suchen |
| `fallfirma_lesen` | Steckbrief der Fallfirma |
| `startordner_holen` | Startordner eines Tages in einen **neuen** Ordner laden |
| `loesung_holen` | Lösung laden – erst, wenn sie freigegeben ist |

Der Server liest nur. Er schreibt nur beim Holen – in einen neuen, leeren Ordner, den du nennst. Nichts wird überschrieben oder gesendet.

## Für Dozentinnen, Dozenten und die Akademie

**Dozentinnen und Dozenten des Kurses:** Plugin `ki-projektmanager-dozent` – derselbe Ablauf wie im Original auf dem eigenen GitHub, einrichten mit `/kurs-einrichten`.

**Ausführliche Anleitung: [AKADEMIE.md](AKADEMIE.md)**. Dort steht, wie man den Kursinhalt ansieht, eigene Tage aus der Vorlage baut und ein eigenes Kurs-Plugin anlegt.

```bash
claude plugin install ki-akademie-vorlage@ki-automation-kurs
```

Zusätzlich: `vorlagen_liste`, `vorlage_holen`, `anleitung_lesen` – die Tag-Vorlage (Ordnergerüst, Dashboard, Lernpfad) und der Baustein **Team-MCP** (jedes Team sieht nur seine Werkzeuge) als Grundlage für eigene Kurse. Logos sind nicht enthalten; eigene in `dashboard/marke/` ablegen.

## Updates

```bash
claude plugin marketplace update ki-automation-kurs
```

## Rückmeldung

Fehler oder Ideen bitte als [Issue](https://github.com/THEORIGINALBITTER/ki-automation-plugin/issues).
