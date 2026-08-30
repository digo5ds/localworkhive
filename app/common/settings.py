"""Application settings loaded from environment variables / a .env file."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Centralized application settings.

    Attributes:
        localstack_endpoint (str): Base URL used to reach the local AWS emulator.
        api_port (int): Port the FastAPI application listens on.
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    localstack_endpoint: str = "http://localhost:4566"
    api_port: int = 8000


settings = Settings()
