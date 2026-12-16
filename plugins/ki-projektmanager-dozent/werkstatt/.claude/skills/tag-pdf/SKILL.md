---
name: tag-pdf
description: Lädt die Folien-PDF eines Tages (A4 quer) in den passenden Tagesordner und aktualisiert Dashboard und GitHub. Kontextbefehl „/tag-pdf 8“. Verwenden, wenn der Dozent die PDF des Tages ablegen will, „PDF vom Tag laden“ sagt, oder nach dem Anlegen eines Tages.
---

# Folien-PDF des Tages ablegen

Argument: Tagesnummer (z. B. `8`), optional ein Pfad zur PDF. Ohne Nummer: höchsten Ordner in `projekttage/` nehmen und kurz bestätigen lassen.

## Ablauf

1. **Agent `tag-pdf`** mit der Nummer (und ggf. dem Pfad) starten. Ist er nicht verfügbar: `python3 master/tag-pdf.py NN` selbst ausführen.
2. **Ergebnis „KEINE_PDF“:** Die PDF muss der Dozent einmal in AZAV OS erzeugen (Anmeldung und Druckdialog kann Claude nicht übernehmen). Ihm geben:
   - Link: `https://portal.futureway-akademie.de/inhalte/<einheit_id>/folien?kurs={{KURS_ID}}` (einheit_id aus `projekttage/tagNN/lindgruen-tagNN/tag.json`)
   - Schritte: Präsentation öffnen → „Als PDF“ → im Druckdialog **Papierformat A4**, **Querformat** → „Als PDF sichern“ in **Downloads** unter dem Namen `tagNN.pdf`.
   - Dann mit dem Monitor-Werkzeug auf die Datei warten (Bedingung: `ls ~/Downloads/*[Tt]ag*NN*.pdf` bzw. `*[Tt]ag*N*.pdf` mit Änderung in den letzten 15 Minuten, höchstens 20 Minuten warten) und den Agenten erneut starten. Kein Polling mit sleep.
3. **Mehrere Kandidaten:** Liste zeigen, Dozent wählt, dann Agent mit dem Pfad starten.
4. **PDF ohne Text** (Folien als Bilder): Der Agent rendert Seite 1 und die letzte Seite und prüft sie per Bild; passt es, legt er mit `--sichtgeprueft` ab.
5. **Prüfung fehlgeschlagen:** Fehler nennen (meist falsches Format: nicht A4 quer, oder falscher Tag) und um eine neue PDF bitten. Nichts ablegen.
6. **Schon vorhanden:** fragen, ob ersetzt werden soll; nur nach Ja mit `--ersetzen`.
7. **Nach erfolgreicher Ablage:** `python3 master/veroeffentlichen.py NN --github` ausführen, damit Student- und Dozent-Repo und beide ZIPs die PDF enthalten. Enthält die PDF Sprechernotizen, legt das Skript sie nur ins Dozent-Paket.
8. Zeile in `wissen/tage/tagNN.md` ergänzen: „PDF: tagNN.pdf, <Seiten> Seiten, A4 quer“.
9. Kurz melden: Ablageorte, Seitenzahl, Hinweise, GitHub aktualisiert.
