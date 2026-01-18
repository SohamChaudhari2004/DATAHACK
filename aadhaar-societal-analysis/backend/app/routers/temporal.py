"""
Temporal Router
API endpoints for temporal analysis
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from ..services.temporal_service import get_temporal_service

router = APIRouter(prefix="/temporal", tags=["Temporal"])


@router.get("/daily-trend")
async def get_daily_trends(
    state: Optional[str] = Query(default=None, description="Filter by state name")
):
    """Get daily enrollment trends"""
    try:
        temporal = get_temporal_service()
        result = temporal.get_daily_trends(state=state)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/weekly-pattern")
async def get_weekly_patterns(
    state: Optional[str] = Query(default=None, description="Filter by state name")
):
    """Get day-of-week enrollment patterns"""
    try:
        temporal = get_temporal_service()
        result = temporal.get_weekly_patterns(state=state)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/monthly-totals")
async def get_monthly_totals(
    state: Optional[str] = Query(default=None, description="Filter by state name")
):
    """Get monthly enrollment totals"""
    try:
        temporal = get_temporal_service()
        result = temporal.get_monthly_totals(state=state)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/state-comparison")
async def get_state_temporal_comparison(
    states: Optional[str] = Query(default=None, description="Comma-separated list of states")
):
    """Compare temporal patterns across states"""
    try:
        temporal = get_temporal_service()
        state_list = states.split(",") if states else None
        result = temporal.get_state_temporal_comparison(states=state_list)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/summary")
async def get_temporal_summary():
    """Get comprehensive temporal summary"""
    try:
        temporal = get_temporal_service()
        result = temporal.get_temporal_summary()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
