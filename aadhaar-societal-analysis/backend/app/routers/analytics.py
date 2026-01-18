"""
Analytics Router
API endpoints for core analytics
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from ..services.analytics_service import get_analytics_service
from ..models.schemas import (
    DigitalDivideResponse,
    VulnerabilityResponse,
    AgeDistributionResponse,
    StateRankingsResponse
)

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/digital-divide")
async def get_digital_divide_analysis():
    """Get urban-rural digital divide analysis"""
    try:
        analytics = get_analytics_service()
        result = analytics.get_digital_divide_analysis()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/vulnerability-index")
async def get_vulnerability_index(
    top_n: int = Query(default=20, ge=1, le=100, description="Number of top vulnerable districts to return")
):
    """Get vulnerability index for districts"""
    try:
        analytics = get_analytics_service()
        result = analytics.get_vulnerability_index(top_n=top_n)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/age-distribution")
async def get_age_distribution():
    """Get age distribution analysis by state"""
    try:
        analytics = get_analytics_service()
        result = analytics.get_age_distribution()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/state-rankings")
async def get_state_rankings():
    """Get state performance rankings"""
    try:
        analytics = get_analytics_service()
        result = analytics.get_state_rankings()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
