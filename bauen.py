#!/usr/bin/env python3
"""Baut die beiden Plugins des Kurs-Konnektors (Prototyp).

    python3 prototyp/kurs-plugin/bauen.py            # nur bauen
    python3 prototyp/kurs-plugin/bauen.py --github   # bauen und ins öffentliche Repo ki-automation-plugin laden

Quelle:
  - Kursinhalte nur aus den Student-Paketen   projekttage/tagNN/student/lindgruen-tagNN/
    (keine Sprechernotizen, nichts aus dozent/). Lösung nur als Link, wenn loesung-frei existiert.
  - Vorlagen (nur Akademie-Plugin)            master/tag-vorlage/, master/bausteine/team-mcp/
  - Server und Skills                          prototyp/kurs-plugin/quelle/

Ziel (wird jedes Mal neu erzeugt, nicht von Hand ändern):
  plugins/ki-projektmanager/       Teilnehmende
  plugins/ki-akademie-vorlage/     Akademie (Teilnehmende + Vorlagen)
"""
import datetime
import json
import shutil
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
FA = HIER.parent.parent
QUELLE = HIER / "quelle"
PLUGINS = HIER / "plugins"
KONTO = "THEORIGINALBITTER"
KURSSEITE = f"https://{KONTO.lower()}.github.io/ki-automation-kurs/"

# Was je Tag aus dem Student-Paket übernommen wird (nur Text, kein Dashboard, keine PDFs)
TAGDATEIEN = ["tag.json", "lernpfad.json", "folien.json", "korrekturen.json",
              "begriffe.json", "roter-faden.json", "start.json"]
VERBOTEN = ("sprechernotiz", "notizen", "speaker")  # Schlüssel, die nie ins Plugin dürfen
IGNORIEREN = shutil.ignore_patterns("__pycache__", ".DS_Store", "*.pyc", ".git")
# Futureway-Logos und Bildmarken nicht ins öffentliche Plugin (Schriften mit freier Lizenz bleiben)
OHNE_MARKE = shutil.ignore_patterns("__pycache__", ".DS_Store", "*.pyc", ".git", "logo-*", "bildmarke-*", "quellen.json")

VORLAGEN = {
    "tag-vorlage": {"quelle": FA / "master" / "tag-vorlage", "einstieg": "LERNPFAD.md",
                    "beschreibung": "Gerüst eines Projekttags: CLAUDE.md, tag.json, lernpfad.json, start.json, roter-faden.json, Dashboard (bauen.py, seite.html)."},
    "team-mcp": {"quelle": FA / "master" / "bausteine" / "team-mcp", "einstieg": "LIESMICH.md",
                 "beschreibung": "Ein MCP-Server, jedes Team sieht nur seine Werkzeuge – mit drei Schutzebenen (Server, settings.json, Agent)."},
}


def ohne_sterne(s):
    import re
    return re.sub(r"\*([^*]+)\*", r"\1", s or "")


def pruefen_ohne_notizen(daten, wo):
    if isinstance(daten, dict):
        for k, v in daten.items():
            if any(w in k.lower() for w in VERBOTEN) and v not in (False, None, "", [], {}):
                sys.exit(f"ABBRUCH: {wo} enthält „{k}“ – Sprechernotizen gehören nicht ins Plugin.")
            pruefen_ohne_notizen(v, wo)
    elif isinstance(daten, list):
        for v in daten:
            pruefen_ohne_notizen(v, wo)


def tage_sammeln(ziel):
    tage = []
    for student in sorted(FA.glob("projekttage/tag*/student")):
        tagordner, nn = student.parent, student.parent.name[3:]
        ordner = student / f"lindgruen-tag{nn}"
        try:
            kopf = json.loads((ordner / "tag.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if kopf.get("sprechernotizen"):
            sys.exit(f"ABBRUCH: Tag {nn} ist als Fassung mit Sprechernotizen markiert.")
        zielordner = ziel / "tage" / f"tag{nn}"
        zielordner.mkdir(parents=True, exist_ok=True)
        for name in TAGDATEIEN:
            datei = ordner / name
            if not datei.exists():
                continue
            daten = json.loads(datei.read_text(encoding="utf-8"))
            pruefen_ohne_notizen(daten, f"tag{nn}/{name}")
            (zielordner / name).write_text(json.dumps(daten, ensure_ascii=False, indent=1), encoding="utf-8")
        stationen = []
        lp = zielordner / "lernpfad.json"
        if lp.exists():
            stationen = [ohne_sterne(s.get("titel", "")) for s in json.loads(lp.read_text(encoding="utf-8")).get("stationen", [])]
        repo = f"https://github.com/{KONTO}/ki-automation-tag{nn}-student"
        frei = (tagordner / "loesung-frei").exists()
        tage.append({
            "nr": nn,
            "thema": (kopf.get("untertitel") or kopf.get("titel") or "").split(" · Lindgrün")[0],
            "datum": kopf.get("datum", ""),
            "datum_lang": kopf.get("datum_lang", kopf.get("datum", "")),
            "repo": repo,
            "zip": f"{repo}/raw/main/zip/ki-automation-tag{nn}-student.zip",
            "loesung": f"{repo}/raw/main/zip/ki-automation-tag{nn}-loesung.zip" if frei else "",
            "stationen": stationen,
        })
    return tage


def daten_bauen(ziel):
    tage = tage_sammeln(ziel)
    if not tage:
        sys.exit("ABBRUCH: Kein Student-Paket gefunden. Erst python3 master/veroeffentlichen.py NN laufen lassen.")
    (ziel / "kurs.json").write_text(json.dumps({
        "kurs": "KI-Projektmanager (Futureway KI Akademie)",
        "fallfirma": "Lindgrün Haustechnik GmbH (fiktiv, alle Daten erfunden)",
        "kursseite": KURSSEITE,
        "stand": f"{datetime.date.today():%Y-%m-%d}",
        "tage": tage,
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    # Fallfirma: nur der Steckbrief, ohne lokale Pfade
    zeilen = (FA / "wissen" / "fallfirma-lindgruen.md").read_text(encoding="utf-8").splitlines()
    (ziel / "fallfirma.md").write_text("\n".join(z for z in zeilen if "/Volumes/" not in z) + "\n", encoding="utf-8")
    return tage


def vorlagen_bauen(ziel):
    ziel.mkdir(parents=True)
    verzeichnis = {}
    for name, v in VORLAGEN.items():
        shutil.copytree(v["quelle"], ziel / name, ignore=OHNE_MARKE)
        # lokale Pfade des Dozenten unkenntlich machen
        for datei in (ziel / name).rglob("*"):
            if datei.is_file() and datei.suffix in {".md", ".txt", ".json", ".py", ".html", ".bat", ".command"}:
                try:
                    text = datei.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    continue
                if str(FA) in text:
                    datei.write_text(text.replace(str(FA), "<kursordner>"), encoding="utf-8")
        verzeichnis[name] = {"ordner": name, "einstieg": v["einstieg"], "beschreibung": v["beschreibung"]}
    (ziel / "vorlagen.json").write_text(json.dumps(verzeichnis, ensure_ascii=False, indent=1), encoding="utf-8")


def plugin_bauen(name, rolle, beschreibung, skills, version, mit_vorlagen, befehl=("python3",)):
    p = PLUGINS / name
    (p / ".claude-plugin").mkdir(parents=True)
    (p / ".claude-plugin" / "plugin.json").write_text(json.dumps({
        "name": name, "version": version, "description": beschreibung,
        "author": {"name": "Kurs KI-Projektmanager (Futureway KI Akademie)"},
        "keywords": ["kurs", "mcp", "ki-projektmanager", "lindgruen"],
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    (p / ".mcp.json").write_text(json.dumps({"mcpServers": {"kurs": {
        "command": befehl[0],
        "args": [*befehl[1:], "${CLAUDE_PLUGIN_ROOT}/server/kurs_mcp.py"],
        "env": {"KURS_ROLLE": rolle},
    }}}, indent=2), encoding="utf-8")
    shutil.copytree(QUELLE / "server", p / "server", ignore=IGNORIEREN)
    for s in skills:
        shutil.copytree(QUELLE / "skills" / s, p / "skills" / s, ignore=IGNORIEREN)
    tage = daten_bauen(p / "daten")
    if mit_vorlagen:
        vorlagen_bauen(p / "vorlagen")
    return tage


def main():
    if PLUGINS.exists():
        shutil.rmtree(PLUGINS)
    version = f"0.1.{datetime.datetime.now():%Y%m%d%H%M}"  # jede Fassung neu, damit Updates ankommen
    tage = plugin_bauen("ki-projektmanager", "teilnehmende",
                        "Kurs KI-Projektmanager für Teilnehmende: Tage, Lernpfad, Folien, Begriffe, Startordner, Lösung nach Freigabe.",
                        ["kurstag"], version, False)
    plugin_bauen("ki-projektmanager-windows", "teilnehmende",
                 "Wie ki-projektmanager, für Windows (startet Python mit py -3; Python von python.org).",
                 ["kurstag"], version, False, ("py", "-3"))
    plugin_bauen("ki-akademie-vorlage", "akademie",
                 "Kurs KI-Projektmanager für die Akademie: Inhalte plus Tag-Vorlage und Team-MCP-Baustein für eigene Kurse.",
                 ["kurstag", "tag-vorlage"], version, True)
    sys.path.insert(0, str(HIER))
    import werkstatt
    werkstatt.bauen(PLUGINS, version)
    print(f"Gebaut: Version {version} · Tage {', '.join(t['nr'] for t in tage)} · "
          f"Lösung frei: {', '.join(t['nr'] for t in tage if t['loesung']) or 'keine'}")
    print(f"  {PLUGINS / 'ki-projektmanager'}")
    print(f"  {PLUGINS / 'ki-akademie-vorlage'}")
    print(f"  {PLUGINS / 'ki-projektmanager-dozent'}  (Werkstatt)")
    if "--github" in sys.argv:
        import subprocess
        git = ["git", "-C", str(HIER), "-c", f"user.name={KONTO}", "-c", f"user.email={KONTO}@users.noreply.github.com"]
        subprocess.run(git + ["add", "-A"], check=True)
        if subprocess.run(git + ["diff", "--cached", "--quiet"]).returncode == 0:
            print("GitHub: nichts Neues.")
            return
        subprocess.run(git + ["commit", "-q", "-m", f"Kursdaten {version} (Tage {', '.join(t['nr'] for t in tage)})"], check=True)
        subprocess.run(git + ["push", "-q"], check=True)
        print(f"GitHub: hochgeladen – https://github.com/{KONTO}/ki-automation-plugin")


if __name__ == "__main__":
    main()
