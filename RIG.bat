@echo off
setlocal
title RIG - Report Intelligence Generator
cd /d "%~dp0"

echo.
echo   RIG - Report Intelligence Generator
echo.

if exist "runtime\python.exe" (
    "runtime\python.exe" -X utf8 app.py --self-test
    if errorlevel 1 (
        echo   Startup check failed. Extract the entire ZIP to a new folder and try again.
        pause
        exit /b 1
    )
    echo   Keep this window open while generating and downloading documents.
    "runtime\python.exe" -X utf8 app.py --open-browser
    pause
    exit /b
)

where py >nul 2>&1
if %errorlevel% equ 0 (set "PY=py -3") else (set "PY=python")

%PY% --version >nul 2>&1
if %errorlevel% neq 0 (
    echo   Python not found.
    echo   Install Python 3.11 or later from https://www.python.org/downloads/ and check "Add Python to PATH".
    echo.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo   Creating virtual environment...
    %PY% -m venv .venv
    if errorlevel 1 (
        echo   Failed to create .venv.
        pause
        exit /b 1
    )
)

echo   Installing dependencies...
".venv\Scripts\python.exe" -m pip install -q -r requirements.txt
if errorlevel 1 (
    echo   Dependency install failed. Check your internet connection and retry.
    pause
    exit /b 1
)

echo.
echo   Starting RIG...
echo   Close this window to stop the app.
echo.
".venv\Scripts\python.exe" app.py --open-browser

pause
