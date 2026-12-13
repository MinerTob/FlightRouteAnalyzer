@echo off
cd /d "%~dp0"
if not defined VCINSTALLDIR call "C:\Program Files\Microsoft Visual Studio\18\VC\Auxiliary\Build\vcvars64.bat" -vcvars_ver=14.44 || exit /b 1
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_TRY_COMPILE_CONFIGURATION=Release %* && cmake --build build && ctest --test-dir build --output-on-failure

