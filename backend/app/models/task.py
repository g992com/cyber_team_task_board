import json
from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import Column, String, Text, DateTime, Integer, ForeignKey, Index, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.mysql import JSON

from ..core.database import Base


class TaskStatus(str, PyEnum):
    TODO = "todo"
    DOING = "doing"
    BLOCKED = "blocked"
    DONE = "done"
    CONDITIONAL_APPROVAL = "conditional_approval"


class Task(Base):
    __tablename__ = "tasks"

    id = Column(String(128), primary_key=True, index=True)
    index = Column(Integer, autoincrement=True, unique=True, index=True)
    owner_role = Column(String(64), nullable=False, index=True)
    phase_id = Column(String(64), nullable=True, index=True)
    status = Column(Enum(TaskStatus), default=TaskStatus.TODO, index=True)
    payload = Column(JSON, nullable=False)
    markdown = Column(Text, nullable=False)
    blocker = Column(Text, nullable=True)
    result_links = Column(JSON, default=list)
    claimed_by = Column(String(64), nullable=True)
    is_review_task = Column(Integer, default=0, index=True)
    parent_task_id = Column(String(128), ForeignKey("tasks.id"), nullable=True)
    
    payload_updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    markdown_updated_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    parent_task = relationship("Task", remote_side=[id], backref="review_tasks")
    version = Column(Integer, default=1)

    __mapper_args__ = {
        "version_id_col": version
    }

    @property
    def is_stale(self) -> bool:
        return self.payload_updated_at > self.markdown_updated_at

    def has_valid_payload(self) -> bool:
        if not isinstance(self.payload, dict):
            return False
        required = ["title", "description"]
        return all(k in self.payload and self.payload[k] for k in required)

    def has_placeholders(self) -> bool:
        import re
        return bool(re.search(r'<[^>]+>', self.markdown))

    def can_claim(self) -> tuple[bool, str]:
        if self.status != TaskStatus.TODO:
            return False, f"Task status is {self.status}, only todo can be claimed"
        if not self.has_valid_payload():
            return False, "Payload is invalid or missing required fields"
        if self.has_placeholders():
            return False, "Markdown contains unresolved placeholders"
        if self.is_stale:
            return False, "Task card is stale, please re-render first"
        return True, ""
