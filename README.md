# KI-Projektmanager – Kurs-Plugin für Claude Code (Prototyp)

Der Kurs **KI-Projektmanager** (Futureway KI Akademie) als Plugin für Claude Code.
Ein MCP-Server `kurs` bringt die Kurstage direkt in dein Claude: Lernpfad, Folientexte, Begriffe, Startordner – und am Abend die Lösung.

Fallfirma ist die **Lindgrün Haustechnik GmbH – fiktiv, alle Daten erfunden.**

## Warum? Die Vorteile

**Für Teilnehmende**
- **Lernpfad mit echten, aktuellen Ordnern.** Jede Station erklärt einen Schritt des Tages mit einem Schaubild aus den *echten* Dateien im Tagesordner, also den Agenten, Skills, Regeln und Arbeitsdateien mit ihrem Pfad. Alles ist klickbar. Die Erklärung passt immer genau zu dem Ordner, den man vor sich hat.
- **Roter Faden.** Was gestern gebaut wurde, liegt heute aktiv im neuen Ordner und arbeitet mit. Der Lernpfad beginnt mit „Wo stehen wir?“: gestern, heute, morgen.
- **Selbst bauen statt abschreiben.** Morgens kommt der Startordner. Das Dashboard zeigt, was heute fehlt, und gibt für jede Datei eine Anleitung. Nach jedem Schritt wird aus „fehlt noch“ ein „gebaut“. Die Lösung kommt erst abends.
- **Selbsttest, Arbeitsblätter und Begriffe** zu genau dem, was heute gebaut wird.
- **Ehrliche Folien.** Die Folien bleiben wortgetreu. Wo eine Aussage nicht stimmt, steht die Richtigstellung direkt daneben.
- **Ein Link für den ganzen Kurs**, und mit diesem Plugin kann man Claude direkt zum Kurs fragen.

**Für Dozentinnen und Dozenten**
- **Ein Lerntag an einem Abend.** Du nennst die Tagesnummer, Claude holt die Folien aus AZAV OS und baut alles: Lernpfad, Dashboard, Startordner, Lösung, Arbeitsblätter.
- **Sprechernotizen bleiben bei dir.** Die Student- und Dozenten-Fassung werden automatisch getrennt. Findet die Prüfung eine Notiz im Student-Paket, bricht sie ab.
- **Du gibst frei.** In AZAV OS wird nur gelesen. Tagesdoku, Lösung und Veröffentlichen laufen erst nach deinem Ja.
- **Cockpit:** zeigt für jeden Tag, was fertig ist und welcher Schritt als Nächstes kommt.

## Was du brauchst (Teilnehmende)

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

### Dozentinnen und Dozenten des Kurses: `ki-projektmanager-dozent`

Derselbe Ablauf wie im Original, mit deiner Kohorte und auf deinem GitHub.

**Was du brauchst:**
- **Claude Code** (Desktop-App, Bereich *Code*) und **Python 3**
- **Git**: Das Programm verbindet deinen Kursordner mit GitHub. Test: `git --version`. Mac: `xcode-select --install`. Windows: [git-scm.com](https://git-scm.com/download/win)
- **GitHub-Konto** und die **GitHub CLI** `gh` ([cli.github.com](https://cli.github.com)). Einmal im Terminal ausführen: `gh auth login`. Damit darf Git auf deinem Konto Repos anlegen und hochladen.
- Den Konnektor **AZAV OS** in Claude (*Einstellungen → Konnektoren*)

```bash
claude plugin install ki-projektmanager-dozent@ki-automation-kurs
```

Dann in Claude Code: **`/kurs-einrichten`**. Claude prüft Python, Git, GitHub und AZAV OS, fragt nach Kohorte und Ordner, zeigt eine Vorschau und legt nach deinem Ja alles an.

### Akademie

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
