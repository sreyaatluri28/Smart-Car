"""
Application configuration settings
"""
from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import List, Union
import os
import json


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "Smart Car Audio Surveillance"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    SECRET_KEY: str
    ALLOWED_ORIGINS: Union[str, List[str]] = "http://localhost:3000"
    
    @field_validator('ALLOWED_ORIGINS', mode='before')
    @classmethod
    def parse_allowed_origins(cls, v):
        """Parse ALLOWED_ORIGINS from various formats"""
        if isinstance(v, str):
            # Try JSON parsing first
            if v.startswith('['):
                try:
                    return json.loads(v)
                except json.JSONDecodeError:
                    pass
            # Otherwise treat as comma-separated
            return [origin.strip() for origin in v.split(',')]
        return v
    
    # Database - PostgreSQL
    DATABASE_URL: str
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10
    
    # Database - MongoDB
    MONGODB_URL: str
    MONGODB_DB_NAME: str
    
    # Redis
    REDIS_URL: str
    REDIS_CACHE_TTL: int = 3600
    
    # JWT Authentication
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # AWS Configuration
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_REGION: str = "us-east-1"
    AWS_S3_BUCKET: str = ""
    AWS_S3_AUDIO_PREFIX: str = "audio/"
    
    # ML Service
    ML_SERVICE_URL: str = "http://localhost:8001"
    ML_MODEL_VERSION: str = "v1.0"
    AUDIO_MAX_FILE_SIZE: int = 52428800  # 50MB
    AUDIO_ALLOWED_FORMATS: str = "wav,mp3,flac,m4a"
    
    # IOT Manager Service
    IOT_SERVICE_URL: str = "http://localhost:8002"
    IOT_DEVICE_TIMEOUT: int = 300
    IOT_MAX_DEVICES_PER_CAR: int = 10
    
    # Email Configuration
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    EMAIL_FROM: str = "noreply@smartcar-audio.com"
    EMAIL_FROM_NAME: str = "Smart Car Surveillance"
    
    # Twilio (SMS Notifications)
    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    TWILIO_FROM_NUMBER: str = ""
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # Alert Configuration
    ALERT_RETENTION_DAYS: int = 90
    ALERT_BATCH_SIZE: int = 100
    CRITICAL_ALERT_IMMEDIATE_SEND: bool = True
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_BURST: int = 10
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    LOG_ROTATION: str = "10 MB"
    LOG_RETENTION: str = "30 days"
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        
    def get_allowed_origins_list(self) -> List[str]:
        """Parse allowed origins from string or list"""
        if isinstance(self.ALLOWED_ORIGINS, str):
            return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]
        return self.ALLOWED_ORIGINS
    
    def get_audio_formats_list(self) -> List[str]:
        """Get list of allowed audio formats"""
        return [fmt.strip() for fmt in self.AUDIO_ALLOWED_FORMATS.split(",")]


# Create settings instance
settings = Settings()
