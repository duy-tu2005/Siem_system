# SIEM System - PowerShell Setup Script

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  SIEM System - Quick Setup" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
$pythonCheck = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Python not found. Please install Python 3.7+" -ForegroundColor Red
    pause
    exit 1
}

Write-Host "[OK] Python found: $pythonCheck" -ForegroundColor Green
Write-Host ""

# Install Server dependencies
Write-Host "[INSTALLING] Server dependencies..." -ForegroundColor Yellow
Set-Location server
pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Failed to install server dependencies" -ForegroundColor Red
    pause
    exit 1
}
Set-Location ..
Write-Host "[OK] Server dependencies installed" -ForegroundColor Green
Write-Host ""

# Install Client dependencies
Write-Host "[INSTALLING] Client dependencies..." -ForegroundColor Yellow
Set-Location client
pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Failed to install client dependencies" -ForegroundColor Red
    pause
    exit 1
}

# Setup pywin32 (required for Windows Event Log access)
Write-Host "[SETUP] Registering pywin32 modules..." -ForegroundColor Yellow
python -m pip install --upgrade pywin32 | Out-Null
python -c "import win32api" 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "[WARNING] pywin32 registration may need manual setup" -ForegroundColor Yellow
    Write-Host "Run from PowerShell as Administrator:" -ForegroundColor Yellow
    Write-Host "  python -c `"import win32api`"" -ForegroundColor Yellow
}
Set-Location ..
Write-Host "[OK] Client dependencies installed" -ForegroundColor Green
Write-Host ""

# Create database directory
if (-not (Test-Path "server\logs")) {
    New-Item -ItemType Directory -Path "server\logs" | Out-Null
}

Write-Host "============================================" -ForegroundColor Green
Write-Host "[SETUP COMPLETE]" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Start Server (Terminal 1):" -ForegroundColor White
Write-Host "   cd server; python app.py" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Start Agent (Terminal 2 - as Administrator):" -ForegroundColor White
Write-Host "   cd client; python agent.py" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Generate Test Data (Terminal 3 - Optional):" -ForegroundColor White
Write-Host "   python test_data_gen.py" -ForegroundColor Gray
Write-Host ""
Write-Host "4. Open Dashboard:" -ForegroundColor White
Write-Host "   http://localhost:5000" -ForegroundColor Gray
Write-Host ""
Write-Host "============================================" -ForegroundColor Green

Read-Host "Press Enter to exit"
