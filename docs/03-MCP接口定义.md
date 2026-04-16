# 3) MCP 接口定义

## 基础信息

- Base URL: `/api/v1`
- Content-Type: `application/json`

---

## 接口列表

### 1. list_tasks - 列出任务

**GET** `/tasks`

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| role | string | 否 | 按 owner_role 过滤 |
| status | string | 否 | 按状态过滤：todo/doing/blocked/done/conditional_approval |
| phase | string | 否 | 按 phase_id 过滤 |

**返回**：`Task[]` 任务列表数组

**错误码**：无（始终返回数组，空则 []）

---

### 2. get_task_detail - 获取任务详情

**GET** `/tasks/{task_id}`

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| task_id | string | 是 | 路径参数 |

**返回**：`Task` 完整任务对象

**错误码**：
- `404` - Task not found

---

### 3. claim_task - 承接任务

**POST** `/tasks/claim`

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| task_id | string | 是 | 任务ID |
| by | string | 是 | 操作者角色 |

**返回**：更新后的 `Task`

**错误码**：
- `400` - Permission denied
- `400` - Task status is {status}, only todo can be claimed
- `400` - Payload is invalid or missing required fields
- `400` - Markdown contains unresolved placeholders
- `400` - Task card is stale, please re-render first
- `404` - Task not found

---

### 4. update_task - 更新任务

**POST** `/tasks/update`

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| task_id | string | 是 | 任务ID |
| status | string | 是 | 目标状态 |
| by | string | 是 | 操作者角色 |
| blocker | string | 否 | 阻塞原因（status=blocked 时必填） |
| add_result | string | 否 | 追加的结果链接 |

**返回**：更新后的 `Task`

**错误码**：
- `400` - Permission denied
- `400` - Blocker must be provided when setting status to blocked
- `404` - Task not found

---

### 5. create_task - 创建任务

**POST** `/tasks`

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| task_id | string | 是 | 任务ID |
| owner_role | string | 是 | 任务所有者角色 |
| by | string | 是 | 创建者 |
| phase_id | string | 否 | 阶段ID |
| payload | object | 是 | 任务载荷JSON |
| markdown | string | 是 | Markdown 渲染内容 |
| force | boolean | 否 | 覆盖已存在（默认 false） |

**返回**：创建的 `Task`

**错误码**：
- `400` - Task {id} already exists, use force=true to overwrite

---

### 6. get_board_summary - 获取看板摘要

**GET** `/board/summary`

**参数**：无

**返回**：
```json
{
  "total_tasks": 10,
  "by_status": {"todo": 3, "doing": 2},
  "by_role": {"full-stack-developer": 5},
  "stale_cards": 1,
  "doing_by_role": {"full-stack-developer": 2},
  "pending_reviews": 1
}
```

---

### 7. get_policy - 获取策略规则

**GET** `/policy`

**参数**：无

**返回**：
```json
{
  "version": "1.0.0",
  "valid_statuses": ["todo", "doing", "blocked", "done", "conditional_approval"],
  "rules": ["规则1", "规则2", "..."]
}
```

---

### 8. get_audit_logs - 获取审计日志

**GET** `/audit/logs`

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| skip | int | 否 | 分页偏移（默认0） |
| limit | int | 否 | 分页大小（默认100） |

**返回**：`AuditLog[]` 审计日志数组
