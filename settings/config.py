# settings/config.py
from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import Optional
import os
from pathlib import Path


class Settings(BaseSettings):
    # API configuration
    API_URL: str
    LOG_TOKEN: Optional[str] = None
    
    # JWT configuration
    # JWT_SECRET_KEY: str
    # JWT_ALGORITHM: str = "HS256"
    # ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    # REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Database configuration (if needed)
    # DB_HOST: Optional[str] = None
    # DB_PORT: Optional[int] = None
    # DB_USER: Optional[str] = None
    # DB_PASSWORD: Optional[str] = None
    # DB_NAME: Optional[str] = None
    
    # Flask configuration
    FLASK_SECRET_KEY: str
    FLASK_DEBUG: bool = False
    
    @field_validator("API_URL")
    def validate_api_url(cls, v):
        if not v.startswith(("http://", "https://")):
            raise ValueError("API_URL must start with http:// or https://")
        return v.rstrip("/")  # Remove trailing slash if present
    
    model_config = {
        # This tells pydantic to read from .env file
        "env_file": ".env",
        # Case sensitivity for environment variables
        "case_sensitive": True
    }


# Create a singleton instance
settings = Settings()