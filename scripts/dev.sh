#!/bin/bash

# Task Board Development Startup Script (Bash)
# This script starts both the backend API and frontend dev server

set -e

echo "========================================"
echo "Task Board Development Environment"
echo "========================================"
echo ""

# Colors
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
RED='\033[0;31m'
CYAN='\033[0;36m'
WHITE='\033[1;37m'
NC='\033[0m' # No Color

# Check if MySQL is running
echo -e "${YELLOW}Checking MySQL connection...${NC}"
if mysql -h localhost -P 3306 -u root -p111111 -e "SELECT 1;" > /dev/null 2>&1; then
    echo -e "${GREEN}MySQL is running and accessible${NC}"
else
    echo -e "${RED}WARNING: Could not connect to MySQL. Please ensure MySQL is running on localhost:3306${NC}"
    echo -e "${YELLOW}Connection info: root/111111@localhost:3306${NC}"
    echo ""
    echo -e "${CYAN}To create the database, run:${NC}"
    echo -e "${WHITE}  mysql -u root -p111111 -e \"CREATE DATABASE IF NOT EXISTS taskboard_dev CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;\"${NC}"
    echo ""
fi

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Cleanup function
cleanup() {
    echo ""
    echo -e "${YELLOW}Shutting down services...${NC}"
    if [ -n "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
    fi
    if [ -n "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
    fi
    exit 0
}

trap cleanup SIGINT SIGTERM

# Start Backend
echo -e "${GREEN}Starting Backend (FastAPI)...${NC}"
BACKEND_PATH="$PROJECT_ROOT/backend"
cd "$BACKEND_PATH"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating Python virtual environment...${NC}"
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

echo -e "${YELLOW}Installing backend dependencies...${NC}"
pip install -q -r requirements.txt

echo -e "${YELLOW}Initializing database...${NC}"
export PYTHONPATH="$BACKEND_PATH"
python -c "from app.database import init_db; init_db()" 2>/dev/null || true

echo -e "${GREEN}Starting FastAPI server on http://localhost:8000${NC}"
export PYTHONPATH="$BACKEND_PATH"
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# Wait for backend to start
sleep 3

# Start Frontend
echo -e "${GREEN}Starting Frontend (Vite)...${NC}"
FRONTEND_PATH="$PROJECT_ROOT/frontend"
cd "$FRONTEND_PATH"

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}Installing frontend dependencies...${NC}"
    npm install
fi

echo -e "${GREEN}Starting Vite dev server on http://localhost:5173${NC}"
npm run dev &
FRONTEND_PID=$!

echo ""
echo "========================================"
echo -e "${GREEN}Services Started!${NC}"
echo "========================================"
echo -e "${WHITE}API:      http://localhost:8000${NC}"
echo -e "${WHITE}API Docs: http://localhost:8000/docs${NC}"
echo -e "${WHITE}Web UI:   http://localhost:5173${NC}"
echo ""
echo -e "${YELLOW}Press Ctrl+C to stop all services${NC}"
echo ""

# Wait for processes
wait
