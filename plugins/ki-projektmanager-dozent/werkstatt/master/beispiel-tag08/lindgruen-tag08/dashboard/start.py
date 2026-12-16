"""Baut das Dashboard, startet einen lokalen Server und öffnet den Browser.

MASTER-VERSION. Wird von start-mac.command und start-windows.bat aufgerufen.
Tageseigene Server-Funktionen (wie in tag06 „Auslesen“) hier ergänzen.
"""
import socket
import subprocess
import sys
import threading
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from bauen import PROJEKT, bauen


class Dashboard(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def belegt(port):
    try:
        with socket.create_connection(("localhost", port), timeout=0.3):
            return True
    except OSError:
        return False


def oeffnen(adresse):
    if sys.platform != "darwin" or subprocess.run(["open", "-a", "Safari", adresse]).returncode:
        webbrowser.open(adresse)


if __name__ == "__main__":
    try:
        bauen()
    except (ValueError, OSError) as fehler:
        sys.exit(f"Das Dashboard konnte nicht gebaut werden: {fehler}")
    port = next((p for p in range(8000, 8050) if not belegt(p)), None)
    if port is None:
        sys.exit("Kein freier Port zwischen 8000 und 8049 gefunden.")
    server = ThreadingHTTPServer(("127.0.0.1", port), partial(Dashboard, directory=str(PROJEKT)))
    adresse = f"http://localhost:{port}/"
    print(f"Dashboard: {adresse}\nBeenden: Strg+C (Mac: Ctrl+C) oder dieses Fenster schließen.", flush=True)
    threading.Timer(0.5, oeffnen, [adresse]).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer beendet.")
