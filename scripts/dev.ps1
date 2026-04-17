$ErrorActionPreference = "Stop"

Write-Host "=== Task Board Development Startup ===" -ForegroundColor Green

$backendDir = Join-Path $PSScriptRoot "..\backend"
$frontendDir = Join-Path $PSScriptRoot "..\frontend"

Write-Host "Checking MySQL connection..." -ForegroundColor Yellow
try {
    $mysqlCheck = mysql -u root -p111111 -e "SELECT 1" 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Warning: MySQL connection failed. Please ensure MySQL is running." -ForegroundColor Red
        Write-Host "Connection info: localhost:3306, user: root, password: 111111" -ForegroundColor Yellow
    } else {
        Write-Host "MySQL connection OK" -ForegroundColor Green
    }
} catch {
    Write-Host "MySQL client not found in PATH. Please ensure MySQL is installed and running." -ForegroundColor Yellow
}

Write-Host "`nCreating database if not exists..." -ForegroundColor Yellow
try {
    mysql -u root -p111111 -e "CREATE DATABASE IF NOT EXISTS taskboard_dev CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;" 2>$null
    Write-Host "Database taskboard_dev ready" -ForegroundColor Green
} catch {
    Write-Host "Could not create database. Please create manually: CREATE DATABASE taskboard_dev;" -ForegroundColor Yellow
}

Write-Host "`nStarting Backend..." -ForegroundColor Yellow
Set-Location $backendDir

if (-not (Test-Path "venv")) {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

Write-Host "Activating virtual environment..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1

Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install -e ".[dev]" --quiet

Write-Host "Initializing database..." -ForegroundColor Yellow
python -m app.init_db

Write-Host "Starting FastAPI server on port 8000..." -ForegroundColor Green
Start-Process -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "cd '$backendDir'; .\venv\Scripts\Activate.ps1; uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

Write-Host "`nStarting Frontend..." -ForegroundColor Yellow
Set-Location $frontendDir

if (-not (Test-Path "node_modules")) {
    Write-Host "Installing npm dependencies..." -ForegroundColor Yellow
    npm install
}

Write-Host "Starting Vite dev server on port 3000..." -ForegroundColor Green
Start-Process -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "cd '$frontendDir'; npm run dev"

Write-Host "`n=== Services Started ===" -ForegroundColor Green
Write-Host "Backend API:  http://localhost:8000" -ForegroundColor Cyan
Write-Host "API Docs:     http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "Frontend:     http://localhost:3000" -ForegroundColor Cyan
Write-Host "`nPress any key to exit this window (services will continue running)..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
