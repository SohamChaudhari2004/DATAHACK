"""
Forecasting Router
API endpoints for enrollment predictions
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from ..services.forecast_service import get_forecast_service

router = APIRouter(prefix="/forecast", tags=["Forecasting"])


@router.get("/enrollment")
async def get_enrollment_forecast(
    periods: int = Query(default=30, ge=1, le=90, description="Number of days to forecast"),
    state: Optional[str] = Query(default=None, description="Filter by state name")
):
    """Get enrollment forecast for the next N periods"""
    try:
        forecast = get_forecast_service()
        result = forecast.get_enrollment_forecast(periods=periods, state=state)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/at-risk")
async def get_at_risk_districts(
    threshold: float = Query(default=25, ge=1, le=50, description="Percentile threshold for risk classification")
):
    """Get districts at risk of falling behind enrollment targets"""
    try:
        forecast = get_forecast_service()
        result = forecast.get_at_risk_districts(threshold_percentile=threshold)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/state-comparison")
async def get_state_forecast_comparison(
    top_n: int = Query(default=10, ge=1, le=30, description="Number of top states to include")
):
    """Compare forecasts across top performing states"""
    try:
        forecast = get_forecast_service()
        result = forecast.get_state_forecast_comparison(top_n=top_n)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
