"""
Configuration management for Comic Sorter API.

Uses environment variables with fallback to defaults.
"""

from pydantic_settings import BaseSettings
from pathlib import Path
from typing import List
import os


class Settings(BaseSettings):
    """Application settings."""
    
    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    DEBUG: bool = True
    
    # CORS Configuration
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8080"
    ]
    
    # Comic Sorter Configuration
    SORTER_CONFIG_PATH: Path = Path("../comic_sorter_config.yaml")
    SORTER_TEMP_DIR: Path = Path("./temp")
    SORTER_SCRIPT_PATH: Path = Path("../comic_sorter.py")
    
    # Upload Configuration
    MAX_UPLOAD_SIZE: int = 500 * 1024 * 1024  # 500 MB
    ALLOWED_EXTENSIONS: List[str] = [
        ".cbz", ".cbr", ".pdf", ".epub",
        ".zip", ".rar", ".7z"
    ]
    
    # Background Task Configuration
    TASK_TIMEOUT: int = 3600  # 1 hour
    MAX_CONCURRENT_TASKS: int = 3
    
    # WebSocket Configuration
    WS_HEARTBEAT_INTERVAL: int = 30  # seconds
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Global settings instance
settings = Settings()

# Ensure paths are absolute
if not settings.SORTER_CONFIG_PATH.is_absolute():
    settings.SORTER_CONFIG_PATH = (Path(__file__).parent.parent / settings.SORTER_CONFIG_PATH).resolve()

if not settings.SORTER_TEMP_DIR.is_absolute():
    settings.SORTER_TEMP_DIR = (Path(__file__).parent.parent / settings.SORTER_TEMP_DIR).resolve()

if not settings.SORTER_SCRIPT_PATH.is_absolute():
    settings.SORTER_SCRIPT_PATH = (Path(__file__).parent.parent / settings.SORTER_SCRIPT_PATH).resolve()
