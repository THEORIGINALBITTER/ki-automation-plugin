"""Baut das Dozenten-Plugin ki-projektmanager-dozent (Werkstatt).

Gleicher Kurs, gleiche Folien, gleicher Ablauf wie beim Original-Dozenten.
Aus dem Kursordner (FA) werden Skills, Agenten, master/ und Wissen übernommen.
Nur die Werte, die je Dozent anders sind, werden zu Platzhaltern:

  {{KURSORDNER}}    Pfad des Kursordners
  {{KURS_ID}}       kurs_id der eigenen Kohorte in AZAV OS
  {{KURSNAME}}      Name der Kohorte in AZAV OS
  {{GITHUB_KONTO}}  GitHub-Konto (und {{github_konto}} klein, für GitHub Pages)
  {{AZAV}}          Kennung des AZAV-OS-Konnektors in den Werkzeugnamen

Der Skill kurs-einrichten setzt sie beim Dozenten ein (skills/kurs-einrichten/einrichten.py).
"""
import json
import re
import shutil
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
FA = HIER.parent.parent
QUELLE = HIER / "quelle" / "werkstatt"

ERSETZEN = [  # Reihenfolge wichtig: Längeres zuerst
    ("mcp__11407982-1f18-4caa-86c9-c94bb4e27f11__", "mcp__{{AZAV}}__"),
    ("/Volumes/project_A/FA", "{{KURSORDNER}}"),
    ("c02b6c5f-cf64-48ef-8284-66f34cb9727e", "{{KURS_ID}}"),
    ("KI-Projektmanager DEZ 26 (2)", "{{KURSNAME}}"),
    ("THEORIGINALBITTER", "{{GITHUB_KONTO}}"),
    ("theoriginalbitter", "{{github_konto}}"),
    # Vorbild-Tag: Der neue Dozent hat noch keinen eigenen Tag 08
    ("projekttage/tag08/lindgruen-tag08/", "master/beispiel-tag08/lindgruen-tag08/"),
]
# Diese Werte dürfen danach nirgends mehr stehen
VERBOTEN = ["11407982-1f18", "/Volumes/", "c02b6c5f-cf64", "THEORIGINALBITTER", "theoriginalbitter", "DEZ 26"]
TEXT = {".md", ".py", ".json", ".txt", ".html", ".swift", ".command", ".bat", ".css", ".js"}
WEG = shutil.ignore_patterns("__pycache__", ".DS_Store", "*.pyc", ".git", "settings.local.json",
                             "logo-*", "bildmarke-*", "quellen.json")  # Futureway-Logos nicht öffentlich

MASTER = ["veroeffentlichen.py", "kursseite.py", "link-heute.py", "vortag-uebernehmen.py", "tag-pdf.py",
          "pdf-info.swift", "pdf-seite.swift", "tag-vorlage", "bausteine"]
SKILLS = ["tag-anlegen", "tag-pdf", "link-heute", "tagesdoku"]
AGENTEN = ["tag-pdf.md", "tagesdoku.md"]
WISSEN = ["INDEX.md", "azav-module.md", "azav-werkzeuge.md", "dashboard-master.md", "fallfirma-lindgruen.md",
          "github.md", "roter-faden.md", "tag-pdf.md", "teams-mcp.md"]
# Zeilen mit persönlichen Einschätzungen oder Abläufen nur dieses Dozenten
ZEILEN_WEG = ["Einschätzung des Dozenten", "Lehrgangsleitung", "Gespräch mit der Leitung",
              "master/ci", "prototyp/", "`projekt/`", "`therorie/`", "kurs-plugin.md"]


def kopieren(von, nach):
    if von.is_dir():
        shutil.copytree(von, nach, ignore=WEG)
    else:
        nach.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(von, nach)


def claude_md():
    zeilen = []
    for z in (FA / "CLAUDE.md").read_text(encoding="utf-8").splitlines():
        if any(w in z for w in ZEILEN_WEG):
            continue
        z = z.replace("Ordnerstruktur nach Vorlage **tag06** (`projekttage/tag06/lindgruen-tag06/`)",
                      "Ordnerstruktur nach Vorbild **Tag 08** (`master/beispiel-tag08/lindgruen-tag08/`)")
        z = z.replace(" tag06 und tag07 sind vor dem Master entstanden und bleiben, wie sie sind.", "")
        zeilen.append(z)
    zeilen += ["", "## Werkstatt",
               "",
               "Dieser Kursordner wurde mit dem Plugin `ki-projektmanager-dozent` eingerichtet (Skill `kurs-einrichten`).",
               "Cockpit: `python3 master/status.py --oeffnen` zeigt Einrichtung, Stand jedes Tages und den nächsten Schritt (`status.html`). Bei „Wo stehen wir?“, „Was ist offen?“ ausführen und die Kurzfassung zeigen.",
               "Werte der eigenen Kohorte: `kurs.json`. Neue Fassung der Werkstatt holen: `/kurs-einrichten` → „aktualisieren“ (eigene Tage und Wissen bleiben)."]
    return "\n".join(zeilen) + "\n"


def platzhalter(ordner):
    for d in ordner.rglob("*"):
        if not d.is_file() or d.suffix not in TEXT:
            continue
        try:
            text = d.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        neu = text
        for alt, ph in ERSETZEN:
            neu = neu.replace(alt, ph)
        if d.suffix == ".md":
            neu = "\n".join(z for z in neu.split("\n") if not any(w in z for w in ZEILEN_WEG))
        if neu != text:
            d.write_text(neu, encoding="utf-8")
        for v in VERBOTEN:
            if v in neu:
                sys.exit(f"ABBRUCH Werkstatt: „{v}“ steht noch in {d.relative_to(ordner)}")


def beispiel(ziel):
    """Tag 08 als Vorbild – die freigegebene Lösung aus dem öffentlichen Student-Paket (vollständig, ohne Sprechernotizen), ohne PDFs."""
    quelle = FA / "projekttage" / "tag08" / "student" / "loesung" / "lindgruen-tag08"
    if not quelle.is_dir():
        sys.exit("ABBRUCH Werkstatt: Lösung Tag 08 fehlt (erst veroeffentlichen.py 8 --loesung)")
    shutil.copytree(quelle, ziel / "lindgruen-tag08",
                    ignore=shutil.ignore_patterns("*.pdf", ".DS_Store", "__pycache__", ".git"))
    (ziel / "LIESMICH.md").write_text(
        "# Vorbild Tag 08\n\nSo sieht ein fertiger Projekttag aus (Lösung der Student-Fassung, ohne Sprechernotizen und PDFs).\n"
        "Der Skill `tag-anlegen` nimmt ihn als Muster, z. B. für `lernpfad.json`, `start.json`, `selbsttest.json`.\n"
        "Nicht bearbeiten – eigene Tage entstehen in `projekttage/`.\n", encoding="utf-8")


def bauen(plugins, version):
    p = plugins / "ki-projektmanager-dozent"
    w = p / "werkstatt"
    (p / ".claude-plugin").mkdir(parents=True)
    (p / ".claude-plugin" / "plugin.json").write_text(json.dumps({
        "name": "ki-projektmanager-dozent", "version": version,
        "description": "Werkstatt für Dozenten des Kurses KI-Projektmanager: derselbe Ablauf wie im Original "
                       "(tag-anlegen, tag-pdf, link-heute, tagesdoku, Dashboard-Master, Veröffentlichen auf das eigene GitHub). "
                       "Einrichten mit /kurs-einrichten.",
        "author": {"name": "Kurs KI-Projektmanager (Futureway KI Akademie)"},
        "keywords": ["kurs", "dozent", "azav", "ki-projektmanager"],
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    shutil.copytree(QUELLE.parent / "skills" / "kurs-einrichten", p / "skills" / "kurs-einrichten", ignore=WEG)

    for m in MASTER:
        kopieren(FA / "master" / m, w / "master" / m)
    beispiel(w / "master" / "beispiel-tag08")
    shutil.copytree(HIER / "quelle" / "werkstatt-extra", w, dirs_exist_ok=True, ignore=WEG)  # z. B. master/status.py
    for s in SKILLS:
        kopieren(FA / ".claude" / "skills" / s, w / ".claude" / "skills" / s)
    for a in AGENTEN:
        kopieren(FA / ".claude" / "agents" / a, w / ".claude" / "agents" / a)
    for n in WISSEN:
        kopieren(FA / "wissen" / n, w / "wissen" / n)
    kopieren(FA / "wissen" / "tage", w / "wissen" / "referenz-tage")
    (w / "CLAUDE.md").write_text(claude_md(), encoding="utf-8")
    fallfirma = w / "wissen" / "fallfirma-lindgruen.md"
    fallfirma.write_text("\n".join(z for z in fallfirma.read_text(encoding="utf-8").splitlines()
                                   if "Material:" not in z) + "\n", encoding="utf-8")
    # Wissens-Index: Tage des Originals liegen als Referenz bei, eigene Tage kommen in wissen/tage/
    idx = w / "wissen" / "INDEX.md"
    idx.write_text(idx.read_text(encoding="utf-8").rstrip() +
                   "\n| [referenz-tage/](referenz-tage/) | Notizen des Original-Dozenten zu jedem Tag (gleiche Folien) – als Vorbild lesen, nicht ändern |\n",
                   encoding="utf-8")
    platzhalter(w)
    (w / "werkstatt.json").write_text(json.dumps({"version": version}, indent=2), encoding="utf-8")
    return p
