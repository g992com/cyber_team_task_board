#!/bin/bash
set -e

echo -e "\033[1;36m=== Starting Task Board Development Environment ===\033[0m"

echo -e "\n\033[1;33m[1/4] Creating database and tables...\033[0m"
cd backend
python3 scripts/init_db.py

echo -e "\n\033[1;33m[2/4] Installing backend dependencies...\033[0m"
pip3 install -q -r requirements.txt

echo -e "\n\033[1;33m[3/4] Starting FastAPI server on http://localhost:8000\033[0m"
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

echo -e "\n\033[1;33m[4/4] Installing frontend dependencies...\033[0m"
cd ../frontend
npm install

echo -e "\n\033[1;33mStarting frontend dev server on http://localhost:3000\033[0m"
trap "kill $BACKEND_PID 2>/dev/null; exit" INT TERM EXIT
npm run dev
