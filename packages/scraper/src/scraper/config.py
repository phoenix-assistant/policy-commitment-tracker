"""Configuration for the scraper."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Scraper configuration."""

    model_config = SettingsConfigDict(env_prefix="PCT_", env_file=".env")

    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/policy_tracker"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # S3 Storage
    s3_bucket: str = "policy-tracker-snapshots"
    s3_endpoint: str | None = None  # For MinIO/R2
    aws_access_key_id: str | None = None
    aws_secret_access_key: str | None = None
    aws_region: str = "us-east-1"

    # Scraping
    scrape_interval_hours: int = 6
    max_concurrent_scrapes: int = 5
    request_timeout: int = 30
    user_agent: str = (
        "PolicyCommitmentTracker/1.0 "
        "(+https://github.com/phoenix-assistant/policy-commitment-tracker; research purposes)"
    )

    # Wayback Machine
    wayback_rate_limit_seconds: float = 1.0

    # Alerts
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None
    alert_from_email: str = "alerts@policytracker.org"
    webhook_secret: str | None = None


settings = Settings()
