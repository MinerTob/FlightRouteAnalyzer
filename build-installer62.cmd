@echo off
cd /d "%~dp0"
python -c "import shutil; shutil.make_archive('payload62/payload','zip','Release62/FlightRouteAnalyzer')" || exit /b 1
python -m PyInstaller --noconfirm --windowed --onefile --icon flight.ico --name FlightRouteAnalyzer-Setup-0.6.2 --add-data "payload62/payload.zip;." --add-data "flight.ico;." --add-data "flight.png;." installer.py
