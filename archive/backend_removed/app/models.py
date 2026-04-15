"""
Pydantic models for API request/response schemas.
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from enum import Enum
from datetime import datetime
from pathlib import Path


class OperationMode(str, Enum):
    """Operation modes."""
    MOVE = "move"
    COPY = "copy"
    RENAME = "rename"


class GroupingMethod(str, Enum):
    """Grouping algorithms."""
    SIMPLE = "simple"
    UNION_FIND = "union_find"
    WORD_BASED = "word_based"


class OperationStatus(str, Enum):
    """Operation status."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


# Request Models

class OrganizeRequest(BaseModel):
    """Request to organize files."""
    source_dir: str = Field(..., description="Source directory path")
    dest_dir: str = Field(..., description="Destination directory path")
    mode: OperationMode = Field(OperationMode.MOVE, description="Operation mode")
    grouping_method: GroupingMethod = Field(GroupingMethod.SIMPLE, description="Grouping algorithm")
    threshold: int = Field(50, ge=0, le=100, description="Similarity threshold")
    dry_run: bool = Field(False, description="Preview without executing")
    
    @validator('source_dir', 'dest_dir')
    def validate_path(cls, v):
        """Validate path exists."""
        path = Path(v)
        if not path.exists():
            raise ValueError(f"Path does not exist: {v}")
        return str(path.absolute())


class ConvertRequest(BaseModel):
    """Request to convert file formats."""
    source_dir: str = Field(..., description="Source directory path")
    target_format: str = Field(..., description="Target format (.cbz, .pdf, etc.)")
    output_dir: Optional[str] = Field(None, description="Output directory (defaults to source)")
    compression_level: int = Field(6, ge=0, le=9, description="Compression level for ZIP")


class ConfigUpdate(BaseModel):
    """Request to update configuration."""
    section: str = Field(..., description="Config section name")
    settings: Dict[str, Any] = Field(..., description="Settings to update")


class ProfileCreate(BaseModel):
    """Request to create configuration profile."""
    name: str = Field(..., min_length=1, max_length=50, description="Profile name")
    config: Dict[str, Any] = Field(..., description="Profile configuration")


# Response Models

class HealthResponse(BaseModel):
    """Health check response."""
    status: str = "healthy"
    version: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class FileInfo(BaseModel):
    """File information."""
    path: str
    name: str
    size: int
    format: str
    modified: datetime


class ScanResponse(BaseModel):
    """Directory scan response."""
    total_files: int
    files: List[FileInfo]
    extensions: Dict[str, int]
    total_size: int


class OperationResponse(BaseModel):
    """Operation response."""
    operation_id: str
    status: OperationStatus
    progress: float = Field(0.0, ge=0.0, le=100.0)
    message: Optional[str] = None
    started_at: datetime
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None


class OperationResult(BaseModel):
    """Operation result details."""
    files_processed: int
    files_grouped: int
    groups_created: int
    errors: List[str]
    duration: float


class ConfigResponse(BaseModel):
    """Configuration response."""
    config: Dict[str, Any]
    profile: str
    profiles_available: List[str]


class ProfileResponse(BaseModel):
    """Profile response."""
    name: str
    config: Dict[str, Any]
    created_at: datetime
    updated_at: datetime


class HistoryEntry(BaseModel):
    """History entry."""
    operation_id: str
    operation_type: str
    timestamp: datetime
    files_affected: int
    can_undo: bool


class HistoryResponse(BaseModel):
    """History response."""
    entries: List[HistoryEntry]
    total: int


class ErrorResponse(BaseModel):
    """Error response."""
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None
