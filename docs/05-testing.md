# 5) 测试代码与测试脚本

## 5.1 后端测试

### 5.1.1 测试结构

```
backend/tests/
├── __init__.py
├── conftest.py              # pytest 配置和 fixtures
├── test_services.py         # 服务层单元测试
├── test_api.py              # API 接口测试
└── test_concurrency.py      # 并发测试
```

### 5.1.2 运行测试

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 运行所有测试
pytest tests/ -v

# 运行特定测试文件
pytest tests/test_services.py -v
pytest tests/test_api.py -v
pytest tests/test_concurrency.py -v

# 运行特定测试类
pytest tests/test_services.py::TestCreateTask -v

# 运行特定测试方法
pytest tests/test_services.py::TestCreateTask::test_create_task_success -v

# 生成覆盖率报告
pytest tests/ --cov=app --cov-report=html
```

### 5.1.3 测试覆盖范围

| 测试文件 | 测试数量 | 覆盖功能 |
|---------|---------|---------|
| test_services.py | 15+ | 任务创建、认领、更新、查询、策略 |
| test_api.py | 18+ | MCP 接口、REST API、错误处理 |
| test_concurrency.py | 4+ | 并发控制、锁机制、数据一致性 |

**总计**: 37 个测试用例

### 5.1.4 关键测试用例说明

#### 服务层测试 (test_services.py)

```python
class TestCreateTask:
    """任务创建测试"""
    
    def test_create_task_success(self, db: Session):
        """测试成功创建任务"""
        task = TaskService.create_task(
            db=db,
            task_id="test-001",
            owner_role="full-stack-developer",
            by="admin",
            payload={"title": "Test Task"}
        )
        assert task["task_id"] == "test-001"
        assert task["status"] == "todo"
    
    def test_create_task_duplicate_without_force(self, db: Session):
        """测试重复创建任务（无 force 标志）"""
        # 应抛出 TASK_EXISTS 错误
    
    def test_create_task_duplicate_with_force(self, db: Session):
        """测试强制覆盖已存在任务"""
        # force=True 时应成功覆盖

class TestClaimTask:
    """任务认领测试"""
    
    def test_claim_task_success(self, db: Session):
        """测试成功认领任务"""
        # 验证状态变为 doing
    
    def test_claim_task_wrong_owner(self, db: Session):
        """测试非所有者认领失败"""
        # 应抛出 PermissionError
    
    def test_claim_task_stale(self, db: Session):
        """测试认领陈旧任务失败"""
        # 应抛出 StaleTaskError

class TestUpdateTask:
    """任务更新测试"""
    
    def test_update_task_to_blocked_requires_blocker(self, db: Session):
        """测试设置 blocked 状态必须提供 blocker"""
    
    def test_update_task_conditional_approval_creates_rereview(self, db: Session):
        """测试 conditional_approval 自动创建 re-review 任务"""
```

#### API 测试 (test_api.py)

```python
class TestMCPAPI:
    """MCP 工具接口测试"""
    
    def test_mcp_create_task(self, client: TestClient):
        """测试 MCP 创建任务"""
    
    def test_mcp_claim_task(self, client: TestClient):
        """测试 MCP 认领任务"""
    
    def test_mcp_claim_task_wrong_owner(self, client: TestClient):
        """测试 MCP 认领权限错误"""
        # 验证返回 PERMISSION_DENIED

class TestRESTAPI:
    """REST API 测试"""
    
    def test_create_task_rest(self, client: TestClient):
        """测试 REST 创建任务"""
    
    def test_get_supervision_alerts_rest(self, client: TestClient):
        """测试监督告警接口"""
```

#### 并发测试 (test_concurrency.py)

```python
class TestConcurrency:
    """并发控制测试"""
    
    def test_concurrent_claim_same_task(self, db: Session):
        """测试并发认领同一任务"""
        # 验证只有一个 claim 成功
    
    def test_concurrent_updates_dont_corrupt_data(self, db: Session):
        """测试并发更新不损坏数据"""
        # 验证结果无重复、无丢失
    
    def test_conditional_approval_creates_rereview_atomic(self, db: Session):
        """测试 conditional_approval 原子性"""
        # 验证原任务和 re-review 任务同时创建
```

### 5.1.5 测试配置 (conftest.py)

```python
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.models import Base
from app.database import get_db
from app.main import app
from fastapi.testclient import TestClient

# 使用 SQLite 内存数据库进行测试
TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db():
    """为每个测试创建全新的数据库会话"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(db):
    """创建测试客户端，覆盖数据库依赖"""
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
```

---

## 5.2 前端 E2E 测试

### 5.2.1 测试结构

```
frontend/
├── e2e/
│   └── task-board.spec.ts    # Playwright 测试文件
└── playwright.config.ts      # Playwright 配置
```

### 5.2.2 运行测试

```bash
cd frontend

# 安装依赖
npm install

# 安装 Playwright 浏览器
npx playwright install

# 运行所有 E2E 测试
npm run test:e2e

# 运行测试并显示 UI
npm run test:e2e:ui

# 调试特定测试
npx playwright test --debug
```

### 5.2.3 测试覆盖范围

| 测试场景 | 说明 |
|---------|------|
| 页面导航 | 验证所有页面可正常访问 |
| 创建任务 | 通过表单创建新任务 |
| 查看任务 | 点击任务卡片进入详情页 |
| 认领任务 | 在详情页执行 claim 操作 |
| 过滤任务 | 使用过滤器筛选任务 |
| 审计日志 | 查看操作历史 |
| 监督告警 | 验证告警提示显示 |
| MCP 接口 | 验证 API 可访问性 |

### 5.2.4 关键测试用例

```typescript
import { test, expect } from '@playwright/test';

test.describe('Task Board E2E Tests', () => {
  
  test('should create a new task', async ({ page }) => {
    // 导航到创建页面
    await page.click('text=Create Task');
    
    // 填写表单
    const taskId = `e2e-task-${Date.now()}`;
    await page.fill('input[name="task_id"]', taskId);
    await page.fill('input[name="owner_role"]', 'full-stack-developer');
    await page.fill('input[name="title"]', 'E2E Test Task');
    await page.fill('input[name="by"]', 'e2e-tester');
    
    // 提交表单
    await page.click('button[type="submit"]');
    
    // 验证成功消息
    await expect(page.locator('.alert-success'))
      .toContainText('created successfully');
  });
  
  test('should claim a task', async ({ page }) => {
    // 先创建任务
    // ...
    
    // 进入任务详情
    await page.click(`text=${taskId}`);
    
    // 设置 actor 并 claim
    await page.fill('input[placeholder="Enter your role"]', 'developer');
    await page.click('button:has-text("Claim Task")');
    
    // 验证成功
    await expect(page.locator('.alert-success'))
      .toContainText('claimed successfully');
  });
  
  test('MCP endpoints should be accessible', async ({ request }) => {
    // 测试 MCP 创建任务
    const createResponse = await request.post('/mcp/tools/create_task', {
      params: {
        task_id: 'mcp-e2e-001',
        owner: 'developer',
        by: 'e2e-test',
        payload: JSON.stringify({ title: 'MCP E2E Test' })
      }
    });
    expect(createResponse.ok()).toBeTruthy();
    
    const data = await createResponse.json();
    expect(data.success).toBe(true);
  });
});
```

### 5.2.5 Playwright 配置

```typescript
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: 'list',
  use: {
    baseURL: 'http://localhost:5173',
    trace: 'on-first-retry',
  },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],
  webServer: {
    command: 'npm run dev',
    url: 'http://localhost:5173',
    reuseExistingServer: !process.env.CI,
  },
});
```

---

## 5.3 验收测试脚本

### 5.3.1 用例 1: 完整任务生命周期

```bash
#!/bin/bash
# test_case_1.sh - 完整任务生命周期测试

echo "=== Test Case 1: Task Lifecycle ==="

# 1. Create task
echo "1. Creating task..."
curl -s -X POST "http://localhost:8000/mcp/tools/create_task" \
  -d "task_id=tc1-task" \
  -d "owner=developer" \
  -d "by=admin" \
  -d "payload={\"title\":\"TC1 Task\"}"

# 2. List tasks
echo "2. Listing tasks..."
curl -s -X POST "http://localhost:8000/mcp/tools/list_tasks"

# 3. Claim task
echo "3. Claiming task..."
curl -s -X POST "http://localhost:8000/mcp/tools/claim_task" \
  -d "task_id=tc1-task" \
  -d "by=developer"

# 4. Update to blocked
echo "4. Setting blocked..."
curl -s -X POST "http://localhost:8000/mcp/tools/update_task" \
  -d "task_id=tc1-task" \
  -d "by=developer" \
  -d "status=blocked" \
  -d "blocker=Waiting for API"

# 5. Update to done
echo "5. Setting done..."
curl -s -X POST "http://localhost:8000/mcp/tools/update_task" \
  -d "task_id=tc1-task" \
  -d "by=developer" \
  -d "status=done"

echo "=== Test Case 1 Complete ==="
```

### 5.3.2 用例 2: Conditional Approval 自动创建 Re-review

```bash
#!/bin/bash
# test_case_2.sh - Conditional Approval 测试

echo "=== Test Case 2: Conditional Approval ==="

# Create and claim task
curl -s -X POST "http://localhost:8000/mcp/tools/create_task" \
  -d "task_id=tc2-task" \
  -d "owner=developer" \
  -d "phase=sprint-1" \
  -d "by=admin" \
  -d "payload={\"title\":\"TC2 Task\"}"

curl -s -X POST "http://localhost:8000/mcp/tools/claim_task" \
  -d "task_id=tc2-task" \
  -d "by=developer"

# Set conditional approval
echo "Setting conditional approval..."
curl -s -X POST "http://localhost:8000/mcp/tools/update_task" \
  -d "task_id=tc2-task" \
  -d "by=developer" \
  -d "status=conditional_approval"

# List tasks to verify re-review was created
echo "Listing tasks (should include re-review)..."
curl -s -X POST "http://localhost:8000/mcp/tools/list_tasks" | grep -i "rereview"

echo "=== Test Case 2 Complete ==="
```

### 5.3.3 用例 3: 权限校验

```bash
#!/bin/bash
# test_case_3.sh - 权限校验测试

echo "=== Test Case 3: Permission Check ==="

# Create task for developer
curl -s -X POST "http://localhost:8000/mcp/tools/create_task" \
  -d "task_id=tc3-task" \
  -d "owner=backend-dev" \
  -d "by=admin" \
  -d "payload={\"title\":\"TC3 Task\"}"

# Try to claim with wrong owner (should fail)
echo "Claiming with wrong owner (should fail)..."
RESPONSE=$(curl -s -X POST "http://localhost:8000/mcp/tools/claim_task" \
  -d "task_id=tc3-task" \
  -d "by=frontend-dev")

echo "Response: $RESPONSE"
echo "$RESPONSE" | grep -q "PERMISSION_DENIED" && echo "✓ Permission check works" || echo "✗ Permission check failed"

echo "=== Test Case 3 Complete ==="
```

### 5.3.4 用例 4: 卡片陈旧拦截

```bash
#!/bin/bash
# test_case_4.sh - 陈旧任务拦截测试

# 此测试需要直接操作数据库模拟陈旧状态
# 或使用 API 更新 payload 后尝试 claim

echo "=== Test Case 4: Stale Task Prevention ==="
echo "Note: This test requires direct database manipulation"
echo "1. Create a task"
echo "2. Update payload directly in DB (bypassing markdown render)"
echo "3. Try to claim - should fail with STALE_TASK"
echo "=== Test Case 4 Complete ==="
```

### 5.3.5 用例 5: 并发测试

```bash
#!/bin/bash
# test_case_5.sh - 并发测试

echo "=== Test Case 5: Concurrency ==="

# Create task
curl -s -X POST "http://localhost:8000/mcp/tools/create_task" \
  -d "task_id=tc5-task" \
  -d "owner=developer" \
  -d "by=admin" \
  -d "payload={\"title\":\"TC5 Task\"}"

# Simulate concurrent claims (in background)
echo "Simulating concurrent claims..."
for i in {1..5}; do
  curl -s -X POST "http://localhost:8000/mcp/tools/claim_task" \
    -d "task_id=tc5-task" \
    -d "by=developer" &
done

wait

# Check final status
echo "Final status:"
curl -s -X POST "http://localhost:8000/mcp/tools/get_task_detail" \
  -d "task_id=tc5-task"

echo "=== Test Case 5 Complete ==="
```

---

## 5.4 持续集成建议

### GitHub Actions 示例

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: cd backend && pip install -r requirements.txt
      - run: cd backend && pytest tests/ -v --cov=app

  frontend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '18'
      - run: cd frontend && npm install
      - run: cd frontend && npx playwright install
      - run: cd frontend && npm run test:e2e
```
