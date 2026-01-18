"""
UIDAI Aadhaar Societal Trends Analysis - Backend Configuration
"""
import os
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings"""
    
    # API Configuration
    APP_NAME: str = "Aadhaar Societal Trends API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Data Paths
    DATASET_BASE_PATH: str = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "..", "dataset")
    
    # AI Configuration - Mistral
    MISTRAL_API_KEY: str = "Qx2Ao58y1zgpeCvgBhbND4rwHwB7A8RF"
    AI_MODEL: str = "mistral-large-latest"
    
    # CORS
    ALLOWED_ORIGINS: list = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    class Config:
        env_file = ".env"
        extra = "allow"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
