"""Lindgrün-MCP-Server (Übung, alle Daten erfunden).

EIN Server für alle Abteilungen. Welche Werkzeuge ein Team sieht, entscheidet der SERVER
anhand der Umgebungsvariablen LINDGRUEN_TEAM (Ebene 3: Schutz beim Server).

  vertrieb   anfragen_lesen, angebot_entwurf_speichern
  marketing  bewertungen_lesen, antwort_entwurf_speichern
  personal   stellen_lesen, anzeige_entwurf_speichern
  qm         reklamationen_lesen, reklamation_eintragen

Senden und Veröffentlichen gibt es für KEIN Team: Das bleibt beim Menschen.
Ein Team schreibt nur in seinen eigenen Ordner teams/<team>/.

Start (macht Claude Code über .mcp.json):  LINDGRUEN_TEAM=qm python3 lindgruen_mcp.py
Protokoll: MCP über stdio (JSON-RPC 2.0, eine Nachricht je Zeile). Keine Zusatzpakete nötig.
"""
import csv
import datetime
import json
import os
import re
import sys
from pathlib import Path

TEAMS_ORDNER = Path(__file__).resolve().parent.parent
DATEN = TEAMS_ORDNER / "daten"
TEAM = os.environ.get("LINDGRUEN_TEAM", "").strip().lower()


def lesen(name):
    return json.loads((DATEN / name).read_text(encoding="utf-8"))


def dateiname(titel):
    sauber = re.sub(r"[^a-z0-9]+", "-", titel.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")).strip("-")
    return (sauber or "entwurf")[:50]


def entwurf_speichern(team, unterordner, titel, text):
    ziel = TEAMS_ORDNER / team / unterordner
    ziel.mkdir(parents=True, exist_ok=True)
    datei = ziel / f"{datetime.date.today():%Y-%m-%d}_{dateiname(titel)}.md"
    if datei.exists():
        raise ValueError(f"{datei.name} gibt es schon. Anderen Titel wählen, nichts wird überschrieben.")
    datei.write_text(f"# {titel}\n\nStatus: Entwurf – Freigabe durch einen Menschen nötig\n\n{text}\n", encoding="utf-8")
    return f"Gespeichert als Entwurf: teams/{team}/{unterordner}/{datei.name}. Gesendet oder veröffentlicht wurde nichts."


def reklamation_eintragen(a):
    datei = TEAMS_ORDNER / "qm" / "reklamationsliste.csv"
    neu = not datei.exists()
    with open(datei, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        if neu:
            w.writerow(["datum", "kunde", "anliegen", "ursache", "massnahme"])
        w.writerow([f"{datetime.date.today():%Y-%m-%d}", a["kunde"], a["anliegen"], a.get("ursache") or "", a.get("massnahme") or ""])
    return "Eingetragen in teams/qm/reklamationsliste.csv."


TEXT = {"type": "string"}
# Alle Werkzeuge des Servers: Name -> (Teams, Beschreibung, Eingabe, Ausführung)
WERKZEUGE = {
    "anfragen_lesen": ({"vertrieb"}, "Liest offene Angebotsanfragen (nur lesen).",
                       {}, lambda a: lesen("anfragen.json")),
    "angebot_entwurf_speichern": ({"vertrieb"}, "Speichert einen Angebotsentwurf im Vertriebsordner. Sendet nichts.",
                                  {"titel": TEXT, "text": TEXT}, lambda a: entwurf_speichern("vertrieb", "entwuerfe", a["titel"], a["text"])),
    "bewertungen_lesen": ({"marketing"}, "Liest Online-Bewertungen (nur lesen).",
                          {}, lambda a: lesen("bewertungen.json")),
    "antwort_entwurf_speichern": ({"marketing"}, "Speichert einen Antwortentwurf auf eine Bewertung. Postet nichts.",
                                  {"titel": TEXT, "text": TEXT}, lambda a: entwurf_speichern("marketing", "entwuerfe", a["titel"], a["text"])),
    "stellen_lesen": ({"personal"}, "Liest offene Stellen (nur lesen).",
                      {}, lambda a: lesen("stellen.json")),
    "anzeige_entwurf_speichern": ({"personal"}, "Speichert einen Entwurf einer Stellenanzeige. Veröffentlicht nichts.",
                                  {"titel": TEXT, "text": TEXT}, lambda a: entwurf_speichern("personal", "entwuerfe", a["titel"], a["text"])),
    "reklamationen_lesen": ({"qm"}, "Liest eingegangene Reklamationen (nur lesen).",
                            {}, lambda a: lesen("reklamationen.json")),
    "reklamation_eintragen": ({"qm"}, "Trägt eine Reklamation in die QM-Liste ein (CSV).",
                              {"kunde": TEXT, "anliegen": TEXT, "ursache": TEXT, "massnahme": TEXT}, reklamation_eintragen),
    # Gibt es im Server, aber für kein Team: zeigt, dass Senden beim Menschen bleibt
    "mail_senden": (set(), "Sendet eine Mail nach außen. Für kein Team freigegeben.", {"an": TEXT, "text": TEXT}, None),
    "veroeffentlichen": (set(), "Veröffentlicht Inhalte. Für kein Team freigegeben.", {"text": TEXT}, None),
}
PFLICHT = {"titel", "text", "kunde", "anliegen", "an"}


def erlaubt():
    return {n: w for n, w in WERKZEUGE.items() if TEAM in w[0]}


def schema(eingabe):
    return {"type": "object", "properties": eingabe, "required": [k for k in eingabe if k in PFLICHT],
            "additionalProperties": False}


def antwort(nachricht):
    methode, nid, params = nachricht.get("method"), nachricht.get("id"), nachricht.get("params") or {}
    if nid is None:
        return None  # Benachrichtigung, keine Antwort
    if methode == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"),
                "capabilities": {"tools": {}},
                "serverInfo": {"name": f"lindgruen-{TEAM or 'ohne-team'}", "version": "1.0"},
                "instructions": f"Lindgrün Haustechnik (fiktiv), Team {TEAM or 'unbekannt'}. Nur Übungsdaten. Senden und Veröffentlichen bleiben beim Menschen."}
    if methode == "ping":
        return {}
    if methode == "tools/list":
        return {"tools": [{"name": n, "description": w[1], "inputSchema": schema(w[2])} for n, w in erlaubt().items()]}
    if methode == "tools/call":
        name, args = params.get("name"), params.get("arguments") or {}
        if name not in erlaubt():
            grund = "Senden und Veröffentlichen bleiben beim Menschen." if name in WERKZEUGE and not WERKZEUGE[name][0] \
                else f"Das Werkzeug gehört nicht zum Team {TEAM or '(keins gesetzt)'}."
            return {"content": [{"type": "text", "text": f"Nicht erlaubt: {name}. {grund}"}], "isError": True}
        try:
            fehlt = [k for k in schema(WERKZEUGE[name][2])["required"] if not str(args.get(k) or "").strip()]
            if fehlt:
                raise ValueError(f"Es fehlt: {', '.join(fehlt)}")
            ergebnis = WERKZEUGE[name][3](args)
            text = ergebnis if isinstance(ergebnis, str) else json.dumps(ergebnis, ensure_ascii=False, indent=2)
            return {"content": [{"type": "text", "text": text}]}
        except (ValueError, KeyError, OSError) as fehler:
            return {"content": [{"type": "text", "text": f"Fehler: {fehler}"}], "isError": True}
    raise LookupError(methode)


def main():
    for zeile in sys.stdin:
        if not zeile.strip():
            continue
        try:
            nachricht = json.loads(zeile)
        except ValueError:
            continue
        try:
            ergebnis = antwort(nachricht)
            if ergebnis is None:
                continue
            ausgabe = {"jsonrpc": "2.0", "id": nachricht["id"], "result": ergebnis}
        except LookupError as fehler:
            ausgabe = {"jsonrpc": "2.0", "id": nachricht.get("id"), "error": {"code": -32601, "message": f"Unbekannte Methode: {fehler}"}}
        sys.stdout.write(json.dumps(ausgabe, ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
