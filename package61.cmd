@echo off
cd /d "%~dp0"
python -m PyInstaller --noconfirm --clean --workpath freeze61 --distpath Release61 --windowed --name FlightRouteAnalyzer --add-binary "build\route.dll;build" --add-binary "build\quickmap.dll;build" --add-data "Main.qml;." --add-data "world.sqlite;." --add-data "airports.json;." --add-data "countries.shp;." --add-data "bmng.jpg;." --add-data "cities.bin;." --add-data "cities.png;." --add-data "map.spv;." quickapp.py || exit /b 1
copy /Y Launch4.cmd Release61\FlightRouteAnalyzer\Launch.cmd
copy /Y Software.cmd Release61\FlightRouteAnalyzer\
