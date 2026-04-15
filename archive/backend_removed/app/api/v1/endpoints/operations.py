"""Operation endpoints - organize, convert, etc."""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models import (
    OrganizeRequest, ConvertRequest, OperationResponse,
    OperationStatus, OperationResult
)
from app.core.tasks import execute_organize_operation, execute_convert_operation
from datetime import datetime
import uuid
from typing import Dict
import logging
import asyncio

router = APIRouter()
logger = logging.getLogger(__name__)

# In-memory storage for operations (replace with database in production)
operations: Dict[str, Dict] = {}


@router.post("/organize", response_model=OperationResponse)
async def organize_files(
    request: OrganizeRequest,
    background_tasks: BackgroundTasks
):
    """
    Organize files by grouping similar items.
    
    Creates groups based on filename similarity and moves/copies files
    to destination directory. Progress updates sent via WebSocket.
    
    **Request Body:**
    ```json
    {
        "source_dir": "/path/to/comics",
        "dest_dir": "/path/to/organized",
        "grouping_method": "word_based",
        "threshold": 85,
        "dry_run": false
    }
    ```
    
    **WebSocket Updates:**
    Connect to /api/v1/ws to receive real-time progress:
    - type: "progress" - Operation progress (0-100%)
    - type: "status" - Status changes (started, running, completed)
    - type: "complete" - Operation completion with summary
    """
    operation_id = str(uuid.uuid4())
    
    # Create operation record
    operation = {
        "operation_id": operation_id,
        "type": "organize",
        "status": OperationStatus.PENDING,
        "progress": 0.0,
        "message": "Operation queued",
        "started_at": datetime.utcnow(),
        "completed_at": None,
        "request": request.dict(),
        "result": None
    }
    
    operations[operation_id] = operation
    
    # Queue background task
    background_tasks.add_task(
        execute_organize_operation,
        operation_id,
        request.source_dir,
        request.dest_dir,
        request.grouping_method,
        request.threshold,
        request.dry_run
    )
    
    logger.info(f"Organize operation queued: {operation_id}")
    
    return OperationResponse(
        operation_id=operation_id,
        status=OperationStatus.PENDING,
        progress=0.0,
        message="Operation queued for processing. Connect to WebSocket for updates.",
        started_at=operation["started_at"]
    )


@router.post("/convert", response_model=OperationResponse)
async def convert_files(
    request: ConvertRequest,
    background_tasks: BackgroundTasks
):
    """
    Convert files to target format.
    
    Converts comic books and ebooks to specified format (CBZ, PDF, etc.).
    Progress updates sent via WebSocket.
    
    **Request Body:**
    ```json
    {
        "source_dir": "/path/to/files",
        "target_format": "cbz",
        "dest_dir": "/path/to/converted"
    }
    ```
    """
    operation_id = str(uuid.uuid4())
    
    operation = {
        "operation_id": operation_id,
        "type": "convert",
        "status": OperationStatus.PENDING,
        "progress": 0.0,
        "message": "Conversion queued",
        "started_at": datetime.utcnow(),
        "completed_at": None,
        "request": request.dict(),
        "result": None
    }
    
    operations[operation_id] = operation
    
    # Queue background task
    background_tasks.add_task(
        execute_convert_operation,
        operation_id,
        request.source_dir,
        request.target_format,
        request.dest_dir
    )
    
    logger.info(f"Convert operation queued: {operation_id}")
    
    return OperationResponse(
        operation_id=operation_id,
        status=OperationStatus.PENDING,
        progress=0.0,
        message="Conversion queued for processing. Connect to WebSocket for updates.",
        started_at=operation["started_at"]
    )


@router.get("/{operation_id}", response_model=OperationResponse)
async def get_operation_status(operation_id: str):
    """
    Get operation status.
    
    Returns current status and progress of an operation.
    """
    if operation_id not in operations:
        raise HTTPException(status_code=404, detail="Operation not found")
    
    op = operations[operation_id]
    
    return OperationResponse(
        operation_id=op["operation_id"],
        status=op["status"],
        progress=op["progress"],
        message=op["message"],
        started_at=op["started_at"],
        completed_at=op["completed_at"],
        result=op["result"]
    )


@router.delete("/{operation_id}")
async def cancel_operation(operation_id: str):
    """
    Cancel a running operation.
    
    Attempts to cancel an in-progress operation.
    """
    if operation_id not in operations:
        raise HTTPException(status_code=404, detail="Operation not found")
    
    op = operations[operation_id]
    
    if op["status"] in [OperationStatus.COMPLETED, OperationStatus.FAILED, OperationStatus.CANCELLED]:
        raise HTTPException(status_code=400, detail="Operation already finished")
    
    op["status"] = OperationStatus.CANCELLED
    op["message"] = "Operation cancelled by user"
    op["completed_at"] = datetime.utcnow()
    
    logger.info(f"Operation cancelled: {operation_id}")
    
    return {"message": "Operation cancelled", "operation_id": operation_id}


@router.get("/")
async def list_operations():
    """
    List all operations.
    
    Returns list of all operations with their current status.
    """
    return {
        "operations": [
            {
                "operation_id": op["operation_id"],
                "type": op["type"],
                "status": op["status"],
                "progress": op["progress"],
                "started_at": op["started_at"]
            }
            for op in operations.values()
        ],
        "total": len(operations)
    }
