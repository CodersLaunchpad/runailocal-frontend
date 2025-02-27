# settings/config.py
from enum import Enum
from pydantic_settings import BaseSettings
from pydantic import field_validator, BaseModel
from typing import Optional
import os
from pathlib import Path

# Define allowed check types as an Enum
class CheckType(str, Enum):
    username = "username"
    useremail = "useremail"
    categoryname = "categoryname"

# Pydantic model for validating the request from the frontend
class CheckAvailabilityRequest(BaseModel):
    check_type: CheckType
    value: str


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

    check_mapping: dict = {
        CheckType.username.value: {"collection": "users", "field": "username"},
        CheckType.useremail.value: {"collection": "users", "field": "email"},
        CheckType.categoryname.value: {"collection": "categories", "field": "name"}
    }
    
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