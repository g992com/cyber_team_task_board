# 3) MCP 接口定义

## 3.1 接口概览

| 工具名称 | HTTP 方法 | 端点 | 功能描述 |
|---------|----------|------|---------|
| list_tasks | POST | /mcp/tools/list_tasks | 列出任务（支持过滤） |
| get_task_detail | POST | /mcp/tools/get_task_detail | 获取任务详情 |
| claim_task | POST | /mcp/tools/claim_task | 认领任务 (todo→doing) |
| update_task | POST | /mcp/tools/update_task | 更新任务状态/元数据 |
| create_task | POST | /mcp/tools/create_task | 创建新任务 |
| get_board_summary | POST | /mcp/tools/get_board_summary | 获取看板统计 |
| get_policy | POST | /mcp/tools/get_policy | 获取策略规则 |

## 3.2 详细接口定义

### 3.2.1 list_tasks

**功能**: 列出任务，支持按角色、状态、阶段过滤

**请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|-------|------|------|------|
| role | string | 否 | 按 owner_role 过滤 |
| status | string | 否 | 按状态过滤 (todo/doing/blocked/done/conditional_approval) |
| phase | string | 否 | 按 phase_id 过滤 |

**返回结构**:
```json
{
  "success": true,
  "data": [
    {
      "task_id": "string",
      "owner_role": "string",
      "phase_id": "string|null",
      "status": "string",
      "payload": { "title": "...", "description": "...", ... },
      "markdown": "string",
      "blocker": "string|null",
      "result_links": ["string"],
      "is_stale": false,
      "created_at": "2024-01-01T00:00:00",
      "updated_at": "2024-01-01T00:00:00"
    }
  ],
  "count": 1
}
```

**错误码**: 无特定错误码

---

### 3.2.2 get_task_detail

**功能**: 获取单个任务的详细信息

**请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|-------|------|------|------|
| task_id | string | 是 | 任务 ID |

**返回结构**:
```json
{
  "success": true,
  "data": {
    "task_id": "string",
    "owner_role": "string",
    "phase_id": "string|null",
    "status": "string",
    "payload": { ... },
    "markdown": "string",
    "blocker": "string|null",
    "result_links": ["string"],
    "is_stale": false,
    "claimed_by": "string|null",
    "claimed_at": "2024-01-01T00:00:00|null",
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-01T00:00:00"
  }
}
```

**错误码**:

| 错误码 | 说明 |
|-------|------|
| TASK_NOT_FOUND | 任务不存在 |

---

### 3.2.3 claim_task

**功能**: 认领任务，将状态从 todo 转换为 doing

**前置条件**:
- 任务状态必须为 `todo`
- 调用者必须是任务的 `owner_role`
- 任务不能是陈旧状态 (is_stale = false)
- Markdown 中不能包含占位符

**请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|-------|------|------|------|
| task_id | string | 是 | 任务 ID |
| by | string | 是 | 执行者角色 |

**返回结构** (成功):
```json
{
  "success": true,
  "data": {
    "task_id": "string",
    "status": "doing",
    "claimed_by": "string",
    "claimed_at": "2024-01-01T00:00:00",
    ...
  }
}
```

**错误码**:

| 错误码 | HTTP 状态 | 说明 |
|-------|----------|------|
| PERMISSION_DENIED | 403 | 非 owner_role 尝试 claim |
| STALE_TASK | 409 | 任务陈旧，需重新渲染 |
| VALIDATION_ERROR | 400 | 包含占位符或 payload 无效 |
| INVALID_STATUS | 400 | 任务状态不是 todo |
| TASK_NOT_FOUND | 404 | 任务不存在 |

---

### 3.2.4 update_task

**功能**: 更新任务状态、添加 blocker 或 result_links

**状态转换规则**:
- `doing` → `blocked`: 必须提供 blocker
- `doing` → `done`: 正常完成
- `doing` → `conditional_approval`: 自动创建 re-review 任务
- `blocked` → `doing`: 解除阻塞
- `blocked` → `done`: 强制完成

**请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|-------|------|------|------|
| task_id | string | 是 | 任务 ID |
| by | string | 是 | 执行者角色 |
| status | string | 否 | 新状态 |
| blocker | string | 否 | 阻塞原因 (设置 blocked 状态时必填) |
| add_result | string | 否 | 添加结果链接 |

**返回结构** (成功):
```json
{
  "success": true,
  "data": {
    "task_id": "string",
    "status": "string",
    "blocker": "string|null",
    "result_links": ["string"],
    ...
  }
}
```

**错误码**:

| 错误码 | HTTP 状态 | 说明 |
|-------|----------|------|
| PERMISSION_DENIED | 403 | 非 owner_role 尝试更新 |
| VALIDATION_ERROR | 400 | 缺少 blocker 或参数无效 |
| INVALID_TRANSITION | 400 | 非法状态转换 |
| TASK_NOT_FOUND | 404 | 任务不存在 |

---

### 3.2.5 create_task

**功能**: 创建新任务

**请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|-------|------|------|------|
| task_id | string | 是 | 任务 ID (唯一) |
| owner | string | 是 | 所有者角色 |
| by | string | 是 | 创建者 |
| phase | string | 否 | 阶段 ID |
| payload | JSON | 否 | 任务内容 {title, description, priority, tags} |
| force | boolean | 否 | 强制覆盖已存在的任务 |

**返回结构** (成功):
```json
{
  "success": true,
  "data": {
    "task_id": "string",
    "owner_role": "string",
    "phase_id": "string|null",
    "status": "todo",
    "payload": { ... },
    "markdown": "string",
    "created_at": "2024-01-01T00:00:00",
    ...
  }
}
```

**错误码**:

| 错误码 | HTTP 状态 | 说明 |
|-------|----------|------|
| TASK_EXISTS | 400 | 任务已存在 (force=false) |
| VALIDATION_ERROR | 400 | payload 格式无效 |

---

### 3.2.6 get_board_summary

**功能**: 获取看板统计摘要

**请求参数**: 无

**返回结构**:
```json
{
  "success": true,
  "data": {
    "total_tasks": 10,
    "by_status": {
      "todo": 3,
      "doing": 2,
      "blocked": 1,
      "done": 3,
      "conditional_approval": 1
    },
    "by_role": {
      "full-stack-developer": 5,
      "backend-developer": 3,
      "frontend-developer": 2
    },
    "stale_tasks": 1,
    "doing_without_claim": 0,
    "full_stack_developer_doing_count": 2
  }
}
```

**错误码**: 无

---

### 3.2.7 get_policy

**功能**: 获取当前策略规则和版本

**请求参数**: 无

**返回结构**:
```json
{
  "success": true,
  "data": {
    "version": "1.0.0",
    "valid_statuses": ["todo", "doing", "blocked", "done", "conditional_approval"],
    "rules": {
      "claim": {
        "allowed_transition": "todo -> doing",
        "requires_owner": true,
        "preconditions": ["payload_valid", "no_placeholders", "not_stale"]
      },
      "blocked": {
        "requires_blocker": true
      },
      "conditional_approval": {
        "auto_creates_rereview": true,
        "inherits_owner_role": true,
        "inherits_phase": true
      }
    }
  }
}
```

**错误码**: 无

## 3.3 通用响应格式

所有 MCP 接口返回统一的响应结构:

**成功响应**:
```json
{
  "success": true,
  "data": { ... }
}
```

**错误响应**:
```json
{
  "success": false,
  "error": "错误描述信息",
  "code": "ERROR_CODE"
}
```

## 3.4 调用示例

### cURL 示例

```bash
# 创建任务
curl -X POST "http://localhost:8000/mcp/tools/create_task" \
  -d "task_id=task-001" \
  -d "owner=developer" \
  -d "by=admin" \
  -d "payload={\"title\":\"My Task\",\"description\":\"Task description\"}"

# 列出任务
curl -X POST "http://localhost:8000/mcp/tools/list_tasks" \
  -d "role=developer" \
  -d "status=todo"

# 认领任务
curl -X POST "http://localhost:8000/mcp/tools/claim_task" \
  -d "task_id=task-001" \
  -d "by=developer"

# 更新任务状态
curl -X POST "http://localhost:8000/mcp/tools/update_task" \
  -d "task_id=task-001" \
  -d "by=developer" \
  -d "status=done" \
  -d "add_result=https://github.com/example/pr/123"

# 获取看板摘要
curl -X POST "http://localhost:8000/mcp/tools/get_board_summary"

# 获取策略
curl -X POST "http://localhost:8000/mcp/tools/get_policy"
```

### Python 示例

```python
import requests

# 创建任务
response = requests.post(
    "http://localhost:8000/mcp/tools/create_task",
    params={
        "task_id": "task-001",
        "owner": "developer",
        "by": "admin",
        "payload": '{"title": "My Task"}'
    }
)
data = response.json()
if data["success"]:
    print(f"Task created: {data['data']['task_id']}")
else:
    print(f"Error: {data['error']} (code: {data.get('code')})")
```
