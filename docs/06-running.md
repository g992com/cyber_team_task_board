# 本地运行步骤

## 前置条件

1. **MySQL 8.x** 已安装并运行
   - 服务器地址：localhost
   - 端口：3306
   - 用户名：root
   - 密码：111111

2. **Python 3.11+** 已安装

3. **Node.js 18+** 已安装

---

## Windows 启动步骤

### 方式一：一键启动脚本

```powershell
# 1. 创建数据库
mysql -u root -p111111 -e "CREATE DATABASE IF NOT EXISTS taskboard_dev CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 2. 运行启动脚本
.\scripts\dev.ps1
```

### 方式二：手动启动

```powershell
# 1. 创建数据库
mysql -u root -p111111 -e "CREATE DATABASE IF NOT EXISTS taskboard_dev CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 2. 启动后端
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -e ".[dev]"
python -m app.init_db
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 3. 新开终端，启动前端
cd frontend
npm install
npm run dev
```

---

## Linux 启动步骤

### 方式一：一键启动脚本

```bash
# 1. 创建数据库
mysql -u root -p111111 -e "CREATE DATABASE IF NOT EXISTS taskboard_dev CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 2. 添加执行权限
chmod +x scripts/dev.sh

# 3. 运行启动脚本
./scripts/dev.sh
```

### 方式二：手动启动

```bash
# 1. 创建数据库
mysql -u root -p111111 -e "CREATE DATABASE IF NOT EXISTS taskboard_dev CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 2. 启动后端
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -e ".[dev]"
python -m app.init_db
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 3. 新开终端，启动前端
cd frontend
npm install
npm run dev
```

---

## 使用 Makefile（Linux）

```bash
# 安装依赖
make install

# 初始化数据库
make init-db

# 启动开发服务器
make dev

# 运行测试
make test

# 仅运行后端测试
make test-backend

# 清理
make clean
```

---

## 访问地址

启动成功后：

| 服务 | 地址 |
|------|------|
| 前端应用 | http://localhost:3000 |
| 后端 API | http://localhost:8000 |
| API 文档 | http://localhost:8000/docs |
| ReDoc 文档 | http://localhost:8000/redoc |

---

## 数据库初始化

### 首次运行

数据库表会在首次启动时自动创建。也可以手动初始化：

```bash
cd backend
python -m app.init_db
```

### 重置数据库

```bash
cd backend
python -m app.init_db --drop  # 删除并重建所有表
```

---

## 环境变量配置（可选）

创建 `backend/.env` 文件覆盖默认配置：

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=111111
DB_NAME=taskboard_dev
```

---

## 常见问题

### MySQL 连接失败

确保 MySQL 服务正在运行：
```bash
# Linux
sudo systemctl start mysql

# Windows（服务管理器）
net start mysql
```

### 端口被占用

```bash
# 查看端口占用
# Linux
lsof -i :8000
lsof -i :3000

# Windows
netstat -ano | findstr :8000
netstat -ano | findstr :3000
```

### 前端代理不生效

确保 `frontend/vite.config.ts` 中的代理配置正确：
```typescript
server: {
  proxy: {
    '/api': { target: 'http://localhost:8000' },
    '/mcp': { target: 'http://localhost:8000' },
  }
}
```
