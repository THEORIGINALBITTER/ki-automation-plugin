#!/usr/bin/env python3
"""Gibt den GitHub-Link des heutigen Projekttags (oder eines Tages NN) mit fertigem Teams-Text aus.

    python3 master/link-heute.py        # Tag mit heutigem Datum
    python3 master/link-heute.py 8      # Tag 08
    python3 master/link-heute.py --kopieren   # Teams-Text zusätzlich in die Zwischenablage (Mac)

Liest nur: tag.json der Tagesordner, GitHub über gh, ZIP-Link per HEAD-Abfrage. Sendet nichts.
"""
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
KONTO = "{{GITHUB_KONTO}}"
TAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]


def alle_tage():
    for p in sorted(WURZEL.glob("projekttage/tag*/lindgruen-tag*/tag.json")):
        try:
            yield json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue


def gh(*args):
    r = subprocess.run(["gh", "api", *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def zip_ok(url):
    # curl statt urllib: python.org-Python hat auf dem Mac oft keine Zertifikate
    try:
        r = subprocess.run(["curl", "-sIL", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", "15", url], capture_output=True, text=True)
        return r.stdout.strip().endswith("200")
    except OSError:
        return False


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    kopieren = "--kopieren" in sys.argv
    tage = list(alle_tage())
    if args:
        nn = f"{int(args[0]):02d}"
        tag = next((t for t in tage if t.get("nummer") == nn), None)
        if not tag:
            sys.exit(f"Tag {nn} ist nicht angelegt.")
    else:
        heute = dt.date.today().isoformat()
        tag = next((t for t in tage if t.get("datum") == heute), None)
        if not tag:
            spaeter = sorted((t for t in tage if t.get("datum", "") > heute), key=lambda t: t["datum"])
            hinweis = f" Nächster angelegter Tag: Tag {spaeter[0]['nummer']} am {spaeter[0]['datum']}." if spaeter else ""
            sys.exit("Heute ist laut den Tagesordnern kein Projekttag angelegt." + hinweis)
        nn = tag["nummer"]

    titel = (tag.get("untertitel") or tag.get("titel") or "").replace("*", "").split(" · Lindgrün")[0]
    d = dt.date.fromisoformat(tag["datum"])
    datum_lang = tag.get("datum_lang") or f"{TAGE[d.weekday()]}, {d.day}. {MONATE[d.month - 1]} {d.year}"
    repo_name = f"ki-automation-tag{nn}-student"
    repo = f"https://github.com/{KONTO}/{repo_name}"
    zip_url = f"{repo}/raw/main/zip/{repo_name}.zip"

    warnungen = []
    info = gh(f"repos/{KONTO}/{repo_name}", "--jq", ".visibility + \" \" + .pushed_at")
    stand = "?"
    if not info:
        warnungen.append(f"Repo fehlt oder gh nicht angemeldet – veröffentlichen: python3 master/veroeffentlichen.py {nn} --github")
    else:
        sicht, gepusht = info.split(" ", 1)
        if sicht != "public":
            warnungen.append(f"Repo ist {sicht}, nicht öffentlich")
        try:
            stand = dt.datetime.fromisoformat(gepusht.replace("Z", "+00:00")).astimezone().strftime("%d.%m.%Y %H:%M")
        except ValueError:
            stand = gepusht
        inhalt = gh(f"repos/{KONTO}/{repo_name}/contents", "--jq", ".[].name") or ""
        if "loesung" in inhalt.split():
            warnungen.append("Ordner loesung/ liegt schon im Student-Repo")
    if not zip_ok(zip_url):
        warnungen.append("ZIP-Link nicht erreichbar")

    teams = (f"Guten Morgen! Hier ist der Startordner für heute (Tag {nn} · {titel}):\n{zip_url}\n"
             f"1. ZIP herunterladen und entpacken.\n"
             f"2. Im Ordner lindgruen-tag{nn} doppelklicken: start-mac.command (Mac) oder start-windows.bat (Windows) – das Dashboard öffnet sich.\n"
             f"3. Den Ordner in Claude (Bereich Code) öffnen. Was ihr heute selbst baut, zeigt das Dashboard unter „Ordnersystem“ → „Baust du heute“.\n"
             f"Ich baue euch zum Nachschlagen und Üben ein Dashboard aller Tage, damit ihr den roten Faden habt:\n"
             f"https://{{github_konto}}.github.io/ki-automation-kurs/")

    print(f"Tag {nn} · {titel} · {datum_lang}")
    print(f"Repo:  {repo}")
    print(f"ZIP:   {zip_url}")
    print(f"Stand: {stand} · Prüfung: " + ("ok" if not warnungen else "ACHTUNG – " + "; ".join(warnungen)))
    print("\n--- Text für Teams ---\n" + teams + "\n----------------------")
    if kopieren:
        try:
            subprocess.run(["pbcopy"], input=teams, text=True, check=True)
            print("Teams-Text liegt in der Zwischenablage.")
        except Exception:
            print("Zwischenablage nicht verfügbar – Text oben kopieren.")


if __name__ == "__main__":
    main()
