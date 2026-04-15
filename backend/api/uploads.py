"""
File upload endpoints for web interface.
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from typing import List
import logging
import shutil
from pathlib import Path
import aiofiles

from backend.config import settings
from backend.models.schemas import FileInfo, ErrorResponse
from backend.services.operation_tracker import get_tracker, OperationState

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/upload", tags=["Upload"])
async def upload_file(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None
) -> dict:
    """
    Upload a single file for processing.
    
    Args:
        file: File to upload
        
    Returns:
        Dictionary with upload status and file info
    """
    try:
        # Validate file type
        allowed_extensions = {'.cbz', '.cbr', '.pdf', '.epub', '.zip', '.rar'}
        file_ext = Path(file.filename).suffix.lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type: {file_ext}. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # Create upload directory if it doesn't exist
        settings.upload_dir.mkdir(parents=True, exist_ok=True)
        
        # Save file
        file_path = settings.upload_dir / file.filename
        
        # Handle duplicate filenames
        if file_path.exists():
            base = file_path.stem
            ext = file_path.suffix
            counter = 1
            while file_path.exists():
                file_path = settings.upload_dir / f"{base}_{counter}{ext}"
                counter += 1
        
        # Save uploaded file
        async with aiofiles.open(file_path, 'wb') as out_file:
            content = await file.read()
            await out_file.write(content)
        
        logger.info(f"Uploaded file: {file_path}")
        
        # Get file info
        stat = file_path.stat()
        
        return {
            'success': True,
            'message': 'File uploaded successfully',
            'file': {
                'path': str(file_path),
                'filename': file.filename,
                'size': stat.st_size,
                'format': file_ext[1:].upper()
            }
        }
    
    except Exception as e:
        logger.error(f"Upload failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload/multiple", tags=["Upload"])
async def upload_multiple_files(
    files: List[UploadFile] = File(...),
    background_tasks: BackgroundTasks = None
) -> dict:
    """
    Upload multiple files for batch processing.
    
    Args:
        files: List of files to upload
        
    Returns:
        Dictionary with upload status for all files
    """
    try:
        uploaded_files = []
        failed_files = []
        
        settings.upload_dir.mkdir(parents=True, exist_ok=True)
        
        for file in files:
            try:
                # Validate file type
                allowed_extensions = {'.cbz', '.cbr', '.pdf', '.epub', '.zip', '.rar'}
                file_ext = Path(file.filename).suffix.lower()
                
                if file_ext not in allowed_extensions:
                    failed_files.append({
                        'filename': file.filename,
                        'error': f'Unsupported file type: {file_ext}'
                    })
                    continue
                
                # Save file
                file_path = settings.upload_dir / file.filename
                
                # Handle duplicates
                if file_path.exists():
                    base = file_path.stem
                    ext = file_path.suffix
                    counter = 1
                    while file_path.exists():
                        file_path = settings.upload_dir / f"{base}_{counter}{ext}"
                        counter += 1
                
                # Save uploaded file
                async with aiofiles.open(file_path, 'wb') as out_file:
                    content = await file.read()
                    await out_file.write(content)
                
                stat = file_path.stat()
                uploaded_files.append({
                    'path': str(file_path),
                    'filename': file.filename,
                    'size': stat.st_size,
                    'format': file_ext[1:].upper()
                })
                
            except Exception as e:
                logger.error(f"Failed to upload {file.filename}: {e}")
                failed_files.append({
                    'filename': file.filename,
                    'error': str(e)
                })
        
        return {
            'success': len(failed_files) == 0,
            'uploaded_count': len(uploaded_files),
            'failed_count': len(failed_files),
            'uploaded_files': uploaded_files,
            'failed_files': failed_files
        }
    
    except Exception as e:
        logger.error(f"Multiple upload failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/upload/{filename}", tags=["Upload"])
async def delete_uploaded_file(filename: str) -> dict:
    """
    Delete an uploaded file.
    
    Args:
        filename: Name of file to delete
        
    Returns:
        Success status
    """
    try:
        file_path = settings.upload_dir / filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="File not found")
        
        # Security check: ensure file is in upload directory
        if not str(file_path.resolve()).startswith(str(settings.upload_dir.resolve())):
            raise HTTPException(status_code=403, detail="Access denied")
        
        file_path.unlink()
        logger.info(f"Deleted uploaded file: {file_path}")
        
        return {
            'success': True,
            'message': f'File {filename} deleted successfully'
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/upload/list", tags=["Upload"])
async def list_uploaded_files() -> dict:
    """
    List all uploaded files in the upload directory.
    
    Returns:
        List of uploaded files with metadata
    """
    try:
        if not settings.upload_dir.exists():
            return {
                'success': True,
                'files': [],
                'total_count': 0
            }
        
        files = []
        for file_path in settings.upload_dir.iterdir():
            if file_path.is_file():
                stat = file_path.stat()
                files.append({
                    'path': str(file_path),
                    'filename': file_path.name,
                    'size': stat.st_size,
                    'format': file_path.suffix[1:].upper() if file_path.suffix else 'UNKNOWN'
                })
        
        return {
            'success': True,
            'files': files,
            'total_count': len(files)
        }
    
    except Exception as e:
        logger.error(f"List failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
