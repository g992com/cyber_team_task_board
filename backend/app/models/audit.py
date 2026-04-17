from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Integer, Index

from ..core.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    who = Column(String(128), nullable=False, index=True)
    when = Column(DateTime, default=datetime.utcnow, index=True)
    action = Column(String(64), nullable=False, index=True)
    target = Column(String(128), nullable=True, index=True)
    params_summary = Column(Text, nullable=True)
    result = Column(String(32), nullable=True)
    error = Column(Text, nullable=True)
    duration_ms = Column(Integer, nullable=True)

    idx_when_action = Index("idx_when_action", when, action)
    idx_target_action = Index("idx_target_action", target, action)
