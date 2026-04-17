from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class AuditLogResponse(BaseModel):
    id: int
    who: str
    when: datetime
    action: str
    target: Optional[str]
    params_summary: Optional[str]
    result: Optional[str]
    error: Optional[str]
    duration_ms: Optional[int]

    class Config:
        from_attributes = True
