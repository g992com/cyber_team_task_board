# 2) 关键设计说明

## 2.1 数据层设计

### 三层数据模型

1. **任务索引 (Index)**
   - `task_id`: 全局唯一标识符，主键
   - 用于快速定位和关联

2. **任务 Payload (JSON，真源)**
   - 存储任务的核心数据
   - 字段: `title`, `description`, `priority`, `tags`, `custom_fields`
   - 所有业务逻辑以 payload 为准
   - 支持动态扩展字段

3. **任务卡 (Markdown，渲染视图)**
   - 由 payload 自动生成的只读视图
   - 用于人类阅读和展示
   - 包含格式化后的标题、描述、元数据等
   - **不可作为反向真源**

### 数据一致性

- `payload_updated_at`: 记录 payload 最后更新时间
- `markdown_updated_at`: 记录 markdown 最后渲染时间
- **陈旧检测**: 当 `payload_updated_at > markdown_updated_at` 时，任务被标记为 stale

## 2.2 状态机设计

### 合法状态

```
┌─────┐    claim    ┌───────┐   complete   ┌──────┐
│ todo │ ─────────> │ doing │ ───────────> │ done │
└─────┘              └───────┘              └──────┘
                        │
                        │ block
                        v
                    ┌─────────┐   unblock   ┌───────┐
                    │ blocked │ ──────────> │ doing │
                    └─────────┘             └───────┘
                        │
                        │ conditional_approval
                        v
            ┌───────────────────────┐
            │ conditional_approval  │ ──> 自动创建 re-review 任务
            └───────────────────────┘
```

### 状态转换规则

| 当前状态 | 允许转换 | 条件 |
|---------|---------|------|
| todo | doing | claim 操作，需满足前置校验 |
| doing | blocked | 必须提供 blocker 原因 |
| doing | done | 正常完成 |
| doing | conditional_approval | 条件通过，自动创建 re-review |
| blocked | doing | 解除阻塞 |
| blocked | done | 强制完成 |
| done | - | 终态，不可转换 |
| conditional_approval | - | 终态，不可转换 |

## 2.3 写入入口设计

### 统一服务层

- **所有写操作必须通过 `TaskService`**
- 前端和 MCP 客户端禁止直接操作数据库或文件
- 服务层负责: 参数校验、权限检查、状态转换、审计记录

### 写入流程

```
Client Request
    ↓
API Endpoint (main.py)
    ↓
TaskService (services.py)
    ↓
[权限校验] → [状态机校验] → [业务规则校验]
    ↓
[执行操作] + [记录审计日志]
    ↓
Database
```

## 2.4 Claim 前就绪校验

Claim 操作 (todo → doing) 前必须满足:

1. **Payload 结构合法**
   - 必须是有效的 JSON 对象
   - 必须包含 `title` 字段且非空

2. **无占位符**
   - 标题和描述中不能包含 `<...>` 模式的占位符
   - 防止未完成的内容被认领

3. **非陈旧状态**
   - `payload_updated_at <= markdown_updated_at`
   - 若 payload 更新后未重新渲染 markdown，禁止 claim

4. **权限校验**
   - 只有 `owner_role` 匹配的用户可以 claim

## 2.5 权限与审计设计

### 权限模型

- **默认权限**: 仅 `owner_role` 可 claim/update 本任务
- **扩展点**: 可通过添加 `collaborators` 字段支持多角色

### 审计日志

每条审计记录包含:
- `timestamp`: 操作时间
- `action`: 操作类型 (create_task, claim_task, update_task, etc.)
- `actor`: 执行者
- `target_type`: 目标类型 (task)
- `target_id`: 目标 ID
- `params_summary`: 参数摘要 (JSON 序列化)
- `result`: 结果 (success/error)
- `error_message`: 错误信息 (如有)

## 2.6 并发一致性设计

### 线程级锁

- 使用 `threading.RLock` 实现每任务独占锁
- `ConcurrencyControl.task_lock(task_id)` 上下文管理器
- 防止同一任务的并发修改竞争

### 数据库事务

- 所有写操作在数据库事务中执行
- 失败自动回滚
- 支持乐观锁 (版本号/时间戳比对)

### 锁粒度

- 细粒度: 按 `task_id` 锁定，不同任务可并行
- 超时机制: 防止死锁

## 2.7 Conditional Approval 自动处理

当任务状态设置为 `conditional_approval` 时:

1. 原任务状态变更为 `conditional_approval`
2. **自动创建 re-review 任务**:
   - ID: `{original_task_id}-rereview-{timestamp}`
   - 状态: `todo`
   - `owner_role`: 继承原任务
   - `phase_id`: 继承原任务
   - 标题: `Re-review: {原标题}`
   - 描述: 包含原任务链接和条件说明

3. 记录审计日志
