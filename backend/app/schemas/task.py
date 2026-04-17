from datetime import datetime
from typing import Optional, Dict, List, Any
from pydantic import BaseModel, Field

from ..models.task import TaskStatus


class TaskBase(BaseModel):
    owner_role: str
    phase_id: Optional[str] = None
    payload: Dict[str, Any]
    markdown: str


class TaskCreate(TaskBase):
    task_id: str = Field(..., alias="task_id")
    by: str
    force: bool = False


class TaskClaim(BaseModel):
    task_id: str
    by: str


class TaskUpdate(BaseModel):
    task_id: str
    status: TaskStatus
    by: str
    blocker: Optional[str] = None
    add_result: Optional[str] = None


class TaskResponse(BaseModel):
    id: str
    index: int
    owner_role: str
    phase_id: Optional[str]
    status: TaskStatus
    payload: Dict[str, Any]
    markdown: str
    blocker: Optional[str]
    result_links: List[str]
    claimed_by: Optional[str]
    is_review_task: bool
    parent_task_id: Optional[str]
    is_stale: bool
    payload_updated_at: datetime
    markdown_updated_at: datetime
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TaskListFilter(BaseModel):
    role: Optional[str] = None
    status: Optional[TaskStatus] = None
    phase: Optional[str] = None


class BoardSummary(BaseModel):
    total_tasks: int
    by_status: Dict[str, int]
    by_role: Dict[str, int]
    stale_cards: int
    doing_by_role: Dict[str, int]
    pending_reviews: int


class PolicyResponse(BaseModel):
    version: str
    valid_statuses: List[str]
    rules: List[str]
