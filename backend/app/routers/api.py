from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.services import TaskService, TaskServiceError
from app.schemas import (
    TaskCreate, TaskClaim, TaskUpdate, TaskResponse, TaskListResponse,
    AuditLogListResponse, BoardSummary, PolicyResponse
)

router = APIRouter(prefix="/api", tags=["REST API"])


def _task_to_response(task) -> TaskResponse:
    return TaskResponse(
        id=task.id,
        task_id=task.task_id,
        owner_role=task.owner_role,
        phase_id=task.phase_id,
        status=task.status,
        payload=task.payload,
        markdown=task.markdown,
        blocker=task.blocker,
        result_links=task.result_links,
        payload_updated_at=task.payload_updated_at,
        markdown_updated_at=task.markdown_updated_at,
        created_at=task.created_at,
        updated_at=task.updated_at,
        created_by=task.created_by
    )


@router.get("/tasks", response_model=TaskListResponse)
async def list_tasks(
    role: Optional[str] = None,
    status: Optional[str] = None,
    phase: Optional[str] = None,
    db: Session = Depends(get_db)
):
    service = TaskService(db)
    tasks = service.list_tasks(role=role, status=status, phase=phase)
    return TaskListResponse(
        tasks=[_task_to_response(t) for t in tasks],
        total=len(tasks)
    )


@router.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(task_id: str, db: Session = Depends(get_db)):
    service = TaskService(db)
    task = service.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return _task_to_response(task)


@router.post("/tasks", response_model=TaskResponse)
async def create_task(data: TaskCreate, db: Session = Depends(get_db)):
    service = TaskService(db)
    try:
        task = service.create_task(data)
        return _task_to_response(task)
    except TaskServiceError as e:
        raise HTTPException(status_code=400, detail={"message": e.message, "code": e.code})


@router.post("/tasks/{task_id}/claim", response_model=TaskResponse)
async def claim_task(task_id: str, by: str = Query(...), db: Session = Depends(get_db)):
    service = TaskService(db)
    try:
        task = service.claim_task(TaskClaim(task_id=task_id, by=by))
        return _task_to_response(task)
    except TaskServiceError as e:
        raise HTTPException(status_code=400, detail={"message": e.message, "code": e.code})


@router.patch("/tasks/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: str,
    status: str = Query(...),
    by: str = Query(...),
    blocker: Optional[str] = None,
    add_result: Optional[str] = None,
    db: Session = Depends(get_db)
):
    service = TaskService(db)
    try:
        from app.models import TaskStatus
        status_enum = TaskStatus(status)
        task = service.update_task(TaskUpdate(
            task_id=task_id,
            status=status_enum,
            by=by,
            blocker=blocker,
            add_result=add_result
        ))
        return _task_to_response(task)
    except TaskServiceError as e:
        raise HTTPException(status_code=400, detail={"message": e.message, "code": e.code})
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid status value")


@router.post("/tasks/{task_id}/refresh", response_model=TaskResponse)
async def refresh_markdown(task_id: str, db: Session = Depends(get_db)):
    service = TaskService(db)
    try:
        task = service.refresh_markdown(task_id)
        return _task_to_response(task)
    except TaskServiceError as e:
        raise HTTPException(status_code=400, detail={"message": e.message, "code": e.code})


@router.get("/board/summary", response_model=BoardSummary)
async def get_board_summary(db: Session = Depends(get_db)):
    service = TaskService(db)
    return BoardSummary(**service.get_board_summary())


@router.get("/policy", response_model=PolicyResponse)
async def get_policy(db: Session = Depends(get_db)):
    service = TaskService(db)
    return PolicyResponse(**service.get_policy())


@router.get("/audit-logs", response_model=AuditLogListResponse)
async def get_audit_logs(
    target: Optional[str] = None,
    limit: int = Query(100, le=500),
    db: Session = Depends(get_db)
):
    service = TaskService(db)
    logs = service.get_audit_logs(target=target, limit=limit)
    from app.schemas import AuditLogResponse
    return AuditLogListResponse(
        logs=[AuditLogResponse.model_validate(log) for log in logs],
        total=len(logs)
    )
