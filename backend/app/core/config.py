from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Application
    APP_NAME: str = "Multi-Agent Data Analyst"
    DEBUG: bool = True

    # Database
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5433
    POSTGRES_DB: str = "northwind"
    POSTGRES_USER: str = "agent_readonly"
    AGENT_DB_PASSWORD: SecretStr

    # LLM
    LLM_PROVIDER: str = "groq"
    LLM_MODEL: str = "qwen/qwen3.8-27b"
    GROQ_API_KEY: SecretStr | None = None
    GOOGLE_API_KEY: SecretStr | None = None

    # SQL Safety
    MAX_ROWS: int = 100
    QUERY_TIMEOUT: int = 30


settings = Settings()