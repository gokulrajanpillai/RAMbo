@echo off
REM ===================================================================
REM  RAMbo — Build standalone .exe with PyInstaller
REM ===================================================================

echo [RAMbo] Building standalone executable...

cd /d "%~dp0\.."

REM Activate venv if it exists
if exist "venv\Scripts\activate.bat" call "venv\Scripts\activate.bat"

python -m PyInstaller ^
    --noconfirm ^
    --onefile ^
    --windowed ^
    --name RAMbo ^
    --icon "rambo\resources\icon.ico" ^
    --add-data "rambo\resources;rambo\resources" ^
    rambo\app.py

echo.
echo [RAMbo] Build complete.  Output: dist\RAMbo.exe
pause
