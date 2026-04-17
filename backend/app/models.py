from sqlalchemy import Column, String, DateTime, Text, Integer, JSON, Index, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum

Base = declarative_base()


class TaskStatus(str, Enum):
    TODO = "todo"
    DOING = "doing"
    BLOCKED = "blocked"
    DONE = "done"
    CONDITIONAL_APPROVAL = "conditional_approval"


class TaskDB(Base):
    __tablename__ = "tasks"
    
    task_id = Column(String(255), primary_key=True, index=True)
    owner_role = Column(String(255), nullable=False, index=True)
    phase_id = Column(String(255), nullable=True, index=True)
    status = Column(String(50), nullable=False, default=TaskStatus.TODO, index=True)
    
    # Data layer
    payload = Column(JSON, nullable=False)
    markdown = Column(Text, nullable=True)
    
    # Metadata
    blocker = Column(Text, nullable=True)
    result_links = Column(JSON, nullable=True, default=list)
    
    # Timestamps
    payload_updated_at = Column(DateTime, nullable=False, default=func.now())
    markdown_updated_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now())
    claimed_by = Column(String(255), nullable=True)
    claimed_at = Column(DateTime, nullable=True)
    
    __table_args__ = (
        Index('idx_status_role', 'status', 'owner_role'),
        Index('idx_phase', 'phase_id'),
    )


class AuditLogDB(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, nullable=False, default=func.now(), index=True)
    action = Column(String(100), nullable=False, index=True)
    actor = Column(String(255), nullable=False)
    target_type = Column(String(100), nullable=False)
    target_id = Column(String(255), nullable=False, index=True)
    params_summary = Column(Text, nullable=True)
    result = Column(String(50), nullable=False)
    error_message = Column(Text, nullable=True)
    
    __table_args__ = (
        Index('idx_target', 'target_type', 'target_id'),
        Index('idx_actor', 'actor'),
    )


# Pydantic Models for API
class TaskPayload(BaseModel):
    title: str
    description: Optional[str] = None
    priority: Optional[str] = "medium"
    tags: Optional[List[str]] = []
    custom_fields: Optional[Dict[str, Any]] = {}


class TaskCreate(BaseModel):
    task_id: str
    owner_role: str
    phase: Optional[str] = None
    payload: TaskPayload
    force: bool = False


class TaskUpdate(BaseModel):
    status: Optional[TaskStatus] = None
    blocker: Optional[str] = None
    add_result: Optional[str] = None
    by: str


class TaskClaim(BaseModel):
    by: str


class TaskResponse(BaseModel):
    task_id: str
    owner_role: str
    phase_id: Optional[str]
    status: TaskStatus
    payload: Dict[str, Any]
    markdown: Optional[str]
    blocker: Optional[str]
    result_links: List[str]
    payload_updated_at: datetime
    markdown_updated_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    claimed_by: Optional[str]
    claimed_at: Optional[datetime]
    is_stale: bool = False

    class Config:
        from_attributes = True


class TaskListFilter(BaseModel):
    role: Optional[str] = None
    status: Optional[TaskStatus] = None
    phase: Optional[str] = None


class AuditLogResponse(BaseModel):
    id: int
    timestamp: datetime
    action: str
    actor: str
    target_type: str
    target_id: str
    params_summary: Optional[str]
    result: str
    error_message: Optional[str]

    class Config:
        from_attributes = True


class BoardSummary(BaseModel):
    total_tasks: int
    by_status: Dict[str, int]
    by_role: Dict[str, int]
    stale_tasks: int
    doing_without_claim: int


class PolicyResponse(BaseModel):
    version: str = "1.0.0"
    valid_statuses: List[str] = ["todo", "doing", "blocked", "done", "conditional_approval"]
    rules: Dict[str, Any] = {
        "claim": {
            "allowed_transition": "todo -> doing",
            "requires_owner": True,
            "preconditions": ["payload_valid", "no_placeholders", "not_stale"]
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
