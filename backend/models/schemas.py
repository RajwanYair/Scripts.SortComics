"""
Pydantic models for API request/response schemas.
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field, field_validator
from pathlib import Path


class GroupingAlgorithm(str, Enum):
    """Available grouping algorithms."""
    SIMPLE = "simple"
    UNION_FIND = "union_find"
    WORD_BASED = "word_based"


class OperationType(str, Enum):
    """Types of operations."""
    SCAN = "scan"
    GROUP = "group"
    CONVERT = "convert"
    PREVIEW = "preview"
    UNDO = "undo"


class FileFormat(str, Enum):
    """Supported file formats."""
    CBZ = "cbz"
    CBR = "cbr"
    PDF = "pdf"
    EPUB = "epub"


# Request Models

class ScanRequest(BaseModel):
    """Request to scan a directory for comic files."""
    path: str = Field(..., description="Directory path to scan")
    recursive: bool = Field(True, description="Scan subdirectories")
    file_types: Optional[List[str]] = Field(None, description="File types to scan for")
    
    @field_validator('path')
    @classmethod
    def validate_path(cls, v: str) -> str:
        """Ensure path is valid."""
        if not v or v.strip() == "":
            raise ValueError("Path cannot be empty")
        return v


class GroupRequest(BaseModel):
    """Request to group files."""
    files: List[str] = Field(..., description="List of file paths to group")
    algorithm: GroupingAlgorithm = Field(GroupingAlgorithm.SIMPLE, description="Grouping algorithm to use")
    threshold: Optional[float] = Field(0.7, ge=0.0, le=1.0, description="Similarity threshold")
    preview: bool = Field(False, description="Preview only, don't execute")


class ConvertRequest(BaseModel):
    """Request to convert files."""
    files: List[str] = Field(..., description="List of file paths to convert")
    target_format: FileFormat = Field(..., description="Target format")
    output_dir: Optional[str] = Field(None, description="Output directory")
    preview: bool = Field(False, description="Preview only, don't execute")
    overwrite: bool = Field(False, description="Overwrite existing files")


class ConfigUpdateRequest(BaseModel):
    """Request to update configuration."""
    config: Dict[str, Any] = Field(..., description="Configuration dictionary")
    profile: Optional[str] = Field(None, description="Profile name to update")


class UndoRequest(BaseModel):
    """Request to undo an operation."""
    operation_id: str = Field(..., description="Operation ID to undo")


# Response Models

class FileInfo(BaseModel):
    """Information about a file."""
    path: str
    size: int
    modified: datetime
    format: Optional[str] = None
    series: Optional[str] = None
    issue: Optional[int] = None


class ScanResponse(BaseModel):
    """Response from scan operation."""
    success: bool
    total_files: int
    files: List[FileInfo]
    scan_time: float
    message: Optional[str] = None


class GroupInfo(BaseModel):
    """Information about a group of files."""
    group_id: int
    files: List[str]
    series_name: Optional[str] = None
    issue_count: int


class GroupResponse(BaseModel):
    """Response from group operation."""
    success: bool
    total_groups: int
    groups: List[GroupInfo]
    processing_time: float
    message: Optional[str] = None


class ConvertResponse(BaseModel):
    """Response from convert operation."""
    success: bool
    converted_files: int
    failed_files: int
    output_files: List[str]
    processing_time: float
    errors: Optional[List[str]] = None
    message: Optional[str] = None


class OperationStatus(BaseModel):
    """Status of an operation."""
    operation_id: str
    operation_type: OperationType
    status: str  # "pending", "running", "completed", "failed"
    progress: float = Field(0.0, ge=0.0, le=100.0)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    message: Optional[str] = None
    result: Optional[Dict[str, Any]] = None


class StatusResponse(BaseModel):
    """Response from status check."""
    success: bool
    operations: List[OperationStatus]


class ConfigResponse(BaseModel):
    """Response from config retrieval."""
    success: bool
    config: Dict[str, Any]
    profiles: List[str]
    current_profile: Optional[str] = None


class ErrorResponse(BaseModel):
    """Error response."""
    success: bool = False
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = "healthy"
    version: str
    timestamp: datetime = Field(default_factory=datetime.now)
