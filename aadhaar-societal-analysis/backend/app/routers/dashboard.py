"""
Dashboard Router
API endpoints for dashboard KPIs and summary statistics
"""
from fastapi import APIRouter, HTTPException
from ..services.analytics_service import get_analytics_service
from ..models.schemas import KPIResponse, SummaryStats

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/kpis", response_model=KPIResponse)
async def get_dashboard_kpis():
    """Get main dashboard KPI metrics"""
    try:
        analytics = get_analytics_service()
        kpis = analytics.get_dashboard_kpis()
        return KPIResponse(**kpis)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/summary")
async def get_summary_stats():
    """Get quick summary statistics"""
    try:
        analytics = get_analytics_service()
        summary = analytics.get_summary_stats()
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "Aadhaar Societal Analysis API"}
