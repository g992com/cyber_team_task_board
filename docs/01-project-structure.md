# 1) 项目结构（目录树）

```
task-board/
├── backend/                      # 后端服务
│   ├── app/                      # 应用代码
│   │   ├── __init__.py
│   │   ├── main.py               # FastAPI 主应用 + MCP 接口
│   │   ├── models.py             # SQLAlchemy 模型 + Pydantic 模式
│   │   ├── services.py           # 业务逻辑服务层
│   │   ├── database.py           # 数据库连接管理
│   │   ├── markdown_renderer.py  # Markdown 渲染器
│   │   ├── audit.py              # 审计日志服务
│   │   ├── concurrency.py        # 并发控制机制
│   │   └── config.py             # 配置管理
│   ├── tests/                    # 测试代码
│   │   ├── __init__.py
│   │   ├── conftest.py           # pytest 配置和 fixtures
│   │   ├── test_services.py      # 服务层单元测试
│   │   ├── test_api.py           # API 接口测试
│   │   └── test_concurrency.py   # 并发测试
│   ├── requirements.txt          # Python 依赖
│   └── alembic.ini               # 数据库迁移配置
├── frontend/                     # 前端应用
│   ├── src/                      # 源代码
│   │   ├── pages/                # 页面组件
│   │   │   ├── BoardPage.tsx     # 看板页面
│   │   │   ├── BoardPage.css
│   │   │   ├── TaskDetailPage.tsx # 任务详情页
│   │   │   ├── TaskDetailPage.css
│   │   │   ├── CreateTaskPage.tsx # 创建任务页
│   │   │   ├── CreateTaskPage.css
│   │   │   ├── AuditPage.tsx     # 审计日志页
│   │   │   └── AuditPage.css
│   │   ├── App.tsx               # 主应用组件
│   │   ├── App.css
│   │   ├── main.tsx              # 入口文件
│   │   ├── index.css             # 全局样式
│   │   ├── types.ts              # TypeScript 类型定义
│   │   └── api.ts                # API 客户端
│   ├── e2e/                      # E2E 测试
│   │   └── task-board.spec.ts    # Playwright 测试
│   ├── package.json              # Node.js 依赖
│   ├── tsconfig.json             # TypeScript 配置
│   ├── vite.config.ts            # Vite 配置
│   ├── playwright.config.ts      # Playwright 配置
│   └── index.html                # HTML 模板
├── scripts/                      # 启动脚本
│   ├── dev.ps1                   # Windows 开发启动
│   ├── dev.sh                    # Linux/Mac 开发启动
│   ├── init-db.ps1               # Windows 数据库初始化
│   └── init-db.sh                # Linux/Mac 数据库初始化
├── docs/                         # 项目文档
│   ├── 01-project-structure.md   # 本文件
│   ├── 02-design.md              # 关键设计说明
│   ├── 03-mcp-interface.md       # MCP 接口定义
│   ├── 04-key-implementation.md  # 关键代码实现
│   ├── 05-testing.md             # 测试代码与脚本
│   ├── 06-deployment.md          # 本地运行步骤
│   ├── 07-acceptance.md          # 验收结果
│   └── 08-limitations.md         # 已知限制与改进建议
└── README.md                     # 项目说明
```

## 目录说明

### backend/
- **app/**: 核心业务逻辑
  - `main.py`: FastAPI 应用入口，包含 MCP 工具接口和 REST API
  - `services.py`: 业务规则实现，包括状态机、权限校验等
  - `models.py`: 数据模型定义
  - `audit.py`: 审计日志记录
  - `concurrency.py`: 线程锁和并发控制
- **tests/**: 单元测试和集成测试

### frontend/
- **src/pages/**: 四个主要页面（看板、详情、创建、审计）
- **e2e/**: Playwright 端到端测试

### scripts/
- 跨平台的开发和数据库初始化脚本

### docs/
- 完整的项目文档，按编号顺序阅读
