# MCP 接口定义

## 1. list_tasks

列出任务列表

**参数：**
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| role | string | 否 | 按角色过滤 |
| status | string | 否 | 按状态过滤 |
| phase | string | 否 | 按阶段过滤 |

**返回：**
```json
{
  "success": true,
  "data": [
    {
      "task_id": "TASK-001",
      "owner_role": "developer",
      "status": "todo",
      "payload": {...},
      ...
    }
  ]
}
```

**错误码：** `INTERNAL_ERROR`

---

## 2. get_task_detail

获取任务详情

**参数：**
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| task_id | string | 是 | 任务ID |

**返回：**
```json
{
  "success": true,
  "data": {
    "task_id": "TASK-001",
    "owner_role": "developer",
    "status": "todo",
    "payload": {...},
    "markdown": "# Task Title...",
    "blocker": null,
    "result_links": null,
    ...
  }
}
```

**错误码：** `TASK_NOT_FOUND`, `INTERNAL_ERROR`

---

## 3. claim_task

认领任务

**参数：**
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| task_id | string | 是 | 任务ID |
| by | string | 是 | 操作者身份 |

**返回：**
```json
{
  "success": true,
  "data": {
    "task_id": "TASK-001",
    "status": "doing",
    ...
  }
}
```

**错误码：**
- `TASK_NOT_FOUND` - 任务不存在
- `PERMISSION_DENIED` - 权限不足
- `INVALID_STATUS` - 状态不允许 claim
- `INVALID_PAYLOAD` - payload 无效
- `HAS_PLACEHOLDER` - markdown 包含占位符
- `CARD_STALE` - 卡片陈旧
- `MULTIPLE_DOING` - full-stack-developer 已有 doing 任务

---

## 4. update_task

更新任务状态

**参数：**
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| task_id | string | 是 | 任务ID |
| status | string | 是 | 新状态 |
| by | string | 是 | 操作者身份 |
| blocker | string | 否 | 阻塞原因（blocked 状态必填） |
| add_result | string | 否 | 添加结果链接（done 状态可选） |

**返回：**
```json
{
  "success": true,
  "data": {
    "task_id": "TASK-001",
    "status": "done",
    "result_links": ["https://..."],
    ...
  }
}
```

**错误码：**
- `TASK_NOT_FOUND` - 任务不存在
- `PERMISSION_DENIED` - 权限不足
- `BLOCKER_REQUIRED` - blocked 状态缺少 blocker

---

## 5. create_task

创建任务

**参数：**
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| task_id | string | 是 | 任务ID |
| owner_role | string | 是 | 所属角色 |
| by | string | 是 | 创建者 |
| phase_id | string | 否 | 阶段ID |
| payload | object | 是 | 任务数据（需含 title、description） |
| force | boolean | 否 | 强制覆盖已存在的任务 |

**返回：**
```json
{
  "success": true,
  "data": {
    "task_id": "TASK-001",
    "status": "todo",
    ...
  }
}
```

**错误码：**
- `TASK_EXISTS` - 任务已存在（未设置 force）
- `INVALID_PAYLOAD` - payload 无效

---

## 6. get_board_summary

获取看板摘要

**参数：** 无

**返回：**
```json
{
  "success": true,
  "data": {
    "total_tasks": 10,
    "by_status": {"todo": 5, "doing": 2, ...},
    "by_role": {"developer": 5, ...},
    "doing_count_by_role": {"developer": 2},
    "stale_cards": ["TASK-001"],
    "missing_rereview": ["TASK-002"],
    "multiple_doing_warnings": ["full-stack-developer has 2 doing tasks"]
  }
}
```

**错误码：** `INTERNAL_ERROR`

---

## 7. get_policy

获取规则策略

**参数：** 无

**返回：**
```json
{
  "success": true,
  "data": {
    "version": "1.0.0",
    "valid_statuses": ["todo", "doing", "blocked", "done", "conditional_approval"],
    "claim_rules": {...},
    "permission_rules": {...},
    "state_transitions": {...}
  }
}
```

**错误码：** `INTERNAL_ERROR`
