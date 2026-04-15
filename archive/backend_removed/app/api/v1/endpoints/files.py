"""File operation endpoints - upload, scan, browse."""

from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from fastapi.responses import FileResponse
from typing import List, Optional
from pathlib import Path
import logging
import shutil
import tempfile
from datetime import datetime

from app.models import ScanResponse, FileInfo

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/upload")
async def upload_files(
    files: List[UploadFile] = File(...),
    destination: Optional[str] = None
):
    """
    Upload files to server.
    
    Args:
        files: List of files to upload
        destination: Optional destination directory
    
    Returns:
        dict: Upload status and file information
    """
    if not destination:
        destination = tempfile.gettempdir()
    
    dest_path = Path(destination)
    if not dest_path.exists():
        dest_path.mkdir(parents=True, exist_ok=True)
    
    uploaded_files = []
    
    for upload_file in files:
        try:
            file_path = dest_path / upload_file.filename
            
            # Save file
            with file_path.open("wb") as buffer:
                shutil.copyfileobj(upload_file.file, buffer)
            
            uploaded_files.append({
                "filename": upload_file.filename,
                "path": str(file_path),
                "size": file_path.stat().st_size,
                "content_type": upload_file.content_type
            })
            
            logger.info(f"Uploaded file: {upload_file.filename} -> {file_path}")
            
        except Exception as e:
            logger.error(f"Error uploading {upload_file.filename}: {e}")
            raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
    
    return {
        "status": "success",
        "uploaded_count": len(uploaded_files),
        "files": uploaded_files
    }


@router.get("/scan", response_model=ScanResponse)
async def scan_directory(
    path: str = Query(..., description="Directory path to scan"),
    recursive: bool = Query(True, description="Scan subdirectories"),
    file_types: Optional[str] = Query(None, description="Comma-separated file extensions (e.g., .cbz,.pdf)")
):
    """
    Scan directory for comic/ebook files.
    
    Args:
        path: Directory path to scan
        recursive: Whether to scan subdirectories
        file_types: Optional file type filter
    
    Returns:
        ScanResponse: List of files found with metadata
    """
    scan_path = Path(path)
    
    if not scan_path.exists():
        raise HTTPException(status_code=404, detail=f"Directory not found: {path}")
    
    if not scan_path.is_dir():
        raise HTTPException(status_code=400, detail=f"Path is not a directory: {path}")
    
    # Default comic/ebook extensions
    if file_types:
        extensions = [ext.strip() for ext in file_types.split(',')]
    else:
        extensions = ['.cbz', '.cbr', '.pdf', '.epub', '.mobi', '.azw3', '.cb7', '.cbt']
    
    files = []
    
    try:
        if recursive:
            pattern = '**/*'
        else:
            pattern = '*'
        
        for file_path in scan_path.glob(pattern):
            if file_path.is_file() and file_path.suffix.lower() in extensions:
                try:
                    stat = file_path.stat()
                    files.append(FileInfo(
                        filename=file_path.name,
                        path=str(file_path),
                        size=stat.st_size,
                        modified=datetime.fromtimestamp(stat.st_mtime),
                        extension=file_path.suffix.lower()
                    ))
                except Exception as e:
                    logger.warning(f"Error reading file {file_path}: {e}")
                    continue
        
        logger.info(f"Scanned {path}: found {len(files)} files")
        
        return ScanResponse(
            path=str(scan_path),
            file_count=len(files),
            files=files
        )
        
    except Exception as e:
        logger.error(f"Error scanning directory {path}: {e}")
        raise HTTPException(status_code=500, detail=f"Scan failed: {str(e)}")


@router.get("/browse")
async def browse_directory(
    path: str = Query(".", description="Directory path to browse"),
    show_hidden: bool = Query(False, description="Show hidden files/directories")
):
    """
    Browse directory tree structure.
    
    Args:
        path: Directory path to browse
        show_hidden: Whether to show hidden files
    
    Returns:
        dict: Directory tree structure
    """
    browse_path = Path(path).resolve()
    
    if not browse_path.exists():
        raise HTTPException(status_code=404, detail=f"Path not found: {path}")
    
    try:
        items = []
        
        for item in browse_path.iterdir():
            # Skip hidden files if requested
            if not show_hidden and item.name.startswith('.'):
                continue
            
            try:
                stat = item.stat()
                items.append({
                    "name": item.name,
                    "path": str(item),
                    "type": "directory" if item.is_dir() else "file",
                    "size": stat.st_size if item.is_file() else None,
                    "modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
                })
            except Exception as e:
                logger.warning(f"Error reading item {item}: {e}")
                continue
        
        # Sort: directories first, then files, alphabetically
        items.sort(key=lambda x: (x["type"] != "directory", x["name"].lower()))
        
        return {
            "path": str(browse_path),
            "parent": str(browse_path.parent) if browse_path.parent != browse_path else None,
            "items": items,
            "total": len(items)
        }
        
    except Exception as e:
        logger.error(f"Error browsing directory {path}: {e}")
        raise HTTPException(status_code=500, detail=f"Browse failed: {str(e)}")


@router.get("/info")
async def get_file_info(
    path: str = Query(..., description="File path")
):
    """
    Get detailed information about a file.
    
    Args:
        path: File path
    
    Returns:
        dict: File metadata and information
    """
    file_path = Path(path)
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"File not found: {path}")
    
    if not file_path.is_file():
        raise HTTPException(status_code=400, detail=f"Path is not a file: {path}")
    
    try:
        stat = file_path.stat()
        
        # Try to extract metadata using comic_sorter (if available)
        metadata = {}
        try:
            # TODO: Integrate with MetadataExtractor from comic_sorter.py
            pass
        except Exception as e:
            logger.warning(f"Could not extract metadata: {e}")
        
        return {
            "filename": file_path.name,
            "path": str(file_path),
            "size": stat.st_size,
            "size_human": _human_readable_size(stat.st_size),
            "extension": file_path.suffix.lower(),
            "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "accessed": datetime.fromtimestamp(stat.st_atime).isoformat(),
            "metadata": metadata
        }
        
    except Exception as e:
        logger.error(f"Error getting file info for {path}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get file info: {str(e)}")


@router.delete("/delete")
async def delete_files(
    paths: List[str] = Query(..., description="File paths to delete")
):
    """
    Delete files.
    
    Args:
        paths: List of file paths to delete
    
    Returns:
        dict: Deletion status
    """
    deleted = []
    failed = []
    
    for path_str in paths:
        file_path = Path(path_str)
        
        try:
            if not file_path.exists():
                failed.append({"path": path_str, "error": "File not found"})
                continue
            
            if file_path.is_file():
                file_path.unlink()
                deleted.append(path_str)
                logger.info(f"Deleted file: {path_str}")
            else:
                failed.append({"path": path_str, "error": "Not a file"})
                
        except Exception as e:
            logger.error(f"Error deleting {path_str}: {e}")
            failed.append({"path": path_str, "error": str(e)})
    
    return {
        "status": "completed",
        "deleted_count": len(deleted),
        "failed_count": len(failed),
        "deleted": deleted,
        "failed": failed
    }


def _human_readable_size(size: int) -> str:
    """Convert bytes to human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} PB"
