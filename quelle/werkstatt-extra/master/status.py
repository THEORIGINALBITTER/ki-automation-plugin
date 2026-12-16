#!/usr/bin/env python3
"""Cockpit für den Kursordner: Ist alles eingerichtet? Wo steht jeder Tag? Was ist der nächste Schritt?

    python3 master/status.py              # baut status.html im Kursordner und zeigt eine Kurzfassung
    python3 master/status.py --oeffnen    # dazu im Browser öffnen
    python3 master/status.py --offline    # ohne GitHub-Abfrage (schneller)
    python3 master/status.py --ziel X.html
    python3 master/status.py --kurs <ordner>   # anderen Kursordner ansehen

Liest nur (Ordner, kurs.json, wissen/tagesdoku.md, GitHub über gh). Ändert und sendet nichts.
"""
import datetime as dt
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

KURS = Path(__file__).resolve().parent.parent
if "--kurs" in sys.argv:  # anderer Kursordner (nur lesen)
    KURS = Path(sys.argv[sys.argv.index("--kurs") + 1]).expanduser().resolve()


def befehl(*args):
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=30)
        return r.returncode, (r.stdout or r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired):
        return 127, ""


def kursdaten():
    k = {}
    try:
        k = json.loads((KURS / "kurs.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    if not k.get("github_konto"):  # Ordner ohne kurs.json (Original-Dozent): Werte aus Skript und CLAUDE.md
        m = re.search(r'GITHUB_KONTO = "([^"]+)"', (KURS / "master" / "veroeffentlichen.py").read_text(encoding="utf-8"))
        k["github_konto"] = m.group(1) if m else ""
    if not k.get("kurs_id"):
        m = re.search(r"kurs_id `([0-9a-f-]{36})`", (KURS / "CLAUDE.md").read_text(encoding="utf-8"))
        k["kurs_id"] = m.group(1) if m else ""
    if not k.get("kursname"):
        m = re.search(r"Dozent des Kurses \*\*(.+?)\*\*", (KURS / "CLAUDE.md").read_text(encoding="utf-8"))
        k["kursname"] = m.group(1) if m else "Kurs"
    return k


def einrichtung(k, offline):
    punkte = []  # (ok, was, detail, hilfe)
    v = sys.version_info
    punkte.append((v >= (3, 9), "Python", f"{v.major}.{v.minor}.{v.micro}", "Python 3.9 oder neuer installieren (python.org)"))
    punkte.append((bool(shutil.which("git")), "git", "vorhanden" if shutil.which("git") else "fehlt", "Mac: xcode-select --install"))
    gh = shutil.which("gh")
    punkte.append((bool(gh), "GitHub CLI (gh)", "vorhanden" if gh else "fehlt", "https://cli.github.com installieren"))
    login = ""
    if gh and not offline:
        code, login = befehl("gh", "api", "user", "-q", ".login")
        angemeldet = code == 0 and bool(login)
        punkte.append((angemeldet, "GitHub angemeldet", login if angemeldet else "nicht angemeldet",
                       "Im Terminal selbst ausführen: gh auth login"))
        if angemeldet:
            passt = login.lower() == k["github_konto"].lower()
            punkte.append((passt, "GitHub-Konto passt zu kurs.json", f"angemeldet {login}, kurs.json {k['github_konto']}",
                           "gh auth switch oder kurs.json prüfen (/kurs-einrichten)"))
    punkte.append((bool(k.get("kurs_id")), "Kohorte (kurs_id)", f"{k.get('kursname', '')} · {k.get('kurs_id') or 'fehlt'}",
                   "/kurs-einrichten ausführen"))
    punkte.append((None, "AZAV OS", "prüft Claude: in Claude Code fragen „Siehst du AZAV OS?“",
                   "Konnektor AZAV OS in Claude unter Einstellungen → Konnektoren verbinden"))
    if k.get("werkstatt"):
        punkte.append((True, "Werkstatt-Version", k["werkstatt"], ""))
    return punkte


def repos(konto, offline):
    if offline or not shutil.which("gh") or not konto:
        return None
    code, aus = befehl("gh", "repo", "list", konto, "--limit", "500", "--json", "name,visibility,pushedAt")
    if code:
        return None
    return {r["name"]: r for r in json.loads(aus or "[]")}


def tagesdoku():
    try:
        text = (KURS / "wissen" / "tagesdoku.md").read_text(encoding="utf-8")
    except OSError:
        return {}
    erg = {}
    for z in text.splitlines():
        teile = [t.strip() for t in z.strip("|").split("|")]
        if len(teile) >= 4 and re.fullmatch(r"\d{2}", teile[1]):
            erg[teile[1]] = teile[3].lower().startswith("ja")
    return erg


def tage(gh, doku):
    heute = dt.date.today().isoformat()
    for tagordner in sorted(KURS.glob("projekttage/tag[0-9][0-9]")):
        nn = tagordner.name[3:]
        arbeit = next((p for p in sorted(tagordner.glob(f"*-tag{nn}")) if (p / "tag.json").exists()), None)
        if not arbeit:
            continue
        try:
            t = json.loads((arbeit / "tag.json").read_text(encoding="utf-8"))
            folien = len(json.loads((arbeit / "folien.json").read_text(encoding="utf-8")))
        except (OSError, ValueError):
            t, folien = {}, 0
        try:
            stationen = len(json.loads((arbeit / "lernpfad.json").read_text(encoding="utf-8")).get("stationen", []))
        except (OSError, ValueError):
            stationen = 0
        index = arbeit / "index.html"
        quellen = [arbeit / n for n in ("tag.json", "folien.json", "lernpfad.json") if (arbeit / n).exists()]
        aktuell = index.exists() and all(index.stat().st_mtime >= q.stat().st_mtime - 1 for q in quellen)
        pdf = (tagordner / f"tag{nn}.pdf").exists()
        lokal = (tagordner / "student").is_dir() and (tagordner / "dozent").is_dir()
        frei = (tagordner / "loesung-frei").exists()
        datum = t.get("datum", "")
        vorbei = bool(datum) and datum <= heute
        s_name, d_name = f"ki-automation-tag{nn}-student", f"ki-automation-tag{nn}-dozent"
        online, warnung = None, ""
        if gh is not None:
            s, d = gh.get(s_name), gh.get(d_name)
            online = bool(s and d)
            if s and s["visibility"] != "PUBLIC":
                warnung = "Student-Repo ist nicht öffentlich"
            if d and d["visibility"] != "PRIVATE":
                warnung = "ACHTUNG: Dozent-Repo ist nicht privat"
        schritte = []
        if stationen < 4:
            schritte.append(("Lernpfad fehlt oder hat zu wenige Stationen", f"„Tag {int(nn)}“ → Skill tag-anlegen fortsetzen"))
        if not aktuell:
            schritte.append(("Dashboard nicht aktuell", f"cd {arbeit.relative_to(KURS)} && python3 dashboard/bauen.py"))
        if not pdf:
            schritte.append(("Folien-PDF fehlt", f"/tag-pdf {int(nn)}"))
        if not lokal or online is False:
            schritte.append(("Noch nicht veröffentlicht", f"python3 master/veroeffentlichen.py {int(nn)} --github"))
        if vorbei and not frei:
            schritte.append(("Lösung noch nicht frei", f"abends: python3 master/veroeffentlichen.py {int(nn)} --github --loesung"))
        if vorbei and not doku.get(nn):
            schritte.append(("Tagesdoku nicht eingetragen", "Skill tagesdoku"))
        yield {"nr": nn, "titel": (t.get("untertitel") or t.get("titel") or "").split(" · ")[0], "datum": datum,
               "datum_lang": t.get("datum_lang", datum), "folien": folien, "stationen": stationen,
               "dashboard": aktuell, "pdf": pdf, "lokal": lokal, "online": online, "frei": frei,
               "doku": doku.get(nn), "vorbei": vorbei, "heute": datum == heute, "warnung": warnung, "schritte": schritte,
               "repo": f"https://github.com/{{konto}}/{s_name}"}


def zeichen(wert):
    return {True: "✓", False: "✗", None: "–"}[wert]


def seite(k, punkte, liste, gh):
    konto = k["github_konto"]
    e = html.escape
    kursseite = f"https://{konto.lower()}.github.io/ki-automation-kurs/"
    zeilen_e = "".join(
        f"<tr class='{ {True: 'ok', False: 'fehlt', None: 'info'}[ok] }'><td>{zeichen(ok)}</td><td>{e(was)}</td><td>{e(detail)}</td>"
        f"<td>{'' if ok else e(hilfe)}</td></tr>" for ok, was, detail, hilfe in punkte)
    karten = []
    for t in reversed(liste):
        marken = "".join(f"<span class='marke {'gut' if w else 'aus'}'>{zeichen(w)} {n}</span>" for n, w in (
            ("Lernpfad", t["stationen"] >= 4), ("Dashboard", t["dashboard"]), ("PDF", t["pdf"]),
            ("veröffentlicht", t["online"] if t["online"] is not None else t["lokal"]),
            ("Lösung frei", t["frei"]), ("Tagesdoku", t["doku"])))
        if t["schritte"]:
            naechst = "<ol>" + "".join(f"<li>{e(w)} → <code>{e(c)}</code></li>" for w, c in t["schritte"]) + "</ol>"
        else:
            naechst = "<p class='gut'>Fertig – nichts zu tun.</p>"
        warn = f"<p class='warn'>{e(t['warnung'])}</p>" if t["warnung"] else ""
        karten.append(
            f"<article class='karte{' heute' if t['heute'] else ''}'><div class='kopf'><h3>Tag {t['nr']}</h3>"
            f"<span>{e(t['titel'])}</span><span class='leise'>{e(t['datum_lang'])}{' · heute' if t['heute'] else ''}</span></div>"
            f"<div class='marken'>{marken}</div><p class='leise'>{t['folien']} Folien · {t['stationen']} Lernpfad-Stationen · "
            f"<a href='{e(t['repo'].replace('{konto}', konto))}'>Student-Repo</a></p>{warn}{naechst}</article>")
    offen = sum(1 for t in liste if t["schritte"])
    gh_hinweis = "" if gh is not None else "<p class='leise'>GitHub nicht abgefragt (offline oder nicht angemeldet) – „veröffentlicht“ zeigt nur den lokalen Stand.</p>"
    return f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cockpit · {e(k['kursname'])}</title>
<style>
:root{{color-scheme:light dark;--bg:light-dark(#e9eaec,#141517);--flaeche:light-dark(#fff,#1f2124);--ink:light-dark(#111,#f1f1f1);--leise:light-dark(#55585e,#a9adb5);--linie:light-dark(#cfd2d6,#383b40);--akzent:light-dark(#c73c00,#ff7a3d);--gut:light-dark(#1d7a3a,#5fd38a);--schlecht:light-dark(#b42318,#ff8a80)}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 -apple-system,"Segoe UI",Roboto,sans-serif}}
main{{max-width:960px;margin:0 auto;padding:36px 20px 80px}}h1{{font-size:28px;margin:0 0 4px}}h2{{font-size:21px;margin:34px 0 12px}}h3{{margin:0;font-size:19px}}
.leise{{color:var(--leise)}}a{{color:inherit;text-underline-offset:3px}}code{{font:13px/1.4 ui-monospace,Menlo,monospace;background:var(--bg);padding:1px 5px;border-radius:4px}}
.karte{{background:var(--flaeche);border:1px solid var(--linie);border-radius:12px;padding:16px 20px;margin:0 0 12px}}.karte.heute{{border:2px solid var(--akzent)}}
.kopf{{display:flex;gap:12px;align-items:baseline;flex-wrap:wrap}}.marken{{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0 6px}}
.marke{{font-size:13px;border:1px solid currentColor;border-radius:5px;padding:0 6px}}.marke.gut,.gut{{color:var(--gut)}}.marke.aus{{color:var(--leise)}}
.warn{{color:var(--schlecht);font-weight:600}}ol{{margin:6px 0 0;padding-left:22px}}
table{{width:100%;border-collapse:collapse;background:var(--flaeche);border:1px solid var(--linie);border-radius:12px;overflow:hidden}}
td{{padding:8px 12px;border-top:1px solid var(--linie);vertical-align:top}}tr:first-child td{{border-top:0}}td:first-child{{width:28px;font-weight:700}}
tr.ok td:first-child{{color:var(--gut)}}tr.fehlt td:first-child{{color:var(--schlecht)}}tr.info td:first-child{{color:var(--leise)}}
</style></head><body><main>
<h1>Cockpit · {e(k['kursname'])}</h1>
<p class="leise">Kursordner {e(str(KURS))} · GitHub {e(konto)} · <a href="{e(kursseite)}">Kursseite</a> · Stand {dt.datetime.now():%d.%m.%Y %H:%M} · neu bauen: <code>python3 master/status.py</code></p>
<h2>Einrichtung</h2><table>{zeilen_e}</table>
<h2>Tage <span class="leise">({len(liste)} angelegt, {offen} mit offenen Schritten)</span></h2>
{gh_hinweis}{''.join(karten) or "<p>Noch kein Tag angelegt. In Claude Code eine Tagesnummer nennen, z. B. „Tag 1“.</p>"}
<p class="leise">Nur lesen: Diese Seite ändert und sendet nichts.</p>
</main></body></html>
"""


def main():
    offline = "--offline" in sys.argv
    ziel = KURS / "status.html"
    if "--ziel" in sys.argv:
        ziel = Path(sys.argv[sys.argv.index("--ziel") + 1]).expanduser()
    k = kursdaten()
    punkte = einrichtung(k, offline)
    gh = repos(k["github_konto"], offline)
    liste = list(tage(gh, tagesdoku()))
    ziel.write_text(seite(k, punkte, liste, gh), encoding="utf-8")
    print(f"Cockpit: {ziel}")
    for ok, was, detail, hilfe in punkte:
        print(f"  {zeichen(ok)} {was}: {detail}" + (f"  → {hilfe}" if ok is False else ""))
    for t in liste:
        print(f"  Tag {t['nr']}: " + ("fertig" if not t["schritte"] else "; ".join(w for w, _ in t["schritte"]))
              + (f"  ⚠ {t['warnung']}" if t["warnung"] else ""))
    if "--oeffnen" in sys.argv:
        befehl("open" if sys.platform == "darwin" else "xdg-open", str(ziel))


if __name__ == "__main__":
    main()
