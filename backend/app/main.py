from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware  # ← THIS LINE WAS MISSING
from app.api.v1.incidents import router as incidents_router
from app.api.v1.health import router as health_router
from app.api.v1.dispatch import router as dispatch_router
from app.api.v1.analytics import router as analytics_router
from app.api.v1.sms_ingest import router as sms_router
from app.db.base import Base
from app.db.session import engine

app = FastAPI(title="SCDF Emergency System")

# CORS FIX — ALLOW FRONTEND
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to your domain later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(incidents_router, prefix="/api/v1/incidents")
app.include_router(dispatch_router, prefix="/api/v1/incidents")
app.include_router(analytics_router, prefix="/api/v1/analytics")
app.include_router(sms_router, prefix="/api/v1")

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/")
async def root():
    return {"status": "SCDF Command Center Online", "time": "2025"}
