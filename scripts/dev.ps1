# Task Board Development Startup Script (PowerShell)
# This script starts both the backend API and frontend dev server

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Task Board Development Environment" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if MySQL is running
Write-Host "Checking MySQL connection..." -ForegroundColor Yellow
try {
    $mysqlCheck = & mysql -h localhost -P 3306 -u root -p111111 -e "SELECT 1;" 2>$null
    Write-Host "MySQL is running and accessible" -ForegroundColor Green
} catch {
    Write-Host "WARNING: Could not connect to MySQL. Please ensure MySQL is running on localhost:3306" -ForegroundColor Red
    Write-Host "Connection info: root/111111@localhost:3306" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "To create the database, run:" -ForegroundColor Cyan
    Write-Host "  mysql -u root -p111111 -e \"CREATE DATABASE IF NOT EXISTS taskboard_dev CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;\"" -ForegroundColor White
    Write-Host ""
}

# Get script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptDir

# Function to cleanup processes on exit
function Cleanup {
    Write-Host "`nShutting down services..." -ForegroundColor Yellow
    if ($backendJob) { Stop-Job $backendJob -ErrorAction SilentlyContinue }
    if ($frontendJob) { Stop-Job $frontendJob -ErrorAction SilentlyContinue }
    Get-Job | Remove-Job -Force -ErrorAction SilentlyContinue
    exit
}

# Register cleanup on Ctrl+C
trap { Cleanup }

# Start Backend
Write-Host "Starting Backend (FastAPI)..." -ForegroundColor Green
$backendPath = Join-Path $projectRoot "backend"
Set-Location $backendPath

# Check if virtual environment exists, create if not
if (-not (Test-Path "venv")) {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

# Activate virtual environment and install dependencies
& .\venv\Scripts\Activate.ps1

Write-Host "Installing backend dependencies..." -ForegroundColor Yellow
pip install -q -r requirements.txt

Write-Host "Initializing database..." -ForegroundColor Yellow
$env:PYTHONPATH = $backendPath
python -c "from app.database import init_db; init_db()" 2>$null

Write-Host "Starting FastAPI server on http://localhost:8000" -ForegroundColor Green
$backendJob = Start-Job -ScriptBlock {
    param($path)
    Set-Location $path
    & .\venv\Scripts\Activate.ps1
    $env:PYTHONPATH = $path
    python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
} -ArgumentList $backendPath

# Wait for backend to start
Start-Sleep -Seconds 3

# Start Frontend
Write-Host "Starting Frontend (Vite)..." -ForegroundColor Green
$frontendPath = Join-Path $projectRoot "frontend"
Set-Location $frontendPath

# Check if node_modules exists
if (-not (Test-Path "node_modules")) {
    Write-Host "Installing frontend dependencies..." -ForegroundColor Yellow
    npm install
}

Write-Host "Starting Vite dev server on http://localhost:5173" -ForegroundColor Green
$frontendJob = Start-Job -ScriptBlock {
    param($path)
    Set-Location $path
    npm run dev
} -ArgumentList $frontendPath

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Services Started!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "API:    http://localhost:8000" -ForegroundColor White
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host "Web UI: http://localhost:5173" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop all services" -ForegroundColor Yellow
Write-Host ""

# Show job output
while ($true) {
    Receive-Job $backendJob -ErrorAction SilentlyContinue | Write-Host -ForegroundColor DarkGray
    Receive-Job $frontendJob -ErrorAction SilentlyContinue | Write-Host -ForegroundColor DarkCyan
    Start-Sleep -Milliseconds 100
}
