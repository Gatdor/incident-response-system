from fastapi import APIRouter, Depends
from app.services.analytics_service import AnalyticsService
from app.db.session import get_db

router = APIRouter(tags=["Analytics"])

@router.get("/heatmap")
async def heatmap(db = Depends(get_db)):
    return await AnalyticsService.get_heatmap(db)
