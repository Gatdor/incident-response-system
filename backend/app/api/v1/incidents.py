from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from typing import List, Optional
from uuid import UUID
import os

from app.schemas.incident import IncidentCreate, IncidentResponse, IncidentListResponse
from app.services.incident_service import IncidentService
from app.core.kafka_client import KafkaProducerClient
from app.db.session import get_db

router = APIRouter(tags=["Incidents"])

os.makedirs("uploads", exist_ok=True)
producer = KafkaProducerClient(topic="incidents")

@router.post("/report", response_model=IncidentResponse, status_code=status.HTTP_201_CREATED)
async def report_incident(
    type: str = Form(...),
    description: Optional[str] = Form(""),
    lat: Optional[float] = Form(None),
    lon: Optional[float] = Form(None),
    source: Optional[str] = Form("web"),
    radius_km: Optional[float] = Form(None),
    media: List[UploadFile] = File(None),
    db = Depends(get_db)
):
    payload = IncidentCreate(type=type, description=description or None, lat=lat, lon=lon, source=source)
    incident = await IncidentService.create_incident(db, payload)

    if media:
        for file in media:
            if file.filename:
                path = f"uploads/{incident.id}_{file.filename}"
                with open(path, "wb") as f:
                    content = await file.read()
                    f.write(content)

    await producer.send({
        "incident_id": str(incident.id),
        "type": incident.type,
        "description": incident.description or "",
        "lat": incident.lat,
        "lon": incident.lon,
        "source": incident.source,
        "created_at": str(incident.created_at),
    })

    return incident

@router.get("/{incident_id}", response_model=IncidentResponse)
async def get_incident(incident_id: UUID, db = Depends(get_db)):
    incident = await IncidentService.get_incident(db, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident

# FIXED: Return the exact format your frontend expects
@router.get("", response_model=IncidentListResponse)
async def list_incidents(db = Depends(get_db)):
    results, total = await IncidentService.list_incidents(db=db, limit=1000, offset=0)
    return IncidentListResponse(total=total, items=results, limit=1000, offset=0)
