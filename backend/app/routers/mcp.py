from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional, Any
from app.database import get_db
from app.services import TaskService, TaskServiceError
from app.schemas import (
    TaskCreate, TaskClaim, TaskUpdate, TaskResponse, TaskListResponse,
    AuditLogListResponse, BoardSummary, PolicyResponse, MCPToolResponse
)
from app.models import TaskStatus

router = APIRouter(prefix="/mcp", tags=["MCP Tools"])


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


@router.get("/list_tasks", response_model=MCPToolResponse)
async def mcp_list_tasks(
    role: Optional[str] = None,
    status: Optional[str] = None,
    phase: Optional[str] = None,
    db: Session = Depends(get_db)
):
    service = TaskService(db)
    try:
        tasks = service.list_tasks(role=role, status=status, phase=phase)
        return MCPToolResponse(
            success=True,
            data=[_task_to_response(t).model_dump() for t in tasks]
        )
    except Exception as e:
        return MCPToolResponse(success=False, error=str(e), error_code="INTERNAL_ERROR")


@router.get("/get_task_detail", response_model=MCPToolResponse)
async def mcp_get_task_detail(
    task_id: str,
    db: Session = Depends(get_db)
):
    service = TaskService(db)
    try:
        task = service.get_task(task_id)
        if not task:
            return MCPToolResponse(success=False, error="Task not found", error_code="TASK_NOT_FOUND")
        return MCPToolResponse(success=True, data=_task_to_response(task).model_dump())
    except Exception as e:
        return MCPToolResponse(success=False, error=str(e), error_code="INTERNAL_ERROR")


@router.post("/claim_task", response_model=MCPToolResponse)
async def mcp_claim_task(
    data: TaskClaim,
    db: Session = Depends(get_db)
):
    service = TaskService(db)
    try:
        task = service.claim_task(data)
        return MCPToolResponse(success=True, data=_task_to_response(task).model_dump())
    except TaskServiceError as e:
        return MCPToolResponse(success=False, error=e.message, error_code=e.code)
    except Exception as e:
        return MCPToolResponse(success=False, error=str(e), error_code="INTERNAL_ERROR")


@router.post("/update_task", response_model=MCPToolResponse)
async def mcp_update_task(
    data: TaskUpdate,
    db: Session = Depends(get_db)
):
    service = TaskService(db)
    try:
        task = service.update_task(data)
        return MCPToolResponse(success=True, data=_task_to_response(task).model_dump())
    except TaskServiceError as e:
        return MCPToolResponse(success=False, error=e.message, error_code=e.code)
    except Exception as e:
        return MCPToolResponse(success=False, error=str(e), error_code="INTERNAL_ERROR")


@router.post("/create_task", response_model=MCPToolResponse)
async def mcp_create_task(
    data: TaskCreate,
    db: Session = Depends(get_db)
):
    service = TaskService(db)
    try:
        task = service.create_task(data)
        return MCPToolResponse(success=True, data=_task_to_response(task).model_dump())
    except TaskServiceError as e:
        return MCPToolResponse(success=False, error=e.message, error_code=e.code)
    except Exception as e:
        return MCPToolResponse(success=False, error=str(e), error_code="INTERNAL_ERROR")


@router.get("/get_board_summary", response_model=MCPToolResponse)
async def mcp_get_board_summary(db: Session = Depends(get_db)):
    service = TaskService(db)
    try:
        summary = service.get_board_summary()
        return MCPToolResponse(success=True, data=summary)
    except Exception as e:
        return MCPToolResponse(success=False, error=str(e), error_code="INTERNAL_ERROR")


@router.get("/get_policy", response_model=MCPToolResponse)
async def mcp_get_policy(db: Session = Depends(get_db)):
    service = TaskService(db)
    try:
        policy = service.get_policy()
        return MCPToolResponse(success=True, data=policy)
    except Exception as e:
        return MCPToolResponse(success=False, error=str(e), error_code="INTERNAL_ERROR")
