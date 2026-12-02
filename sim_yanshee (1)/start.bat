@echo off
:: start.bat — Windows one-click launcher for the YanShee Simulator
::
:: Usage:
::   start.bat          (uses port from .env or default 9090)
::   start.bat 8080     (override port)

setlocal

if "%1"=="" (
    set PORT_ARG=
) else (
    set PORT_ARG=%1
)

echo.
echo  ╔═══════════════════════════════════════════════╗
echo  ║        YanShee Simulator — Launcher           ║
echo  ╚═══════════════════════════════════════════════╝
echo.

:: Check Python is available
where python >nul 2>&1
if errorlevel 1 (
    echo  [ERROR] Python not found. Please install Python 3.10+ and add it to PATH.
    pause
    exit /b 1
)

:: Install/upgrade dependencies quietly
echo  [1/3] Installing dependencies from requirements.txt ...
pip install -q -r requirements.txt
if errorlevel 1 (
    echo  [ERROR] pip install failed. Check requirements.txt and your network.
    pause
    exit /b 1
)

:: Copy .env.example → .env if .env does not yet exist
if not exist .env (
    echo  [2/3] Creating .env from .env.example ...
    copy /Y .env.example .env >nul
    echo         Edit .env to customise HOST, PORT, and secrets before going live.
) else (
    echo  [2/3] .env already exists — skipping copy.
)

echo  [3/3] Starting server ...
echo.

if "%PORT_ARG%"=="" (
    python run.py
) else (
    python run.py %PORT_ARG%
)

pause
