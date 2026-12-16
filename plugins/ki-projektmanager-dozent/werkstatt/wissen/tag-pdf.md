# Folien-PDF je Tag

- Quelle: AZAV OS, Folien-Präsentation der Einheit → „Als PDF“ → Safari-Druckdialog: A4, Querformat → „Als PDF sichern“ (Downloads, Name `tagNN.pdf`).
  Per MCP gibt es nur die PowerPoint-Fassung als Text (`kursstudio_folien_pptx`), keine designgetreue PDF; das Portal braucht die Anmeldung des Dozenten.
- Format: A4 quer = 841,89 × 595,28 pt (Beispiel `projekttage/tag07/tag07.pdf`: 24 Seiten, Safari, ohne Sprechernotizen). Abfrage-/Pausenfolien fehlen meist im Druck.
- Befehl: `/tag-pdf NN` → Agent `tag-pdf` → `python3 master/tag-pdf.py NN [pfad] [--ersetzen]` (Prüfung mit PDFKit über `master/pdf-info.swift`).
- Ablage: `projekttage/tagNN/tagNN.pdf` (geht ins Dozent-Repo) und `lindgruen-tagNN/arbeitsblaetter/TagNN-Folien.pdf` (Student + Dozent). Mit Sprechernotizen nur Dozent.
- PDFs aus AZAV OS können **ohne Textebene** kommen (tag08: Folien als Bilder). Dann Sichtprüfung mit `master/pdf-seite.swift` und Ablage mit `--sichtgeprueft`.
- Danach `python3 master/veroeffentlichen.py NN --github`.

| Tag | PDF | Seiten |
|---|---|---|
| 07 | `projekttage/tag07/tag07.pdf` (vor dem Skill abgelegt) | 24 |
| 08 | `projekttage/tag08/tag08.pdf` (ohne Textebene, per Sichtprüfung bestätigt) | 30 |
