from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional, Dict, Any
import json

from app.models import AuditLogDB


class AuditLogger:
    """Audit logging service for all write operations"""
    
    @staticmethod
    def log(
        db: Session,
        action: str,
        actor: str,
        target_type: str,
        target_id: str,
        params: Optional[Dict[str, Any]] = None,
        result: str = "success",
        error_message: Optional[str] = None
    ) -> AuditLogDB:
        """Log an audit entry"""
        
        # Create params summary (truncate if too long)
        params_summary = None
        if params:
            try:
                params_str = json.dumps(params, ensure_ascii=False, default=str)
                if len(params_str) > 1000:
                    params_str = params_str[:997] + "..."
                params_summary = params_str
            except Exception:
                params_summary = str(params)[:1000]
        
        audit_entry = AuditLogDB(
            action=action,
            actor=actor,
            target_type=target_type,
            target_id=target_id,
            params_summary=params_summary,
            result=result,
            error_message=error_message
        )
        
        db.add(audit_entry)
        db.flush()
        
        return audit_entry
    
    @staticmethod
    def get_logs(
        db: Session,
        target_type: Optional[str] = None,
        target_id: Optional[str] = None,
        actor: Optional[str] = None,
        action: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ):
        """Query audit logs with filters"""
        query = db.query(AuditLogDB)
        
        if target_type:
            query = query.filter(AuditLogDB.target_type == target_type)
        if target_id:
            query = query.filter(AuditLogDB.target_id == target_id)
        if actor:
            query = query.filter(AuditLogDB.actor == actor)
        if action:
            query = query.filter(AuditLogDB.action == action)
        
        return query.order_by(AuditLogDB.timestamp.desc()).offset(offset).limit(limit).all()


# Global audit logger instance
audit_logger = AuditLogger()
