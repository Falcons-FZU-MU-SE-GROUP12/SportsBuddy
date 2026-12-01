@echo off
setlocal EnableExtensions EnableDelayedExpansion
chcp 65001 >nul 2>&1

title SportsBuddy Beta v0.2.0 Launcher

set "ROOT_DIR=%~dp0"
set "BACKEND_DIR=%ROOT_DIR%src\backend"
set "FRONTEND_DIR=%ROOT_DIR%src\frontend"
set "VENV_PY=%BACKEND_DIR%\.venv\Scripts\python.exe"
set "PY_CMD="

echo ============================================================
echo   SportsBuddy Beta v0.2.0 - One-Click Local Demo Launcher
echo   Falcons (Group 12) ^| EE308FZ Software Engineering
echo ============================================================
echo.

if exist "%VENV_PY%" (
    set "PY_CMD="%VENV_PY%""
    echo [1/5] Found backend venv Python: %VENV_PY%
) else (
    where py >nul 2>&1
    if !errorlevel! equ 0 (
        py -3.11 --version >nul 2>&1
        if !errorlevel! equ 0 (
            set "PY_CMD=py -3.11"
            echo [1/5] Using system launcher: py -3.11
        )
    )
    if not defined PY_CMD (
        where python >nul 2>&1
        if !errorlevel! equ 0 (
            set "PY_CMD=python"
            echo [1/5] Using system Python: python
        )
    )
)

if not defined PY_CMD (
    echo [ERROR] Python 3.11+ was not found.
    echo         Please install Python 3.11+ or create src\backend\.venv first.
    pause
    exit /b 1
)

where node >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js was not found in PATH.
    echo         Please install Node.js 18+ ^(recommended Node 20^) and retry.
    pause
    exit /b 1
)
echo [2/5] Found Node.js runtime.

echo [3/5] Seeding idempotent Beta demo database...
pushd "%BACKEND_DIR%"
call %PY_CMD% seed_demo.py
if errorlevel 1 (
    popd
    echo [ERROR] seed_demo.py failed. Check Python dependencies:
    echo         pip install -r src\backend\requirements.txt
    pause
    exit /b 1
)
popd

echo [4/5] Starting FastAPI backend on http://127.0.0.1:8000 ...
start "SportsBuddy Backend (:8000)" cmd /k "cd /d "%BACKEND_DIR%" && %PY_CMD% -m uvicorn main:app --host 127.0.0.1 --port 8000"

echo [5/5] Starting static frontend server on http://127.0.0.1:5178 ...
start "SportsBuddy Frontend (:5178)" cmd /k "cd /d "%FRONTEND_DIR%" && node tools/server.mjs"

echo.
echo Waiting 2 seconds for servers to initialize...
timeout /t 2 /nobreak >nul 2>&1 || ping -n 3 127.0.0.1 >nul

set "DEMO_URL=http://127.0.0.1:5178/frontend/?mock=0"
echo Opening browser: %DEMO_URL%
start "" "%DEMO_URL%"

echo.
echo ============================================================
echo   SportsBuddy Beta v0.2.0 is running!
echo ------------------------------------------------------------
echo   Frontend App : http://127.0.0.1:5178/frontend/?mock=0
echo   Swagger Docs : http://127.0.0.1:8000/docs
echo.
echo   Demo Accounts (Password for all: demo123456)
echo     - demo_org    : Zhang San (Organizer - Create / Check-in Code / Attendance)
echo     - demo_lisi   : Li Si     (Participant - Reminders / Stats / Credit Logs / Join)
echo     - demo_wangwu : Wang Wu   (Participant - Secondary attendee)
echo.
echo   Recommended Beta Demo Flow:
echo     1. Login as demo_lisi -^> Discover Reminders Banner
echo     2. One-sentence NLP time match (e.g. weekend badminton)
echo     3. Activities keyword search & filters
echo     4. Me page: Sports Stats & Credit Score Audit Logs
echo     5. Check-in / Switch to demo_org for Attendance & Review
echo ============================================================
echo.
echo Keep the two opened server windows running during the demo.
pause
endlocal
