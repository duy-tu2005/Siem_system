@echo off
REM SIEM System Setup Script for Windows

echo ============================================
echo  SIEM System - Quick Setup
echo ============================================
echo.

REM Check Python installation
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Please install Python 3.7+
    pause
    exit /b 1
)

echo [OK] Python found
echo.

REM Install Server dependencies
echo [INSTALLING] Server dependencies...
cd server
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install server dependencies
    pause
    exit /b 1
)
cd..
echo [OK] Server dependencies installed
echo.

REM Install Client dependencies
echo [INSTALLING] Client dependencies...
cd client
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install client dependencies
    pause
    exit /b 1
)

REM Setup pywin32 (required for Windows Event Log access)
echo [SETUP] Registering pywin32 modules...
python -m pip install --upgrade pywin32 >nul 2>&1
python -c "import win32api" >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARNING] pywin32 registration may need manual setup
    echo Run from PowerShell as Administrator:
    echo   python -c "import win32api"
)
cd ..
echo [OK] Client dependencies installed
echo.

REM Create database directory
if not exist "server\logs" mkdir server\logs

echo ============================================
echo [SETUP COMPLETE]
echo.
echo Next steps:
echo.
echo 1. Start Server (Terminal 1):
echo    cd server
echo    python app.py
echo.
echo 2. Start Agent (Terminal 2):
echo    cd client
echo    python agent.py
echo.
echo 3. Open Dashboard:
echo    http://localhost:5000/index.html
echo.
echo ============================================
pause
