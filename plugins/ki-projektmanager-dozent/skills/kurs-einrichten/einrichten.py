#!/usr/bin/env python3
"""Richtet einen Kursordner für eine Dozentin / einen Dozenten ein – derselbe Ablauf wie im Original.

Neu:          python3 einrichten.py --ordner ~/Kurs --kurs-id <id> --kursname "<Name>" --kursstart 2027-01-11 \
                                   --github <konto> --azav <konnektor-kennung>
Aktualisieren: python3 einrichten.py --ordner ~/Kurs --aktualisieren
Nur prüfen:   zusätzlich --probe (schreibt nichts, zeigt nur, was passieren würde)

Neu:          Ordner muss neu oder leer sein. Kopiert Werkstatt, setzt die Werte ein, legt kurs.json,
              wissen/kurs.md, wissen/tage.md, wissen/tagesdoku.md und projekttage/ an.
Aktualisieren: liest kurs.json und erneuert nur Werkstatt-Dateien (master/, .claude/skills, .claude/agents,
              Wissens-Referenz). Eigene Tage (projekttage/), CLAUDE.md und eigenes Wissen bleiben.
"""
import argparse
import datetime as dt
import json
import re
import shutil
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent.parent
WERKSTATT = PLUGIN / "werkstatt"
TEXT = {".md", ".py", ".json", ".txt", ".html", ".swift", ".command", ".bat", ".css", ".js"}

# Beim Aktualisieren erneuert (gehört der Werkstatt); alles andere gehört dem Dozenten
WERKSTATT_TEILE = ["master/veroeffentlichen.py", "master/kursseite.py", "master/link-heute.py",
                   "master/vortag-uebernehmen.py", "master/tag-pdf.py", "master/pdf-info.swift", "master/pdf-seite.swift", "master/status.py",
                   "master/tag-vorlage", "master/bausteine", "master/beispiel-tag08",
                   ".claude/skills/tag-anlegen", ".claude/skills/tag-pdf", ".claude/skills/link-heute", ".claude/skills/tagesdoku",
                   ".claude/agents/tag-pdf.md", ".claude/agents/tagesdoku.md",
                   "wissen/azav-module.md", "wissen/dashboard-master.md",
                   "wissen/fallfirma-lindgruen.md", "wissen/referenz-tage"]


def pruefen(werte):
    fehler = []
    if not re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", werte["kurs_id"]):
        fehler.append("kurs_id sieht nicht wie eine AZAV-Kennung aus")
    if not re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", werte["azav"]):
        fehler.append("AZAV-Konnektor-Kennung fehlt oder ist falsch (Teil zwischen mcp__ und __folien_mein_tag)")
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", werte["github_konto"]):
        fehler.append("GitHub-Konto ungültig")
    try:
        dt.date.fromisoformat(werte["kursstart"])
    except ValueError:
        fehler.append("kursstart muss JJJJ-MM-TT sein")
    if not werte["kursname"].strip():
        fehler.append("Kursname fehlt")
    if fehler:
        sys.exit("Nicht eingerichtet: " + "; ".join(fehler))


def einsetzen(ziel, werte, kursordner):
    """Setzt die Werte des Dozenten in alle Textdateien unter ziel (Datei oder Ordner) ein."""
    paare = {"{{KURSORDNER}}": str(kursordner), "{{KURS_ID}}": werte["kurs_id"], "{{KURSNAME}}": werte["kursname"],
             "{{GITHUB_KONTO}}": werte["github_konto"], "{{github_konto}}": werte["github_konto"].lower(),
             "{{AZAV}}": werte["azav"]}
    for d in ([ziel] if ziel.is_file() else ziel.rglob("*")):
        if d.is_file() and d.suffix in TEXT:
            try:
                text = d.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            neu = text
            for ph, wert in paare.items():
                neu = neu.replace(ph, wert)
            if neu != text:
                d.write_text(neu, encoding="utf-8")
        if d.suffix == ".command":
            d.chmod(0o755)


def kurs_md(werte):
    start = dt.date.fromisoformat(werte["kursstart"])
    zeilen = []
    for n in range(1, 11):
        tage, d = 0, start
        while tage < n - 1:
            d += dt.timedelta(days=1)
            if d.weekday() < 5:
                tage += 1
        zeilen.append(f"| {n:02d} | {(n - 1) // 5 + 1} | {(n - 1) % 5 + 1} | {d.isoformat()} |")
    return f"""# Kurs

- Name in AZAV OS: **{werte['kursname']}**
- kurs_id: `{werte['kurs_id']}`
- Kursstart: {werte['kursstart']}
- Unterricht: Montag bis Freitag
- Portal: https://portal.futureway-akademie.de/lehrkraft

## Tag-Nummer → Woche/Tag

Ohne Ferien und Feiertage gilt: `woche = (N-1) // 5 + 1`, `tag = (N-1) % 5 + 1` (1 = Montag).

| Tag | Woche | Wochentag | Datum (ohne Feiertage gerechnet) |
|---|---|---|---|
{chr(10).join(zeilen)}

**Wichtig:** An Feiertagen und in Ferien verschiebt sich das. Deshalb immer prüfen:
`folien_mein_tag` mit `woche` + `tag` aufrufen und kontrollieren, dass die Einheit „Tag NN“ heißt.
Passt es nicht, `wochenplan_lesen` ansehen oder Woche/Tag verschieben, bis „Tag NN“ erscheint.
Gefundene Verschiebungen hier in die Tabelle eintragen (✓ geprüft).
"""


def neu(ordner, werte, probe):
    if ordner.exists() and any(p.name not in {".DS_Store"} for p in ordner.iterdir()):
        sys.exit(f"{ordner} ist nicht leer. Für einen bestehenden Kursordner: --aktualisieren. Nichts überschrieben.")
    if probe:
        print(f"PROBE: würde Werkstatt nach {ordner} kopieren und Werte einsetzen: {json.dumps(werte, ensure_ascii=False)}")
        return
    shutil.copytree(WERKSTATT, ordner, dirs_exist_ok=True, ignore=shutil.ignore_patterns("werkstatt.json"))
    werte = dict(werte, werkstatt=json.loads((WERKSTATT / "werkstatt.json").read_text())["version"],
                 eingerichtet=dt.date.today().isoformat())
    (ordner / "kurs.json").write_text(json.dumps(werte, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ordner / "wissen" / "kurs.md").write_text(kurs_md(werte), encoding="utf-8")
    (ordner / "wissen" / "tage").mkdir(exist_ok=True)
    (ordner / "wissen" / "tage.md").write_text(
        "# Angelegte Projekttage\n\n| Tag | Datum | Thema | Ordner | Dashboard |\n|---|---|---|---|---|\n", encoding="utf-8")
    (ordner / "wissen" / "tagesdoku.md").write_text(
        "# Tagesdoku\n\n| Datum | Tag | Thema | gespeichert |\n|---|---|---|---|\n", encoding="utf-8")
    (ordner / "projekttage").mkdir(exist_ok=True)
    einsetzen(ordner, werte, ordner)
    print(f"Eingerichtet: {ordner}")


def aktualisieren(ordner, probe):
    datei = ordner / "kurs.json"
    if not datei.exists():
        sys.exit(f"{datei} fehlt – das ist kein eingerichteter Kursordner.")
    werte = json.loads(datei.read_text(encoding="utf-8"))
    version = json.loads((WERKSTATT / "werkstatt.json").read_text())["version"]
    print(f"Werkstatt {werte.get('werkstatt', '?')} → {version}")
    for teil in WERKSTATT_TEILE:
        von, nach = WERKSTATT / teil, ordner / teil
        if not von.exists():
            continue
        print(("PROBE: " if probe else "") + f"erneuert: {teil}")
        if probe:
            continue
        if nach.is_dir():
            shutil.rmtree(nach)
        elif nach.exists():
            nach.unlink()
        if von.is_dir():
            shutil.copytree(von, nach)
        else:
            nach.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(von, nach)
        einsetzen(nach, werte, ordner)
    if not probe:
        werte["werkstatt"] = version
        datei.write_text(json.dumps(werte, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("Aktualisiert. Eigene Tage, CLAUDE.md, kurs.json und eigenes Wissen sind unverändert.")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--ordner", required=True)
    a.add_argument("--kurs-id")
    a.add_argument("--kursname")
    a.add_argument("--kursstart")
    a.add_argument("--github")
    a.add_argument("--azav")
    a.add_argument("--aktualisieren", action="store_true")
    a.add_argument("--probe", action="store_true")
    args = a.parse_args()
    ordner = Path(args.ordner).expanduser().resolve()
    if args.aktualisieren:
        return aktualisieren(ordner, args.probe)
    werte = {"kursname": args.kursname or "", "kurs_id": (args.kurs_id or "").lower(),
             "kursstart": args.kursstart or "", "github_konto": args.github or "", "azav": (args.azav or "").lower()}
    pruefen(werte)
    neu(ordner, werte, args.probe)


if __name__ == "__main__":
    main()
