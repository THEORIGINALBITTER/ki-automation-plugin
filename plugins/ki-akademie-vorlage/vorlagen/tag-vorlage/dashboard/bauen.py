"""Baut index.html aus tag.json, folien.json, lernpfad.json (falls da) und dashboard/ansichten/*.html.

MASTER-VERSION – kommt aus <kursordner>/master/tag-vorlage.
Aufruf im Projektordner: python3 dashboard/bauen.py
"""
import json
import sys
from pathlib import Path

PROJEKT = Path(__file__).resolve().parent.parent
UNSICHTBAR = {".DS_Store", "__pycache__", ".git", "settings.local.json"}
TEXT = {".md", ".txt", ".json", ".py", ".html", ".csv", ".command", ".bat", ".svg"}
MAX_VORSCHAU = 60_000  # Zeichen je Datei im Ordnersystem


def lesen(datei):
    """Liest eine Textdatei, auch wenn Windows sie im älteren Format gespeichert hat."""
    try:
        return datei.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        return datei.read_text(encoding="cp1252", errors="replace")


def pruefen(tag, folien):
    for feld in ("nummer", "titel", "datum"):
        if not tag.get(feld):
            raise ValueError(f"tag.json: Feld {feld!r} fehlt")
    if not isinstance(folien, list):
        raise ValueError("folien.json muss eine Liste sein")
    for i, f in enumerate(folien, 1):
        if not isinstance(f, dict) or not {"nr", "typ", "daten"} <= set(f):
            raise ValueError(f"folien.json: Folie {i} braucht nr, typ und daten")


GRUNDGERUEST = {"index.html", "tag.json", "folien.json", "lernpfad.json", "roter-faden.json", "anleitungen.json", "begriffe.json", "start.json", "korrekturen.json", "selbsttest.json", "LERNPFAD.md",
                "LIESMICH.txt", "CLAUDE.md", "start-mac.command", "start-windows.bat"}


def art_von(pfad):
    """Art einer Datei für die Marken im Ordnersystem (gleiche Farben wie im Lernpfad)."""
    teile = pfad.split("/")
    name = teile[-1].lower()
    if name in {"claude.md", "agents.md"}:
        return "regel"
    if teile[0] in {"dashboard", "arbeitsblaetter"} or pfad in GRUNDGERUEST or name in {"liesmich.md", "liesmich.txt", ".gitkeep"}:
        return None
    if "agents" in teile and name.endswith(".md"):
        return "agent"
    if "skills" in teile and name == "skill.md":
        return "skill"
    if name == ".mcp.json":
        return "werkzeug"
    if name.endswith(".py"):
        return "programm"
    if name in {"claude.md", "agents.md", "settings.json"} or any(w in pfad.lower() for w in ("feldliste", "pruefliste", "checkliste", "steckbrief", "vorlage", "regel")):
        return "regel"
    if name.endswith((".json", ".txt", ".md", ".csv")):
        return "datei"
    return None


def vom_vortag_liste():
    """Pfade, die master/vortag-uebernehmen.py aktiv aus dem Vortag übernommen hat (vom-vortag/uebernommen.json)."""
    liste = PROJEKT / "vom-vortag" / "uebernommen.json"
    if not liste.exists():
        return set()
    return set(json.loads(liste.read_text(encoding="utf-8")).get("dateien", []))


VOM_VORTAG = vom_vortag_liste()


def herkunft_von(pfad):
    """neu = heute dazugekommen, vortag = vom Vortag übernommen (uebernommen.json oder vom-vortag/), None = Grundgerüst des Masters."""
    teile = pfad.split("/")
    if teile[0] == "vom-vortag" or pfad in VOM_VORTAG:
        return "vortag"
    if teile[0] in {"dashboard"} or pfad in GRUNDGERUEST or pfad == "arbeitsblaetter/LIESMICH.txt" or teile[-1] == ".gitkeep":
        return None
    return "neu"


def lernpfad_pruefen(lp, baum):
    """lernpfad.json: Stationen mit titel, worum und Check (frage, optionen, richtig)."""
    if not isinstance(lp, dict) or not isinstance(lp.get("stationen"), list):
        raise ValueError("lernpfad.json braucht ein Objekt mit der Liste 'stationen'")
    for i, s in enumerate(lp["stationen"], 1):
        for feld in ("titel", "worum"):
            if not s.get(feld):
                raise ValueError(f"lernpfad.json: Station {i} braucht {feld!r}")
        for pfad in s.get("dateien", []):
            if pfad not in baum:
                raise ValueError(f"lernpfad.json: Station {i} nennt {pfad!r}, die Datei gibt es nicht")
        arten = {"agent", "skill", "werkzeug", "datei", "regel", "programm", "modell", "mensch"}
        for k, kasten in enumerate(s.get("schaubild", []), 1):
            if not kasten.get("titel") or kasten.get("art") not in arten:
                raise ValueError(f"lernpfad.json: Station {i}, Schaubild-Kasten {k} braucht titel und art ({', '.join(sorted(arten))})")
            if kasten.get("datei") and kasten["datei"] not in baum:
                raise ValueError(f"lernpfad.json: Station {i}, Schaubild-Kasten {k} nennt {kasten['datei']!r}, die Datei gibt es nicht")
        c = s.get("check")
        if c is not None:
            if not c.get("frage") or not isinstance(c.get("optionen"), list) or len(c["optionen"]) < 2:
                raise ValueError(f"lernpfad.json: Station {i}: Check braucht frage und mindestens 2 optionen")
            if not isinstance(c.get("richtig"), int) or not 0 <= c["richtig"] < len(c["optionen"]):
                raise ValueError(f"lernpfad.json: Station {i}: 'richtig' muss die Nummer einer Option sein (ab 0)")


def bauen():
    tag = json.loads(lesen(PROJEKT / "tag.json"))
    folien = json.loads(lesen(PROJEKT / "folien.json"))
    pruefen(tag, folien)
    # Sprechernotizen nur im Dozenten-Dashboard, nicht im Paket für Teilnehmende
    if not tag.get("sprechernotizen", False):
        folien = [{k: v for k, v in f.items() if k != "notizen"} for f in folien]

    ansichten = "\n".join(lesen(d) for d in sorted((PROJEKT / "dashboard" / "ansichten").glob("*.html")))

    baum, dateien = [], {}
    for d in sorted(PROJEKT.rglob("*")):
        teile = d.relative_to(PROJEKT).parts
        if not d.is_file() or UNSICHTBAR & set(teile) or d.name in {"index.html", ".gitkeep"}:
            continue
        pfad = "/".join(teile)
        baum.append(pfad)
        if pfad == "folien.json":
            # Vorschau zeigt dieselbe Fassung wie das Dashboard (ohne Notizen, wenn so eingestellt)
            dateien[pfad] = json.dumps(folien, ensure_ascii=False, indent=1)[:MAX_VORSCHAU]
        elif d.suffix.lower() in TEXT and d.stat().st_size < MAX_VORSCHAU * 2:
            dateien[pfad] = lesen(d)[:MAX_VORSCHAU]
    baum.append("index.html")

    # Startordner: was baut der Student heute? (start.json: bauen = Pfade oder Ordner/, ziel = feste Liste im Startordner)
    start = json.loads(lesen(PROJEKT / "start.json")) if (PROJEKT / "start.json").exists() else {}
    regeln = [(b if isinstance(b, dict) else {"pfad": b}) for b in start.get("bauen", [])]
    def regel_fuer(p):
        return next((r for r in regeln if p == r["pfad"] or (r["pfad"].endswith("/") and p.startswith(r["pfad"]))), None)
    ziel = start.get("ziel") or [p for p in baum if regel_fuer(p)]
    fehlt = [p for p in ziel if p not in baum]
    for p in fehlt:
        baum.append(p)
        dateien[p] = "Diese Datei baust du heute – sie fehlt noch.\nWie das geht, steht unten unter „So legst du das an“.\nDanach das Dashboard neu bauen (start-mac.command / start-windows.bat)."
    bauen_wann = {p: (regel_fuer(p) or {}).get("wann", "") for p in ziel}

    lernpfad = None
    if (PROJEKT / "lernpfad.json").exists():
        lernpfad = json.loads(lesen(PROJEKT / "lernpfad.json"))
        lernpfad_pruefen(lernpfad, baum)
        if not lernpfad["stationen"]:
            lernpfad = None
    roterfaden = None
    if (PROJEKT / "roter-faden.json").exists():
        roterfaden = json.loads(lesen(PROJEKT / "roter-faden.json"))
        for i, br in enumerate(roterfaden.get("bruecken", []), 1):
            if br.get("datei") not in baum:
                raise ValueError(f"roter-faden.json: Brücke {i} nennt {br.get('datei')!r}, die Datei gibt es nicht")
        if not roterfaden.get("kette"):
            raise ValueError("roter-faden.json braucht 'kette' (Tage mit Baustein)")
    anleitungen = {}
    if (PROJEKT / "anleitungen.json").exists():
        anleitungen = json.loads(lesen(PROJEKT / "anleitungen.json"))
        for pfad, an in anleitungen.items():
            ordner = pfad.rstrip("/")
            if pfad not in baum and not any(b.startswith(ordner + "/") for b in baum):
                raise ValueError(f"anleitungen.json: {pfad!r} gibt es nicht (Datei oder Ordner)")
            if not an.get("titel") or not isinstance(an.get("schritte"), list):
                raise ValueError(f"anleitungen.json: {pfad!r} braucht titel und schritte")
    korrekturen = {}
    if (PROJEKT / "korrekturen.json").exists():
        korrekturen = json.loads(lesen(PROJEKT / "korrekturen.json"))
        nummern = {str(f["nr"]) for f in folien}
        for nr, k in korrekturen.items():
            if nr not in nummern:
                raise ValueError(f"korrekturen.json: Folie {nr} gibt es nicht")
            if not k.get("text"):
                raise ValueError(f"korrekturen.json: Folie {nr} braucht text")
    selbsttest = {}
    if (PROJEKT / "selbsttest.json").exists():
        selbsttest = json.loads(lesen(PROJEKT / "selbsttest.json"))
        for i, fr in enumerate(selbsttest.get("fragen", []), 1):
            if not fr.get("frage"):
                raise ValueError(f"selbsttest.json: Frage {i} braucht frage")
            if fr.get("schritte"):
                continue
            opt, rich = (fr.get("zeilen"), fr.get("fehler")) if fr.get("zeilen") else (fr.get("optionen"), fr.get("richtig"))
            if not opt or not rich or any(not isinstance(r, int) or r < 0 or r >= len(opt) for r in rich):
                raise ValueError(f"selbsttest.json: Frage {i} braucht optionen + richtig (oder zeilen + fehler, oder schritte) mit gültigen Nummern")
            if fr.get("datei") and fr["datei"] not in baum:
                raise ValueError(f"selbsttest.json: Frage {i}: Datei {fr['datei']!r} gibt es nicht")
    begriffe = {}
    if (PROJEKT / "begriffe.json").exists():
        begriffe = json.loads(lesen(PROJEKT / "begriffe.json"))
        for name, bg in begriffe.items():
            if not bg.get("erklaerung") or not bg.get("stellen"):
                raise ValueError(f"begriffe.json: {name!r} braucht erklaerung und stellen")
            for st in bg["stellen"]:
                if st.get("datei") not in baum:
                    raise ValueError(f"begriffe.json: {name!r} nennt {st.get('datei')!r}, die Datei gibt es nicht")
                if st.get("suche") and st["datei"] not in fehlt and st["suche"] not in dateien.get(st["datei"], ""):
                    raise ValueError(f"begriffe.json: {name!r}: {st['suche']!r} steht nicht in {st['datei']}")
    if lernpfad is None:
        print("Hinweis: lernpfad.json fehlt oder ist leer – die Ansicht „Lernpfad“ wird ausgeblendet.")

    daten = json.dumps({"tag": tag, "folien": folien, "lernpfad": lernpfad, "roterfaden": roterfaden, "anleitungen": anleitungen, "begriffe": begriffe, "korrekturen": korrekturen, "selbsttest": selbsttest,
                        "arten": {p: a for p in baum if (a := art_von(p))},
                        "herkunft": {p: h for p in baum if (h := ("bauen" if p in bauen_wann else herkunft_von(p)))},
                        "bauen": bauen_wann, "fehlt": fehlt, "starthinweis": start.get("hinweis", ""), "baum": sorted(baum), "dateien": dateien},
                       ensure_ascii=False).replace("<", "\\u003c")
    seite = lesen(PROJEKT / "dashboard" / "seite.html")
    seite = (seite.replace("<!-- TAG-ANSICHTEN -->", ansichten)
                  .replace("__TITEL__", tag["titel"].replace("<", "&lt;"))
                  .replace("__DATEN__", daten))
    (PROJEKT / "index.html").write_text(seite, encoding="utf-8")
    eigene = ansichten.count('class="ansicht')
    print(f"index.html gebaut: Tag {tag['nummer']}, {len(folien)} Folien, {eigene} eigene Ansichten"
          + (f", heute zu bauen: {len(ziel)} Dateien, davon fehlen {len(fehlt)}" if ziel else ""))


if __name__ == "__main__":
    try:
        bauen()
    except (ValueError, OSError, json.JSONDecodeError) as fehler:
        sys.exit(f"Fehler: {fehler}")
