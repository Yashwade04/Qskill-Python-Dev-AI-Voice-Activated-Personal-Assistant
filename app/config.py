"""
Application Configuration

Loads environment variables from .env file using pydantic-settings.
All configuration values are centralized here for easy management.
"""

from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # MongoDB
    MONGODB_URI: str = Field(default="mongodb://localhost:27017", description="MongoDB connection URI")
    DB_NAME: str = Field(default="voice_assistant", description="MongoDB database name")

    # External API Keys
    OPENWEATHER_API_KEY: str = Field(default="", description="OpenWeatherMap API key")
    NEWS_API_KEY: str = Field(default="", description="NewsAPI key")

    # Speech Recognition
    WHISPER_ENABLED: bool = Field(default=False, description="Use faster-whisper instead of Google Speech API")
    WHISPER_MODEL: str = Field(default="tiny", description="Whisper model size")

    # Server
    HOST: str = Field(default="0.0.0.0", description="Server host")
    PORT: int = Field(default=8000, description="Server port")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Global settings instance
settings = Settings()
