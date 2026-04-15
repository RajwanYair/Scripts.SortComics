"""
Backend configuration management.
Loads settings from environment variables and .env file.
"""
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path


class Settings(BaseSettings):
    """Backend configuration settings."""
    
    # API Configuration
    api_title: str = "Comic Book Sorter API"
    api_version: str = "2.1.0"
    api_prefix: str = "/api/v1"
    
    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = True
    debug: bool = True
    
    # CORS Configuration
    allow_origins: list[str] = ["http://localhost:3000", "http://localhost:5173"]
    allow_credentials: bool = True
    allow_methods: list[str] = ["*"]
    allow_headers: list[str] = ["*"]
    
    # Security
    secret_key: str = "your-secret-key-change-in-production"
    access_token_expire_minutes: int = 30
    
    # Comic Sorter Configuration
    comic_sorter_config_path: Optional[Path] = None
    
    # Storage
    upload_dir: Path = Path("./uploads")
    temp_dir: Path = Path("./temp")
    
    # Cloud Storage (Optional)
    enable_google_drive: bool = False
    enable_dropbox: bool = False
    enable_s3: bool = False
    
    google_credentials_path: Optional[Path] = None
    dropbox_access_token: Optional[str] = None
    s3_bucket: Optional[str] = None
    s3_region: Optional[str] = None
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )


# Global settings instance
settings = Settings()

# Ensure directories exist
settings.upload_dir.mkdir(parents=True, exist_ok=True)
settings.temp_dir.mkdir(parents=True, exist_ok=True)
