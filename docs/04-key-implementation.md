# 4) 关键代码实现

## 4.1 后端核心实现

### 4.1.1 服务层 (services.py)

服务层是核心业务逻辑的实现，包含状态机、权限校验、审计记录等。

**关键类**: `TaskService`

```python
class TaskService:
    """Core task service with all business rules"""
    
    @staticmethod
    def create_task(db, task_id, owner_role, by, phase=None, payload=None, force=False):
        """Create a new task with validation and audit logging"""
        # Check if task exists
        existing = db.query(TaskDB).filter(TaskDB.task_id == task_id).first()
        if existing and not force:
            raise TaskServiceError(f"Task {task_id} already exists", "TASK_EXISTS")
        
        # Validate payload
        if payload:
            is_valid, error_msg = validate_payload(payload)
            if not is_valid:
                raise ValidationError(error_msg)
        
        # Render markdown from payload
        markdown = render_task_markdown(...)
        
        # Create task
        task = TaskDB(...)
        db.add(task)
        
        # Audit log
        audit_logger.log(db, action="create_task", actor=by, ...)
        
        return TaskService._to_response(task)
    
    @staticmethod
    def claim_task(db, task_id, by):
        """Claim task with concurrency control and pre-checks"""
        with ConcurrencyControl.task_lock(task_id):
            task = db.query(TaskDB).filter(TaskDB.task_id == task_id).first()
            
            # Permission check
            if task.owner_role != by:
                raise PermissionError(f"Only {task.owner_role} can claim this task")
            
            # Status check
            if task.status != TaskStatus.TODO:
                raise TaskServiceError("Cannot claim task in status ...")
            
            # Stale check
            if TaskService._check_is_stale(task):
                raise StaleTaskError("Task is stale...")
            
            # Placeholder check
            placeholders = check_placeholders(task.markdown)
            if placeholders:
                raise ValidationError(f"Task contains placeholders: {placeholders}")
            
            # Update task
            task.status = TaskStatus.DOING
            task.claimed_by = by
            task.claimed_at = datetime.utcnow()
            
            audit_logger.log(db, action="claim_task", actor=by, ...)
            
            return TaskService._to_response(task)
```

**文件位置**: `backend/app/services.py`

---

### 4.1.2 MCP 接口 (main.py)

MCP 工具接口定义，提供 AI 代理访问入口。

```python
@app.post("/mcp/tools/create_task")
def mcp_create_task(task_id: str, owner: str, by: str, ...):
    """MCP Tool: Create a new task"""
    try:
        task = TaskService.create_task(db, task_id, owner, by, ...)
        db.commit()
        return {"success": True, "data": task}
    except ValidationError as e:
        db.rollback()
        return {"success": False, "error": e.message, "code": "VALIDATION_ERROR"}
    except TaskServiceError as e:
        db.rollback()
        return {"success": False, "error": e.message, "code": e.code}

@app.post("/mcp/tools/claim_task")
def mcp_claim_task(task_id: str, by: str, db: Session = Depends(get_db)):
    """MCP Tool: Claim a task (todo -> doing)"""
    try:
        task = TaskService.claim_task(db, task_id, by)
        db.commit()
        return {"success": True, "data": task}
    except PermissionError as e:
        db.rollback()
        return {"success": False, "error": e.message, "code": "PERMISSION_DENIED"}
    except StaleTaskError as e:
        db.rollback()
        return {"success": False, "error": e.message, "code": "STALE_TASK"}
```

**文件位置**: `backend/app/main.py`

---

### 4.1.3 审计日志 (audit.py)

审计日志服务，记录所有写操作。

```python
class AuditLogger:
    """Audit logging service for all write operations"""
    
    @staticmethod
    def log(db, action, actor, target_type, target_id, 
            params=None, result="success", error_message=None):
        """Log an audit entry"""
        
        # Create params summary (truncate if too long)
        params_summary = None
        if params:
            params_str = json.dumps(params, ensure_ascii=False, default=str)
            if len(params_str) > 1000:
                params_str = params_str[:997] + "..."
            params_summary = params_str
        
        audit_entry = AuditLogDB(
            action=action,
            actor=actor,
            target_type=target_type,
            target_id=target_id,
            params_summary=params_summary,
            result=result,
            error_message=error_message
        )
        
        db.add(audit_entry)
        db.flush()
        return audit_entry
```

**文件位置**: `backend/app/audit.py`

---

### 4.1.4 并发控制 (concurrency.py)

线程级锁和并发控制机制。

```python
class ConcurrencyControl:
    """Concurrency control mechanisms for task operations"""
    
    _task_locks = {}
    _global_lock = threading.RLock()
    
    @classmethod
    @contextmanager
    def task_lock(cls, task_id: str, timeout: float = 10.0):
        """Acquire a lock for a specific task"""
        with cls._global_lock:
            if task_id not in cls._task_locks:
                cls._task_locks[task_id] = threading.RLock()
            lock = cls._task_locks[task_id]
        
        acquired = lock.acquire(timeout=timeout)
        if not acquired:
            raise TimeoutError(f"Could not acquire lock for task {task_id}")
        
        try:
            yield
        finally:
            lock.release()
    
    @staticmethod
    def with_optimistic_lock(db, task_id, expected_version):
        """Verify task hasn't been modified since expected version"""
        task = db.query(TaskDB).filter(TaskDB.task_id == task_id).first()
        
        if not task:
            raise ValueError(f"Task {task_id} not found")
        
        if task.updated_at != expected_version:
            raise OptimisticLockError(
                f"Task {task_id} was modified by another process"
            )
        
        return task
```

**文件位置**: `backend/app/concurrency.py`

---

## 4.2 前端核心实现

### 4.2.1 API 客户端 (api.ts)

前端 API 调用封装。

```typescript
// REST API for Web UI
export const api = {
  listTasks: (filters?) =>
    axios.get<Task[]>(`${API_BASE}/tasks`, { params: filters }),
  
  getTask: (taskId) =>
    axios.get<Task>(`${API_BASE}/tasks/${taskId}`),
  
  createTask: (data, by) =>
    axios.post<Task>(`${API_BASE}/tasks`, data, { params: { by } }),
  
  claimTask: (taskId, by) =>
    axios.post<Task>(`${API_BASE}/tasks/${taskId}/claim`, { by }),
  
  updateTask: (taskId, data) =>
    axios.patch<Task>(`${API_BASE}/tasks/${taskId}`, data),
  
  getBoardSummary: () =>
    axios.get<BoardSummary>(`${API_BASE}/board/summary`),
  
  getAuditLogs: (filters?) =>
    axios.get<AuditLog[]>(`${API_BASE}/audit-logs`, { params: filters }),
};

// MCP Tools API
export const mcp = {
  listTasks: (params?) =>
    axios.post(`${MCP_BASE}/list_tasks`, null, { params }),
  
  getTaskDetail: (taskId) =>
    axios.post(`${MCP_BASE}/get_task_detail`, null, { params: { task_id: taskId } }),
  
  claimTask: (taskId, by) =>
    axios.post(`${MCP_BASE}/claim_task`, null, { params: { task_id: taskId, by } }),
  
  updateTask: (params) =>
    axios.post(`${MCP_BASE}/update_task`, null, { params }),
  
  createTask: (params) =>
    axios.post(`${MCP_BASE}/create_task`, null, { params }),
};
```

**文件位置**: `frontend/src/api.ts`

---

### 4.2.2 看板页面 (BoardPage.tsx)

Kanban 风格看板，按状态分列显示任务。

```typescript
export default function BoardPage() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [filters, setFilters] = useState({ role: '', status: '', phase: '' });
  
  const getTasksByStatus = (status: TaskStatus) => {
    return tasks.filter(t => t.status === status);
  };
  
  return (
    <div className="board-page">
      <div className="board-columns">
        {STATUS_COLUMNS.map(status => (
          <div key={status} className="board-column">
            <div className="column-header">
              <span className={getStatusBadgeClass(status)}>
                {STATUS_LABELS[status]}
              </span>
            </div>
            <div className="column-content">
              {getTasksByStatus(status).map(task => (
                <Link to={`/task/${task.task_id}`} className={`task-card ${task.is_stale ? 'stale' : ''}`}>
                  <div className="task-header">
                    <span className="task-id">{task.task_id}</span>
                    {task.is_stale && <span className="stale-badge">STALE</span>}
                  </div>
                  <h4 className="task-title">{task.payload.title}</h4>
                </Link>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
```

**文件位置**: `frontend/src/pages/BoardPage.tsx`

---

### 4.2.3 任务详情页 (TaskDetailPage.tsx)

任务详情展示和操作页面。

```typescript
export default function TaskDetailPage() {
  const [task, setTask] = useState<Task | null>(null);
  const [actor, setActor] = useState('full-stack-developer');
  
  const handleClaim = async () => {
    try {
      await api.claimTask(taskId!, actor);
      loadTask();  // Refresh
    } catch (err) {
      setActionError(err.response?.data?.detail);
    }
  };
  
  const handleUpdate = async () => {
    try {
      await api.updateTask(taskId!, {
        by: actor,
        status: updateStatus,
        blocker: blocker,
        add_result: resultLink
      });
      loadTask();
    } catch (err) {
      setActionError(err.response?.data?.detail);
    }
  };
  
  return (
    <div className="task-detail-page">
      {task.is_stale && (
        <div className="alert alert-warning">
          This task is stale. The payload has been updated after the last markdown render.
        </div>
      )}
      
      <div className="task-payload card">
        <h3>Payload (Source of Truth)</h3>
        <pre>{JSON.stringify(task.payload, null, 2)}</pre>
      </div>
      
      <div className="task-actions card">
        {canClaim && <button onClick={handleClaim}>Claim Task</button>}
        {canUpdate && (
          <div className="action-section">
            <select value={updateStatus} onChange={...}>
              <option value="">Select status...</option>
              {VALID_STATUSES.map(s => <option value={s}>{s}</option>)}
            </select>
            <button onClick={handleUpdate}>Update Task</button>
          </div>
        )}
      </div>
    </div>
  );
}
```

**文件位置**: `frontend/src/pages/TaskDetailPage.tsx`

---

## 4.3 关键算法说明

### 4.3.1 陈旧任务检测

```python
def _check_is_stale(task: TaskDB) -> bool:
    """Check if task markdown is stale compared to payload"""
    if not task.markdown_updated_at:
        return True
    return task.payload_updated_at > task.markdown_updated_at
```

### 4.3.2 占位符检测

```python
def check_placeholders(markdown: str) -> list:
    """Check for placeholder patterns like <...> in markdown"""
    pattern = r'<[^>]+>'
    matches = re.findall(pattern, markdown)
    
    valid_html = ['<br>', '<hr>', '<p>', '</p>', ...]
    placeholders = [m for m in matches if m not in valid_html]
    return placeholders
```

### 4.3.3 Conditional Approval 自动创建 Re-review

```python
def _create_rereview_task(db, original_task, by):
    """Create a re-review task when conditional_approval is set"""
    rereview_id = f"{original_task.task_id}-rereview-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    
    payload = {
        "title": f"Re-review: {original_task.payload.get('title', 'Task')}",
        "description": f"This task was conditionally approved...",
        "priority": "high",
        "tags": ["re-review", "conditional-approval"],
        "original_task_id": original_task.task_id
    }
    
    rereview_task = TaskDB(
        task_id=rereview_id,
        owner_role=original_task.owner_role,  # 继承 owner_role
        phase_id=original_task.phase_id,       # 继承 phase_id
        status=TaskStatus.TODO,
        payload=payload,
        ...
    )
    
    db.add(rereview_task)
    audit_logger.log(db, action="create_rereview_task", ...)
    return rereview_task
```
