# Configuration and settings
import os
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Configuration
    APP_NAME: str = "OpenAI Agent SDK API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # OpenAI Configuration
    OPENAI_API_KEY: str
    
    # Server Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # CORS Configuration
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:8000", "http://127.0.0.1:3000"]
    
    # Logging Configuration
    LOG_LEVEL: str = "INFO"
    
    # n8n-MCP Configuration
    N8N_API_URL: str = ""
    N8N_API_KEY: str = ""
    N8N_MCP_URL: str = "https://n8n-mcp.com/sse"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
