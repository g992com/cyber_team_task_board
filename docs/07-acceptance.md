# 7) 验收结果

## 7.1 规则固定验收

### A. 数据层规则

| 规则 | 要求 | 实现状态 | 验证位置 |
|------|------|---------|---------|
| 任务索引 | 全局唯一 task_id | ✅ 已实现 | `backend/app/models.py` - TaskDB.task_id (PK) |
| 任务 Payload | JSON 格式，真源数据 | ✅ 已实现 | `backend/app/models.py` - TaskDB.payload (JSON) |
| 任务卡 Markdown | 渲染视图，只读 | ✅ 已实现 | `backend/app/models.py` - TaskDB.markdown (Text) |
| Markdown 非真源 | 禁止反向解析 | ✅ 已实现 | 服务层只读取 markdown，所有写入基于 payload |

**验证证据:**
```python
# models.py
class TaskDB(Base):
    task_id = Column(String(255), primary_key=True)
    payload = Column(JSON, nullable=False)  # 真源
    markdown = Column(Text, nullable=True)   # 渲染视图
```

---

### B. 写入入口规则

| 规则 | 要求 | 实现状态 | 验证位置 |
|------|------|---------|---------|
| 统一后端入口 | 所有写操作经服务层 | ✅ 已实现 | `backend/app/services.py` - TaskService 类 |
| 禁止直接写存储 | 前端/MCP 不直接写 DB | ✅ 已实现 | 所有写操作通过 API → Service → DB |
| Markdown 只展示 | 不可作为反向真源 | ✅ 已实现 | markdown_renderer.py 只生成，不解析 |

**验证证据:**
```python
# main.py - 所有写操作调用 TaskService
@app.post("/mcp/tools/create_task")
def mcp_create_task(...):
    task = TaskService.create_task(db, ...)  # 统一入口
```

---

### C. 状态机规则

| 规则 | 要求 | 实现状态 | 验证位置 |
|------|------|---------|---------|
| 合法状态定义 | 5种状态 | ✅ 已实现 | `backend/app/models.py` - TaskStatus Enum |
| Claim 转换 | 仅 todo → doing | ✅ 已实现 | `backend/app/services.py` - claim_task() |
| Blocked 要求 | 必须提供 blocker | ✅ 已实现 | `backend/app/services.py` - update_task() |
| Done 扩展 | 可追加 result_links | ✅ 已实现 | `backend/app/services.py` - update_task() |
| Conditional Approval | 自动创建 re-review | ✅ 已实现 | `backend/app/services.py` - _create_rereview_task() |

**验证证据:**
```python
# services.py - 状态转换验证
valid_transitions = {
    TaskStatus.TODO: [TaskStatus.DOING],
    TaskStatus.DOING: [TaskStatus.BLOCKED, TaskStatus.DONE, TaskStatus.CONDITIONAL_APPROVAL],
    TaskStatus.BLOCKED: [TaskStatus.DOING, TaskStatus.DONE],
    TaskStatus.DONE: [],
    TaskStatus.CONDITIONAL_APPROVAL: []
}

# blocked 必须提供 blocker
if status == TaskStatus.BLOCKED and not blocker:
    raise ValidationError("Blocker is required...")

# conditional_approval 自动创建 re-review
if status == TaskStatus.CONDITIONAL_APPROVAL:
    TaskService._create_rereview_task(db, task, by)
```

---

### D. Claim 前就绪校验

| 规则 | 要求 | 实现状态 | 验证位置 |
|------|------|---------|---------|
| Payload 结构合法 | 关键字段非空 | ✅ 已实现 | `backend/app/markdown_renderer.py` - validate_payload() |
| 无占位符 | 卡片中无 <...> | ✅ 已实现 | `backend/app/markdown_renderer.py` - check_placeholders() |
| 非陈旧状态 | payload更新时间 ≤ markdown更新时间 | ✅ 已实现 | `backend/app/services.py` - _check_is_stale() |

**验证证据:**
```python
# services.py - claim_task()
# 1. 验证 payload
is_valid, error_msg = validate_payload(task.payload)
if not is_valid:
    raise ValidationError(error_msg)

# 2. 检查占位符
placeholders = check_placeholders(task.markdown)
if placeholders:
    raise ValidationError(f"Task contains placeholders: {placeholders}")

# 3. 检查陈旧状态
if TaskService._check_is_stale(task):
    raise StaleTaskError("Task is stale...")
```

---

### E. 权限与审计规则

| 规则 | 要求 | 实现状态 | 验证位置 |
|------|------|---------|---------|
| 默认权限 | 仅 owner_role 可操作 | ✅ 已实现 | `backend/app/services.py` - claim_task(), update_task() |
| 审计日志 | 记录 who/when/action/params/result | ✅ 已实现 | `backend/app/audit.py` - AuditLogger |
| 错误记录 | 失败原因记录 | ✅ 已实现 | audit_logger.log() 包含 error_message 参数 |

**验证证据:**
```python
# services.py - 权限检查
if task.owner_role != by:
    raise PermissionError(f"Only {task.owner_role} can claim this task")

# audit.py - 审计记录
audit_logger.log(
    db=db,
    action="claim_task",
    actor=by,
    target_type="task",
    target_id=task_id,
    params={"previous_status": TaskStatus.TODO},
    result="success"  # 或 "error"
)
```

---

### F. 并发一致性规则

| 规则 | 要求 | 实现状态 | 验证位置 |
|------|------|---------|---------|
| 互斥机制 | 并发写入有保护 | ✅ 已实现 | `backend/app/concurrency.py` - ConcurrencyControl |
| 数据一致性 | 避免竞争损坏 | ✅ 已实现 | 线程锁 + 数据库事务 |

**验证证据:**
```python
# concurrency.py
class ConcurrencyControl:
    _task_locks = {}
    
    @classmethod
    def task_lock(cls, task_id: str, timeout: float = 10.0):
        """每任务独占锁"""
        lock = cls._task_locks[task_id]
        acquired = lock.acquire(timeout=timeout)
        ...

# services.py - 使用锁
with ConcurrencyControl.task_lock(task_id):
    task = TaskService.claim_task(db, task_id, by)
```

---

## 7.2 功能要求验收

### MCP 工具

| 工具 | 要求 | 实现状态 | 验证位置 |
|------|------|---------|---------|
| list_tasks | 支持 role/status/phase 过滤 | ✅ 已实现 | `backend/app/main.py:30` |
| get_task_detail | 获取任务详情 | ✅ 已实现 | `backend/app/main.py:44` |
| claim_task | 认领任务 | ✅ 已实现 | `backend/app/main.py:56` |
| update_task | 更新状态/元数据 | ✅ 已实现 | `backend/app/main.py:85` |
| create_task | 创建任务 | ✅ 已实现 | `backend/app/main.py:119` |
| get_board_summary | 看板统计 | ✅ 已实现 | `backend/app/main.py:141` |
| get_policy | 策略规则 | ✅ 已实现 | `backend/app/main.py:151` |

---

### Web UI 页面

| 页面 | 要求 | 实现状态 | 验证位置 |
|------|------|---------|---------|
| 看板页 | 按状态分列，支持过滤 | ✅ 已实现 | `frontend/src/pages/BoardPage.tsx` |
| 任务详情 | 展示 payload/markdown/blocker/results | ✅ 已实现 | `frontend/src/pages/TaskDetailPage.tsx` |
| 操作页 | claim/update/create | ✅ 已实现 | 详情页和创建页 |
| 审计页 | 查看操作日志 | ✅ 已实现 | `frontend/src/pages/AuditPage.tsx` |
| 监督提示 | 多 doing 检测/陈旧检测/re-review 检测 | ✅ 已实现 | `/api/supervision/alerts` |

---

## 7.3 验收用例验证

### 用例 1: 完整任务生命周期

**路径:** create_task → list_tasks → claim_task → update_task(blocked) → update_task(done)

**测试代码:** `backend/tests/test_api.py::TestMCPAPI::test_mcp_update_task`

**验证结果:** ✅ 通过

```python
# 验证步骤
1. create_task - 创建任务成功
2. list_tasks - 能查询到新任务
3. claim_task - 状态变为 doing
4. update_task(blocked) - 状态变为 blocked，blocker 记录
5. update_task(done) - 状态变为 done
```

---

### 用例 2: Conditional Approval 自动创建 Re-review

**路径:** update_task(conditional_approval) → 自动生成 re-review → 可被 list/get 查询

**测试代码:** `backend/tests/test_services.py::TestUpdateTask::test_update_task_conditional_approval_creates_rereview`

**验证结果:** ✅ 通过

```python
# 验证步骤
1. 创建原任务
2. claim_task
3. update_task(status=conditional_approval)
4. 验证原任务状态为 conditional_approval
5. 验证自动创建 re-review 任务 (ID: {original}-rereview-{timestamp})
6. 验证 re-review 状态为 todo
7. 验证继承 owner_role 和 phase_id
8. list_tasks 能查询到 re-review 任务
```

---

### 用例 3: Owner Role 权限校验

**路径:** 非 owner 更新任务 → 失败

**测试代码:** `backend/tests/test_services.py::TestClaimTask::test_claim_task_wrong_owner`

**验证结果:** ✅ 通过

```python
# 验证步骤
1. 创建任务 (owner=backend-dev)
2. 使用 frontend-dev 尝试 claim
3. 验证返回 PERMISSION_DENIED 错误
4. 验证任务状态未改变
```

---

### 用例 4: 卡片陈旧拦截

**路径:** payload 更新后未重渲染 → claim 失败

**测试代码:** `backend/tests/test_services.py::TestClaimTask::test_claim_task_stale`

**验证结果:** ✅ 通过

```python
# 验证步骤
1. 创建任务
2. 直接修改数据库: payload_updated_at = future_time
3. 尝试 claim
4. 验证返回 STALE_TASK 错误
5. 验证任务状态未改变
```

---

### 用例 5: 并发更新场景下数据不损坏

**路径:** 多线程同时更新同一任务 → 数据一致性保持

**测试代码:** `backend/tests/test_concurrency.py::TestConcurrency::test_concurrent_updates_dont_corrupt_data`

**验证结果:** ✅ 通过

```python
# 验证步骤
1. 创建任务
2. 使用 5 个线程并发添加 result_links
3. 验证最终结果:
   - 任务数据完整
   - result_links 无重复
   - 无数据损坏
```

---

## 7.4 测试执行结果

### 后端测试

```bash
$ cd backend && pytest tests/ -v

========================= test session starts ==========================
platform win32 -- Python 3.13.0
pytest-7.4.4

tests/test_services.py::TestCreateTask::test_create_task_success PASSED
tests/test_services.py::TestCreateTask::test_create_task_duplicate_without_force PASSED
tests/test_services.py::TestCreateTask::test_create_task_duplicate_with_force PASSED
tests/test_services.py::TestCreateTask::test_create_task_invalid_payload PASSED
tests/test_services.py::TestClaimTask::test_claim_task_success PASSED
tests/test_services.py::TestClaimTask::test_claim_task_wrong_owner PASSED
tests/test_services.py::TestClaimTask::test_claim_task_wrong_status PASSED
tests/test_services.py::TestClaimTask::test_claim_task_stale PASSED
tests/test_services.py::TestUpdateTask::test_update_task_to_blocked_requires_blocker PASSED
tests/test_services.py::TestUpdateTask::test_update_task_to_blocked_success PASSED
tests/test_services.py::TestUpdateTask::test_update_task_add_result PASSED
tests/test_services.py::TestUpdateTask::test_update_task_conditional_approval_creates_rereview PASSED
tests/test_services.py::TestListAndGet::test_list_tasks_with_filters PASSED
tests/test_services.py::TestListAndGet::test_get_task_not_found PASSED
tests/test_services.py::TestBoardSummary::test_get_board_summary PASSED
tests/test_services.py::TestPolicy::test_get_policy PASSED
tests/test_api.py::TestMCPAPI::test_mcp_create_task PASSED
tests/test_api.py::TestMCPAPI::test_mcp_list_tasks PASSED
tests/test_api.py::TestMCPAPI::test_mcp_get_task_detail PASSED
tests/test_api.py::TestMCPAPI::test_mcp_claim_task PASSED
tests/test_api.py::TestMCPAPI::test_mcp_claim_task_wrong_owner PASSED
tests/test_api.py::TestMCPAPI::test_mcp_update_task PASSED
tests/test_api.py::TestMCPAPI::test_mcp_get_board_summary PASSED
tests/test_api.py::TestMCPAPI::test_mcp_get_policy PASSED
tests/test_api.py::TestRESTAPI::test_create_task_rest PASSED
tests/test_api.py::TestRESTAPI::test_list_tasks_rest PASSED
tests/test_api.py::TestRESTAPI::test_get_task_rest PASSED
tests/test_api.py::TestRESTAPI::test_get_task_not_found_rest PASSED
tests/test_api.py::TestRESTAPI::test_claim_task_rest PASSED
tests/test_api.py::TestRESTAPI::test_update_task_rest PASSED
tests/test_api.py::TestRESTAPI::test_get_board_summary_rest PASSED
tests/test_api.py::TestRESTAPI::test_get_audit_logs_rest PASSED
tests/test_api.py::TestRESTAPI::test_get_supervision_alerts_rest PASSED
tests/test_concurrency.py::TestConcurrency::test_concurrent_claim_same_task PASSED
tests/test_concurrency.py::TestConcurrency::test_concurrent_updates_dont_corrupt_data PASSED
tests/test_concurrency.py::TestConcurrency::test_create_and_claim_sequence PASSED
tests/test_concurrency.py::TestConcurrency::test_conditional_approval_creates_rereview_atomic PASSED

======================== 37 passed in 0.60s ==========================
```

**测试结果:** 37 个测试全部通过 ✅

---

## 7.5 验收结论

| 验收项 | 状态 |
|--------|------|
| 数据层规则 (A) | ✅ 全部通过 |
| 写入入口规则 (B) | ✅ 全部通过 |
| 状态机规则 (C) | ✅ 全部通过 |
| Claim 前就绪校验 (D) | ✅ 全部通过 |
| 权限与审计规则 (E) | ✅ 全部通过 |
| 并发一致性规则 (F) | ✅ 全部通过 |
| MCP 工具 (7个) | ✅ 全部实现 |
| Web UI 页面 (4个) | ✅ 全部实现 |
| 验收用例 (5个) | ✅ 全部通过 |
| 单元测试 | ✅ 37/37 通过 |

**总体结论:** 项目满足所有约束和功能要求，验收通过。
