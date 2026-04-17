# 关键设计说明

## 数据层设计

任务索引存储在 MySQL 的 `tasks` 表中，包含 `task_id`（唯一标识）、`owner_role`、`status` 等字段。任务 payload 以 JSON 格式存储在 `payload` 字段，作为数据真源。Markdown 卡片由 payload 自动渲染生成，存储在 `markdown` 字段，仅用于展示，不可作为反向真源。

## 状态机设计

合法状态包括：`todo`、`doing`、`blocked`、`done`、`conditional_approval`。

状态转换规则：
- `todo` → `doing`（通过 claim）
- `doing` → `blocked`（需提供 blocker）
- `doing` → `done`（可追加 result_links）
- `doing` → `conditional_approval`（自动创建 re-review 任务）
- `blocked` → `doing` / `done`
- `conditional_approval` → `done`

## 权限控制

默认仅 `owner_role` 匹配的用户可 claim/update 任务。`admin` 角色拥有全局权限，可操作任意任务。所有写操作必须记录审计日志。

## 审计日志

所有写操作记录到 `audit_logs` 表，包含字段：`who`（操作者）、`action`（操作类型）、`target`（目标任务）、`params_summary`（参数摘要）、`result`（结果：success/failed）、`error`（错误信息）。

## 并发控制

使用数据库事务保证一致性。删除后重新创建任务时先 commit 再创建，避免唯一约束冲突。SQLite 测试环境使用 `check_same_thread=False` 支持多线程。

## Claim 前校验

1. payload 结构合法且关键字段非空（title、description）
2. 卡片中不得出现占位符（如 `<...>`）
3. 若 payload 更新时间 > markdown 更新时间，判定卡片陈旧，禁止 claim

## 监督提示

- 检测 `owner_role=full-stack-developer` 是否存在多张 doing
- 检测 `conditional_approval` 后是否生成 re-review
- 检测卡片陈旧
