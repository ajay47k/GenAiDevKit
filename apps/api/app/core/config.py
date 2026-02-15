from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application configuration using pydantic-settings."""

    # Service
    env: str = Field(default="local", description="Environment (local/dev/prod)")
    log_level: str = Field(default="INFO", description="Logging level")
    service_name: str = Field(default="genai-api", description="Service name")

    # LLM
    llm_provider: str = Field(default="gemini", description="LLM provider (gemini/openai/anthropic)")
    gemini_api_key: str = Field(default="", description="Google Gemini API key")
    gemini_model: str = Field(default="gemini-1.5-flash", description="Gemini model ID")
    gemini_timeout_seconds: int = Field(default=60, description="Gemini request timeout")

    # API
    api_host: str = Field(default="0.0.0.0", description="API host")
    api_port: int = Field(default=8000, description="API port")
    api_title: str = Field(default="GenAI API", description="API title")

    # Telemetry (minimal hooks)
    telemetry_enabled: bool = Field(default=False, description="Enable OpenTelemetry")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


def get_settings() -> Settings:
    """Get application settings singleton."""
    return Settings()
