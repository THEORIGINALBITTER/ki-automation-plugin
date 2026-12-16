#!/bin/bash
# Mac: Doppelklick startet das Dashboard.
cd "$(dirname "$0")" || exit 1
if python3 --version >/dev/null 2>&1; then
  exec python3 dashboard/start.py
fi
echo "Python 3 fehlt (python.org). Das Dashboard wird ohne Server geöffnet, mit dem Stand vom letzten Bau."
open index.html
