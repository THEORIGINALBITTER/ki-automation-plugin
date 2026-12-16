"""Übernimmt die Ergebnisse des Vortags in den neuen Tag (roter Faden) – aktiv, nicht als Ablage.

Aufruf:  python3 master/vortag-uebernehmen.py 9 --liste
             -> zeigt nur, was Tag 08 anbietet (Gruppen und Dashboard-Ansichten); kopiert nichts.
             Damit fragt der Skill tag-anlegen den Dozenten, was mit soll.
         python3 master/vortag-uebernehmen.py 9 [--ohne postfach/,entwuerfe/] [--ansichten rollen,mcp|alle|keine]
             -> aus master/beispiel-tag08/lindgruen-tag08/ nach projekttage/tag09/lindgruen-tag09/

Der neue Tag baut auf dem Vortag auf: Agenten, Skills und Arbeitsdateien von gestern
liegen danach direkt im Tagesordner und arbeiten mit.
  .claude/agents/*, .claude/skills/*  -> .claude/ des neuen Tages (aktiv)
  Inhaltsordner und -dateien          -> gleiche Pfade im neuen Tag (z. B. postfach/, teams/)
  --ohne                              -> diese Pfade/Ordner (Anfang des Pfads) bleiben weg
  --ansichten                         -> Dashboard-Ansichten des Vortags (ids) nach dashboard/vom-vortag/;
                                         bauen.py zeigt sie im Tab „Vom Vortag“ mit Link zu Tag NN.
                                         Praxis und Einschübe (data-in) werden nie übernommen.
Nicht übernommen: Dashboard (außer --ansichten), index.html, die Tagesdateien (tag.json, folien.json,
lernpfad.json, roter-faden.json, anleitungen.json, begriffe.json, korrekturen.json, selbsttest.json,
start.json), Startdateien, CLAUDE.md/LIESMICH.txt im Hauptordner, arbeitsblaetter/ (PDFs),
Bilder/Videos und der vom-vortag/ des Vortags.
Nichts wird überschrieben: Gibt es eine Datei schon, bleibt sie und wird gemeldet.
Ist der Vortag schon übernommen (vom-vortag/uebernommen.json da), werden nur noch Ansichten ergänzt.
Die Liste aller übernommenen Pfade steht in vom-vortag/uebernommen.json –
das Dashboard markiert diese Dateien als „Vom Vortag“.
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

FA = Path(__file__).resolve().parent.parent
OBEN_WEG = {"dashboard", "index.html", "tag.json", "folien.json", "lernpfad.json", "roter-faden.json",
            "anleitungen.json", "begriffe.json", "korrekturen.json", "selbsttest.json", "start.json",
            "LERNPFAD.md", "start-mac.command", "start-windows.bat", "arbeitsblaetter", "vom-vortag",
            "CLAUDE.md", "LIESMICH.txt"}
UEBERALL_WEG = {".DS_Store", "__pycache__", ".git", ".gitkeep"}
MEDIEN = {".png", ".jpg", ".jpeg", ".gif", ".mp4", ".mov", ".mp3", ".wav"}


def quelle_finden(n):
    tag = FA / "projekttage" / f"tag{n:02d}"
    for kandidat in (tag / f"lindgruen-tag{n:02d}", tag / f"Tag{n:02d}-Student" / "abteilungsmappe"):
        if kandidat.is_dir():
            return kandidat
    return None


def dateien(quelle, ohne=()):
    for d in sorted(quelle.rglob("*")):
        rel = d.relative_to(quelle)
        if not d.is_file() or rel.parts[0] in OBEN_WEG or UEBERALL_WEG & set(rel.parts) or d.suffix.lower() in MEDIEN:
            continue
        if any(rel.as_posix().startswith(o) for o in ohne):
            continue
        yield d, rel


def gruppe(rel):
    """Gruppe für die Auswahl: .claude/agents/x.md, .claude/skills/name/, sonst oberster Ordner/ oder Datei."""
    t = rel.parts
    if t[0] == ".claude" and len(t) > 2:
        return "/".join(t[:3]) + ("/" if t[1] == "skills" else "")
    return t[0] + ("/" if len(t) > 1 else "")


def ansichten_von(quelle):
    """Dashboard-Ansichten des Vortags, die in den Tab „Vom Vortag“ dürfen: [(datei, id, titel)]."""
    ordner = quelle / "dashboard" / "ansichten"
    liste = []
    for d in sorted(ordner.glob("*.html")) if ordner.is_dir() else []:
        kopf = re.match(r'\s*<section class="ansicht"([^>]*)>', d.read_text(encoding="utf-8"))
        if not kopf or "data-in=" in kopf.group(1):
            continue
        sid = re.search(r'\bid="([^"]+)"', kopf.group(1))
        if not sid or sid.group(1) == "praxis":
            continue
        titel = re.search(r'\bdata-titel="([^"]+)"', kopf.group(1))
        liste.append((d, sid.group(1), titel.group(1) if titel else sid.group(1)))
    return liste


def main():
    ap = argparse.ArgumentParser(description="Vortag in den neuen Tag übernehmen (roter Faden).")
    ap.add_argument("nummer", type=int)
    ap.add_argument("--liste", action="store_true", help="nur zeigen, was der Vortag anbietet")
    ap.add_argument("--ohne", default="", help="Pfade/Ordner, die nicht mit sollen (kommagetrennt)")
    ap.add_argument("--ansichten", default="keine", help="ids der Dashboard-Ansichten, 'alle' oder 'keine'")
    a = ap.parse_args()
    n = a.nummer
    quelle = quelle_finden(n - 1)
    ziel = FA / "projekttage" / f"tag{n:02d}" / f"lindgruen-tag{n:02d}"
    if quelle is None:
        sys.exit(f"Kein Arbeitsordner für Tag {n - 1:02d} gefunden.")
    angebot = ansichten_von(quelle)

    if a.liste:
        gruppen = {}
        for _, rel in dateien(quelle):
            gruppen[gruppe(rel)] = gruppen.get(gruppe(rel), 0) + 1
        print(f"Tag {n - 1:02d} ({quelle.relative_to(FA)}) bietet an:")
        print("Dateien (Gruppe: Anzahl) – weglassen mit --ohne:")
        for g, z in gruppen.items():
            print(f"   {g}: {z}")
        print("Dashboard-Ansichten (id: Titel) – mitnehmen mit --ansichten:")
        for d, sid, titel in angebot:
            print(f"   {sid}: {titel}  ({d.name})")
        return

    if not ziel.is_dir():
        sys.exit(f"{ziel} gibt es noch nicht – erst den Tag anlegen (Master kopieren).")
    liste = ziel / "vom-vortag" / "uebernommen.json"
    info = json.loads(liste.read_text(encoding="utf-8")) if liste.exists() else None
    uebernommen, uebersprungen = [], []
    if info is None:
        ohne = tuple(o.strip() for o in a.ohne.split(",") if o.strip())
        for d, rel in dateien(quelle, ohne):
            nach = ziel / rel
            if nach.exists():
                uebersprungen.append(rel.as_posix())
                continue
            nach.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(d, nach)
            uebernommen.append(rel.as_posix())
        info = {"vortag": f"{n - 1:02d}", "quelle": quelle.relative_to(FA).as_posix(), "dateien": uebernommen}
        if ohne:
            info["ohne"] = list(ohne)
        print(f"Aus {quelle.relative_to(FA)} nach {ziel.relative_to(FA)} übernommen ({len(uebernommen)} Dateien, aktiv):")
        for p in uebernommen:
            print("  ", p)
    else:
        print(f"{liste.relative_to(FA)} gibt es schon – Dateien bleiben, wie sie sind; nur Ansichten werden ergänzt.")

    # Titel des Vortags für den Tab „Vom Vortag“
    if not info.get("vortag_titel") and (quelle / "tag.json").exists():
        info["vortag_titel"] = json.loads((quelle / "tag.json").read_text(encoding="utf-8")).get("titel", "")

    wahl = a.ansichten.strip()
    if wahl and wahl != "keine":
        ids = {d[1] for d in angebot} if wahl == "alle" else {w.strip() for w in wahl.split(",") if w.strip()}
        unbekannt = ids - {d[1] for d in angebot}
        if unbekannt:
            sys.exit(f"Diese Ansichten hat Tag {n - 1:02d} nicht: {', '.join(sorted(unbekannt))} (siehe --liste)")
        vv = ziel / "dashboard" / "vom-vortag"
        vv.mkdir(parents=True, exist_ok=True)
        info.setdefault("ansichten", [])
        for d, sid, titel in angebot:
            if sid not in ids:
                continue
            nach = vv / d.name
            if nach.exists():
                uebersprungen.append(nach.relative_to(ziel).as_posix())
                continue
            shutil.copy2(d, nach)
            info["ansichten"].append({"id": sid, "titel": titel, "datei": nach.relative_to(ziel).as_posix()})
            print(f"Ansicht übernommen: {sid} ({titel}) -> {nach.relative_to(ziel)}")
        print("Achtung: In den Ansichten steht „heute“ für den Vortag – auf „Tag NN“ umschreiben.")

    liste.parent.mkdir(exist_ok=True)
    liste.write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if uebersprungen:
        print("Schon vorhanden, nicht überschrieben:")
        for p in uebersprungen:
            print("  ", p)
    print("Liste: vom-vortag/uebernommen.json. Jetzt roter-faden.json (bruecken) ausfüllen.")
    print("Nicht Benötigtes löschen und dann auch aus uebernommen.json streichen.")


if __name__ == "__main__":
    main()
