#!/usr/bin/env python3
"""Baut die Kursseite für Teilnehmende: alle veröffentlichten Projekttage mit ZIP-, Repo- und Lösungslink.

    python3 master/kursseite.py            # nur bauen: kursseite/index.html
    python3 master/kursseite.py --github   # bauen und nach GitHub (öffentliches Repo ki-automation-kurs, GitHub Pages)

Quelle sind nur die Student-Pakete (projekttage/tagNN/student/) – also nichts aus der Dozenten-Fassung.
Ein Tag erscheint, sobald sein Student-Paket existiert. „Lösung“ nur, wenn projekttage/tagNN/loesung-frei existiert.
veroeffentlichen.py ruft das nach jedem --github automatisch auf.
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

FA = Path(__file__).resolve().parent.parent
ZIEL = FA / "kursseite"
KONTO = "{{GITHUB_KONTO}}"
REPO = "ki-automation-kurs"
SEITE = f"https://{KONTO.lower()}.github.io/{REPO}/"


def ohne_sterne(s):
    return re.sub(r"\*([^*]+)\*", r"\1", s or "")


def tage():
    for student in sorted(FA.glob("projekttage/tag*/student")):
        tagordner = student.parent
        nn = tagordner.name[3:]
        ordner = student / f"lindgruen-tag{nn}"
        try:
            t = json.loads((ordner / "tag.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        stationen = []
        try:
            lp = json.loads((ordner / "lernpfad.json").read_text(encoding="utf-8"))
            stationen = [ohne_sterne(s.get("titel", "")) for s in lp.get("stationen", [])]
        except (OSError, ValueError):
            pass
        name = f"ki-automation-tag{nn}-student"
        repo = f"https://github.com/{KONTO}/{name}"
        frei = (tagordner / "loesung-frei").exists()
        yield {
            "nr": nn,
            "thema": (t.get("untertitel") or t.get("titel") or "").split(" · Lindgrün")[0],
            "datum": t.get("datum", ""),
            "datum_lang": t.get("datum_lang", t.get("datum", "")),
            "repo": repo,
            "zip": f"{repo}/raw/main/zip/{name}.zip",
            "loesung": f"{repo}/raw/main/zip/ki-automation-tag{nn}-loesung.zip" if frei else "",
            "stationen": stationen,
        }


VORLAGE = """<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>KI-Automation · Kursseite</title>
<style>
:root{color-scheme:light dark;--bg:light-dark(#e9eaec,#141517);--flaeche:light-dark(#fff,#1f2124);--ink:light-dark(#111,#f1f1f1);--leise:light-dark(#55585e,#a9adb5);--linie:light-dark(#cfd2d6,#383b40);--akzent:light-dark(#c73c00,#ff7a3d);--aufakzent:light-dark(#fff,#141517)}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Geist,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:920px;margin:0 auto;padding:40px 20px 80px}
h1{font-size:30px;line-height:1.1;margin:0 0 6px;font-weight:600}
h2{font-size:22px;line-height:1.2;margin:40px 0 14px}
h3{font-size:20px;line-height:1.25;margin:4px 0 2px}
.leise{color:var(--leise)}
a{color:inherit;text-underline-offset:3px}a:hover{color:var(--akzent)}
a:focus-visible{outline:3px solid var(--akzent);outline-offset:2px}
.karte{background:var(--flaeche);border:1px solid var(--linie);border-radius:12px;padding:20px 22px;margin:0 0 14px}
.karte.heute{border:2px solid var(--akzent)}
.kopf{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap}
.marke{font:600 13px/1.5 inherit;border:1px solid currentColor;border-radius:5px;padding:0 6px}
.marke.akzent{color:var(--akzent)}
.knoepfe{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0 0}
.knopf{display:inline-flex;align-items:center;min-height:44px;padding:8px 16px;border:1px solid var(--linie);border-radius:8px;text-decoration:none;background:var(--flaeche)}
.knopf.haupt{background:var(--akzent);border-color:var(--akzent);color:var(--aufakzent)}
.knopf.haupt:hover{color:var(--aufakzent);filter:brightness(1.08)}
.knopf.aus{color:var(--leise);border-style:dashed;cursor:default}
ol.stationen{margin:12px 0 0;padding-left:22px;color:var(--leise);font-size:15px}
ol.stationen li{margin:2px 0}
.schritte{margin:0;padding-left:22px}.schritte li{margin:4px 0}
footer{margin-top:48px;font-size:14px}
</style>
</head>
<body>
<main>
<h1>KI-Automation · Kursseite</h1>
<p class="leise" style="margin:0">Alle Projekttage mit Startordner und Lösung. Lesezeichen setzen – der Link bleibt den ganzen Kurs gleich.</p>

<h2 id="heute-titel">Heute</h2>
<div id="heute"></div>

<h2>So startest du</h2>
<div class="karte">
<ol class="schritte">
<li><b>Startordner</b> des Tages herunterladen und entpacken.</li>
<li>Im Ordner <code>lindgruen-tagNN</code> doppelklicken: <code>start-mac.command</code> (Mac) oder <code>start-windows.bat</code> (Windows). Das Dashboard öffnet sich.</li>
<li>Den Ordner in Claude (Bereich Code) öffnen. Was du heute selbst baust, zeigt das Dashboard unter „Ordnersystem“.</li>
<li>Die <b>Lösung</b> kommt am Ende des Tages. Bau erst selbst – dafür ist der Tag da.</li>
</ol>
</div>

<h2>Alle Tage</h2>
<div id="alle"></div>

<footer class="leise">Fallfirma Lindgrün Haustechnik GmbH – alle Firmen, Personen und Daten sind erfunden. Stand: __STAND__</footer>
</main>
<script>
const TAGE = __DATEN__;
const el = (tag, attr = {}, ...kinder) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(attr)) e.setAttribute(k, v); e.append(...kinder); return e; };
const heute = new Date().toLocaleDateString('sv-SE');
function karte(t, hervor) {
  const k = el('article', { class: 'karte' + (hervor ? ' heute' : ''), id: 'tag' + t.nr });
  const kopf = el('div', { class: 'kopf' }, el('span', { class: 'marke akzent' }, 'Tag ' + t.nr), el('span', { class: 'leise' }, t.datum_lang));
  if (t.datum === heute) kopf.append(el('span', { class: 'marke' }, 'heute'));
  k.append(kopf, el('h3', {}, t.thema));
  const kn = el('div', { class: 'knoepfe' },
    el('a', { class: 'knopf haupt', href: t.zip }, 'Startordner (ZIP)'),
    t.loesung ? el('a', { class: 'knopf', href: t.loesung }, 'Lösung (ZIP)') : el('span', { class: 'knopf aus', title: 'kommt am Ende des Tages' }, 'Lösung folgt'),
    el('a', { class: 'knopf', href: t.repo }, 'Auf GitHub ansehen'));
  k.append(kn);
  if (t.stationen.length) k.append(el('ol', { class: 'stationen', 'aria-label': 'Lernpfad' }, ...t.stationen.map(s => el('li', {}, s))));
  return k;
}
const sortiert = [...TAGE].sort((a, b) => a.datum.localeCompare(b.datum));
const jetzt = sortiert.find(t => t.datum === heute);
const naechster = sortiert.find(t => t.datum > heute);
const letzter = [...sortiert].reverse().find(t => t.datum < heute);
const oben = jetzt || naechster || letzter;
document.getElementById('heute-titel').textContent = jetzt ? 'Heute' : naechster ? 'Als Nächstes' : 'Zuletzt';
if (oben) document.getElementById('heute').append(karte(oben, true));
else document.getElementById('heute').append(el('p', { class: 'leise' }, 'Noch kein Tag veröffentlicht.'));
const alle = document.getElementById('alle');
[...sortiert].reverse().forEach(t => alle.append(karte(t, false)));
</script>
</body>
</html>
"""


def bauen():
    import datetime as dt
    daten = list(tage())
    ZIEL.mkdir(exist_ok=True)
    roh = json.dumps(daten, ensure_ascii=False).replace("</", "<\\/")
    stand = dt.datetime.now().strftime("%d.%m.%Y %H:%M")
    (ZIEL / "index.html").write_text(VORLAGE.replace("__DATEN__", roh).replace("__STAND__", html.escape(stand)), encoding="utf-8")
    (ZIEL / "README.md").write_text(
        f"# KI-Automation · Kursseite\n\nAlle Projekttage mit Startordner und Lösung: **{SEITE}**\n\n"
        + "\n".join(f"- Tag {t['nr']} · {t['thema']} · {t['datum_lang']} – [Startordner]({t['zip']}) · [Repo]({t['repo']})"
                    + (f" · [Lösung]({t['loesung']})" if t["loesung"] else "") for t in reversed(daten))
        + "\n\nAlle Firmen, Personen und Daten sind erfunden (Lindgrün Haustechnik GmbH, fiktiv).\n", encoding="utf-8")
    (ZIEL / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Kursseite gebaut: {len(daten)} Tag(e) → {ZIEL / 'index.html'}")
    return daten


def lauf(*befehl):
    print("  $", " ".join(befehl))
    subprocess.run(befehl, cwd=ZIEL, check=True)


def hochladen():
    if not (ZIEL / ".git").exists():
        lauf("git", "init", "-q", "-b", "main")
    lauf("git", "add", "-A")
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ZIEL).returncode:
        lauf("git", "commit", "-q", "-m", "Kursseite aktualisiert\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>")
    vorhanden = subprocess.run(["gh", "repo", "view", f"{KONTO}/{REPO}"], capture_output=True).returncode == 0
    if vorhanden:
        sicht = subprocess.run(["gh", "repo", "view", f"{KONTO}/{REPO}", "--json", "visibility", "-q", ".visibility"],
                               capture_output=True, text=True).stdout.strip().lower()
        if sicht != "public":
            sys.exit(f"Abbruch: {REPO} ist {sicht}, erwartet public.")
        if subprocess.run(["git", "remote", "get-url", "origin"], cwd=ZIEL, capture_output=True).returncode:
            lauf("git", "remote", "add", "origin", f"https://github.com/{KONTO}/{REPO}.git")
        lauf("git", "push", "-q", "-u", "origin", "main")
    else:
        lauf("gh", "repo", "create", f"{KONTO}/{REPO}", "--public", "--description", "KI-Automation Kurs · alle Projekttage für Teilnehmende",
             "--homepage", SEITE, "--source", ".", "--remote", "origin", "--push")
    # GitHub Pages einschalten (einmalig; danach meldet die API nur „existiert schon“)
    if subprocess.run(["gh", "api", f"repos/{KONTO}/{REPO}/pages"], capture_output=True).returncode:
        subprocess.run(["gh", "api", "-X", "POST", f"repos/{KONTO}/{REPO}/pages",
                        "-f", "source[branch]=main", "-f", "source[path]=/"], capture_output=True)
    print(f"  Kursseite: {SEITE}  (Repo: https://github.com/{KONTO}/{REPO}, öffentlich)")


if __name__ == "__main__":
    bauen()
    if "--github" in sys.argv:
        hochladen()
