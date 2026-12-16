# GitHub-Veröffentlichung

- Konto: {{GITHUB_KONTO}} (gh CLI, angemeldet)
- Je Tag zwei Repos (Entscheidung des Dozenten, 2026-12-15):
  - `ki-automation-tagNN-student` – **öffentlich**, ohne Sprechernotizen
  - `ki-automation-tagNN-dozent` – **privat**, mit Sprechernotizen, `dozent-tagNN.html`, `sprechernotizen.md`
- Beide: Tagesordner `lindgruen-tagNN/` + `zip/ki-automation-tagNN-<art>.zip` + README.
- Werkzeug: `python3 master/veroeffentlichen.py NN --github` (prüft, dass keine Notiz ins Student-Paket gelangt).
- Lokale Repos: `projekttage/tagNN/student/` und `projekttage/tagNN/dozent/` – werden bei jedem Lauf neu erzeugt.
- Veröffentlicht: Tag 08.
- tag06 und tag07 liegen noch nicht in diesem Schema auf GitHub (tag06 hat das ältere Repo `lindgruen-kundenservice`).
