#!/bin/bash
set -e

echo "=== Task Board Development Startup ==="

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$(cd "$SCRIPT_DIR/../backend" && pwd)"
FRONTEND_DIR="$(cd "$SCRIPT_DIR/../frontend" && pwd)"

echo "Checking MySQL connection..."
if mysql -u root -p111111 -e "SELECT 1" &>/dev/null; then
    echo "MySQL connection OK"
else
    echo "Warning: MySQL connection failed. Please ensure MySQL is running."
    echo "Connection info: localhost:3306, user: root, password: 111111"
fi

echo ""
echo "Creating database if not exists..."
mysql -u root -p111111 -e "CREATE DATABASE IF NOT EXISTS taskboard_dev CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;" 2>/dev/null || echo "Could not create database. Please create manually: CREATE DATABASE taskboard_dev;"

echo ""
echo "Starting Backend..."
cd "$BACKEND_DIR"

if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing dependencies..."
pip install -e ".[dev]" --quiet

echo "Initializing database..."
python -m app.init_db

echo "Starting FastAPI server on port 8000..."
gnome-terminal -- bash -c "cd '$BACKEND_DIR' && source venv/bin/activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000; exec bash" 2>/dev/null || \
xterm -e "cd '$BACKEND_DIR' && source venv/bin/activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000; bash" 2>/dev/null || \
( uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 & )

echo ""
echo "Starting Frontend..."
cd "$FRONTEND_DIR"

if [ ! -d "node_modules" ]; then
    echo "Installing npm dependencies..."
    npm install
fi

echo "Starting Vite dev server on port 3000..."
gnome-terminal -- bash -c "cd '$FRONTEND_DIR' && npm run dev; exec bash" 2>/dev/null || \
xterm -e "cd '$FRONTEND_DIR' && npm run dev; bash" 2>/dev/null || \
( npm run dev & )

echo ""
echo "=== Services Started ==="
echo "Backend API:  http://localhost:8000"
echo "API Docs:     http://localhost:8000/docs"
echo "Frontend:     http://localhost:3000"
echo ""
echo "Press Enter to exit this window (services will continue running)..."
read
