from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Enum, Index
from sqlalchemy.sql import func
import enum
from app.database import Base


class TaskStatus(str, enum.Enum):
    TODO = "todo"
    DOING = "doing"
    BLOCKED = "blocked"
    DONE = "done"
    CONDITIONAL_APPROVAL = "conditional_approval"


class Task(Base):
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String(100), unique=True, nullable=False, index=True)
    owner_role = Column(String(100), nullable=False)
    phase_id = Column(String(100), nullable=True)
    status = Column(Enum(TaskStatus), default=TaskStatus.TODO, nullable=False)
    payload = Column(JSON, nullable=False)
    markdown = Column(Text, nullable=True)
    blocker = Column(Text, nullable=True)
    result_links = Column(JSON, nullable=True)
    payload_updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    markdown_updated_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    created_by = Column(String(100), nullable=False)
    
    __table_args__ = (
        Index('idx_status', 'status'),
        Index('idx_owner_role', 'owner_role'),
        Index('idx_phase_id', 'phase_id'),
    )


class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    who = Column(String(100), nullable=False)
    action = Column(String(50), nullable=False)
    target = Column(String(100), nullable=False)
    params_summary = Column(Text, nullable=True)
    result = Column(String(50), nullable=False)
    error = Column(Text, nullable=True)
    created_at = Column(DateTime, default=func.now())
    
    __table_args__ = (
        Index('idx_audit_target', 'target'),
        Index('idx_audit_created', 'created_at'),
    )
