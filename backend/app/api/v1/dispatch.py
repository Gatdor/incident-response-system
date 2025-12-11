from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID
from app.services.dispatch_service import DispatchService
from app.db.session import get_db

router = APIRouter(tags=["Dispatch"])

@router.post("/{incident_id}/dispatch")
async def dispatch_incident(incident_id: UUID, db = Depends(get_db)):
    result = await DispatchService.dispatch_nearest(db, incident_id)
    if not result:
        raise HTTPException(status_code=404, detail="No available responders or incident not found")
    return result
