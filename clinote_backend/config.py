from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application configuration from environment variables."""

    # GCP Configuration
    gcp_project_id: str
    gcp_region: str = "europe-west1"
    gcs_audio_bucket: str
    gcs_audio_retention_days: int = 30
    firestore_database_id: str = "(default)"

    # Environment
    environment: str = "development"
    version: str = "1.0.0"
    cors_origins: str = "*"
    api_key_cache_ttl_s: int = 60

    # Google Gemini
    gemini_api_key: str
    gemini_model: str = "gemini-2.0-flash"
    gemini_temperature: float = 0.3

    # Speechmatics
    speechmatics_api_key: str
    speechmatics_webhook_secret: str
    speechmatics_base_url: str = "https://asr.api.speechmatics.com/v2"

    # SMTP Configuration
    smtp_host: str
    smtp_port: int = 587
    smtp_user: str
    smtp_password: str
    smtp_from_email: str = "noreply@clinote.com"

    # Webhook Configuration
    webhook_base_url: str

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Return singleton Settings instance."""
    return Settings()
