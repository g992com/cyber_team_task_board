import re
from typing import Optional, Dict, Any, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from app.models import Task, TaskStatus, AuditLog
from app.schemas import TaskCreate, TaskClaim, TaskUpdate


class TaskServiceError(Exception):
    def __init__(self, message: str, code: str):
        self.message = message
        self.code = code
        super().__init__(message)


class TaskService:
    VALID_STATUSES = [TaskStatus.TODO, TaskStatus.DOING, TaskStatus.BLOCKED, TaskStatus.DONE, TaskStatus.CONDITIONAL_APPROVAL]
    PLACEHOLDER_PATTERN = re.compile(r'<[^>]*>')
    
    def __init__(self, db: Session):
        self.db = db
    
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
    
    def _validate_payload(self, payload: Dict[str, Any]) -> bool:
        if not payload or not isinstance(payload, dict):
            return False
        required_fields = ['title', 'description']
        for field in required_fields:
            if field not in payload or not payload[field]:
                return False
        return True
    
    def _check_placeholder(self, markdown: str) -> bool:
        if not markdown:
            return True
        return not bool(self.PLACEHOLDER_PATTERN.search(markdown))
    
    def _is_card_stale(self, task: Task) -> bool:
        if not task.markdown_updated_at:
            return False
        return task.payload_updated_at > task.markdown_updated_at
    
    def _render_markdown(self, payload: Dict[str, Any]) -> str:
        lines = [
            f"# {payload.get('title', 'Untitled Task')}",
            "",
            f"**Description:** {payload.get('description', 'No description')}",
            ""
        ]
        
        if 'acceptance_criteria' in payload:
            lines.append("## Acceptance Criteria")
            for item in payload['acceptance_criteria']:
                lines.append(f"- {item}")
            lines.append("")
        
        if 'dependencies' in payload:
            lines.append("## Dependencies")
            for dep in payload['dependencies']:
                lines.append(f"- {dep}")
            lines.append("")
        
        if 'notes' in payload:
            lines.append(f"## Notes\n{payload['notes']}")
            lines.append("")
        
        return "\n".join(lines)
    
    def _check_permission(self, task: Task, by: str) -> bool:
        return task.owner_role == by or by == "admin"
    
    def _check_multiple_doing(self, owner_role: str) -> bool:
        count = self.db.query(Task).filter(
            Task.owner_role == owner_role,
            Task.status == TaskStatus.DOING
        ).count()
        return count > 0
    
    def create_task(self, data: TaskCreate) -> Task:
        existing = self.db.query(Task).filter(Task.task_id == data.task_id).first()
        if existing:
            if not data.force:
                self._log_audit(data.by, "create_task", data.task_id, f"owner={data.owner_role}", "failed", "Task already exists")
                raise TaskServiceError(f"Task {data.task_id} already exists", "TASK_EXISTS")
            self.db.delete(existing)
            self.db.commit()
        
        if not self._validate_payload(data.payload):
            self._log_audit(data.by, "create_task", data.task_id, f"owner={data.owner_role}", "failed", "Invalid payload")
            raise TaskServiceError("Invalid payload: missing required fields", "INVALID_PAYLOAD")
        
        markdown = self._render_markdown(data.payload)
        
        task = Task(
            task_id=data.task_id,
            owner_role=data.owner_role,
            phase_id=data.phase_id,
            status=TaskStatus.TODO,
            payload=data.payload,
            markdown=markdown,
            payload_updated_at=datetime.utcnow(),
            markdown_updated_at=datetime.utcnow(),
            created_by=data.by
        )
        
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        
        self._log_audit(data.by, "create_task", data.task_id, f"owner={data.owner_role}, phase={data.phase_id}", "success")
        
        return task
    
    def claim_task(self, data: TaskClaim) -> Task:
        task = self.db.query(Task).filter(Task.task_id == data.task_id).first()
        if not task:
            self._log_audit(data.by, "claim_task", data.task_id, "", "failed", "Task not found")
            raise TaskServiceError(f"Task {data.task_id} not found", "TASK_NOT_FOUND")
        
        if not self._check_permission(task, data.by):
            self._log_audit(data.by, "claim_task", data.task_id, "", "failed", "Permission denied")
            raise TaskServiceError("Permission denied: not the owner", "PERMISSION_DENIED")
        
        if task.status != TaskStatus.TODO:
            self._log_audit(data.by, "claim_task", data.task_id, f"current_status={task.status}", "failed", "Invalid status for claim")
            raise TaskServiceError(f"Cannot claim task with status {task.status}", "INVALID_STATUS")
        
        if not self._validate_payload(task.payload):
            self._log_audit(data.by, "claim_task", data.task_id, "", "failed", "Invalid payload")
            raise TaskServiceError("Task payload is invalid", "INVALID_PAYLOAD")
        
        if not self._check_placeholder(task.markdown):
            self._log_audit(data.by, "claim_task", data.task_id, "", "failed", "Markdown contains placeholders")
            raise TaskServiceError("Markdown contains placeholders", "HAS_PLACEHOLDER")
        
        if self._is_card_stale(task):
            self._log_audit(data.by, "claim_task", data.task_id, "", "failed", "Card is stale")
            raise TaskServiceError("Card is stale: payload updated after markdown", "CARD_STALE")
        
        if task.owner_role == "full-stack-developer" and self._check_multiple_doing(task.owner_role):
            self._log_audit(data.by, "claim_task", data.task_id, "", "failed", "Multiple doing tasks")
            raise TaskServiceError("full-stack-developer already has a doing task", "MULTIPLE_DOING")
        
        task.status = TaskStatus.DOING
        self.db.commit()
        self.db.refresh(task)
        
        self._log_audit(data.by, "claim_task", data.task_id, "", "success")
        
        return task
    
    def update_task(self, data: TaskUpdate) -> Task:
        task = self.db.query(Task).filter(Task.task_id == data.task_id).first()
        if not task:
            self._log_audit(data.by, "update_task", data.task_id, "", "failed", "Task not found")
            raise TaskServiceError(f"Task {data.task_id} not found", "TASK_NOT_FOUND")
        
        if not self._check_permission(task, data.by):
            self._log_audit(data.by, "update_task", data.task_id, f"status={data.status}", "failed", "Permission denied")
            raise TaskServiceError("Permission denied: not the owner", "PERMISSION_DENIED")
        
        if data.status == TaskStatus.BLOCKED and not data.blocker:
            self._log_audit(data.by, "update_task", data.task_id, f"status={data.status}", "failed", "Blocker required")
            raise TaskServiceError("Blocker is required for blocked status", "BLOCKER_REQUIRED")
        
        task.status = data.status
        
        if data.blocker:
            task.blocker = data.blocker
        
        if data.add_result:
            if not task.result_links:
                task.result_links = []
            task.result_links.append(data.add_result)
        
        self.db.commit()
        self.db.refresh(task)
        
        self._log_audit(data.by, "update_task", data.task_id, f"status={data.status}", "success")
        
        if data.status == TaskStatus.CONDITIONAL_APPROVAL:
            self._create_rereview_task(task)
        
        return task
    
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
            payload_updated_at=datetime.utcnow(),
            markdown_updated_at=datetime.utcnow(),
            created_by="system"
        )
        
        self.db.add(rereview_task)
        self.db.commit()
        
        self._log_audit("system", "create_rereview", rereview_id, f"from={original_task.task_id}", "success")
    
    def get_task(self, task_id: str) -> Optional[Task]:
        return self.db.query(Task).filter(Task.task_id == task_id).first()
    
    def list_tasks(self, role: str = None, status: str = None, phase: str = None) -> List[Task]:
        query = self.db.query(Task)
        
        if role:
            query = query.filter(Task.owner_role == role)
        if status:
            try:
                status_enum = TaskStatus(status)
                query = query.filter(Task.status == status_enum)
            except ValueError:
                pass
        if phase:
            query = query.filter(Task.phase_id == phase)
        
        return query.order_by(Task.created_at.desc()).all()
    
    def get_board_summary(self) -> Dict[str, Any]:
        tasks = self.db.query(Task).all()
        
        by_status = {}
        for status in TaskStatus:
            by_status[status.value] = sum(1 for t in tasks if t.status == status)
        
        by_role = {}
        for task in tasks:
            by_role[task.owner_role] = by_role.get(task.owner_role, 0) + 1
        
        doing_count_by_role = {}
        for task in tasks:
            if task.status == TaskStatus.DOING:
                doing_count_by_role[task.owner_role] = doing_count_by_role.get(task.owner_role, 0) + 1
        
        stale_cards = [t.task_id for t in tasks if self._is_card_stale(t)]
        
        conditional_tasks = [t for t in tasks if t.status == TaskStatus.CONDITIONAL_APPROVAL]
        missing_rereview = []
        for ct in conditional_tasks:
            rereview_id = f"{ct.task_id}-rereview"
            if not any(t.task_id == rereview_id for t in tasks):
                missing_rereview.append(ct.task_id)
        
        multiple_doing_warnings = []
        for role, count in doing_count_by_role.items():
            if role == "full-stack-developer" and count > 1:
                multiple_doing_warnings.append(f"full-stack-developer has {count} doing tasks")
        
        return {
            "total_tasks": len(tasks),
            "by_status": by_status,
            "by_role": by_role,
            "doing_count_by_role": doing_count_by_role,
            "stale_cards": stale_cards,
            "missing_rereview": missing_rereview,
            "multiple_doing_warnings": multiple_doing_warnings
        }
    
    def get_policy(self) -> Dict[str, Any]:
        return {
            "version": "1.0.0",
            "valid_statuses": [s.value for s in TaskStatus],
            "claim_rules": {
                "from_status": "todo",
                "validation": ["payload_valid", "no_placeholder", "card_not_stale"]
            },
            "permission_rules": {
                "default": "only owner_role can claim/update",
                "admin_override": True
            },
            "state_transitions": {
                "todo": ["doing"],
                "doing": ["blocked", "done", "conditional_approval"],
                "blocked": ["doing", "done"],
                "done": [],
                "conditional_approval": ["done"]
            }
        }
    
    def get_audit_logs(self, target: str = None, limit: int = 100) -> List[AuditLog]:
        query = self.db.query(AuditLog)
        if target:
            query = query.filter(AuditLog.target == target)
        return query.order_by(AuditLog.created_at.desc()).limit(limit).all()
    
    def refresh_markdown(self, task_id: str) -> Task:
        task = self.db.query(Task).filter(Task.task_id == task_id).first()
        if not task:
            raise TaskServiceError(f"Task {task_id} not found", "TASK_NOT_FOUND")
        
        task.markdown = self._render_markdown(task.payload)
        task.markdown_updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(task)
        
        return task
