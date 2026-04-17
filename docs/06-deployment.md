# 6) 本地运行步骤

## 6.1 环境要求

### 必需组件

| 组件 | 版本 | 用途 |
|------|------|------|
| Python | 3.11+ | 后端运行环境 |
| Node.js | 18+ | 前端构建和运行 |
| MySQL | 8.x | 数据持久化 |
| npm | 9+ | 前端包管理 |

### 验证安装

```bash
# 验证 Python
python --version  # 应显示 3.11 或更高

# 验证 Node.js
node --version    # 应显示 v18 或更高
npm --version     # 应显示 9 或更高

# 验证 MySQL
mysql --version   # 应显示 8.x
```

---

## 6.2 数据库准备

### 6.2.1 启动 MySQL

确保 MySQL 服务正在运行:

**Windows:**
```powershell
# 检查 MySQL 服务状态
Get-Service MySQL*

# 启动 MySQL 服务 (如未运行)
Start-Service MySQL80
```

**Linux:**
```bash
# 检查 MySQL 状态
sudo systemctl status mysql

# 启动 MySQL
sudo systemctl start mysql
```

**macOS:**
```bash
# 使用 Homebrew 安装的 MySQL
brew services start mysql
```

### 6.2.2 创建数据库

使用提供的脚本自动创建:

**Windows:**
```powershell
.\scripts\init-db.ps1
```

**Linux/macOS:**
```bash
./scripts/init-db.sh
```

**或手动创建:**

```bash
# 连接到 MySQL
mysql -u root -p111111

# 创建数据库
CREATE DATABASE IF NOT EXISTS taskboard_dev 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

# 退出
exit
```

**连接信息:**
- 主机: `localhost`
- 端口: `3306`
- 用户名: `root`
- 密码: `111111`
- 数据库: `taskboard_dev`

---

## 6.3 快速启动（推荐）

使用一键启动脚本同时启动后端和前端:

### Windows

```powershell
# 在项目根目录执行
.\scripts\dev.ps1
```

脚本将自动:
1. 检查 MySQL 连接
2. 创建 Python 虚拟环境 (如不存在)
3. 安装后端依赖
4. 初始化数据库表
5. 启动 FastAPI 服务 (http://localhost:8000)
6. 安装前端依赖 (如不存在)
7. 启动 Vite 开发服务器 (http://localhost:5173)

### Linux / macOS

```bash
# 在项目根目录执行
./scripts/dev.sh
```

**注意:** 首次运行可能需要几分钟来安装依赖。

---

## 6.4 手动启动

如需分别启动前后端服务，按以下步骤操作:

### 6.4.1 启动后端

```bash
# 进入后端目录
cd backend

# 创建虚拟环境 (首次)
python -m venv venv

# 激活虚拟环境
# Windows:
.\venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 初始化数据库表
$env:PYTHONPATH = "."  # Windows
export PYTHONPATH="."  # Linux/macOS
python -c "from app.database import init_db; init_db()"

# 启动服务
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

后端服务地址: http://localhost:8000

API 文档: http://localhost:8000/docs

### 6.4.2 启动前端

在另一个终端窗口:

```bash
# 进入前端目录
cd frontend

# 安装依赖 (首次)
npm install

# 启动开发服务器
npm run dev
```

前端地址: http://localhost:5173

---

## 6.5 验证安装

### 6.5.1 检查后端健康

```bash
curl http://localhost:8000/health
```

预期响应:
```json
{"status": "healthy"}
```

### 6.5.2 测试 MCP 接口

```bash
# 创建测试任务
curl -X POST "http://localhost:8000/mcp/tools/create_task" \
  -d "task_id=test-verify" \
  -d "owner=developer" \
  -d "by=admin" \
  -d "payload={\"title\":\"Verification Task\"}"

# 列出任务
curl -X POST "http://localhost:8000/mcp/tools/list_tasks"
```

### 6.5.3 访问 Web UI

打开浏览器访问: http://localhost:5173

应看到 Task Board 界面，包含:
- 导航栏: Board / Create Task / Audit Logs
- 看板视图: 按状态分列 (To Do / Doing / Blocked / Done / Conditional Approval)

---

## 6.6 故障排除

### 问题 1: MySQL 连接失败

**症状:**
```
ERROR: Cannot connect to MySQL
```

**解决:**
```bash
# 检查 MySQL 是否运行
# Windows:
Get-Service MySQL*

# Linux:
sudo systemctl status mysql

# 检查连接参数
mysql -h localhost -P 3306 -u root -p111111 -e "SELECT 1;"

# 如密码不同，修改 backend/app/config.py 中的 DATABASE_URL
```

### 问题 2: 端口被占用

**症状:**
```
Address already in use
```

**解决:**
```bash
# 查找占用 8000 端口的进程
# Windows:
netstat -ano | findstr :8000

# Linux/macOS:
lsof -i :8000

# 终止进程或修改端口
# 后端: 修改 app/config.py 中的 API_PORT
# 前端: 修改 vite.config.ts 中的 port
```

### 问题 3: Python 依赖安装失败

**症状:**
```
ERROR: Could not build wheels for ...
```

**解决:**
```bash
# 升级 pip
pip install --upgrade pip

# 安装编译工具
# Windows: 安装 Visual C++ Build Tools
# Linux: sudo apt-get install python3-dev build-essential
# macOS: xcode-select --install

# 或使用预编译包
pip install --only-binary :all: -r requirements.txt
```

### 问题 4: 前端依赖安装失败

**症状:**
```
npm ERR! code ECONNRESET
```

**解决:**
```bash
# 使用淘宝镜像
npm config set registry https://registry.npmmirror.com

# 清除缓存重试
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

### 问题 5: 数据库表未创建

**症状:**
```
Table 'taskboard_dev.tasks' doesn't exist
```

**解决:**
```bash
# 手动初始化
cd backend
python -c "
from app.database import init_db
init_db()
print('Database initialized')
"
```

---

## 6.7 生产环境部署建议

### 后端部署

```bash
# 使用生产级服务器
pip install gunicorn

# 启动 (Linux)
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app --bind 0.0.0.0:8000

# 或使用 systemd/supervisor 管理进程
```

### 前端部署

```bash
# 构建生产版本
cd frontend
npm run build

# 部署 dist/ 目录到静态服务器 (nginx, Apache, CDN)
```

### 环境变量配置

创建 `.env` 文件:

```bash
# Database
DATABASE_URL=mysql+pymysql://root:111111@localhost:3306/taskboard_dev

# API
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=false

# Frontend (build time)
VITE_API_URL=http://localhost:8000
```

---

## 6.8 开发工作流

### 日常开发

```bash
# 1. 启动所有服务
.\scripts\dev.ps1  # Windows
./scripts/dev.sh   # Linux/Mac

# 2. 在浏览器中访问 http://localhost:5173

# 3. 修改代码，服务会自动重载

# 4. 运行测试
# 后端:
cd backend && pytest tests/ -v

# 前端:
cd frontend && npm run test:e2e
```

### 数据库迁移 (可选)

如需使用 Alembic 进行数据库迁移:

```bash
cd backend

# 创建迁移
alembic revision --autogenerate -m "description"

# 应用迁移
alembic upgrade head

# 回滚
alembic downgrade -1
```
