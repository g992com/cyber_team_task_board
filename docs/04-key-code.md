# 关键代码实现

## 后端服务层

### 状态机核心逻辑

文件：`backend/app/services.py`

```python
def claim_task(self, data: TaskClaim) -> Task:
    task = self.db.query(Task).filter(Task.task_id == data.task_id).first()
    if not task:
        raise TaskServiceError(f"Task {data.task_id} not found", "TASK_NOT_FOUND")
    
    # 权限校验
    if not self._check_permission(task, data.by):
        raise TaskServiceError("Permission denied: not the owner", "PERMISSION_DENIED")
    
    # 状态校验
    if task.status != TaskStatus.TODO:
        raise TaskServiceError(f"Cannot claim task with status {task.status}", "INVALID_STATUS")
    
    # payload 校验
    if not self._validate_payload(task.payload):
        raise TaskServiceError("Task payload is invalid", "INVALID_PAYLOAD")
    
    # 占位符校验
    if not self._check_placeholder(task.markdown):
        raise TaskServiceError("Markdown contains placeholders", "HAS_PLACEHOLDER")
    
    # 卡片陈旧校验
    if self._is_card_stale(task):
        raise TaskServiceError("Card is stale: payload updated after markdown", "CARD_STALE")
    
    task.status = TaskStatus.DOING
    self.db.commit()
    return task
```

### 审计日志

```python
def _log_audit(self, who: str, action: str, target: str, params_summary: str, result: str, error: str = None):
    log = AuditLog(
        who=who,
        action=action,
        target=target,
        params_summary=params_summary,
        result=result,
        error=error
    )
    self.db.add(log)
    self.db.commit()
```

### 并发控制

```python
def create_task(self, data: TaskCreate) -> Task:
    existing = self.db.query(Task).filter(Task.task_id == data.task_id).first()
    if existing:
        if not data.force:
            raise TaskServiceError(f"Task {data.task_id} already exists", "TASK_EXISTS")
        self.db.delete(existing)
        self.db.commit()  # 先提交删除，避免唯一约束冲突
    
    # 创建新任务...
```

### Conditional Approval 自动创建 Re-review

```python
def _create_rereview_task(self, original_task: Task):
    rereview_id = f"{original_task.task_id}-rereview"
    existing = self.db.query(Task).filter(Task.task_id == rereview_id).first()
    if existing:
        return
    
    rereview_payload = {
        "title": f"Re-review: {original_task.payload.get('title', '')}",
        "description": f"Re-review task for {original_task.task_id}",
        "original_task_id": original_task.task_id
    }
    
    rereview_task = Task(
        task_id=rereview_id,
        owner_role=original_task.owner_role,
        phase_id=original_task.phase_id,
        status=TaskStatus.TODO,
        payload=rereview_payload,
        markdown=self._render_markdown(rereview_payload),
        created_by="system"
    )
    self.db.add(rereview_task)
    self.db.commit()
```

---

## 前端组件

### 看板组件

文件：`frontend/src/components/KanbanBoard.tsx`

```tsx
const KanbanBoard: React.FC = () => {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [summary, setSummary] = useState<BoardSummary | null>(null);
  
  const fetchData = async () => {
    const [tasksData, summaryData] = await Promise.all([
      taskApi.list(params),
      boardApi.summary(),
    ]);
    setTasks(tasksData);
    setSummary(summaryData);
  };
  
  // 渲染看板列...
};
```

### 任务详情模态框

文件：`frontend/src/components/TaskDetailModal.tsx`

```tsx
const TaskDetailModal: React.FC<Props> = ({ task, onClose, onUpdate }) => {
  const handleClaim = async () => {
    await taskApi.claim(task.task_id, by);
    onUpdate();
  };
  
  const handleUpdate = async () => {
    await taskApi.update(task.task_id, {
      status: newStatus,
      by,
      blocker,
      add_result: addResult,
    });
    onUpdate();
  };
  
  // 渲染详情...
};
```

---

## 数据库模型

文件：`backend/app/models.py`

```python
class Task(Base):
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True)
    task_id = Column(String(100), unique=True, nullable=False)
    owner_role = Column(String(100), nullable=False)
    status = Column(Enum(TaskStatus), default=TaskStatus.TODO)
    payload = Column(JSON, nullable=False)
    markdown = Column(Text, nullable=True)
    blocker = Column(Text, nullable=True)
    result_links = Column(JSON, nullable=True)
    payload_updated_at = Column(DateTime)
    markdown_updated_at = Column(DateTime)
    created_by = Column(String(100), nullable=False)


class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True)
    who = Column(String(100), nullable=False)
    action = Column(String(50), nullable=False)
    target = Column(String(100), nullable=False)
    params_summary = Column(Text)
    result = Column(String(50), nullable=False)
    error = Column(Text)
    created_at = Column(DateTime, default=func.now())
```
