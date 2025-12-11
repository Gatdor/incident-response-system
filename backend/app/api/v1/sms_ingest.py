from fastapi import APIRouter, Depends, Form
from app.services.incident_service import IncidentService
from app.schemas.incident import IncidentCreate
from app.db.session import get_db

router = APIRouter(tags=["SMS Ingest"])

@router.post("/sms-webhook")
async def sms_webhook(
    From: str = Form(...),
    Body: str = Form(...),
    db = Depends(get_db)
):
    text = Body.lower()
    inc_type = "other"
    if any(w in text for w in ["fire", "burning", "smoke"]): 
        inc_type = "fire"
    elif any(w in text for w in ["accident", "crash"]): 
        inc_type = "traffic_accident"
    elif any(w in text for w in ["flood", "water"]): 
        inc_type = "flood"
    elif any(w in text for w in ["medical", "hurt", "injured"]): 
        inc_type = "medical_emergency"

    payload = IncidentCreate(
        type=inc_type,
        description=Body,
        source=f"sms:{From}"
    )
    incident = await IncidentService.create_incident(db, payload)
    return {"status": "incident_created", "id": str(incident.id), "type": inc_type}
