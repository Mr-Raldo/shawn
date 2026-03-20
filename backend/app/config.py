"""
Configuration management using Pydantic Settings
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Application
    APP_NAME: str = "NASA Claims Backend"
    ENV: str = "development"
    DEBUG: bool = True

    # Database - Supabase
    SUPABASE_URL: str
    SUPABASE_KEY: str
    SUPABASE_SERVICE_KEY: str

    # JWT Authentication
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 60

    # MongoDB - Civil Registry (External)
    MONGODB_URI: str
    MONGODB_DB_NAME: str = "nssa_civil_registry"

    # ML Model
    ML_MODEL_PATH: str = "ml_data/fraud_model.pkl"
    ML_MODEL_VERSION: str = "1.0.0"

    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
