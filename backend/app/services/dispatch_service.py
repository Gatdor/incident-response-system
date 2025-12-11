from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.models.responder import Responder
from app.models.incident import Incident
from math import radians, cos, sin, sqrt, atan2

def haversine(lat1, lon1, lat2, lon2):
    R = 6371  # Earth radius in km
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    return R * c

class DispatchService:
    @staticmethod
    async def dispatch_nearest(db: AsyncSession, incident_id: UUID):
        # Get incident
        incident_result = await db.execute(select(Incident).where(Incident.id == incident_id))
        incident = incident_result.scalars().first()
        if not incident or not incident.lat or not incident.lon:
            return None

        # Get available responders
        responders_result = await db.execute(
            select(Responder).where(Responder.status == "available")
        )
        responders = responders_result.scalars().all()

        if not responders:
            return None

        # Find nearest
        nearest = min(responders, key=lambda r: haversine(
            incident.lat, incident.lon, r.lat, r.lon
        ))

        # Assign
        nearest.status = "busy"
        incident.responder_id = nearest.id
        await db.commit()

        return {
            "incident_id": str(incident.id),
            "responder_id": str(nearest.id),
            "responder_name": nearest.name,
            "distance_km": round(haversine(incident.lat, incident.lon, nearest.lat, nearest.lon), 2)
        }
