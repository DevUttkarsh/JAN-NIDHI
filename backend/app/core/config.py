from functools import lru_cache
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    ENVIRONMENT: Literal["development", "test", "production"] = "development"
    APP_NAME: str = "JAN NIDHI API"
    APP_VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"

    DATABASE_URL: str = "sqlite:///./jannidhi_dev.db"
    SUPABASE_URL: str = ""
    SUPABASE_PUBLISHABLE_KEY: str = ""
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"

    SECRET_KEY: str = "dev_only_secret_key_please_override_in_production_32b"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    ADMIN_BOOTSTRAP_EMAIL: str = "admin@jannidhi.org"
    ADMIN_BOOTSTRAP_PASSWORD: str = "ChangeMe!JanNidhi2026"

    BACKEND_CORS_ORIGINS: str = "http://localhost:3000"

    # AI / LLM provider configuration
    AI_PROVIDER: Literal["groq", "nvidia", "hosted_openai", "ollama", "fallback"] = "fallback"
    GROQ_API_KEY: str = ""
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"
    GROQ_MODEL: str = "qwen/qwen3.8-27b"
    OPENAI_API_KEY: str = ""
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
    NVIDIA_API_KEY: str = ""
    NVIDIA_BASE_URL: str = "https://integrate.api.nvidia.com/v1"
    NVIDIA_MODEL: str = "nvidia/nemotron-3.5-lightning-30b-a3b"
    NVIDIA_MAX_TOKENS: int = 16384
    NVIDIA_SEED: int = 0
    NVIDIA_REASONING_EFFORT: str = "low"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.1"

    # Authorized Government Data Source credentials (optional)
    DATA_GOV_API_KEY: str = ""
    PFMS_API_TOKEN: str = ""
    PAIMANA_API_TOKEN: str = ""
    EGRAMSWARAJ_API_TOKEN: str = ""

    # External Object Storage (S3-compatible)
    S3_ENDPOINT_URL: str = ""
    S3_BUCKET_NAME: str = "jannidhi-documents"
    S3_ACCESS_KEY_ID: str = ""
    S3_SECRET_ACCESS_KEY: str = ""
    S3_REGION: str = "ap-south-1"

    # Email / OTP Delivery (Brevo API / SMTP / Resend)
    BREVO_API_KEY: str = ""
    BREVO_SENDER_NAME: str = "JAN NIDHI"
    BREVO_SENDER_EMAIL: str = "noreply@jannidhi.org"
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = "noreply@jannidhi.org"
    SMTP_USE_TLS: bool = True
    SMTP_USE_SSL: bool = False
    RESEND_API_KEY: str = ""

    OTP_EXPIRY_SECONDS: int = 300
    OTP_RESEND_COOLDOWN_SECONDS: int = 60
    OTP_ALLOW_PREVIEW_FALLBACK: bool = False
    REQUIRE_ADMIN_MFA: bool | None = None
    MAX_REQUEST_BODY_BYTES: int = 5_242_880  # 5 MB global request size guard
    MAX_UPLOAD_FILE_BYTES: int = 5_242_880   # 5 MB max document upload

    # Self-updating background sync (runs automatically inside FastAPI without requiring Celery/paid cron)
    AUTO_SYNC_ENABLED: bool = True
    AUTO_SYNC_INTERVAL_MINUTES: int = 600
    AUTO_SYNC_ON_STARTUP: bool = True

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        """Convert Render's postgres:// or postgresql:// URLs to psycopg v3 dialect."""
        if not value:
            return "sqlite:///./jannidhi_dev.db"
        if value.startswith("postgres://"):
            return value.replace("postgres://", "postgresql+psycopg://", 1)
        if value.startswith("postgresql://") and "+psycopg" not in value:
            return value.replace("postgresql://", "postgresql+psycopg://", 1)
        return value

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.BACKEND_CORS_ORIGINS.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
