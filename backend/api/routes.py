"""
API route handlers for comic sorter operations.
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
import logging

from backend.models.schemas import (
    ScanRequest, ScanResponse,
    GroupRequest, GroupResponse,
    ConvertRequest, ConvertResponse,
    ConfigResponse, ConfigUpdateRequest,
    StatusResponse, OperationStatus, OperationType
)
from backend.services.comic_sorter_service import get_service
from backend.services.operation_tracker import get_tracker, OperationState
from backend.api.uploads import router as upload_router
from backend.api.config import router as config_router
from backend.api.normalizer import router as normalizer_router

logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# Include upload routes
router.include_router(upload_router)

# Include config routes  
router.include_router(config_router, prefix="/config", tags=["Configuration"])

# Include normalizer routes
router.include_router(normalizer_router, tags=["Normalizer"])


@router.post("/scan", response_model=ScanResponse, tags=["Operations"])
async def scan_directory(request: ScanRequest, background_tasks: BackgroundTasks):
    """
    Scan a directory for comic files.
    
    Args:
        request: Scan request with directory path and options
        
    Returns:
        ScanResponse with list of found files and operation ID
    """
    tracker = get_tracker()
    operation_id = await tracker.create_operation(
        "scan",
        metadata={"path": request.path, "recursive": request.recursive}
    )
    
    try:
        await tracker.start_operation(operation_id, f"Scanning {request.path}")
        logger.info(f"Scanning directory: {request.path} (op: {operation_id})")
        
        service = get_service()
        
        await tracker.update_progress(operation_id, 50, "Reading files...")
        result = await service.scan_directory(
            directory=request.path,
            recursive=request.recursive,
            file_types=request.file_types
        )
        
        await tracker.complete_operation(
            operation_id,
            result={"total_files": result["total_files"]},
            message=f"Found {result['total_files']} files"
        )
        
        response = ScanResponse(**result)
        response.message = f"Operation ID: {operation_id}"
        return response
    
    except Exception as e:
        await tracker.fail_operation(operation_id, str(e), "Scan failed")
        logger.error(f"Scan failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/group", response_model=GroupResponse, tags=["Operations"])
async def group_files(request: GroupRequest, background_tasks: BackgroundTasks):
    """
    Group files by series.
    
    Args:
        request: Group request with file list and algorithm
        
    Returns:
        GroupResponse with grouped files and operation ID
    """
    tracker = get_tracker()
    operation_id = await tracker.create_operation(
        "group",
        metadata={"file_count": len(request.files), "algorithm": request.algorithm.value}
    )
    
    try:
        await tracker.start_operation(
            operation_id,
            f"Grouping {len(request.files)} files with {request.algorithm.value}"
        )
        logger.info(f"Grouping {len(request.files)} files (op: {operation_id})")
        
        service = get_service()
        
        await tracker.update_progress(operation_id, 30, "Analyzing files...")
        result = await service.group_files(
            files=request.files,
            algorithm=request.algorithm.value,
            threshold=request.threshold,
            preview=request.preview
        )
        
        await tracker.complete_operation(
            operation_id,
            result={"total_groups": result["total_groups"]},
            message=f"Created {result['total_groups']} groups"
        )
        
        response = GroupResponse(**result)
        response.message = f"Operation ID: {operation_id}"
        return response
    
    except Exception as e:
        await tracker.fail_operation(operation_id, str(e), "Grouping failed")
        logger.error(f"Grouping failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/convert", response_model=ConvertResponse, tags=["Operations"])
async def convert_files(request: ConvertRequest, background_tasks: BackgroundTasks):
    """
    Convert files to target format.
    
    Args:
        request: Convert request with file list and target format
        
    Returns:
        ConvertResponse with conversion results and operation ID
    """
    tracker = get_tracker()
    operation_id = await tracker.create_operation(
        "convert",
        metadata={
            "file_count": len(request.files),
            "target_format": request.target_format.value
        }
    )
    
    try:
        await tracker.start_operation(
            operation_id,
            f"Converting {len(request.files)} files to {request.target_format.value}"
        )
        logger.info(f"Converting {len(request.files)} files (op: {operation_id})")
        
        service = get_service()
        
        await tracker.update_progress(operation_id, 20, "Starting conversion...")
        result = await service.convert_files(
            files=request.files,
            target_format=request.target_format.value,
            output_dir=request.output_dir,
            preview=request.preview,
            overwrite=request.overwrite
        )
        
        await tracker.complete_operation(
            operation_id,
            result={"converted_files": result["converted_files"]},
            message=f"Converted {result['converted_files']} files"
        )
        
        response = ConvertResponse(**result)
        response.message = f"Operation ID: {operation_id}"
        return response
    
    except Exception as e:
        await tracker.fail_operation(operation_id, str(e), "Conversion failed")
        logger.error(f"Conversion failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/config", response_model=ConfigResponse, tags=["Configuration"])
async def get_config():
    """
    Get current configuration.
    
    Returns:
        ConfigResponse with current settings and profiles
    """
    try:
        logger.info("Retrieving configuration")
        service = get_service()
        
        result = await service.get_config()
        return ConfigResponse(**result)
    
    except Exception as e:
        logger.error(f"Config retrieval failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/config", response_model=ConfigResponse, tags=["Configuration"])
async def update_config(request: ConfigUpdateRequest):
    """
    Update configuration.
    
    Args:
        request: Configuration update request
        
    Returns:
        ConfigResponse with updated configuration
    """
    try:
        logger.info(f"Updating configuration (profile: {request.profile or 'default'})")
        service = get_service()
        
        await service.update_config(
            config_updates=request.config,
            profile=request.profile
        )
        
        # Return updated config
        result = await service.get_config()
        return ConfigResponse(**result)
    
    except Exception as e:
        logger.error(f"Config update failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status", response_model=StatusResponse, tags=["Operations"])
async def get_status():
    """
    Get status of all operations.
    
    Returns:
        StatusResponse with list of operation statuses
    """
    try:
        tracker = get_tracker()
        operations = await tracker.get_all_operations()
        
        operation_statuses = [
            OperationStatus(
                operation_id=op.operation_id,
                operation_type=OperationType(op.operation_type),
                status=op.state.value,
                progress=op.progress,
                started_at=op.started_at,
                completed_at=op.completed_at,
                message=op.message,
                result=op.result
            )
            for op in operations
        ]
        
        return StatusResponse(
            success=True,
            operations=operation_statuses
        )
    except Exception as e:
        logger.error(f"Status check failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{operation_id}", response_model=OperationStatus, tags=["Operations"])
async def get_operation_status(operation_id: str):
    """
    Get status of a specific operation.
    
    Args:
        operation_id: ID of the operation to check
        
    Returns:
        OperationStatus for the requested operation
    """
    tracker = get_tracker()
    operation = await tracker.get_operation(operation_id)
    
    if operation is None:
        raise HTTPException(status_code=404, detail="Operation not found")
    
    return OperationStatus(
        operation_id=operation.operation_id,
        operation_type=OperationType(operation.operation_type),
        status=operation.state.value,
        progress=operation.progress,
        started_at=operation.started_at,
        completed_at=operation.completed_at,
        message=operation.message,
        result=operation.result
    )


@router.post("/cancel/{operation_id}", tags=["Operations"])
async def cancel_operation(operation_id: str):
    """
    Cancel a pending or running operation.
    
    Args:
        operation_id: ID of the operation to cancel
        
    Returns:
        Success status
    """
    tracker = get_tracker()
    cancelled = await tracker.cancel_operation(operation_id)
    
    if not cancelled:
        raise HTTPException(
            status_code=400,
            detail="Operation cannot be cancelled (not found or already completed)"
        )
    
    return {
        'success': True,
        'message': f'Operation {operation_id} cancelled successfully'
    }


# Export router
__all__ = ['router']
