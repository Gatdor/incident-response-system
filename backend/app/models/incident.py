from sqlalchemy import (
    Column,
    String,
    Integer,
    Float,
    DateTime,
    func
)
from sqlalchemy.dialects.postgresql import UUID
import uuid

from app.db.base import Base


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    type = Column(String, nullable=False)
    description = Column(String, nullable=True)

    severity = Column(Integer, nullable=True)
    threat_score = Column(Float, nullable=True)

    lat = Column(Float, nullable=True)
    lon = Column(Float, nullable=True)

    source = Column(String, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
