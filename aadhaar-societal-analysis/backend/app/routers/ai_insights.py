"""
AI Insights Router
API endpoints for AI-powered insights using Multi-Agent System
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from ..services.ai_service import get_ai_service


router = APIRouter(prefix="/insights", tags=["AI Insights"])


class QueryRequest(BaseModel):
    """Request model for AI queries"""
    question: str
    context: Optional[str] = None
    agent_type: Optional[str] = None  # data_scientist, policy_analyst, geographic_analyst, forecaster


class AgentInfo(BaseModel):
    """Agent information model"""
    id: str
    name: str
    description: str


@router.post("/query")
async def query_insights(request: QueryRequest):
    """
    Answer a natural language question about the data using AI agents.
    
    Args:
        question: The question to answer
        context: Optional additional context
        agent_type: Optional specific agent to use (data_scientist, policy_analyst, geographic_analyst, forecaster)
    
    Returns:
        AI-generated insight with agent information and tools used
    """
    try:
        ai_service = get_ai_service()
        result = await ai_service.query_insights(
            question=request.question,
            context=request.context,
            agent_type=request.agent_type
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/auto-generate")
async def get_auto_insights():
    """Get automatically generated insights from the data"""
    try:
        ai_service = get_ai_service()
        result = ai_service.generate_auto_insights()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/recommendations")
async def get_policy_recommendations():
    """Get AI-generated policy recommendations based on data analysis"""
    try:
        ai_service = get_ai_service()
        result = ai_service.get_policy_recommendations()
        return {"recommendations": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/agents", response_model=List[AgentInfo])
async def get_available_agents():
    """
    Get list of available AI agents for analysis.
    
    Returns list of agents with their specializations:
    - data_scientist: Statistical analysis and pattern recognition
    - policy_analyst: Policy recommendations and equity analysis
    - geographic_analyst: Regional patterns and spatial analysis
    - forecaster: Predictions and risk assessment
    """
    try:
        ai_service = get_ai_service()
        agents = ai_service.get_available_agents()
        return agents
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
