from typing import Optional, List, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_

from ..models.task import Task, TaskStatus
from ..schemas.task import TaskCreate, TaskUpdate
from .audit_service import AuditService
from ..core.config import get_settings

settings = get_settings()


class TaskService:
    def __init__(self, db: Session):
        self.db = db
        self.audit_service = AuditService(db)

    def _check_permission(self, task: Task, by: str) -> bool:
        return task.owner_role == by or by == "admin" or by == "system"

    def _create_review_task(self, parent_task: Task, by: str) -> Task:
        review_id = f"{parent_task.id}-review"
        existing = self.db.query(Task).filter(Task.id == review_id).first()
        if existing:
            return existing

        review_task = Task(
            id=review_id,
            owner_role=parent_task.owner_role,
            phase_id=parent_task.phase_id,
            status=TaskStatus.TODO,
            payload={
                "title": f"Review: {parent_task.payload.get('title', '')}",
                "description": f"Please review the task: {parent_task.id}\nThis task was conditionally approved and requires re-review.",
                "parent_task": parent_task.id,
            },
            markdown=f"# Review: {parent_task.payload.get('title', '')}\n\nPlease review task **{parent_task.id}**.\n\nThis task was conditionally approved and requires final review.",
            is_review_task=1,
            parent_task_id=parent_task.id,
            payload_updated_at=datetime.utcnow(),
            markdown_updated_at=datetime.utcnow(),
        )
        self.db.add(review_task)
        self.db.flush()
        return review_task

    def create_task(self, data: TaskCreate) -> Tuple[Optional[Task], Optional[str]]:
        start = self.audit_service.log_start()
        params = f"task_id={data.task_id}, owner={data.owner_role}, force={data.force}"

        try:
            existing = self.db.query(Task).filter(Task.id == data.task_id).first()
            if existing and not data.force:
                raise ValueError(f"Task {data.task_id} already exists, use force=true to overwrite")

            if existing:
                self.db.delete(existing)
                self.db.flush()

            task = Task(
                id=data.task_id,
                owner_role=data.owner_role,
                phase_id=data.phase_id,
                status=TaskStatus.TODO,
                payload=data.payload,
                markdown=data.markdown,
                result_links=[],
                payload_updated_at=datetime.utcnow(),
                markdown_updated_at=datetime.utcnow(),
            )
            self.db.add(task)
            self.db.commit()
            self.db.refresh(task)

            self.audit_service.log(
                who=data.by,
                action="create_task",
                target=data.task_id,
                params_summary=params,
                result="success",
                start_time=start,
            )
            return task, None

        except Exception as e:
            self.db.rollback()
            self.audit_service.log(
                who=data.by,
                action="create_task",
                target=data.task_id,
                params_summary=params,
                result="error",
                error=str(e),
                start_time=start,
            )
            return None, str(e)

    def claim_task(self, task_id: str, by: str) -> Tuple[Optional[Task], Optional[str]]:
        start = self.audit_service.log_start()
        
        try:
            task = self.db.query(Task).filter(Task.id == task_id).with_for_update().first()
            if not task:
                raise ValueError(f"Task {task_id} not found")

            if not self._check_permission(task, by):
                raise ValueError(f"Permission denied: only {task.owner_role} can claim this task")

            can_claim, reason = task.can_claim()
            if not can_claim:
                raise ValueError(reason)

            task.status = TaskStatus.DOING
            task.claimed_by = by
            task.updated_at = datetime.utcnow()
            
            self.db.commit()
            self.db.refresh(task)

            self.audit_service.log(
                who=by,
                action="claim_task",
                target=task_id,
                params_summary=f"by={by}",
                result="success",
                start_time=start,
            )
            return task, None

        except Exception as e:
            self.db.rollback()
            self.audit_service.log(
                who=by,
                action="claim_task",
                target=task_id,
                params_summary=f"by={by}",
                result="error",
                error=str(e),
                start_time=start,
            )
            return None, str(e)

    def update_task(self, data: TaskUpdate) -> Tuple[Optional[Task], Optional[str]]:
        start = self.audit_service.log_start()
        params = f"status={data.status}, by={data.by}"

        try:
            task = self.db.query(Task).filter(Task.id == data.task_id).with_for_update().first()
            if not task:
                raise ValueError(f"Task {data.task_id} not found")

            if not self._check_permission(task, data.by):
                raise ValueError(f"Permission denied: only {task.owner_role} can update this task")

            if data.status == TaskStatus.BLOCKED and not data.blocker:
                raise ValueError("Blocker must be provided when setting status to blocked")

            if data.status == TaskStatus.CONDITIONAL_APPROVAL:
                self._create_review_task(task, data.by)

            if data.blocker is not None:
                task.blocker = data.blocker

            if data.add_result is not None and data.add_result:
                if not isinstance(task.result_links, list):
                    task.result_links = []
                task.result_links.append(data.add_result)

            task.status = data.status
            task.updated_at = datetime.utcnow()
            
            self.db.commit()
            self.db.refresh(task)

            self.audit_service.log(
                who=data.by,
                action="update_task",
                target=data.task_id,
                params_summary=params,
                result="success",
                start_time=start,
            )
            return task, None

        except Exception as e:
            self.db.rollback()
            self.audit_service.log(
                who=data.by,
                action="update_task",
                target=data.task_id,
                params_summary=params,
                result="error",
                error=str(e),
                start_time=start,
            )
            return None, str(e)

    def get_task(self, task_id: str) -> Optional[Task]:
        return self.db.query(Task).filter(Task.id == task_id).first()

    def list_tasks(
        self,
        role: Optional[str] = None,
        status: Optional[TaskStatus] = None,
        phase: Optional[str] = None,
    ) -> List[Task]:
        query = self.db.query(Task)
        conditions = []
        
        if role:
            conditions.append(Task.owner_role == role)
        if status:
            conditions.append(Task.status == status)
        if phase:
            conditions.append(Task.phase_id == phase)
            
        if conditions:
            query = query.filter(and_(*conditions))
            
        return query.order_by(Task.created_at.desc()).all()

    def get_board_summary(self) -> dict:
        tasks = self.db.query(Task).all()
        
        by_status = {}
        by_role = {}
        doing_by_role = {}
        stale_cards = 0
        pending_reviews = 0

        for task in tasks:
            by_status[task.status.value] = by_status.get(task.status.value, 0) + 1
            
            by_role[task.owner_role] = by_role.get(task.owner_role, 0) + 1
            
            if task.status == TaskStatus.DOING:
                doing_by_role[task.owner_role] = doing_by_role.get(task.owner_role, 0) + 1

            if task.is_stale:
                stale_cards += 1

            if task.is_review_task and task.status == TaskStatus.TODO:
                pending_reviews += 1

        return {
            "total_tasks": len(tasks),
            "by_status": by_status,
            "by_role": by_role,
            "stale_cards": stale_cards,
            "doing_by_role": doing_by_role,
            "pending_reviews": pending_reviews,
        }

    def get_policy(self) -> dict:
        return {
            "version": settings.POLICY_VERSION,
            "valid_statuses": [s.value for s in TaskStatus],
            "rules": [
                "Only tasks in todo status can be claimed",
                "Blocked status requires a blocker description",
                "Payload must have title and description",
                "Markdown may not contain placeholders",
                "Stale cards must be re-rendered before claim",
                "Only owner_role may claim/update their tasks",
                "Conditional approval auto-creates re-review tasks",
            ],
        }
