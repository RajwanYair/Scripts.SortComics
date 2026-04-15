"""Status and health check endpoints."""

from fastapi import APIRouter, Depends
from app.models import HealthResponse
from datetime import datetime
import sys
from pathlib import Path

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint.
    
    Returns system health status and version information.
    """
    return HealthResponse(
        status="healthy",
        version="2.1.0-alpha",
        timestamp=datetime.utcnow()
    )


@router.get("/info")
async def system_info():
    """
    Get system information.
    
    Returns information about the backend system.
    """
    return {
        "version": "2.1.0-alpha",
        "python_version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        "platform": sys.platform,
        "sorter_version": "2.0.0"
    }
