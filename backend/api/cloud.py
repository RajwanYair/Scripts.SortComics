"""
Cloud storage API endpoints.
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from pathlib import Path
import logging

from backend.services.cloud_storage import (
    get_cloud_service,
    CloudAuth,
    CloudFile
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/cloud", tags=["cloud"])


class AddProviderRequest(BaseModel):
    """Request to add a cloud provider."""
    provider: str
    access_token: str
    refresh_token: Optional[str] = None
    user_email: Optional[str] = None


class ListFilesRequest(BaseModel):
    """Request to list files."""
    provider: str
    folder_id: Optional[str] = None


class UploadRequest(BaseModel):
    """Request to upload a file."""
    provider: str
    local_path: str
    remote_folder_id: Optional[str] = None


class DownloadRequest(BaseModel):
    """Request to download a file."""
    provider: str
    file_id: str
    local_path: str


class DeleteRequest(BaseModel):
    """Request to delete a file."""
    provider: str
    file_id: str


class CreateFolderRequest(BaseModel):
    """Request to create a folder."""
    provider: str
    name: str
    parent_id: Optional[str] = None


class SearchRequest(BaseModel):
    """Request to search files."""
    provider: str
    query: str


@router.post("/providers")
async def add_provider(request: AddProviderRequest):
    """
    Add a cloud storage provider.
    
    Supported providers: google_drive, dropbox, onedrive
    """
    try:
        auth = CloudAuth(
            provider=request.provider,
            access_token=request.access_token,
            refresh_token=request.refresh_token,
            user_email=request.user_email
        )
        
        service = get_cloud_service()
        service.add_provider(auth)
        
        return {
            "success": True,
            "provider": request.provider,
            "message": f"Successfully added {request.provider} provider"
        }
    
    except Exception as e:
        logger.error(f"Failed to add provider: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/providers")
async def list_providers():
    """List all configured cloud providers."""
    service = get_cloud_service()
    return {
        "providers": list(service.providers.keys())
    }


@router.post("/files/list")
async def list_files(request: ListFilesRequest) -> Dict[str, Any]:
    """List files from a cloud provider."""
    try:
        service = get_cloud_service()
        provider = service.get_provider(request.provider)
        files = await provider.list_files(request.folder_id)
        
        return {
            "provider": request.provider,
            "folder_id": request.folder_id,
            "files": [
                {
                    "id": f.id,
                    "name": f.name,
                    "size": f.size,
                    "modified": f.modified.isoformat(),
                    "mime_type": f.mime_type,
                    "path": f.path,
                    "is_folder": f.is_folder
                }
                for f in files
            ],
            "total": len(files)
        }
    
    except Exception as e:
        logger.error(f"Failed to list files: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/files/all")
async def list_all_files() -> Dict[str, Any]:
    """List files from all configured providers."""
    try:
        service = get_cloud_service()
        all_files = await service.list_all_files()
        
        result = {}
        for provider, files in all_files.items():
            result[provider] = [
                {
                    "id": f.id,
                    "name": f.name,
                    "size": f.size,
                    "modified": f.modified.isoformat(),
                    "mime_type": f.mime_type,
                    "path": f.path,
                    "is_folder": f.is_folder
                }
                for f in files
            ]
        
        return {"providers": result}
    
    except Exception as e:
        logger.error(f"Failed to list all files: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/files/upload")
async def upload_file(request: UploadRequest):
    """Upload a file to cloud storage."""
    try:
        local_path = Path(request.local_path)
        if not local_path.exists():
            raise HTTPException(status_code=404, detail="Local file not found")
        
        service = get_cloud_service()
        cloud_file = await service.sync_to_cloud(
            local_path,
            request.provider,
            request.remote_folder_id
        )
        
        return {
            "success": True,
            "file": {
                "id": cloud_file.id,
                "name": cloud_file.name,
                "size": cloud_file.size,
                "provider": cloud_file.provider,
                "path": cloud_file.path
            }
        }
    
    except Exception as e:
        logger.error(f"Failed to upload file: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/files/download")
async def download_file(request: DownloadRequest):
    """Download a file from cloud storage."""
    try:
        local_path = Path(request.local_path)
        
        service = get_cloud_service()
        result_path = await service.sync_from_cloud(
            request.file_id,
            request.provider,
            local_path
        )
        
        return {
            "success": True,
            "local_path": str(result_path),
            "size": result_path.stat().st_size
        }
    
    except Exception as e:
        logger.error(f"Failed to download file: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/files/delete")
async def delete_file(request: DeleteRequest):
    """Delete a file from cloud storage."""
    try:
        service = get_cloud_service()
        provider = service.get_provider(request.provider)
        success = await provider.delete_file(request.file_id)
        
        if not success:
            raise HTTPException(status_code=400, detail="Failed to delete file")
        
        return {
            "success": True,
            "message": "File deleted successfully"
        }
    
    except Exception as e:
        logger.error(f"Failed to delete file: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/folders/create")
async def create_folder(request: CreateFolderRequest):
    """Create a folder in cloud storage."""
    try:
        service = get_cloud_service()
        provider = service.get_provider(request.provider)
        folder = await provider.create_folder(request.name, request.parent_id)
        
        return {
            "success": True,
            "folder": {
                "id": folder.id,
                "name": folder.name,
                "path": folder.path,
                "provider": folder.provider
            }
        }
    
    except Exception as e:
        logger.error(f"Failed to create folder: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/files/search")
async def search_files(request: SearchRequest):
    """Search for files in cloud storage."""
    try:
        service = get_cloud_service()
        provider = service.get_provider(request.provider)
        files = await provider.search_files(request.query)
        
        return {
            "provider": request.provider,
            "query": request.query,
            "files": [
                {
                    "id": f.id,
                    "name": f.name,
                    "size": f.size,
                    "modified": f.modified.isoformat(),
                    "mime_type": f.mime_type,
                    "path": f.path,
                    "is_folder": f.is_folder
                }
                for f in files
            ],
            "total": len(files)
        }
    
    except Exception as e:
        logger.error(f"Failed to search files: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/files/{provider}/{file_id}")
async def get_file_info(provider: str, file_id: str):
    """Get information about a specific file."""
    try:
        service = get_cloud_service()
        provider_obj = service.get_provider(provider)
        file_info = await provider_obj.get_file_info(file_id)
        
        return {
            "id": file_info.id,
            "name": file_info.name,
            "size": file_info.size,
            "modified": file_info.modified.isoformat(),
            "mime_type": file_info.mime_type,
            "path": file_info.path,
            "provider": file_info.provider,
            "is_folder": file_info.is_folder
        }
    
    except Exception as e:
        logger.error(f"Failed to get file info: {e}")
        raise HTTPException(status_code=404, detail=str(e))
