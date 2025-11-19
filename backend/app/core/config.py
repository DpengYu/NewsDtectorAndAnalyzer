import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql://user:password@localhost:5432/newsdetector"
    )

    # Redis
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # Security
    secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    access_token_expire_minutes: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
    )

    # AI Service
    zhipu_api_key: str = os.getenv("ZHIPU_API_KEY", "")

    # Email
    smtp_host: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port: int = int(os.getenv("SMTP_PORT", "587"))
    smtp_user: str = os.getenv("SMTP_USER", "")
    smtp_password: str = os.getenv("SMTP_PASSWORD", "")
    email_from: str = os.getenv("EMAIL_FROM", "")

    # Development
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"

    # Data retention
    data_retention_days: int = int(os.getenv("DATA_RETENTION_DAYS", "30"))

    # Fetcher settings
    fetch_interval_minutes: int = int(os.getenv("FETCH_INTERVAL_MINUTES", "60"))
    fetch_limit_per_platform: int = int(os.getenv("FETCH_LIMIT_PER_PLATFORM", "50"))

    # Push settings
    daily_push_enabled: bool = os.getenv("DAILY_PUSH_ENABLED", "False").lower() == "true"
    daily_push_time: str = os.getenv("DAILY_PUSH_TIME", "09:00")

    class Config:
        env_file = ".env"


settings = Settings()