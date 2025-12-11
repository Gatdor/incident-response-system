import asyncio
from app.db.session import async_session
from app.models.responder import Responder
import uuid

async def seed():
    async with async_session() as db:
        responders = [
            Responder(name="Fire Station 1 - Jurong", lat=1.3342, lon=103.7431),
            Responder(name="Fire Station 2 - Woodlands", lat=1.4382, lon=103.7890),
            Responder(name="Fire Station 3 - Changi", lat=1.3521, lon=103.9815),
        ]
        db.add_all(responders)
        await db.commit()
        print("3 responders seeded!")

asyncio.run(seed())
