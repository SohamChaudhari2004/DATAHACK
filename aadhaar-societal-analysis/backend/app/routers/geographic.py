"""
Geographic Router
API endpoints for geographic analysis
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from ..services.geographic_service import get_geographic_service

router = APIRouter(prefix="/geographic", tags=["Geographic"])


@router.get("/state-enrollment")
async def get_state_enrollment():
    """Get state-wise enrollment data"""
    try:
        geo_service = get_geographic_service()
        result = geo_service.get_state_enrollment()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/district-enrollment")
async def get_district_enrollment(
    state: Optional[str] = Query(default=None, description="Filter by state name")
):
    """Get district-wise enrollment data"""
    try:
        geo_service = get_geographic_service()
        result = geo_service.get_district_enrollment(state=state)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/hotspots")
async def get_hotspots(
    top_n: int = Query(default=20, ge=1, le=50, description="Number of hotspots/coldspots to return")
):
    """Get enrollment hotspots and coldspots"""
    try:
        geo_service = get_geographic_service()
        result = geo_service.get_hotspots(top_n=top_n)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pincode-distribution")
async def get_pincode_distribution(
    state: Optional[str] = Query(default=None, description="Filter by state name"),
    district: Optional[str] = Query(default=None, description="Filter by district name")
):
    """Get pincode-level distribution"""
    try:
        geo_service = get_geographic_service()
        result = geo_service.get_pincode_distribution(state=state, district=district)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/map-data")
async def get_map_data():
    """Get data formatted for India map visualization"""
    try:
        geo_service = get_geographic_service()
        result = geo_service.get_state_map_data()
        return {"map_data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
