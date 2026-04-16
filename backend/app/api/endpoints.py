from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..schemas import (
    TaskCreate,
    TaskClaim,
    TaskUpdate,
    TaskResponse,
    BoardSummary,
    PolicyResponse,
    AuditLogResponse,
)
from ..services import TaskService, AuditService
from ..models.task import TaskStatus

router = APIRouter()


@router.get("/tasks", response_model=List[TaskResponse])
def list_tasks(
    role: Optional[str] = None,
    status: Optional[TaskStatus] = None,
    phase: Optional[str] = None,
    db: Session = Depends(get_db),
):
    service = TaskService(db)
    tasks = service.list_tasks(role=role, status=status, phase=phase)
    return tasks


@router.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task_detail(task_id: str, db: Session = Depends(get_db)):
    service = TaskService(db)
    task = service.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.post("/tasks/claim", response_model=TaskResponse)
def claim_task(data: TaskClaim, db: Session = Depends(get_db)):
    service = TaskService(db)
    task, error = service.claim_task(data.task_id, data.by)
    if error:
        raise HTTPException(status_code=400, detail=error)
    return task


@router.post("/tasks/update", response_model=TaskResponse)
def update_task(data: TaskUpdate, db: Session = Depends(get_db)):
    service = TaskService(db)
    task, error = service.update_task(data)
    if error:
        raise HTTPException(status_code=400, detail=error)
    return task


@router.post("/tasks", response_model=TaskResponse)
def create_task(data: TaskCreate, db: Session = Depends(get_db)):
    service = TaskService(db)
    task, error = service.create_task(data)
    if error:
        raise HTTPException(status_code=400, detail=error)
    return task


@router.get("/board/summary", response_model=BoardSummary)
def get_board_summary(db: Session = Depends(get_db)):
    service = TaskService(db)
    return service.get_board_summary()


@router.get("/policy", response_model=PolicyResponse)
def get_policy(db: Session = Depends(get_db)):
    service = TaskService(db)
    return service.get_policy()


@router.get("/audit/logs", response_model=List[AuditLogResponse])
def get_audit_logs(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    service = AuditService(db)
    return service.get_logs(skip=skip, limit=limit)
