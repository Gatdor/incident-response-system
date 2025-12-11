# backend/app/workers/incident_consumer.py
import asyncio
import json
import logging
from uuid import UUID

from app.core.kafka_client import KafkaConsumerClient
from app.db.session import async_session
from app.services.threat_scoring import calculate_threat_score
from app.services.classification_ai import classify_incident
from app.models.incident import Incident
from sqlalchemy import update

logger = logging.getLogger("workers.incident_consumer")


async def process_incident(message: dict):
    incident_id = UUID(message["incident_id"])
    description = message.get("description", "")
    inc_type = message.get("type", "unknown")
    lat = message.get("lat")
    lon = message.get("lon")

    logger.info(f"Processing incident {incident_id}")

    async with async_session() as db:
        try:
            # 1. AI Classification → refine type + extract keywords
            classified = await classify_incident(description or inc_type)

            # 2. Threat Scoring
            threat_score = calculate_threat_score(
                incident_type=classified["type"],
                description=description,
                keywords=classified.get("keywords", []),
                location=(lat, lon) if lat and lon else None
            )

            severity = score_to_severity(threat_score)

            # 3. Update incident in DB
            stmt = (
                update(Incident)
                .where(Incident.id == incident_id)
                .values(
                    type=classified["type"],
                    severity=severity,
                    threat_score=threat_score,
                    description=description or classified.get("summary")
                )
            )
            await db.execute(stmt)
            await db.commit()

            logger.info(f"Incident {incident_id} enriched | Severity: {severity} | Score: {threat_score:.2f}")

        except Exception as e:
            logger.error(f"Failed to process incident {incident_id}: {e}")
            await db.rollback()
            # Optionally send to DLQ topic


def score_to_severity(score: float) -> int:
    if score >= 90:
        return 5
    elif score >= 75:
        return 4
    elif score >= 50:
        return 3
    elif score >= 25:
        return 2
    else:
        return 1


async def start_consumer():
    consumer = KafkaConsumerClient(
        brokers="localhost:9092",
        topic="incidents",
        group_id="incident-enrichment-group"
    )

    logger.info("Starting incident consumer worker...")

    async for msg in consumer.consume():
        try:
            data = json.loads(msg.value.decode("utf-8"))
            await process_incident(data)
        except json.JSONDecodeError:
            logger.error("Received invalid JSON from Kafka")
        except Exception as e:
            logger.exception(f"Unexpected error in consumer loop: {e}")


if __name__ == "__main__":
    asyncio.run(start_consumer())