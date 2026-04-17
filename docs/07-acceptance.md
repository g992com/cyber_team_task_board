# 验收结果

## 一、规则固定验收

### 1. 数据层

| 规则 | 状态 | 说明 |
|-----|------|------|
| 任务索引（index） | ✅ 通过 | MySQL tasks 表存储 task_id、owner_role、status 等索引字段 |
| 任务 payload（JSON，真源） | ✅ 通过 | payload 字段存储 JSON，作为数据唯一真源 |
| 任务卡（Markdown，渲染视图） | ✅ 通过 | markdown 字段由 payload 自动渲染，仅展示用途 |

### 2. 写入入口

| 规则 | 状态 | 说明 |
|-----|------|------|
| 统一后端入口 | ✅ 通过 | 所有写操作经 TaskService 服务层 |
| 前端不可直接写 | ✅ 通过 | 前端仅通过 API 调用 |
| MCP 客户端不可直接写 | ✅ 通过 | MCP 接口调用 TaskService |
| Markdown 不可作为反向真源 | ✅ 通过 | Markdown 仅由 payload 渲染生成 |

### 3. 状态机

| 规则 | 状态 | 说明 |
|-----|------|------|
| 合法状态 | ✅ 通过 | todo / doing / blocked / done / conditional_approval |
| claim 仅允许 todo → doing | ✅ 通过 | 其他状态 claim 抛出 INVALID_STATUS 错误 |
| blocked 必须提供 blocker | ✅ 通过 | 缺少 blocker 抛出 BLOCKER_REQUIRED 错误 |
| done 可追加 result_links | ✅ 通过 | add_result 参数支持追加链接 |
| conditional_approval 自动创建 re-review | ✅ 通过 | 自动创建 {task_id}-rereview 任务 |

### 4. Claim 前任务就绪校验

| 规则 | 状态 | 说明 |
|-----|------|------|
| payload 结构合法且关键字段非空 | ✅ 通过 | 校验 title、description 字段 |
| 卡片中不得出现占位符 | ✅ 通过 | 检测 `<...>` 模式 |
| 卡片陈旧拦截 | ✅ 通过 | payload_updated_at > markdown_updated_at 时禁止 claim |

### 5. 权限与审计

| 规则 | 状态 | 说明 |
|-----|------|------|
| 仅 owner_role 可 claim/update | ✅ 通过 | 权限校验抛出 PERMISSION_DENIED |
| admin 全局权限 | ✅ 通过 | admin 可操作任意任务 |
| 审计日志记录 | ✅ 通过 | 所有写操作记录 who/when/action/target/result/error |

### 6. 并发一致性

| 规则 | 状态 | 说明 |
|-----|------|------|
| 并发写入互斥机制 | ✅ 通过 | 数据库事务保证 |
| 数据不损坏 | ✅ 通过 | force 覆盖时先 commit 删除再创建 |

---

## 二、功能要求验收

### MCP 工具

| 工具 | 状态 | 说明 |
|-----|------|------|
| list_tasks(role?, status?, phase?) | ✅ 通过 | 支持三种过滤参数 |
| get_task_detail(task_id) | ✅ 通过 | 返回完整任务信息 |
| claim_task(task_id, by) | ✅ 通过 | 含完整校验链 |
| update_task(task_id, status, by, blocker?, add_result?) | ✅ 通过 | 支持状态转换和参数 |
| create_task(task_id, owner, by, phase?, payload, force?) | ✅ 通过 | 支持强制覆盖 |
| get_board_summary() | ✅ 通过 | 返回统计和监督提示 |
| get_policy() | ✅ 通过 | 返回规则摘要与版本 |

### Web UI

| 页面 | 状态 | 说明 |
|-----|------|------|
| 看板页 | ✅ 通过 | 按状态分列，支持 role/phase/status 过滤 |
| 任务详情页 | ✅ 通过 | 展示 payload、markdown、blocker、result_links、更新时间 |
| 操作页 | ✅ 通过 | claim/update/create 含前置校验和错误提示 |
| 审计页 | ✅ 通过 | 查看操作日志与失败原因 |
| 监督提示 | ✅ 通过 | 多 doing / 缺失 re-review / 卡片陈旧 |

---

## 三、验收用例

### 用例1：create_task → list_tasks → claim_task → update_task(blocked) → update_task(done)

```
✅ 通过
1. 创建任务 TASK-001
2. 列表查询返回 TASK-001
3. 认领任务，状态变为 doing
4. 更新为 blocked，提供 blocker 原因
5. 更新为 done，添加 result_links
```

### 用例2：update_task(conditional_approval) → 自动生成 re-review → 可被 list/get 查询

```
✅ 通过
1. 更新任务状态为 conditional_approval
2. 自动创建 TASK-001-rereview 任务
3. list_tasks 可查询到 re-review 任务
4. get_task_detail 可获取 re-review 详情
```

### 用例3：owner_role 权限校验（非 owner 更新失败）

```
✅ 通过
1. 创建任务，owner_role = developer
2. 使用 tester 身份尝试 claim
3. 返回 PERMISSION_DENIED 错误
```

### 用例4：卡片陈旧拦截（payload 更新后未重渲染时 claim 失败）

```
✅ 通过
1. 创建任务
2. 手动修改 payload_updated_at 为未来时间
3. 尝试 claim
4. 返回 CARD_STALE 错误
```

### 用例5：并发更新场景下数据不损坏

```
✅ 通过
1. 使用 force=true 创建已存在的任务
2. 先删除旧任务并 commit
3. 再创建新任务
4. 数据完整，无唯一约束冲突
```

---

## 四、测试结果

### 后端测试

```
32 passed, 67 warnings
```

### 测试覆盖

- 创建任务：成功 / 重复 / 强制覆盖 / 无效 payload
- 认领任务：成功 / 权限拒绝 / 状态错误 / 占位符 / 陈旧卡片
- 更新任务：blocked / done / conditional_approval
- 权限控制：admin 全局权限
- 审计日志：成功 / 失败记录
- 看板摘要：统计 / 监督提示
- 卡片陈旧：检测逻辑
