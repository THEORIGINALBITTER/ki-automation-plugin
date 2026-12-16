"""Teilt einen Projekttag in Student- und Dozent-Paket, baut ZIPs und lädt beide nach GitHub.

Aufruf:  python3 master/veroeffentlichen.py 8                         # nur lokal bauen
         python3 master/veroeffentlichen.py 8 --github                # zusätzlich Repos anlegen/aktualisieren
         python3 master/veroeffentlichen.py 8 --github --loesung      # Lösung für Teilnehmende freigeben (bleibt gemerkt)
         python3 master/veroeffentlichen.py 8 --github --ohne-loesung # Lösung wieder zurückziehen

Startordner: Hat der Tag eine start.json, bekommen die Teilnehmenden morgens den STARTORDNER
(lindgruen-tagNN/ ohne die Dateien, die sie heute selbst bauen). Die fertige Fassung (Lösung) liegt
erst nach --loesung in loesung/lindgruen-tagNN/ (Markierung: projekttage/tagNN/loesung-frei).

Quelle (Arbeitsordner):  projekttage/tagNN/lindgruen-tagNN/
Ergebnis:
  projekttage/tagNN/student/  -> GitHub ki-automation-tagNN-student (öffentlich)
      lindgruen-tagNN/   Startordner, ohne Sprechernotizen (auch nicht in folien.json oder index.html)
      zip/ki-automation-tagNN-student.zip
      loesung/lindgruen-tagNN/, zip/ki-automation-tagNN-loesung.zip   nur wenn freigegeben
  projekttage/tagNN/dozent/   -> GitHub ki-automation-tagNN-dozent (privat)
      lindgruen-tagNN/   mit Sprechernotizen im Dashboard
      dozent-tagNN.html, sprechernotizen.md
      zip/ki-automation-tagNN-dozent.zip
"""
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

FA = Path(__file__).resolve().parent.parent
GITHUB_KONTO = "{{GITHUB_KONTO}}"
IGNORIEREN = shutil.ignore_patterns(".DS_Store", "__pycache__", ".git", "settings.local.json")


def lauf(*befehl, cwd):
    print("  $", " ".join(befehl))
    subprocess.run(befehl, cwd=cwd, check=True)


def paket(quelle, ziel, notizen):
    """Kopiert den Arbeitsordner, setzt sprechernotizen und baut das Dashboard."""
    if ziel.exists():
        shutil.rmtree(ziel)
    shutil.copytree(quelle, ziel, ignore=IGNORIEREN)
    tag = json.loads((ziel / "tag.json").read_text(encoding="utf-8"))
    tag["sprechernotizen"] = notizen
    (ziel / "tag.json").write_text(json.dumps(tag, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not notizen:
        folien = json.loads((ziel / "folien.json").read_text(encoding="utf-8"))
        folien = [{k: v for k, v in f.items() if k != "notizen"} for f in folien]
        (ziel / "folien.json").write_text(json.dumps(folien, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    lauf(sys.executable, "dashboard/bauen.py", cwd=ziel)
    shutil.rmtree(ziel / "dashboard" / "__pycache__", ignore_errors=True)
    return tag


def start_regeln(ordner):
    datei = ordner / "start.json"
    if not datei.exists():
        return None, []
    start = json.loads(datei.read_text(encoding="utf-8"))
    return start, [(b if isinstance(b, dict) else {"pfad": b})["pfad"] for b in start.get("bauen", [])]


def start_machen(ordner):
    """Macht aus einem fertigen Paket den Startordner: Dateien, die heute gebaut werden, kommen heraus."""
    start, regeln = start_regeln(ordner)
    if not start:
        return 0
    passt = lambda p: any(p == r or (r.endswith("/") and p.startswith(r)) for r in regeln)
    ziel = []
    for d in sorted(ordner.rglob("*")):
        rel = d.relative_to(ordner).as_posix()
        if d.is_file() and passt(rel) and not rel.startswith("dashboard/"):
            ziel.append(rel)
            d.unlink()
    for r in regeln:  # Ordner-Regeln: leeren Ordner behalten, damit klar ist, wo es hingehört
        if r.endswith("/"):
            (ordner / r).mkdir(parents=True, exist_ok=True)
    for d in sorted(ordner.rglob("*"), key=lambda x: -len(x.parts)):
        if d.is_dir() and not any(d.iterdir()):
            (d / ".gitkeep").write_text("", encoding="utf-8")
    start["ziel"] = ziel
    (ordner / "start.json").write_text(json.dumps(start, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lauf(sys.executable, "dashboard/bauen.py", cwd=ordner)
    shutil.rmtree(ordner / "dashboard" / "__pycache__", ignore_errors=True)
    return len(ziel)


def zippen(ordner, datei):
    datei.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(datei, "w", zipfile.ZIP_DEFLATED) as z:
        for d in sorted(ordner.rglob("*")):
            if d.is_file() and ".DS_Store" not in d.name:
                info = zipfile.ZipInfo.from_file(d, d.relative_to(ordner.parent).as_posix())
                if d.suffix in {".command", ".py", ".bat"}:
                    info.external_attr = 0o755 << 16
                with open(d, "rb") as f:
                    z.writestr(info, f.read(), zipfile.ZIP_DEFLATED)
    print(f"  ZIP: {datei.relative_to(FA)} ({datei.stat().st_size // 1024} KB)")


def sprechernotizen(folien, tag):
    zeilen = [f"# Sprechernotizen · Tag {tag['nummer']} · {tag['untertitel']}", "",
              f"Datum: {tag.get('datum_lang') or tag['datum']} · einheit_id `{tag.get('einheit_id')}`", ""]
    for f in folien:
        d = f.get("daten", {})
        titel = (d.get("titel") or d.get("text") or (d.get("abfrage") or {}).get("frage") or f["typ"]).replace("*", "")
        zeilen += [f"## Folie {f['nr']} · {titel} ({f['typ']})", "", f.get("notizen") or "–", ""]
    return "\n".join(zeilen)


def readme(art, tag, name, gebaut=0, loesung=False):
    ordner = f"lindgruen-tag{tag['nummer']}"
    if art == "student":
        if not gebaut:
            return f"""# KI-Automation · Tag {tag['nummer']} · Student

{tag['untertitel']} · {tag.get('datum_lang') or tag['datum']}

**Download:** [zip/{name}.zip](zip/{name}.zip) – entpacken, Ordner `{ordner}` öffnen, `index.html` doppelklicken.

Inhalt: Dashboard mit Agenda, Folien, Übungen und Selbsttest sowie alle Arbeitsdateien des Tages.
Alle Firmen, Personen und Daten sind erfunden (Lindgrün Haustechnik GmbH, fiktiv).
"""
        loesungstext = (f"**Lösung:** [zip/ki-automation-tag{tag['nummer']}-loesung.zip](zip/ki-automation-tag{tag['nummer']}-loesung.zip) "
                        f"oder Ordner `loesung/{ordner}` – so sieht dein Ordner am Abend aus. Vergleiche mit deinem Ergebnis."
                        if loesung else "**Lösung:** kommt am Ende des Tages. Bau erst selbst – dafür ist der Tag da.")
        return f"""# KI-Automation · Tag {tag['nummer']} · Student

{tag['untertitel']} · {tag.get('datum_lang') or tag['datum']}

**Startordner (morgens):** [zip/{name}.zip](zip/{name}.zip) – entpacken, Ordner `{ordner}` in Claude Code öffnen,
`index.html` doppelklicken (oder `start-mac.command` / `start-windows.bat`).

Material, Regeln und die Ergebnisse von gestern (`vom-vortag/`) liegen bereit. **{gebaut} Dateien baust du heute selbst** –
Agenten, Skill, Übergaben, Team-Ordner. Im Dashboard unter „Ordnersystem“ stehen sie als „fehlt noch“, jeweils mit Anleitung.
Nach jedem Schritt das Dashboard neu bauen: Dann wird aus „fehlt noch“ „gebaut“.

{loesungstext}

Alle Firmen, Personen und Daten sind erfunden (Lindgrün Haustechnik GmbH, fiktiv).
"""
    return f"""# KI-Automation · Tag {tag['nummer']} · Dozent (privat)

{tag['untertitel']} · {tag.get('datum_lang') or tag['datum']} · einheit_id `{tag.get('einheit_id')}`

- `dozent-tag{tag['nummer']}.html` – Dashboard mit Sprechernotizen
- `sprechernotizen.md` – alle Notizen Folie für Folie
- `tag{tag['nummer']}.pdf` – Foliensatz als PDF (A4 quer), falls vorhanden
- `{ordner}/` – vollständiger Tagesordner mit Notizen
- `zip/{name}.zip` – alles als ZIP

Student-Fassung: https://github.com/{GITHUB_KONTO}/ki-automation-tag{tag['nummer']}-student
"""


def github(ordner, name, sichtbarkeit, nummer):
    if not (ordner / ".git").exists():
        lauf("git", "init", "-b", "main", cwd=ordner)
    (ordner / ".gitignore").write_text(".DS_Store\n__pycache__/\n", encoding="utf-8")
    lauf("git", "add", "-A", cwd=ordner)
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ordner).returncode:
        lauf("git", "commit", "-q", "-m",
             f"Tag {nummer}: {name}\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", cwd=ordner)
    vorhanden = subprocess.run(["gh", "repo", "view", f"{GITHUB_KONTO}/{name}"], capture_output=True).returncode == 0
    if vorhanden:
        aktuell = subprocess.run(["gh", "repo", "view", f"{GITHUB_KONTO}/{name}", "--json", "visibility", "-q", ".visibility"],
                                 capture_output=True, text=True).stdout.strip().lower()
        if aktuell != sichtbarkeit:
            sys.exit(f"Abbruch: {name} ist auf GitHub {aktuell}, erwartet {sichtbarkeit}. Bitte von Hand klären.")
        if subprocess.run(["git", "remote", "get-url", "origin"], cwd=ordner, capture_output=True).returncode:
            lauf("git", "remote", "add", "origin", f"https://github.com/{GITHUB_KONTO}/{name}.git", cwd=ordner)
        lauf("git", "push", "-u", "origin", "main", cwd=ordner)
    else:
        lauf("gh", "repo", "create", f"{GITHUB_KONTO}/{name}", f"--{sichtbarkeit}",
             "--description", f"KI-Automation Kurs · Tag {nummer} · {name.rsplit('-', 1)[1]}",
             "--source", ".", "--remote", "origin", "--push", cwd=ordner)
    print(f"  GitHub: https://github.com/{GITHUB_KONTO}/{name} ({sichtbarkeit})")


def main():
    if len(sys.argv) < 2 or not sys.argv[1].isdigit():
        sys.exit(__doc__)
    nn = f"{int(sys.argv[1]):02d}"
    tagordner = FA / "projekttage" / f"tag{nn}"
    quelle = tagordner / f"lindgruen-tag{nn}"
    if not quelle.is_dir():
        sys.exit(f"Arbeitsordner fehlt: {quelle}")

    marke = tagordner / "loesung-frei"
    if "--loesung" in sys.argv:
        marke.write_text("Lösung für Teilnehmende freigegeben\n", encoding="utf-8")
    if "--ohne-loesung" in sys.argv and marke.exists():
        marke.unlink()
    loesung_frei = marke.exists()

    ergebnisse = {}
    for art, notizen, sichtbarkeit in (("student", False, "public"), ("dozent", True, "private")):
        name = f"ki-automation-tag{nn}-{art}"
        ziel = tagordner / art
        print(f"\n[{art}] {name}")
        ziel.mkdir(exist_ok=True)
        tag = paket(quelle, ziel / f"lindgruen-tag{nn}", notizen)
        gebaut = 0
        if art == "student":
            shutil.rmtree(ziel / "loesung", ignore_errors=True)
            (ziel / "zip" / f"ki-automation-tag{nn}-loesung.zip").unlink(missing_ok=True)
            if start_regeln(quelle)[0]:
                if loesung_frei:
                    shutil.copytree(ziel / f"lindgruen-tag{nn}", ziel / "loesung" / f"lindgruen-tag{nn}")
                    zippen(ziel / "loesung" / f"lindgruen-tag{nn}", ziel / "zip" / f"ki-automation-tag{nn}-loesung.zip")
                gebaut = start_machen(ziel / f"lindgruen-tag{nn}")
                print(f"  Startordner: {gebaut} Dateien baut der Student heute selbst · Lösung {'freigegeben' if loesung_frei else 'noch nicht freigegeben'}")
        if art == "dozent":
            shutil.copy(ziel / f"lindgruen-tag{nn}" / "index.html", ziel / f"dozent-tag{nn}.html")
            folien = json.loads((quelle / "folien.json").read_text(encoding="utf-8"))
            (ziel / "sprechernotizen.md").write_text(sprechernotizen(folien, tag), encoding="utf-8")
            pdf = tagordner / f"tag{nn}.pdf"
            if pdf.exists():
                shutil.copy2(pdf, ziel / f"tag{nn}.pdf")
        (ziel / "README.md").write_text(readme(art, tag, name, gebaut, loesung_frei and art == "student"), encoding="utf-8")
        zippen(ziel / f"lindgruen-tag{nn}", ziel / "zip" / f"{name}.zip")
        ergebnisse[art] = (ziel, name, sichtbarkeit)

    # Sicherheitsprüfung: keine Sprechernotizen im Student-Paket
    student = ergebnisse["student"][0]
    folien = json.loads((quelle / "folien.json").read_text(encoding="utf-8"))
    proben = [f["notizen"][:50] for f in folien if len(f.get("notizen") or "") >= 30]
    for d in student.rglob("*"):
        if d.is_file() and d.suffix not in {".zip"}:
            text = d.read_text(encoding="utf-8", errors="ignore")
            if any(p in text or json.dumps(p, ensure_ascii=False)[1:-1] in text for p in proben):
                sys.exit(f"Abbruch: Sprechernotizen im Student-Paket gefunden: {d}")
    with zipfile.ZipFile(student / "zip" / f"ki-automation-tag{nn}-student.zip") as z:
        for n in z.namelist():
            text = z.read(n).decode("utf-8", errors="ignore")
            if any(p in text for p in proben):
                sys.exit(f"Abbruch: Sprechernotizen in der Student-ZIP gefunden: {n}")
    print("\nPrüfung: Student-Paket enthält keine Sprechernotizen.")

    if "--github" in sys.argv:
        for art, (ziel, name, sichtbarkeit) in ergebnisse.items():
            print(f"\n[GitHub {art}]")
            github(ziel, name, sichtbarkeit, nn)
        print("\n[Kursseite]")
        subprocess.run([sys.executable, str(FA / "master" / "kursseite.py"), "--github"], check=True)


if __name__ == "__main__":
    main()
