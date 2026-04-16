import time
from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session

from ..models.audit import AuditLog


class AuditService:
    def __init__(self, db: Session):
        self.db = db

    def log_start(self) -> float:
        return time.time()

    def log(
        self,
        who: str,
        action: str,
        target: Optional[str] = None,
        params_summary: Optional[str] = None,
        result: str = "success",
        error: Optional[str] = None,
        start_time: Optional[float] = None,
    ) -> AuditLog:
        duration_ms = None
        if start_time is not None:
            duration_ms = int((time.time() - start_time) * 1000)

        audit_log = AuditLog(
            who=who,
            when=datetime.utcnow(),
            action=action,
            target=target,
            params_summary=params_summary,
            result=result,
            error=error,
            duration_ms=duration_ms,
        )
        self.db.add(audit_log)
        self.db.commit()
        self.db.refresh(audit_log)
        return audit_log

    def get_logs(self, skip: int = 0, limit: int = 100):
        return (
            self.db.query(AuditLog)
            .order_by(AuditLog.when.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
