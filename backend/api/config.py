"""
Configuration management endpoints.
Provides YAML config loading, validation, and saving.
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any, List
import yaml
import logging
from pathlib import Path

from backend.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()

# Path to config file
CONFIG_PATH = Path(__file__).parent.parent.parent / "comic_sorter_config.yaml"


def load_yaml_config() -> Dict[str, Any]:
    """Load YAML configuration file."""
    try:
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        return config or {}
    except FileNotFoundError:
        logger.error(f"Config file not found: {CONFIG_PATH}")
        raise HTTPException(status_code=404, detail="Configuration file not found")
    except yaml.YAMLError as e:
        logger.error(f"YAML parsing error: {e}")
        raise HTTPException(status_code=400, detail=f"Invalid YAML: {str(e)}")
    except Exception as e:
        logger.error(f"Error loading config: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def save_yaml_config(config: Dict[str, Any]) -> None:
    """Save configuration to YAML file."""
    try:
        with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
            yaml.safe_dump(config, f, default_flow_style=False, sort_keys=False, indent=2)
    except Exception as e:
        logger.error(f"Error saving config: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to save config: {str(e)}")


def validate_config(config: Dict[str, Any]) -> List[str]:
    """
    Validate configuration structure and values.
    
    Returns:
        List of validation error messages (empty if valid)
    """
    errors = []
    
    # Check required sections
    required_sections = ['operation', 'files', 'normalization', 'paths']
    for section in required_sections:
        if section not in config:
            errors.append(f"Missing required section: {section}")
    
    # Validate operation section
    if 'operation' in config:
        op = config['operation']
        
        if 'mode' in op and op['mode'] not in ['move', 'copy', 'rename', 'decrypt', 'convert']:
            errors.append(f"Invalid operation.mode: {op['mode']}")
        
        if 'threshold' in op:
            threshold = op['threshold']
            if not isinstance(threshold, (int, float)) or threshold < 0 or threshold > 100:
                errors.append(f"Invalid operation.threshold: must be 0-100")
        
        if 'grouping_method' in op and op['grouping_method'] not in ['simple', 'union_find', 'word_based']:
            errors.append(f"Invalid operation.grouping_method: {op['grouping_method']}")
    
    # Validate file extensions
    if 'files' in config:
        for ext_list in ['comic_extensions', 'ebook_extensions', 'document_extensions', 'archive_extensions']:
            if ext_list in config['files']:
                if not isinstance(config['files'][ext_list], list):
                    errors.append(f"files.{ext_list} must be a list")
                elif not all(ext.startswith('.') for ext in config['files'][ext_list]):
                    errors.append(f"All extensions in files.{ext_list} must start with '.'")
    
    return errors


@router.get("/config")
async def get_config():
    """
    Get current configuration.
    
    Returns:
        Dictionary containing full YAML configuration
    """
    config = load_yaml_config()
    return {
        "config": config,
        "config_path": str(CONFIG_PATH)
    }


@router.get("/config/sections")
async def get_config_sections():
    """
    Get list of configuration sections.
    
    Returns:
        List of top-level section names
    """
    config = load_yaml_config()
    return {
        "sections": list(config.keys())
    }


@router.get("/config/{section}")
async def get_config_section(section: str):
    """
    Get a specific configuration section.
    
    Args:
        section: Section name (operation, files, normalization, etc.)
        
    Returns:
        Dictionary containing section configuration
    """
    config = load_yaml_config()
    
    if section not in config:
        raise HTTPException(status_code=404, detail=f"Section '{section}' not found")
    
    return {
        "section": section,
        "config": config[section]
    }


@router.post("/config")
async def update_config(request: Dict[str, Any]):
    """
    Update configuration.
    
    Args:
        request: Dictionary with 'config' key containing new configuration
        
    Returns:
        Updated configuration and validation results
    """
    new_config = request.get('config')
    
    if not new_config:
        raise HTTPException(status_code=400, detail="Missing 'config' in request")
    
    # Validate config
    errors = validate_config(new_config)
    
    if errors:
        return {
            "success": False,
            "errors": errors,
            "message": "Configuration validation failed"
        }
    
    # Save config
    save_yaml_config(new_config)
    
    logger.info("Configuration updated successfully")
    
    return {
        "success": True,
        "config": new_config,
        "message": "Configuration saved successfully"
    }


@router.post("/config/{section}")
async def update_config_section(section: str, request: Dict[str, Any]):
    """
    Update a specific configuration section.
    
    Args:
        section: Section name to update
        request: Dictionary with section configuration
        
    Returns:
        Updated configuration
    """
    # Load current config
    config = load_yaml_config()
    
    if section not in config:
        raise HTTPException(status_code=404, detail=f"Section '{section}' not found")
    
    # Update section
    section_config = request.get('config')
    if not section_config:
        raise HTTPException(status_code=400, detail="Missing 'config' in request")
    
    config[section] = section_config
    
    # Validate full config
    errors = validate_config(config)
    
    if errors:
        return {
            "success": False,
            "errors": errors,
            "message": f"Section '{section}' validation failed"
        }
    
    # Save config
    save_yaml_config(config)
    
    logger.info(f"Configuration section '{section}' updated successfully")
    
    return {
        "success": True,
        "section": section,
        "config": config[section],
        "message": f"Section '{section}' saved successfully"
    }


@router.post("/config/validate")
async def validate_config_endpoint(request: Dict[str, Any]):
    """
    Validate configuration without saving.
    
    Args:
        request: Dictionary with 'config' key containing configuration to validate
        
    Returns:
        Validation results
    """
    config = request.get('config')
    
    if not config:
        raise HTTPException(status_code=400, detail="Missing 'config' in request")
    
    errors = validate_config(config)
    
    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "message": "Valid configuration" if not errors else "Configuration has errors"
    }


@router.post("/config/reset")
async def reset_config():
    """
    Reset configuration to defaults.
    
    This will reload from the original config file backup if available,
    or return an error if no backup exists.
    
    Returns:
        Reset status
    """
    # For now, just reload the current file
    # In production, you'd want to have a default_config.yaml backup
    config = load_yaml_config()
    
    return {
        "success": True,
        "config": config,
        "message": "Configuration reloaded"
    }
