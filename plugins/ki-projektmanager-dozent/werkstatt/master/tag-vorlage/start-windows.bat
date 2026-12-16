@echo off
rem Windows: Doppelklick startet das Dashboard.
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"

py -3 --version >nul 2>nul
if not errorlevel 1 (
  py -3 dashboard\start.py
  goto ende
)
python --version >nul 2>nul
if not errorlevel 1 (
  python dashboard\start.py
  goto ende
)
echo Python 3 fehlt (python.org). Das Dashboard wird ohne Server geoeffnet,
echo mit dem Stand vom letzten Bau.
start "" "index.html"

:ende
pause
