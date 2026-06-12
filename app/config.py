"""
ProposalFlow AI — Configuration Module
Uses pydantic-settings for type-safe environment variable management.
"""

from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file."""

    model_config = SettingsConfigDict(
        env_file=".env" if Path(".env").exists() else None,
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ---- Application ----
    APP_NAME: str = "ProposalFlow AI"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    SECRET_KEY: str = "change-me-in-production"
    API_V1_PREFIX: str = "/api/v1"
    CORS_ORIGINS: list[str] = [
        "http://localhost:8501",
        "http://localhost:3000",
        "http://localhost:80",
    ]

    # ---- Google Gemini ----
    GOOGLE_API_KEY: str = ""

    # ---- Database ----
    # The full async connection string. In Docker, this is set via environment.
    DATABASE_URL: str = "postgresql+asyncpg://proposalflow:proposalflow_secret_2024@localhost:5432/proposalflow_db"

    # ---- JWT Auth ----
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    ALGORITHM: str = "HS256"

    # ---- FAISS ----
    FAISS_INDEX_PATH: str = "./data/faiss_index"

    # ---- File Storage ----
    UPLOAD_DIR: str = "./data/uploads"
    GENERATED_DIR: str = "./data/generated"

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"

    @property
    def is_development(self) -> bool:
        return self.ENVIRONMENT == "development"


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance — loaded once per process."""
    return Settings()


settings = get_settings()

