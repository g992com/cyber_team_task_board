# 测试代码与测试脚本

## 后端测试

### 测试框架

- pytest + pytest-asyncio
- SQLite 内存数据库（测试隔离）

### 测试文件

#### test_services.py - 服务层测试

```python
# 测试创建任务
class TestCreateTask:
    def test_create_task_success(self, service):
        data = TaskCreate(
            task_id="TASK-001",
            owner_role="developer",
            by="user1",
            payload={"title": "Test Task", "description": "A test task"}
        )
        task = service.create_task(data)
        assert task.task_id == "TASK-001"
        assert task.status == TaskStatus.TODO

    def test_create_task_duplicate_without_force(self, service):
        # 测试重复创建失败
        ...

    def test_create_task_duplicate_with_force(self, service):
        # 测试强制覆盖
        ...

# 测试认领任务
class TestClaimTask:
    def test_claim_task_success(self, service):
        ...

    def test_claim_task_permission_denied(self, service):
        # 非 owner 认领失败
        ...

    def test_claim_task_with_placeholder(self, service):
        # 占位符检测
        ...

# 测试更新任务
class TestUpdateTask:
    def test_update_task_to_blocked(self, service):
        ...

    def test_update_task_blocked_without_blocker(self, service):
        # blocked 状态缺少 blocker
        ...

    def test_update_task_conditional_approval_creates_rereview(self, service):
        # conditional_approval 自动创建 re-review
        ...

# 测试权限
class TestPermission:
    def test_admin_can_claim_any_task(self, service):
        ...

# 测试审计日志
class TestAuditLog:
    def test_audit_log_created_on_create(self, service):
        ...

# 测试卡片陈旧
class TestCardStale:
    def test_stale_card_cannot_claim(self, service):
        ...
```

#### test_api.py - API 测试

```python
class TestMCPEndpoints:
    def test_create_task(self, client):
        response = client.post("/mcp/create_task", json={...})
        assert response.json()["success"] is True

    def test_list_tasks(self, client):
        ...

    def test_claim_task(self, client):
        ...

class TestRESTEndpoints:
    def test_create_task(self, client):
        ...

    def test_update_task(self, client):
        ...
```

### 运行测试

```bash
cd backend

# 激活虚拟环境
source venv/bin/activate  # Linux
.\venv\Scripts\activate   # Windows

# 运行所有测试
pytest tests/ -v

# 运行带覆盖率
pytest tests/ -v --cov=app

# 运行单个测试文件
pytest tests/test_services.py -v
```

---

## 前端 E2E 测试

### 测试框架

- Playwright

### 测试文件

#### task-board.spec.ts

```typescript
test.describe('Task Board E2E Tests', () => {
  test('should display kanban board', async ({ page }) => {
    await page.goto('/');
    await expect(page.locator('h1')).toContainText('Task Board');
    await expect(page.locator('.kanban-column')).toHaveCount(5);
  });

  test('should create a new task', async ({ page }) => {
    await page.click('text=Create Task');
    await page.fill('input[placeholder="e.g., TASK-001"]', 'E2E-TASK-001');
    // ...
  });

  test('should filter tasks by status', async ({ page }) => {
    // ...
  });

  test('should navigate to audit logs', async ({ page }) => {
    // ...
  });
});
```

### 运行测试

```bash
cd e2e

# 安装依赖
npm install

# 安装 Playwright 浏览器
npx playwright install

# 运行测试
npm test

# 带 UI 运行
npm run test:ui
```

---

## 测试覆盖率

### 后端测试结果

```
32 passed, 67 warnings
```

覆盖场景：
- ✅ 创建任务（成功/重复/强制覆盖/无效 payload）
- ✅ 认领任务（成功/权限拒绝/状态错误/占位符/陈旧卡片）
- ✅ 更新任务（blocked/done/conditional_approval）
- ✅ 权限控制（admin 全局权限）
- ✅ 审计日志（成功/失败记录）
- ✅ 看板摘要
- ✅ 卡片陈旧检测
