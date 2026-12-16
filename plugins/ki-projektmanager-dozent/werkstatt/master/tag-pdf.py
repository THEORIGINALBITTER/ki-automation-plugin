"""Holt die Folien-PDF eines Tages (A4 quer), prüft sie und legt sie in den Tagesordner.

Aufruf:  python3 master/tag-pdf.py 8                 # sucht die PDF selbst
         python3 master/tag-pdf.py 8 ~/Downloads/x.pdf
         python3 master/tag-pdf.py 8 --ersetzen      # vorhandene PDF ersetzen
         python3 master/tag-pdf.py 8 x.pdf --sichtgeprueft   # PDF ohne Text, Tag per Bild geprüft

Sucht in ~/Downloads, ~/Desktop, {{KURSORDNER}} und projekttage/tagNN nach einer PDF der
letzten 3 Tage, deren Name zum Tag passt (tag08, Tag 8, Tag8 …) oder deren erste Seite „Tag 8“ nennt.
Ziele:
  projekttage/tagNN/tagNN.pdf                                  (Originalablage, wie tag07)
  projekttage/tagNN/lindgruen-tagNN/arbeitsblaetter/TagNN-Folien.pdf   (kommt in Student- und Dozent-Paket)
Exit-Codes: 0 ok · 2 keine PDF gefunden · 3 mehrere Kandidaten · 4 Prüfung fehlgeschlagen · 5 schon vorhanden
"""
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

FA = Path(__file__).resolve().parent.parent
A4_QUER = (841.89, 595.28)
TOLERANZ = 3  # pt
SUCHORTE = [Path.home() / "Downloads", Path.home() / "Desktop", FA]


def pdf_info(datei):
    lauf = subprocess.run(["swift", str(FA / "master" / "pdf-info.swift"), str(datei)],
                          capture_output=True, text=True, timeout=180)
    try:
        return json.loads(lauf.stdout)["seiten"]
    except (ValueError, KeyError):
        raise SystemExit(f"PDF kann nicht gelesen werden: {datei}\n{lauf.stderr[:300]}")


def passt_name(name, n):
    return re.search(rf"(?i)tag[\s_-]*0?{n}(?!\d)", name) is not None


def kandidaten(n, tagordner):
    grenze = time.time() - 3 * 86400
    orte = SUCHORTE + [tagordner]
    gefunden = []
    for ort in orte:
        if not ort.is_dir():
            continue
        for d in ort.glob("*.pdf"):
            if d.stat().st_mtime >= grenze and passt_name(d.name, n):
                gefunden.append(d)
    # Ablagen, die wir selbst schreiben, nicht als Quelle nehmen
    ziel = (tagordner / f"tag{n:02d}.pdf").resolve()
    return sorted({d.resolve() for d in gefunden} - {ziel}, key=lambda d: d.stat().st_mtime, reverse=True)


def pruefen(seiten, n, folien):
    fehler, hinweise = [], []
    if not seiten:
        return ["Die PDF hat keine Seiten."], hinweise, False
    falsch = [i + 1 for i, s in enumerate(seiten)
              if abs(s["breite"] - A4_QUER[0]) > TOLERANZ or abs(s["hoehe"] - A4_QUER[1]) > TOLERANZ]
    if falsch:
        s = seiten[falsch[0] - 1]
        fehler.append(f"Nicht A4 quer: Seite(n) {falsch[:5]} sind {s['breite']:.0f} × {s['hoehe']:.0f} pt "
                      f"(erwartet 842 × 595). Beim Sichern Papierformat A4 und Querformat wählen.")
    text = " ".join(s["text"] for s in seiten)
    erste = " ".join(s["text"] for s in seiten[:2])
    if not text.strip():
        # PDF ohne Textebene (Folien als Bilder): Tag und Notizen nur per Sichtprüfung
        if "--sichtgeprueft" in sys.argv:
            hinweise.append("PDF hat keinen Text – Tag und Inhalt wurden per Sichtprüfung bestätigt.")
            return fehler, hinweise, False
        fehler.append("PDF hat keine Textebene (Folien als Bilder). Seite 1 und letzte Seite mit "
                      "`swift master/pdf-seite.swift <pdf> <seite> <ziel.png>` ansehen; passt alles, erneut mit --sichtgeprueft.")
        return fehler, hinweise, False
    if not re.search(rf"Tag\s*0?{n}(?!\d)", erste):
        fehler.append(f"Auf den ersten Seiten steht nicht „Tag {n}“ – ist das die PDF des richtigen Tages?")
    if folien:
        titel = (folien[0].get("daten", {}).get("titel") or "").replace("*", "").strip()
        if titel and titel.lower() not in " ".join(text.split()).lower():
            hinweise.append(f"Titel der ersten Folie „{titel}“ nicht im PDF-Text gefunden.")
        if len(seiten) != len(folien):
            hinweise.append(f"PDF hat {len(seiten)} Seiten, AZAV OS {len(folien)} Folien "
                            "(Abfragen/Pausen werden oft nicht gedruckt).")
    proben = [f["notizen"][:40] for f in folien if len(f.get("notizen") or "") >= 30]
    notizen = any(" ".join(p.split()) in " ".join(text.split()) for p in proben)
    return fehler, hinweise + (["PDF enthält Sprechernotizen – nur Dozent, nicht ins Student-Paket."] if notizen else []), notizen


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args or not args[0].isdigit():
        sys.exit(__doc__)
    n = int(args[0])
    tagordner = FA / "projekttage" / f"tag{n:02d}"
    arbeit = tagordner / f"lindgruen-tag{n:02d}"
    if not arbeit.is_dir():
        print(f"Tagesordner fehlt: {arbeit} – zuerst den Tag anlegen.")
        sys.exit(2)
    ziel = tagordner / f"tag{n:02d}.pdf"
    ziel_ab = arbeit / "arbeitsblaetter" / f"Tag{n:02d}-Folien.pdf"
    if ziel.exists() and "--ersetzen" not in sys.argv:
        print(f"Schon vorhanden: {ziel.relative_to(FA)} (mit --ersetzen austauschen)")
        sys.exit(5)

    if len(args) > 1:
        quelle = Path(args[1]).expanduser().resolve()
        if not quelle.is_file():
            sys.exit(f"Datei fehlt: {quelle}")
    else:
        liste = kandidaten(n, tagordner)
        if not liste:
            print(f"Keine PDF für Tag {n} gefunden (gesucht: {', '.join(str(o) for o in SUCHORTE)}, letzte 3 Tage).")
            sys.exit(2)
        if len(liste) > 1 and abs(liste[0].stat().st_mtime - liste[1].stat().st_mtime) < 600:
            print("Mehrere passende PDFs:")
            for d in liste:
                print(f"  {d}  ({time.strftime('%d.%m. %H:%M', time.localtime(d.stat().st_mtime))})")
            sys.exit(3)
        quelle = liste[0]

    print(f"Quelle: {quelle}")
    folien_datei = arbeit / "folien.json"
    folien = json.loads(folien_datei.read_text(encoding="utf-8")) if folien_datei.exists() else []
    seiten = pdf_info(quelle)
    fehler, hinweise, notizen = pruefen(seiten, n, folien)
    print(f"Seiten: {len(seiten)} · Format: {seiten[0]['breite']:.0f} × {seiten[0]['hoehe']:.0f} pt")
    for h in hinweise:
        print(f"Hinweis: {h}")
    if fehler:
        for f in fehler:
            print(f"FEHLER: {f}")
        sys.exit(4)

    shutil.copy2(quelle, ziel)
    print(f"Abgelegt: {ziel.relative_to(FA)}")
    if notizen:
        ziel_ab.unlink(missing_ok=True)
        print("Nicht ins Student-Paket gelegt (Sprechernotizen).")
    else:
        ziel_ab.parent.mkdir(exist_ok=True)
        shutil.copy2(quelle, ziel_ab)
        print(f"Abgelegt: {ziel_ab.relative_to(FA)}")
    # Dashboard neu bauen (Ordnersystem zeigt die PDF)
    subprocess.run([sys.executable, "dashboard/bauen.py"], cwd=arbeit, check=True)
    shutil.rmtree(arbeit / "dashboard" / "__pycache__", ignore_errors=True)


if __name__ == "__main__":
    main()
