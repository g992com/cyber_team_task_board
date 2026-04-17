$ErrorActionPreference = "Stop"

Write-Host "=== Starting Task Board Development Environment ===" -ForegroundColor Cyan

Write-Host "`n[1/4] Creating database and tables..." -ForegroundColor Yellow
Set-Location backend
python scripts\init_db.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "Database initialization failed" -ForegroundColor Red
    exit 1
}

Write-Host "`n[2/4] Installing backend dependencies..." -ForegroundColor Yellow
pip install -q -r requirements.txt

Write-Host "`n[3/4] Starting FastAPI server on http://localhost:8000" -ForegroundColor Yellow
Start-Job -ScriptBlock {
    Set-Location $using:PWD\backend
    python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
} | Out-Null

Write-Host "`n[4/4] Installing frontend dependencies..." -ForegroundColor Yellow
Set-Location ..\frontend
npm install

Write-Host "`nStarting frontend dev server on http://localhost:3000" -ForegroundColor Yellow
npm run dev
