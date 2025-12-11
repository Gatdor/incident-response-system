from typing import Optional, Tuple, List
from sqlalchemy.future import select
from sqlalchemy import and_
from app.models.incident import Incident
from app.schemas.incident import IncidentCreate
from sqlalchemy.ext.asyncio import AsyncSession

class IncidentService:
    @staticmethod
    async def create_incident(db: AsyncSession, payload: IncidentCreate) -> Incident:
        incident = Incident(
            type=payload.type,
            description=payload.description,
            lat=payload.lat,
            lon=payload.lon,
            source=payload.source
        )
        db.add(incident)
        await db.commit()
        await db.refresh(incident)
        return incident

    @staticmethod
    async def get_incident(db: AsyncSession, incident_id):
        result = await db.execute(select(Incident).where(Incident.id == incident_id))
        return result.scalars().first()

    @staticmethod
    async def list_incidents(
        db: AsyncSession,
        type: Optional[str] = None,
        min_severity: Optional[int] = None,
        source: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> Tuple[List[Incident], int]:
        conditions = []

        if type:
            conditions.append(Incident.type == type)
        if min_severity:
            conditions.append(Incident.severity >= min_severity)
        if source:
            conditions.append(Incident.source == source)

        query = select(Incident).order_by(Incident.created_at.desc())

        if conditions:
            query = query.where(and_(*conditions))

        # Total count
        total_result = await db.execute(select(Incident))
        total = len(total_result.scalars().all())

        # Paginated results
        results = await db.execute(query.limit(limit).offset(offset))
        return results.scalars().all(), total
