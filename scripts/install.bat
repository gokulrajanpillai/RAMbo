@echo off
REM ===================================================================
REM  RAMbo — Quick install script
REM ===================================================================

echo.
echo  ██████╗  █████╗ ███╗   ███╗██████╗  ██████╗
echo  ██╔══██╗██╔══██╗████╗ ████║██╔══██╗██╔═══██╗
echo  ██████╔╝███████║██╔████╔██║██████╔╝██║   ██║
echo  ██╔══██╗██╔══██║██║╚██╔╝██║██╔══██╗██║   ██║
echo  ██║  ██║██║  ██║██║ ╚═╝ ██║██████╔╝╚██████╔╝
echo  ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝╚═════╝  ╚═════╝
echo.
echo  Lightweight Windows 11 System Monitor
echo  ======================================
echo.

cd /d "%~dp0\.."

REM Check Python version
python --version 2>NUL
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH.
    echo         Please install Python 3.10+ from https://python.org
    pause
    exit /b 1
)

REM Create virtual environment
echo [1/3] Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat

REM Install dependencies
echo [2/3] Installing dependencies...
pip install --upgrade pip
pip install -e ".[dev]"

REM Verify installation
echo [3/3] Verifying installation...
python -c "import rambo; print(f'RAMbo v{rambo.__version__} installed successfully!')"

echo.
echo  Installation complete!
echo.
echo  Usage:
echo    rambo              Launch RAMbo
echo    rambo --serve      Launch with API server on port 7007
echo    rambo --help       Show all options
echo.
pause
