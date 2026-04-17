from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import Optional, List, Dict, Any
import uvicorn

from app.database import get_db, init_db
from app.services import TaskService, TaskServiceError, PermissionError, ValidationError, StaleTaskError
from app.models import TaskStatus, TaskCreate, TaskUpdate, TaskClaim
from app.config import get_settings

app = FastAPI(
    title="Task Board API",
    description="MCP-enabled Task Board for AI agents and human supervision",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Error handlers
@app.exception_handler(TaskServiceError)
async def task_service_error_handler(request, exc: TaskServiceError):
    status_code = 400
    if exc.code == "PERMISSION_DENIED":
        status_code = 403
    elif exc.code == "TASK_NOT_FOUND":
        status_code = 404
    raise HTTPException(status_code=status_code, detail={"code": exc.code, "message": exc.message})


# ==================== MCP Tools API ====================

@app.post("/mcp/tools/list_tasks")
def mcp_list_tasks(
    role: Optional[str] = None,
    status: Optional[str] = None,
    phase: Optional[str] = None,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """MCP Tool: List tasks with optional filters"""
    try:
        tasks = TaskService.list_tasks(db, role=role, status=status, phase=phase)
        return {
            "success": True,
            "data": tasks,
            "count": len(tasks)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.post("/mcp/tools/get_task_detail")
def mcp_get_task_detail(task_id: str, db: Session = Depends(get_db)) -> Dict[str, Any]:
    """MCP Tool: Get detailed task information"""
    try:
        task = TaskService.get_task(db, task_id)
        if not task:
            return {"success": False, "error": f"Task {task_id} not found", "code": "TASK_NOT_FOUND"}
        return {"success": True, "data": task}
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.post("/mcp/tools/claim_task")
def mcp_claim_task(task_id: str, by: str, db: Session = Depends(get_db)) -> Dict[str, Any]:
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
    except ValidationError as e:
        db.rollback()
        return {"success": False, "error": e.message, "code": "VALIDATION_ERROR"}
    except TaskServiceError as e:
        db.rollback()
        return {"success": False, "error": e.message, "code": e.code}
    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e)}


@app.post("/mcp/tools/update_task")
def mcp_update_task(
    task_id: str,
    by: str,
    status: Optional[str] = None,
    blocker: Optional[str] = None,
    add_result: Optional[str] = None,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """MCP Tool: Update task status and metadata"""
    try:
        task = TaskService.update_task(db, task_id, by, status=status, blocker=blocker, add_result=add_result)
        db.commit()
        return {"success": True, "data": task}
    except PermissionError as e:
        db.rollback()
        return {"success": False, "error": e.message, "code": "PERMISSION_DENIED"}
    except ValidationError as e:
        db.rollback()
        return {"success": False, "error": e.message, "code": "VALIDATION_ERROR"}
    except TaskServiceError as e:
        db.rollback()
        return {"success": False, "error": e.message, "code": e.code}
    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e)}


@app.post("/mcp/tools/create_task")
def mcp_create_task(
    task_id: str,
    owner: str,
    by: str,
    phase: Optional[str] = None,
    payload: Optional[Dict[str, Any]] = None,
    force: bool = False,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """MCP Tool: Create a new task"""
    try:
        task = TaskService.create_task(db, task_id, owner, by, phase=phase, payload=payload, force=force)
        db.commit()
        return {"success": True, "data": task}
    except ValidationError as e:
        db.rollback()
        return {"success": False, "error": e.message, "code": "VALIDATION_ERROR"}
    except TaskServiceError as e:
        db.rollback()
        return {"success": False, "error": e.message, "code": e.code}
    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e)}


@app.post("/mcp/tools/get_board_summary")
def mcp_get_board_summary(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """MCP Tool: Get board summary statistics"""
    try:
        summary = TaskService.get_board_summary(db)
        return {"success": True, "data": summary}
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.post("/mcp/tools/get_policy")
def mcp_get_policy() -> Dict[str, Any]:
    """MCP Tool: Get current policy and rules"""
    try:
        policy = TaskService.get_policy()
        return {"success": True, "data": policy}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ==================== REST API for Web UI ====================

@app.get("/api/tasks")
def list_tasks(
    role: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    phase: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """List tasks with filters"""
    return TaskService.list_tasks(db, role=role, status=status, phase=phase)


@app.post("/api/tasks")
def create_task(task: TaskCreate, by: str, db: Session = Depends(get_db)):
    """Create a new task"""
    try:
        result = TaskService.create_task(
            db, task.task_id, task.owner_role, by,
            phase=task.phase, payload=task.payload.model_dump() if task.payload else None, force=task.force
        )
        db.commit()
        return result
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/tasks/{task_id}")
def get_task(task_id: str, db: Session = Depends(get_db)):
    """Get task by ID"""
    task = TaskService.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.post("/api/tasks/{task_id}/claim")
def claim_task(task_id: str, claim: TaskClaim, db: Session = Depends(get_db)):
    """Claim a task"""
    try:
        result = TaskService.claim_task(db, task_id, claim.by)
        db.commit()
        return result
    except PermissionError as e:
        db.rollback()
        raise HTTPException(status_code=403, detail=e.message)
    except StaleTaskError as e:
        db.rollback()
        raise HTTPException(status_code=409, detail=e.message)
    except (ValidationError, TaskServiceError) as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=e.message)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.patch("/api/tasks/{task_id}")
def update_task(task_id: str, update: TaskUpdate, db: Session = Depends(get_db)):
    """Update task"""
    try:
        result = TaskService.update_task(
            db, task_id, update.by,
            status=update.status,
            blocker=update.blocker,
            add_result=update.add_result
        )
        db.commit()
        return result
    except PermissionError as e:
        db.rollback()
        raise HTTPException(status_code=403, detail=e.message)
    except (ValidationError, TaskServiceError) as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=e.message)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/board/summary")
def get_board_summary(db: Session = Depends(get_db)):
    """Get board summary"""
    return TaskService.get_board_summary(db)


@app.get("/api/policy")
def get_policy():
    """Get policy"""
    return TaskService.get_policy()


@app.get("/api/audit-logs")
def get_audit_logs(
    target_type: Optional[str] = Query(None),
    target_id: Optional[str] = Query(None),
    actor: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get audit logs"""
    return TaskService.get_audit_logs(db, target_type=target_type, target_id=target_id, actor=actor, limit=limit)


@app.get("/api/supervision/alerts")
def get_supervision_alerts(db: Session = Depends(get_db)):
    """Get supervision alerts"""
    summary = TaskService.get_board_summary(db)
    alerts = []
    
    # Check for full-stack-developer with multiple doing tasks
    if summary.get("full_stack_developer_doing_count", 0) > 1:
        alerts.append({
            "type": "warning",
            "message": f"full-stack-developer has {summary['full_stack_developer_doing_count']} tasks in 'doing' status",
            "code": "MULTIPLE_DOING_TASKS"
        })
    
    # Check for stale tasks
    if summary.get("stale_tasks", 0) > 0:
        alerts.append({
            "type": "warning",
            "message": f"{summary['stale_tasks']} tasks have stale markdown and need re-rendering",
            "code": "STALE_TASKS"
        })
    
    # Check for conditional_approval without re-review
    # This is handled automatically in the service, but we can add a check here if needed
    
    return {"alerts": alerts, "summary": summary}


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    settings = get_settings()
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )
