"""
UIDAI Aadhaar Societal Trends Analysis - FastAPI Application
Main entry point for the backend API
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import routers
from .routers import dashboard, analytics, geographic, temporal, ai_insights, forecasting
from .services.data_loader import get_data_loader


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    # Startup
    logger.info("Starting Aadhaar Societal Analysis API...")
    
    # Pre-load data in background
    try:
        data_loader = get_data_loader()
        logger.info(f"Data loader initialized with base path: {data_loader.base_path}")
        
        # Load a sample to verify data access
        states = data_loader.get_states()
        if states:
            logger.info(f"Successfully connected to data. Found {len(states)} states.")
        else:
            logger.warning("No states found in data. Please verify dataset path.")
    except Exception as e:
        logger.error(f"Error during startup: {e}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Aadhaar Societal Analysis API...")


# Create FastAPI app
app = FastAPI(
    title="Aadhaar Societal Trends Analysis API",
    description="""
    A comprehensive API for analyzing Aadhaar enrollment, biometric verification, 
    and demographic verification data to uncover societal trends and support 
    data-driven policy decisions.
    
    ## Features
    
    - **Dashboard**: Key metrics and summary statistics
    - **Analytics**: Digital divide, vulnerability index, age distribution analysis
    - **Geographic**: State and district-level insights, hotspot detection
    - **Temporal**: Time series analysis and patterns
    - **AI Insights**: Natural language queries and auto-generated insights
    - **Forecasting**: Enrollment predictions and at-risk district identification
    
    ## Data Coverage
    
    - ~5 million records across Biometric, Demographic, and Enrollment data
    - Coverage across all Indian states and Union Territories
    - PIN code level granularity
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "*"  # Allow all origins for development
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(dashboard.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")
app.include_router(geographic.router, prefix="/api")
app.include_router(temporal.router, prefix="/api")
app.include_router(ai_insights.router, prefix="/api")
app.include_router(forecasting.router, prefix="/api")


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Welcome to Aadhaar Societal Trends Analysis API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "dashboard": "/api/dashboard",
            "analytics": "/api/analytics",
            "geographic": "/api/geographic",
            "temporal": "/api/temporal",
            "insights": "/api/insights",
            "forecast": "/api/forecast"
        }
    }


@app.get("/api/states")
async def get_available_states():
    """Get list of available states in the data"""
    try:
        data_loader = get_data_loader()
        states = data_loader.get_states()
        return {"states": states, "count": len(states)}
    except Exception as e:
        return {"error": str(e), "states": []}


@app.get("/api/districts/{state}")
async def get_districts_for_state(state: str):
    """Get list of districts for a specific state"""
    try:
        data_loader = get_data_loader()
        districts = data_loader.get_districts(state=state)
        return {"state": state, "districts": districts, "count": len(districts)}
    except Exception as e:
        return {"error": str(e), "districts": []}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
