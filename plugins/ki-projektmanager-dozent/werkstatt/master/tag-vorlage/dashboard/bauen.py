"""Baut index.html aus tag.json, folien.json, lernpfad.json (falls da) und dashboard/ansichten/*.html.

MASTER-VERSION – kommt aus {{KURSORDNER}}/master/tag-vorlage.
Aufruf im Projektordner: python3 dashboard/bauen.py
"""
import json
import re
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


KURSSEITE = "https://{{github_konto}}.github.io/ki-automation-kurs/"
STUDENT_REPO = "https://github.com/{{GITHUB_KONTO}}/ki-automation-tag{nn}-student"
MASTER_IDS = {"ueberblick", "lernpfad", "selbsttest", "gelernt", "folien", "ordner", "vortag"}


def vortag_tab(heute_html):
    """Tab „Vom Vortag“: Ansichten aus dashboard/vom-vortag/*.html (übernommen mit
    master/vortag-uebernehmen.py --ansichten) als Abschnitte, dazu Link zum Vortag."""
    ordner = PROJEKT / "dashboard" / "vom-vortag"
    teile = sorted(ordner.glob("*.html")) if ordner.is_dir() else []
    if not teile:
        return ""
    info = {}
    if (PROJEKT / "vom-vortag" / "uebernommen.json").exists():
        info = json.loads(lesen(PROJEKT / "vom-vortag" / "uebernommen.json"))
    nn = info.get("vortag") or "?"
    heute_ids = set(re.findall(r'<section class="ansicht"[^>]*\bid="([^"]+)"', heute_html)) | MASTER_IDS
    html, knoepfe, legende = [], [], []
    for d in teile:
        text = lesen(d)
        kopf = re.match(r'\s*<section class="ansicht"([^>]*)>', text)
        if not kopf:
            raise ValueError(f"dashboard/vom-vortag/{d.name}: muss mit <section class=\"ansicht\" …> beginnen")
        attr = kopf.group(1)
        sid = (re.search(r'\bid="([^"]+)"', attr) or [None, None])[1]
        titel = (re.search(r'\bdata-titel="([^"]+)"', attr) or [None, d.stem])[1]
        if not sid:
            raise ValueError(f"dashboard/vom-vortag/{d.name}: Section braucht eine id")
        if sid in heute_ids:
            raise ValueError(f"dashboard/vom-vortag/{d.name}: id {sid!r} gibt es heute schon – im Vortags-Teil umbenennen")
        if "data-in=" in attr:
            raise ValueError(f"dashboard/vom-vortag/{d.name}: Einschübe (data-in) gehören nicht in den Vortag-Tab")
        legende += (re.search(r'\bdata-legende="([^"]+)"', attr) or [None, ""])[1].split()
        neu_attr = re.sub(r"\s+hidden\b", "", attr) + ("" if not knoepfe else " hidden")
        html.append(f'<section class="vortag-teil"{neu_attr}>' + text[kopf.end():])
        knoepfe.append(f'<button type="button" data-teil="{sid}" aria-pressed="{"false" if knoepfe else "true"}">{titel}</button>')
    thema = info.get("vortag_titel") or ""
    leg = " ".join(dict.fromkeys(a for a in legende if a))
    return (f'<section class="ansicht" id="vortag" data-titel="Vom Vortag" data-legende="{leg}" hidden>\n'
            f'  <h2>Vom <em>Vortag</em> · Tag {nn}</h2>\n'
            + (f'  <p>{thema}</p>\n' if thema else "")
            + f'  <p class="leise">Das kennst du von Tag {nn}. Die Dateien von gestern liegen aktiv in diesem Ordner – Pfade hier führen ins Ordnersystem von heute.</p>\n'
            f'  <p class="vortag-links"><a href="{KURSSEITE}#tag{nn}" target="_blank" rel="noopener">Tag {nn} auf der Kursseite</a>'
            f' · <a href="{STUDENT_REPO.format(nn=nn)}" target="_blank" rel="noopener">Startordner Tag {nn} auf GitHub</a></p>\n'
            f'  <div class="filter vortag-nav" role="group" aria-label="Themen von Tag {nn}">{"".join(knoepfe)}</div>\n'
            + "\n".join(html)
            + '\n  <script>\n  (() => {\n    const nav = document.querySelector("#vortag .vortag-nav");\n'
              '    for (const b of nav.querySelectorAll("button")) b.onclick = () => {\n'
              '      for (const x of nav.querySelectorAll("button")) x.setAttribute("aria-pressed", x === b);\n'
              '      for (const t of document.querySelectorAll("#vortag .vortag-teil")) t.hidden = t.id !== b.dataset.teil;\n'
              '    };\n  })();\n  </script>\n</section>\n')


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def freies_projekt(tag, ansichten):
    """Arbeitsblatt „Freies Projekt“ für Profis – kommt aus dem Master in jeden Praxis-Tab.
    Bausteine = Merksätze aus tag.json (gelernt), Vortag = übernommene Agenten/Skills.
    Optional in tag.json: "freies_projekt": {"ideen": [...], "aus": true}."""
    fp = tag.get("freies_projekt") or {}
    if fp.get("aus"):
        return ansichten
    nn = str(tag.get("nummer", "")).zfill(2)
    thema = tag.get("titel", "").split(" · Tag")[0]
    bausteine = "".join(f'<li><span>{esc(g.replace("*", ""))}</span><span class="haken">☐</span></li>' for g in tag.get("gelernt", []))
    vortag = sorted(p for p in VOM_VORTAG if p.startswith(".claude/agents/") or p.endswith("SKILL.md"))
    vortag_html = ("<h3>Darauf kannst du aufbauen</h3><p>Liegt schon aktiv im Ordner: "
                   + ", ".join(f"<code>{esc(p)}</code>" for p in vortag) + ".</p>") if vortag else ""
    ideen = fp.get("ideen") or []
    ideen_html = ("<h3>Ideen, wenn dir nichts einfällt</h3><ul>" + "".join(f"<li>{esc(i)}</li>" for i in ideen) + "</ul>") if ideen else ""
    zeile = lambda titel, kl="": f'<p>{titel}: <span class="feld{(" " + kl) if kl else ""}" contenteditable="true"></span></p>'
    blatt = f'''
  <article class="arbeitsblatt" id="ab-frei" data-verlinken>
    <header class="ab-kopf"><span>Tag {nn} · {esc(thema)} · Freies Projekt</span><span>Name: <span class="feld kurz" contenteditable="true"></span></span></header>
    <h2>Profi · Freies <em>Projekt</em></h2>
    <p class="leise">Für alle, die Basis und Plus sicher können und mehr wollen. Allein oder zu zweit.</p>
    <h3>Ziel</h3>
    <p>Du baust mit den Bausteinen von heute etwas Eigenes – für die Lindgrün Haustechnik GmbH (fiktiv) oder für eine Aufgabe aus deinem Arbeitsalltag. Du entscheidest, was es kann.</p>
    <h3>Spielregeln</h3>
    <ul>
      <li>Nur erfundene Daten. Was fehlt, ist <code>null</code>.</li>
      <li>Nichts wird gesendet oder veröffentlicht. Die Freigabe bleibt bei dir.</li>
      <li>Eigener Ordner im Tagesordner, z. B. <code>projekt-frei/</code>. Bestehende Dateien nicht überschreiben.</li>
    </ul>
    {vortag_html}
    {ideen_html}
    <h3>Bausteine von heute – welche nutzt du? (mindestens zwei)</h3>
    <ol class="ab-schritte">{bausteine}</ol>
    <h3>Schritte</h3>
    <ol class="ab-schritte">
      <li><span><b>Idee</b> in einem Satz: Wer hat welches Problem, was soll danach anders sein?</span><span class="haken">☐</span></li>
      <li><span><b>Plan:</b> Wer macht was (Agenten, Skills, Werkzeuge), wo hält es an, wo gibst du frei?</span><span class="haken">☐</span></li>
      <li><span><b>Bauen</b> in Claude Code – klein anfangen, ein Schritt nach dem anderen.</span><span class="haken">☐</span></li>
      <li><span><b>Testlauf</b> mit erfundenen Daten, Ergebnis und Fehler aufschreiben.</span><span class="haken">☐</span></li>
      <li><span><b>Verbessern:</b> eine Sache ändern, noch einmal laufen lassen.</span><span class="haken">☐</span></li>
    </ol>
    <h3>Mein Projekt</h3>
    <div class="ab-zeilen">
      {zeile("Projektname")}
      {zeile("Idee in einem Satz", "lang")}
      {zeile("Wer macht was", "lang")}
      {zeile("Hier gebe ich frei")}
      {zeile("Ordner")}
    </div>
    <table class="ab-tabelle">
      <tr><th style="width:26%">Testlauf</th><th>Was lief gut?</th><th>Was ging schief?</th><th>Was ändere ich?</th></tr>
      <tr><td>1</td><td contenteditable="true"></td><td contenteditable="true"></td><td contenteditable="true"></td></tr>
      <tr><td>2</td><td contenteditable="true"></td><td contenteditable="true"></td><td contenteditable="true"></td></tr>
    </table>
    <h3>Fertig, wenn …</h3>
    <p>… ein Testlauf durchläuft, du weißt, wo du freigibst, und du in zwei Sätzen erklären kannst, was dein Projekt kann.</p>
  </article>
'''
    karte = ('<section class="karte"><h3 style="margin-top:0">Profi · Freies Projekt</h3><p>Eigenes Vorhaben mit den Bausteinen von heute · allein oder zu zweit</p>'
             '<p style="margin-top:10px"><button type="button" onclick="praxisSpringen(\'ab-frei\')">Zum Blatt</button> '
             '<button type="button" onclick="freiDrucken()">Drucken / als PDF</button></p>'
             + (f'<p class="leise" style="margin-top:8px">Als Datei: <a href="arbeitsblaetter/Tag{nn}-Arbeitsblatt-Frei.pdf">Tag{nn}-Arbeitsblatt-Frei.pdf</a></p>'
                if (PROJEKT / "arbeitsblaetter" / f"Tag{nn}-Arbeitsblatt-Frei.pdf").exists() else "")
             + '</section>')
    skript = ('<script>function freiDrucken(){const k=[...document.body.classList].filter(c=>c.startsWith("druck-"));'
              'document.body.classList.remove(...k);document.body.classList.add("druck-frei");window.print();'
              'setTimeout(()=>document.body.classList.remove("druck-frei"),500);}</script>')
    # ansichten ist hier nur die Datei des Praxis-Tabs.
    # Karte ans Ende des Rasters oben, Blatt nach dem letzten Arbeitsblatt
    raster = ansichten.find('class="raster')
    if raster != -1:
        zu = ansichten.index("</div>", raster)
        ansichten = ansichten[:zu] + karte + ansichten[zu:]
    else:
        blatt = karte + blatt
    letzte = ansichten.rfind("</article>")
    pos = letzte + len("</article>") if letzte != -1 else ansichten.rfind("</section>")
    return ansichten[:pos] + blatt + skript + ansichten[pos:]


def bauen():
    tag = json.loads(lesen(PROJEKT / "tag.json"))
    folien = json.loads(lesen(PROJEKT / "folien.json"))
    pruefen(tag, folien)
    # Sprechernotizen nur im Dozenten-Dashboard, nicht im Paket für Teilnehmende
    if not tag.get("sprechernotizen", False):
        folien = [{k: v for k, v in f.items() if k != "notizen"} for f in folien]

    teile = [lesen(d) for d in sorted((PROJEKT / "dashboard" / "ansichten").glob("*.html"))]
    praxis = [i for i, t in enumerate(teile) if re.search(r'<section class="ansicht"[^>]*\bid="praxis"', t)]
    if praxis:
        teile[praxis[0]] = freies_projekt(tag, teile[praxis[0]])
    elif not (tag.get("freies_projekt") or {}).get("aus"):
        print("Hinweis: Kein Praxis-Tab (id=\"praxis\") – Blatt „Freies Projekt“ fehlt.")
    ansichten = "\n".join(teile)
    ansichten += "\n" + vortag_tab(ansichten)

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
