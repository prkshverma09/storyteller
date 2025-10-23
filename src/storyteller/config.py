"""
Configuration management for StoryTeller.
"""

import os
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv


def load_config() -> Dict[str, Any]:
    """
    Load configuration from environment variables and .env file.

    Returns:
        Dict containing configuration values
    """
    # Load .env file if it exists
    env_path = Path(__file__).parent.parent.parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)

    config = {
        # Application settings
        "version": os.getenv("VERSION", "0.1.0"),
        "debug": os.getenv("DEBUG", "False").lower() == "true",
        "secret_key": os.getenv("SECRET_KEY", "dev-secret-key"),

        # API Keys
        "openai_api_key": os.getenv("OPENAI_API_KEY"),
        "anthropic_api_key": os.getenv("ANTHROPIC_API_KEY"),
        "google_api_key": os.getenv("GOOGLE_API_KEY"),

        # Database
        "database_url": os.getenv("DATABASE_URL", "sqlite:///app.db"),

        # Logging
        "log_level": os.getenv("LOG_LEVEL", "INFO"),
        "log_file": os.getenv("LOG_FILE", "logs/app.log"),

        # External services
        "redis_url": os.getenv("REDIS_URL", "redis://localhost:6379/0"),
        "celery_broker_url": os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0"),

        # Email
        "smtp_server": os.getenv("SMTP_SERVER"),
        "smtp_port": int(os.getenv("SMTP_PORT", "587")),
        "smtp_username": os.getenv("SMTP_USERNAME"),
        "smtp_password": os.getenv("SMTP_PASSWORD"),

        # AWS
        "aws_access_key_id": os.getenv("AWS_ACCESS_KEY_ID"),
        "aws_secret_access_key": os.getenv("AWS_SECRET_ACCESS_KEY"),
        "aws_region": os.getenv("AWS_REGION", "us-east-1"),
        "aws_s3_bucket": os.getenv("AWS_S3_BUCKET"),
    }

    return config


def get_database_config() -> Dict[str, str]:
    """Get database-specific configuration."""
    config = load_config()
    return {
        "url": config["database_url"],
    }


def get_api_keys() -> Dict[str, str]:
    """Get API keys configuration."""
    config = load_config()
    return {
        "openai": config["openai_api_key"],
        "anthropic": config["anthropic_api_key"],
        "google": config["google_api_key"],
    }
