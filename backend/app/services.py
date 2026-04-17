from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime
from typing import Optional, List, Dict, Any
import json

from app.models import TaskDB, TaskStatus, AuditLogDB
from app.markdown_renderer import render_task_markdown, check_placeholders, validate_payload
from app.audit import audit_logger
from app.concurrency import ConcurrencyControl, transactional


class TaskServiceError(Exception):
    """Base exception for task service errors"""
    def __init__(self, message: str, code: str = "TASK_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class PermissionError(TaskServiceError):
    """Permission denied error"""
    def __init__(self, message: str):
        super().__init__(message, "PERMISSION_DENIED")


class ValidationError(TaskServiceError):
    """Validation error"""
    def __init__(self, message: str):
        super().__init__(message, "VALIDATION_ERROR")


class StaleTaskError(TaskServiceError):
    """Task is stale and needs re-rendering"""
    def __init__(self, message: str):
        super().__init__(message, "STALE_TASK")


class TaskService:
    """Core task service with all business rules"""
    
    @staticmethod
    def _check_is_stale(task: TaskDB) -> bool:
        """Check if task markdown is stale compared to payload"""
        if not task.markdown_updated_at:
            return True
        return task.payload_updated_at > task.markdown_updated_at
    
    @staticmethod
    def _to_response(task: TaskDB) -> Dict[str, Any]:
        """Convert TaskDB to response dict with stale flag"""
        return {
            "task_id": task.task_id,
            "owner_role": task.owner_role,
            "phase_id": task.phase_id,
            "status": task.status,
            "payload": task.payload,
            "markdown": task.markdown,
            "blocker": task.blocker,
            "result_links": task.result_links or [],
            "payload_updated_at": task.payload_updated_at,
            "markdown_updated_at": task.markdown_updated_at,
            "created_at": task.created_at,
            "updated_at": task.updated_at,
            "claimed_by": task.claimed_by,
            "claimed_at": task.claimed_at,
            "is_stale": TaskService._check_is_stale(task)
        }
    
    @staticmethod
    def create_task(
        db: Session,
        task_id: str,
        owner_role: str,
        by: str,
        phase: Optional[str] = None,
        payload: Dict[str, Any] = None,
        force: bool = False
    ) -> Dict[str, Any]:
        """Create a new task"""
        
        # Check if task exists
        existing = db.query(TaskDB).filter(TaskDB.task_id == task_id).first()
        if existing and not force:
            raise TaskServiceError(f"Task {task_id} already exists", "TASK_EXISTS")
        
        # Validate payload
        if payload:
            is_valid, error_msg = validate_payload(payload)
            if not is_valid:
                raise ValidationError(error_msg)
        else:
            payload = {"title": f"Task {task_id}"}
        
        # Render markdown
        markdown = render_task_markdown(
            task_id=task_id,
            payload=payload,
            owner_role=owner_role,
            phase_id=phase
        )
        
        now = datetime.utcnow()
        
        if existing and force:
            # Update existing task
            existing.owner_role = owner_role
            existing.phase_id = phase
            existing.payload = payload
            existing.markdown = markdown
            existing.payload_updated_at = now
            existing.markdown_updated_at = now
            existing.status = TaskStatus.TODO
            existing.blocker = None
            existing.result_links = []
            existing.claimed_by = None
            existing.claimed_at = None
            
            db.flush()
            
            audit_logger.log(
                db=db,
                action="create_task",
                actor=by,
                target_type="task",
                target_id=task_id,
                params={"owner_role": owner_role, "phase": phase, "force": True}
            )
            
            return TaskService._to_response(existing)
        
        # Create new task
        task = TaskDB(
            task_id=task_id,
            owner_role=owner_role,
            phase_id=phase,
            status=TaskStatus.TODO,
            payload=payload,
            markdown=markdown,
            payload_updated_at=now,
            markdown_updated_at=now,
            result_links=[]
        )
        
        db.add(task)
        db.flush()
        
        audit_logger.log(
            db=db,
            action="create_task",
            actor=by,
            target_type="task",
            target_id=task_id,
            params={"owner_role": owner_role, "phase": phase}
        )
        
        return TaskService._to_response(task)
    
    @staticmethod
    def get_task(db: Session, task_id: str) -> Optional[Dict[str, Any]]:
        """Get task by ID"""
        task = db.query(TaskDB).filter(TaskDB.task_id == task_id).first()
        if not task:
            return None
        return TaskService._to_response(task)
    
    @staticmethod
    def list_tasks(
        db: Session,
        role: Optional[str] = None,
        status: Optional[str] = None,
        phase: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """List tasks with filters"""
        query = db.query(TaskDB)
        
        if role:
            query = query.filter(TaskDB.owner_role == role)
        if status:
            query = query.filter(TaskDB.status == status)
        if phase:
            query = query.filter(TaskDB.phase_id == phase)
        
        tasks = query.order_by(TaskDB.created_at.desc()).all()
        return [TaskService._to_response(t) for t in tasks]
    
    @staticmethod
    def claim_task(db: Session, task_id: str, by: str) -> Dict[str, Any]:
        """Claim a task (todo -> doing)"""
        
        with ConcurrencyControl.task_lock(task_id):
            task = db.query(TaskDB).filter(TaskDB.task_id == task_id).first()
            
            if not task:
                raise TaskServiceError(f"Task {task_id} not found", "TASK_NOT_FOUND")
            
            # Check ownership
            if task.owner_role != by:
                raise PermissionError(f"Only {task.owner_role} can claim this task")
            
            # Check status
            if task.status != TaskStatus.TODO:
                raise TaskServiceError(
                    f"Cannot claim task in status {task.status}. Must be 'todo'",
                    "INVALID_STATUS"
                )
            
            # Check if stale
            if TaskService._check_is_stale(task):
                raise StaleTaskError(
                    "Task is stale. Payload was updated after last markdown render. "
                    "Please re-render the task first."
                )
            
            # Check for placeholders in markdown
            placeholders = check_placeholders(task.markdown)
            if placeholders:
                raise ValidationError(
                    f"Task contains placeholders: {placeholders}. Please resolve before claiming."
                )
            
            # Validate payload
            is_valid, error_msg = validate_payload(task.payload)
            if not is_valid:
                raise ValidationError(error_msg)
            
            # Update task
            task.status = TaskStatus.DOING
            task.claimed_by = by
            task.claimed_at = datetime.utcnow()
            task.updated_at = datetime.utcnow()
            
            db.flush()
            
            audit_logger.log(
                db=db,
                action="claim_task",
                actor=by,
                target_type="task",
                target_id=task_id,
                params={"previous_status": TaskStatus.TODO}
            )
            
            return TaskService._to_response(task)
    
    @staticmethod
    def update_task(
        db: Session,
        task_id: str,
        by: str,
        status: Optional[str] = None,
        blocker: Optional[str] = None,
        add_result: Optional[str] = None
    ) -> Dict[str, Any]:
        """Update task status and metadata"""
        
        with ConcurrencyControl.task_lock(task_id):
            task = db.query(TaskDB).filter(TaskDB.task_id == task_id).first()
            
            if not task:
                raise TaskServiceError(f"Task {task_id} not found", "TASK_NOT_FOUND")
            
            # Check ownership for updates
            if task.owner_role != by:
                raise PermissionError(f"Only {task.owner_role} can update this task")
            
            previous_status = task.status
            params = {"previous_status": previous_status}
            
            # Handle status transition
            if status:
                # Validate status transition
                valid_transitions = {
                    TaskStatus.TODO: [TaskStatus.DOING],
                    TaskStatus.DOING: [TaskStatus.BLOCKED, TaskStatus.DONE, TaskStatus.CONDITIONAL_APPROVAL],
                    TaskStatus.BLOCKED: [TaskStatus.DOING, TaskStatus.DONE],
                    TaskStatus.DONE: [],
                    TaskStatus.CONDITIONAL_APPROVAL: []
                }
                
                if status not in valid_transitions.get(previous_status, []):
                    raise TaskServiceError(
                        f"Invalid status transition from {previous_status} to {status}",
                        "INVALID_TRANSITION"
                    )
                
                # Blocked requires blocker
                if status == TaskStatus.BLOCKED and not blocker:
                    raise ValidationError("Blocker is required when setting status to 'blocked'")
                
                task.status = status
                params["new_status"] = status
                
                # Handle conditional_approval - create re-review task
                if status == TaskStatus.CONDITIONAL_APPROVAL:
                    TaskService._create_rereview_task(db, task, by)
            
            # Update blocker
            if blocker is not None:
                task.blocker = blocker
                params["blocker"] = blocker
            
            # Add result link
            if add_result:
                if task.result_links is None:
                    task.result_links = []
                task.result_links.append(add_result)
                params["added_result"] = add_result
            
            task.updated_at = datetime.utcnow()
            
            # Re-render markdown if needed
            task.markdown = render_task_markdown(
                task_id=task.task_id,
                payload=task.payload,
                owner_role=task.owner_role,
                phase_id=task.phase_id,
                blocker=task.blocker,
                result_links=task.result_links
            )
            task.markdown_updated_at = datetime.utcnow()
            
            db.flush()
            
            audit_logger.log(
                db=db,
                action="update_task",
                actor=by,
                target_type="task",
                target_id=task_id,
                params=params
            )
            
            return TaskService._to_response(task)
    
    @staticmethod
    def _create_rereview_task(db: Session, original_task: TaskDB, by: str) -> TaskDB:
        """Create a re-review task when conditional_approval is set"""
        
        rereview_id = f"{original_task.task_id}-rereview-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        
        payload = {
            "title": f"Re-review: {original_task.payload.get('title', 'Task')}",
            "description": f"This task was conditionally approved. Please re-review.\n\nOriginal task: {original_task.task_id}",
            "priority": "high",
            "tags": ["re-review", "conditional-approval"],
            "original_task_id": original_task.task_id
        }
        
        markdown = render_task_markdown(
            task_id=rereview_id,
            payload=payload,
            owner_role=original_task.owner_role,
            phase_id=original_task.phase_id
        )
        
        now = datetime.utcnow()
        
        rereview_task = TaskDB(
            task_id=rereview_id,
            owner_role=original_task.owner_role,
            phase_id=original_task.phase_id,
            status=TaskStatus.TODO,
            payload=payload,
            markdown=markdown,
            payload_updated_at=now,
            markdown_updated_at=now,
            result_links=[]
        )
        
        db.add(rereview_task)
        
        audit_logger.log(
            db=db,
            action="create_rereview_task",
            actor=by,
            target_type="task",
            target_id=rereview_id,
            params={"original_task": original_task.task_id}
        )
        
        return rereview_task
    
    @staticmethod
    def get_board_summary(db: Session) -> Dict[str, Any]:
        """Get board summary statistics"""
        
        from sqlalchemy import func
        
        # Total tasks
        total = db.query(TaskDB).count()
        
        # By status
        status_counts = db.query(
            TaskDB.status,
            func.count(TaskDB.task_id)
        ).group_by(TaskDB.status).all()
        
        by_status = {s.value if hasattr(s, 'value') else s: c for s, c in status_counts}
        
        # By role
        role_counts = db.query(
            TaskDB.owner_role,
            func.count(TaskDB.task_id)
        ).group_by(TaskDB.owner_role).all()
        
        by_role = {r: c for r, c in role_counts}
        
        # Stale tasks
        stale_count = 0
        tasks = db.query(TaskDB).all()
        for task in tasks:
            if TaskService._check_is_stale(task):
                stale_count += 1
        
        # Doing without claim (shouldn't happen but check anyway)
        doing_without_claim = db.query(TaskDB).filter(
            and_(
                TaskDB.status == TaskStatus.DOING,
                TaskDB.claimed_by.is_(None)
            )
        ).count()
        
        # Check for full-stack-developer with multiple doing tasks
        fsd_doing = db.query(TaskDB).filter(
            and_(
                TaskDB.owner_role == "full-stack-developer",
                TaskDB.status == TaskStatus.DOING
            )
        ).count()
        
        return {
            "total_tasks": total,
            "by_status": by_status,
            "by_role": by_role,
            "stale_tasks": stale_count,
            "doing_without_claim": doing_without_claim,
            "full_stack_developer_doing_count": fsd_doing
        }
    
    @staticmethod
    def get_policy() -> Dict[str, Any]:
        """Get current policy/rules"""
        return {
            "version": "1.0.0",
            "valid_statuses": ["todo", "doing", "blocked", "done", "conditional_approval"],
            "rules": {
                "claim": {
                    "allowed_transition": "todo -> doing",
                    "requires_owner": True,
                    "preconditions": [
                        "payload_valid",
                        "no_placeholders",
                        "not_stale"
                    ]
                },
                "blocked": {
                    "requires_blocker": True
                },
                "conditional_approval": {
                    "auto_creates_rereview": True,
                    "inherits_owner_role": True,
                    "inherits_phase": True
                }
            }
        }
    
    @staticmethod
    def get_audit_logs(
        db: Session,
        target_type: Optional[str] = None,
        target_id: Optional[str] = None,
        actor: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get audit logs"""
        logs = audit_logger.get_logs(
            db=db,
            target_type=target_type,
            target_id=target_id,
            actor=actor,
            limit=limit
        )
        
        return [{
            "id": log.id,
            "timestamp": log.timestamp,
            "action": log.action,
            "actor": log.actor,
            "target_type": log.target_type,
            "target_id": log.target_id,
            "params_summary": log.params_summary,
            "result": log.result,
            "error_message": log.error_message
        } for log in logs]
