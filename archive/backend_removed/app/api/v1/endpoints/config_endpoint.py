"""Configuration endpoints."""

from fastapi import APIRouter, HTTPException
from app.models import ConfigUpdate, ConfigResponse, ProfileCreate, ProfileResponse
from datetime import datetime
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Mock configuration storage
current_config = {
    "threshold": 50,
    "grouping_method": "simple",
    "mode": "move"
}
current_profile = "default"
profiles = {
    "default": {"name": "default", "config": current_config, "created_at": datetime.utcnow()}
}


@router.get("/", response_model=ConfigResponse)
async def get_config():
    """Get current configuration."""
    return ConfigResponse(
        config=current_config,
        profile=current_profile,
        profiles_available=list(profiles.keys())
    )


@router.put("/")
async def update_config(update: ConfigUpdate):
    """Update configuration section."""
    logger.info(f"Updating config section: {update.section}")
    
    # In real implementation, this would update comic_sorter_config.yaml
    current_config.update(update.settings)
    
    return {"message": "Configuration updated", "section": update.section}


@router.get("/profiles")
async def list_profiles():
    """List all configuration profiles."""
    return {
        "profiles": list(profiles.keys()),
        "current": current_profile,
        "total": len(profiles)
    }


@router.post("/profiles", response_model=ProfileResponse)
async def create_profile(profile: ProfileCreate):
    """Create new configuration profile."""
    if profile.name in profiles:
        raise HTTPException(status_code=400, detail="Profile already exists")
    
    new_profile = {
        "name": profile.name,
        "config": profile.config,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    profiles[profile.name] = new_profile
    logger.info(f"Created profile: {profile.name}")
    
    return ProfileResponse(**new_profile)


@router.get("/profiles/{profile_name}", response_model=ProfileResponse)
async def get_profile(profile_name: str):
    """Get specific profile."""
    if profile_name not in profiles:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    return ProfileResponse(**profiles[profile_name])


@router.delete("/profiles/{profile_name}")
async def delete_profile(profile_name: str):
    """Delete configuration profile."""
    if profile_name == "default":
        raise HTTPException(status_code=400, detail="Cannot delete default profile")
    
    if profile_name not in profiles:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    del profiles[profile_name]
    logger.info(f"Deleted profile: {profile_name}")
    
    return {"message": "Profile deleted", "profile": profile_name}
