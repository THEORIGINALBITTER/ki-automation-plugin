---
name: link-heute
description: Gibt den GitHub-Link (Student-Repo und ZIP) des heutigen Projekttags oder eines Tages NN mit fertigem Teams-Text aus und legt den Text in die Zwischenablage. Verwenden bei „/link-heute“, „Link für Teams“, „GitHub-Link von heute“ oder „Link für Tag 9“. Sendet nichts.
---

# Link für Teams

1. Ausführen (im Ordner `{{KURSORDNER}}`):
   - heute: `python3 master/link-heute.py --kopieren`
   - bestimmter Tag (Argument ist eine Zahl, z. B. `/link-heute 9`): `python3 master/link-heute.py 9 --kopieren`
2. Die Ausgabe unverändert zeigen: Kopfzeile, Repo, ZIP, Stand/Prüfung und den Teams-Text in einem Codeblock.
3. Steht bei „Prüfung“ ACHTUNG, die Warnung kurz erklären und den genannten Befehl nennen. Nicht selbst veröffentlichen – `veroeffentlichen.py` nur auf ausdrücklichen Wunsch des Dozenten.
4. Nichts senden, nichts in Teams posten. Teilen macht der Dozent selbst.
