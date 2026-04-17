# 项目结构

```
cyber_team_task_board/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py           # 配置管理
│   │   ├── database.py         # 数据库连接
│   │   ├── main.py             # FastAPI 入口
│   │   ├── models.py           # SQLAlchemy 模型
│   │   ├── schemas.py          # Pydantic 模式
│   │   ├── services.py         # 业务逻辑层
│   │   ├── init_db.py          # 数据库初始化脚本
│   │   └── routers/
│   │       ├── __init__.py
│   │       ├── mcp.py          # MCP 工具接口
│   │       └── api.py          # REST API
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_services.py   # 服务层测试
│   │   └── test_api.py        # API 测试
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── main.tsx
│   │   ├── App.tsx
│   │   ├── App.css
│   │   ├── api.ts             # API 客户端
│   │   ├── types.ts           # TypeScript 类型
│   │   └── components/
│   │       ├── KanbanBoard.tsx
│   │       ├── TaskDetailModal.tsx
│   │       ├── CreateTaskForm.tsx
│   │       ├── AuditLogPage.tsx
│   │       └── PolicyPage.tsx
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   └── tsconfig.json
├── e2e/
│   ├── tests/
│   │   └── task-board.spec.ts
│   ├── playwright.config.ts
│   └── package.json
├── scripts/
│   ├── dev.ps1                # Windows 启动脚本
│   └── dev.sh                 # Linux 启动脚本
├── docs/                      # 文档目录
│   ├── 01-project-structure.md
│   ├── 02-design.md
│   ├── 03-mcp-interface.md
│   ├── 04-key-code.md
│   ├── 05-testing.md
│   ├── 06-running.md
│   ├── 07-acceptance.md
│   └── 08-limitations.md
├── Makefile
└── .gitignore
```
