from pydantic import BaseModel
from uuid import UUID
from typing import Optional

class ResponderBase(BaseModel):
    name: str
    lat: float
    lon: float
    vehicle_type: Optional[str] = "fire_truck"

class ResponderCreate(ResponderBase):
    pass

class ResponderResponse(ResponderBase):
    id: UUID
    status: str

    class Config:
        from_attributes = True
