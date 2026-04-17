# Database Initialization Script (PowerShell)
# Creates the taskboard_dev database and initializes tables

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Task Board Database Initialization" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# MySQL connection parameters
$MYSQL_HOST = "localhost"
$MYSQL_PORT = 3306
$MYSQL_USER = "root"
$MYSQL_PASS = "111111"
$DB_NAME = "taskboard_dev"

Write-Host "MySQL Connection: ${MYSQL_USER}@${MYSQL_HOST}:${MYSQL_PORT}" -ForegroundColor Yellow
Write-Host "Database: $DB_NAME" -ForegroundColor Yellow
Write-Host ""

# Test MySQL connection
Write-Host "Testing MySQL connection..." -ForegroundColor Yellow
try {
    $result = & mysql -h $MYSQL_HOST -P $MYSQL_PORT -u $MYSQL_USER -p$MYSQL_PASS -e "SELECT 1;" 2>$null
    Write-Host "MySQL connection successful" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Cannot connect to MySQL" -ForegroundColor Red
    Write-Host "Please ensure MySQL is running and credentials are correct" -ForegroundColor Red
    exit 1
}

# Create database
Write-Host ""
Write-Host "Creating database '$DB_NAME'..." -ForegroundColor Yellow
try {
    & mysql -h $MYSQL_HOST -P $MYSQL_PORT -u $MYSQL_USER -p$MYSQL_PASS -e "
        CREATE DATABASE IF NOT EXISTS $DB_NAME 
        CHARACTER SET utf8mb4 
        COLLATE utf8mb4_unicode_ci;
    " 2>$null
    Write-Host "Database created successfully" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Failed to create database" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}

# Initialize tables using SQLAlchemy
Write-Host ""
Write-Host "Initializing database tables..." -ForegroundColor Yellow

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptDir
$backendPath = Join-Path $projectRoot "backend"

Set-Location $backendPath

# Create virtual environment if not exists
if (-not (Test-Path "venv")) {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

# Activate and install dependencies
& .\venv\Scripts\Activate.ps1
pip install -q -r requirements.txt

# Run initialization
$env:PYTHONPATH = $backendPath
try {
    python -c "
from app.database import init_db
from app.config import get_settings

print('Connecting to database...')
init_db()
print('Tables created successfully!')
"
    Write-Host "Tables initialized successfully" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Failed to initialize tables" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Database Initialization Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Database: $DB_NAME" -ForegroundColor White
Write-Host "Tables: tasks, audit_logs" -ForegroundColor White
Write-Host ""
Write-Host "You can now start the application with:" -ForegroundColor Yellow
Write-Host "  .\scripts\dev.ps1" -ForegroundColor Cyan
Write-Host ""
