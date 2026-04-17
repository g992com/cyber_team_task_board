#!/bin/bash

# Database Initialization Script (Bash)
# Creates the taskboard_dev database and initializes tables

set -e

# Colors
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
RED='\033[0;31m'
CYAN='\033[0;36m'
WHITE='\033[1;37m'
NC='\033[0m' # No Color

echo "========================================"
echo -e "${CYAN}Task Board Database Initialization${NC}"
echo "========================================"
echo ""

# MySQL connection parameters
MYSQL_HOST="localhost"
MYSQL_PORT=3306
MYSQL_USER="root"
MYSQL_PASS="111111"
DB_NAME="taskboard_dev"

echo -e "${YELLOW}MySQL Connection: $MYSQL_USER@$MYSQL_HOST:$MYSQL_PORT${NC}"
echo -e "${YELLOW}Database: $DB_NAME${NC}"
echo ""

# Test MySQL connection
echo -e "${YELLOW}Testing MySQL connection...${NC}"
if mysql -h $MYSQL_HOST -P $MYSQL_PORT -u $MYSQL_USER -p$MYSQL_PASS -e "SELECT 1;" > /dev/null 2>&1; then
    echo -e "${GREEN}MySQL connection successful${NC}"
else
    echo -e "${RED}ERROR: Cannot connect to MySQL${NC}"
    echo -e "${RED}Please ensure MySQL is running and credentials are correct${NC}"
    exit 1
fi

# Create database
echo ""
echo -e "${YELLOW}Creating database '$DB_NAME'...${NC}"
mysql -h $MYSQL_HOST -P $MYSQL_PORT -u $MYSQL_USER -p$MYSQL_PASS -e "
    CREATE DATABASE IF NOT EXISTS $DB_NAME 
    CHARACTER SET utf8mb4 
    COLLATE utf8mb4_unicode_ci;
" 2>/dev/null

echo -e "${GREEN}Database created successfully${NC}"

# Initialize tables using SQLAlchemy
echo ""
echo -e "${YELLOW}Initializing database tables...${NC}"

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
BACKEND_PATH="$PROJECT_ROOT/backend"

cd "$BACKEND_PATH"

# Create virtual environment if not exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating Python virtual environment...${NC}"
    python3 -m venv venv
fi

# Activate and install dependencies
source venv/bin/activate
pip install -q -r requirements.txt

# Run initialization
export PYTHONPATH="$BACKEND_PATH"
python -c "
from app.database import init_db
from app.config import get_settings

print('Connecting to database...')
init_db()
print('Tables created successfully!')
"

echo -e "${GREEN}Tables initialized successfully${NC}"

echo ""
echo "========================================"
echo -e "${GREEN}Database Initialization Complete!${NC}"
echo "========================================"
echo ""
echo -e "${WHITE}Database: $DB_NAME${NC}"
echo -e "${WHITE}Tables: tasks, audit_logs${NC}"
echo ""
echo -e "${YELLOW}You can now start the application with:${NC}"
echo -e "${CYAN}  ./scripts/dev.sh${NC}"
echo ""
