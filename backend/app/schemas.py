from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models import TaskStatus


class TaskCreate(BaseModel):
    task_id: str = Field(..., min_length=1, max_length=100)
    owner_role: str = Field(..., min_length=1, max_length=100)
    by: str = Field(..., min_length=1, max_length=100)
    phase_id: Optional[str] = None
    payload: Dict[str, Any] = Field(..., min_length=1)
    force: bool = False


class TaskClaim(BaseModel):
    task_id: str
    by: str = Field(..., min_length=1, max_length=100)


class TaskUpdate(BaseModel):
    task_id: str
    status: TaskStatus
    by: str = Field(..., min_length=1, max_length=100)
    blocker: Optional[str] = None
    add_result: Optional[str] = None


class TaskResponse(BaseModel):
    id: int
    task_id: str
    owner_role: str
    phase_id: Optional[str]
    status: TaskStatus
    payload: Dict[str, Any]
    markdown: Optional[str]
    blocker: Optional[str]
    result_links: Optional[List[str]]
    payload_updated_at: datetime
    markdown_updated_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    created_by: str

    class Config:
        from_attributes = True


class TaskListResponse(BaseModel):
    tasks: List[TaskResponse]
    total: int


class AuditLogResponse(BaseModel):
    id: int
    who: str
    action: str
    target: str
    params_summary: Optional[str]
    result: str
    error: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class AuditLogListResponse(BaseModel):
    logs: List[AuditLogResponse]
    total: int


class BoardSummary(BaseModel):
    total_tasks: int
    by_status: Dict[str, int]
    by_role: Dict[str, int]
    doing_count_by_role: Dict[str, int]
    stale_cards: List[str]
    missing_rereview: List[str]
    multiple_doing_warnings: List[str]


class PolicyResponse(BaseModel):
    version: str
    valid_statuses: List[str]
    claim_rules: Dict[str, Any]
    permission_rules: Dict[str, Any]
    state_transitions: Dict[str, Any]


class MCPToolResponse(BaseModel):
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    error_code: Optional[str] = None
