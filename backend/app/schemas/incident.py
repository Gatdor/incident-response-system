from pydantic import BaseModel, UUID4
from typing import Optional, List
from datetime import datetime

class IncidentBase(BaseModel):
    type: str
    description: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    source: Optional[str] = None

class IncidentCreate(IncidentBase):
    pass

class IncidentResponse(IncidentBase):
    id: UUID4
    severity: Optional[int] = None
    threat_score: Optional[float] = None
    responder_id: Optional[UUID4] = None
    created_at: datetime

    class Config:
        from_attributes = True  # ← THIS WAS MISSING

class IncidentListResponse(BaseModel):
    total: int
    items: List[IncidentResponse]
    limit: int
    offset: int

    class Config:
        from_attributes = True
