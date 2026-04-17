# Task Board Web Application

A full-stack Task Board application for AI agents (via MCP tools) and human supervision (via Web UI).

## Features

- **MCP Tools API**: For AI agents to interact with tasks programmatically
- **Web UI**: React-based interface for human supervision and task management
- **Audit Logging**: All operations are logged for accountability
- **Concurrency Control**: Thread-safe operations with locking mechanisms
- **State Machine**: Enforced task status transitions with validation

## Technology Stack

- **Backend**: Python 3.11 + FastAPI
- **Frontend**: React + Vite + TypeScript
- **Database**: MySQL 8.x
- **Testing**: pytest (backend) + Playwright (frontend E2E)

## Project Structure

```
task-board/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI application
│   │   ├── models.py            # SQLAlchemy models & Pydantic schemas
│   │   ├── services.py          # Business logic
│   │   ├── database.py          # Database connection
│   │   ├── markdown_renderer.py # Markdown generation
│   │   ├── audit.py             # Audit logging
│   │   ├── concurrency.py       # Concurrency control
│   │   └── config.py            # Configuration
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_services.py
│   │   ├── test_api.py
│   │   └── test_concurrency.py
│   ├── requirements.txt
│   └── alembic.ini
├── frontend/
│   ├── src/
│   │   ├── main.tsx
│   │   ├── App.tsx
│   │   ├── App.css
│   │   ├── index.css
│   │   ├── types.ts
│   │   ├── api.ts
│   │   └── pages/
│   │       ├── BoardPage.tsx
│   │       ├── BoardPage.css
│   │       ├── TaskDetailPage.tsx
│   │       ├── TaskDetailPage.css
│   │       ├── CreateTaskPage.tsx
│   │       ├── CreateTaskPage.css
│   │       ├── AuditPage.tsx
│   │       └── AuditPage.css
│   ├── e2e/
│   │   └── task-board.spec.ts
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── playwright.config.ts
├── scripts/
│   ├── dev.ps1                  # Windows dev startup
│   ├── dev.sh                   # Linux/Mac dev startup
│   ├── init-db.ps1              # Windows DB init
│   └── init-db.sh               # Linux/Mac DB init
└── README.md
```

## Prerequisites

1. **MySQL 8.x** running on localhost:3306
2. **Python 3.11+**
3. **Node.js 18+**

## Database Setup

### Create Database

**Windows:**
```powershell
mysql -u root -p111111 -e "CREATE DATABASE IF NOT EXISTS taskboard_dev CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

**Linux/Mac:**
```bash
mysql -u root -p111111 -e "CREATE DATABASE IF NOT EXISTS taskboard_dev CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

Or use the provided script:

**Windows:**
```powershell
.\scripts\init-db.ps1
```

**Linux/Mac:**
```bash
./scripts/init-db.sh
```

## Running the Application

### Development Mode (Windows)
```powershell
.\scripts\dev.ps1
```

### Development Mode (Linux/Mac)
```bash
./scripts/dev.sh
```

This starts:
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Frontend: http://localhost:5173

### Manual Start

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or .\venv\Scripts\activate  # Windows
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## MCP Tools API

The MCP (Model Context Protocol) tools API provides programmatic access for AI agents:

| Tool | Method | Endpoint | Description |
|------|--------|----------|-------------|
| list_tasks | POST | /mcp/tools/list_tasks | List tasks with filters |
| get_task_detail | POST | /mcp/tools/get_task_detail | Get task details |
| claim_task | POST | /mcp/tools/claim_task | Claim a task (todo→doing) |
| update_task | POST | /mcp/tools/update_task | Update task status |
| create_task | POST | /mcp/tools/create_task | Create a new task |
| get_board_summary | POST | /mcp/tools/get_board_summary | Get board statistics |
| get_policy | POST | /mcp/tools/get_policy | Get rules and policy |

### Example Usage

```bash
# Create a task
curl -X POST "http://localhost:8000/mcp/tools/create_task" \
  -d "task_id=task-001" \
  -d "owner=developer" \
  -d "by=admin" \
  -d "payload={\"title\":\"My Task\"}"

# List tasks
curl -X POST "http://localhost:8000/mcp/tools/list_tasks"

# Claim a task
curl -X POST "http://localhost:8000/mcp/tools/claim_task" \
  -d "task_id=task-001" \
  -d "by=developer"
```

## Task State Machine

```
todo → doing → done
  ↓      ↓
blocked  → conditional_approval → (auto-creates re-review task)
```

**Rules:**
- `claim`: Only owner can claim; task must be in `todo` status
- `blocked`: Must provide a blocker reason
- `conditional_approval`: Automatically creates a re-review task
- `done`: Can add result links

## Testing

### Backend Tests
```bash
cd backend
pytest tests/ -v
```

### Frontend E2E Tests
```bash
cd frontend
npm install
npx playwright install
npm run test:e2e
```

## Web UI Features

- **Board Page**: Kanban-style board with status columns
- **Task Detail**: View payload, markdown, and perform actions
- **Create Task**: Form to create new tasks
- **Audit Logs**: View operation history
- **Supervision Alerts**: Warnings for stale tasks, multiple doing tasks, etc.

## Configuration

Environment variables (via `.env` file):
```
DATABASE_URL=mysql+pymysql://root:111111@localhost:3306/taskboard_dev
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=true
```

## License

MIT
