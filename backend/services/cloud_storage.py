"""
Cloud storage integration service.
Supports Google Drive, Dropbox, and OneDrive.
"""
import os
import logging
from typing import Dict, List, Optional, Any
from pathlib import Path
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class CloudFile:
    """Represents a file in cloud storage."""
    id: str
    name: str
    size: int
    modified: datetime
    mime_type: str
    path: str
    provider: str
    is_folder: bool = False


@dataclass
class CloudAuth:
    """Cloud storage authentication info."""
    provider: str
    access_token: str
    refresh_token: Optional[str] = None
    expires_at: Optional[datetime] = None
    user_email: Optional[str] = None


class CloudStorageProvider(ABC):
    """Abstract base class for cloud storage providers."""
    
    def __init__(self, auth: CloudAuth):
        self.auth = auth
        self.provider_name = auth.provider
    
    @abstractmethod
    async def list_files(self, folder_id: Optional[str] = None) -> List[CloudFile]:
        """List files in a folder."""
        pass
    
    @abstractmethod
    async def upload_file(self, local_path: Path, remote_folder_id: Optional[str] = None) -> CloudFile:
        """Upload a file to cloud storage."""
        pass
    
    @abstractmethod
    async def download_file(self, file_id: str, local_path: Path) -> Path:
        """Download a file from cloud storage."""
        pass
    
    @abstractmethod
    async def delete_file(self, file_id: str) -> bool:
        """Delete a file from cloud storage."""
        pass
    
    @abstractmethod
    async def create_folder(self, name: str, parent_id: Optional[str] = None) -> CloudFile:
        """Create a folder in cloud storage."""
        pass
    
    @abstractmethod
    async def search_files(self, query: str) -> List[CloudFile]:
        """Search for files by name or content."""
        pass
    
    @abstractmethod
    async def get_file_info(self, file_id: str) -> CloudFile:
        """Get detailed information about a file."""
        pass
    
    @abstractmethod
    async def refresh_token(self) -> CloudAuth:
        """Refresh the access token."""
        pass


class GoogleDriveProvider(CloudStorageProvider):
    """Google Drive integration."""
    
    def __init__(self, auth: CloudAuth):
        super().__init__(auth)
        self.api_base = "https://www.googleapis.com/drive/v3"
    
    async def list_files(self, folder_id: Optional[str] = None) -> List[CloudFile]:
        """List files in Google Drive."""
        try:
            import httpx
            
            headers = {"Authorization": f"Bearer {self.auth.access_token}"}
            params = {
                "pageSize": 100,
                "fields": "files(id,name,size,modifiedTime,mimeType,parents)"
            }
            
            if folder_id:
                params["q"] = f"'{folder_id}' in parents"
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.api_base}/files",
                    headers=headers,
                    params=params
                )
                response.raise_for_status()
                data = response.json()
                
                files = []
                for item in data.get("files", []):
                    files.append(CloudFile(
                        id=item["id"],
                        name=item["name"],
                        size=int(item.get("size", 0)),
                        modified=datetime.fromisoformat(item["modifiedTime"].replace("Z", "+00:00")),
                        mime_type=item["mimeType"],
                        path=f"/{item['name']}",
                        provider="google_drive",
                        is_folder=item["mimeType"] == "application/vnd.google-apps.folder"
                    ))
                
                return files
        
        except Exception as e:
            logger.error(f"Failed to list Google Drive files: {e}")
            raise
    
    async def upload_file(self, local_path: Path, remote_folder_id: Optional[str] = None) -> CloudFile:
        """Upload file to Google Drive."""
        try:
            import httpx
            
            headers = {"Authorization": f"Bearer {self.auth.access_token}"}
            
            # Create file metadata
            metadata = {"name": local_path.name}
            if remote_folder_id:
                metadata["parents"] = [remote_folder_id]
            
            # Upload file
            with open(local_path, "rb") as f:
                files = {
                    "data": ("metadata", str(metadata), "application/json"),
                    "file": (local_path.name, f, "application/octet-stream")
                }
                
                async with httpx.AsyncClient(timeout=300.0) as client:
                    response = await client.post(
                        f"{self.api_base}/files?uploadType=multipart",
                        headers=headers,
                        files=files
                    )
                    response.raise_for_status()
                    data = response.json()
                    
                    return CloudFile(
                        id=data["id"],
                        name=data["name"],
                        size=local_path.stat().st_size,
                        modified=datetime.now(),
                        mime_type=data.get("mimeType", "application/octet-stream"),
                        path=f"/{data['name']}",
                        provider="google_drive"
                    )
        
        except Exception as e:
            logger.error(f"Failed to upload to Google Drive: {e}")
            raise
    
    async def download_file(self, file_id: str, local_path: Path) -> Path:
        """Download file from Google Drive."""
        try:
            import httpx
            
            headers = {"Authorization": f"Bearer {self.auth.access_token}"}
            
            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.get(
                    f"{self.api_base}/files/{file_id}?alt=media",
                    headers=headers
                )
                response.raise_for_status()
                
                local_path.parent.mkdir(parents=True, exist_ok=True)
                with open(local_path, "wb") as f:
                    f.write(response.content)
                
                return local_path
        
        except Exception as e:
            logger.error(f"Failed to download from Google Drive: {e}")
            raise
    
    async def delete_file(self, file_id: str) -> bool:
        """Delete file from Google Drive."""
        try:
            import httpx
            
            headers = {"Authorization": f"Bearer {self.auth.access_token}"}
            
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"{self.api_base}/files/{file_id}",
                    headers=headers
                )
                response.raise_for_status()
                return True
        
        except Exception as e:
            logger.error(f"Failed to delete from Google Drive: {e}")
            return False
    
    async def create_folder(self, name: str, parent_id: Optional[str] = None) -> CloudFile:
        """Create folder in Google Drive."""
        try:
            import httpx
            
            headers = {
                "Authorization": f"Bearer {self.auth.access_token}",
                "Content-Type": "application/json"
            }
            
            metadata = {
                "name": name,
                "mimeType": "application/vnd.google-apps.folder"
            }
            if parent_id:
                metadata["parents"] = [parent_id]
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.api_base}/files",
                    headers=headers,
                    json=metadata
                )
                response.raise_for_status()
                data = response.json()
                
                return CloudFile(
                    id=data["id"],
                    name=data["name"],
                    size=0,
                    modified=datetime.now(),
                    mime_type=data["mimeType"],
                    path=f"/{data['name']}",
                    provider="google_drive",
                    is_folder=True
                )
        
        except Exception as e:
            logger.error(f"Failed to create Google Drive folder: {e}")
            raise
    
    async def search_files(self, query: str) -> List[CloudFile]:
        """Search files in Google Drive."""
        try:
            import httpx
            
            headers = {"Authorization": f"Bearer {self.auth.access_token}"}
            params = {
                "q": f"name contains '{query}'",
                "pageSize": 100,
                "fields": "files(id,name,size,modifiedTime,mimeType)"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.api_base}/files",
                    headers=headers,
                    params=params
                )
                response.raise_for_status()
                data = response.json()
                
                files = []
                for item in data.get("files", []):
                    files.append(CloudFile(
                        id=item["id"],
                        name=item["name"],
                        size=int(item.get("size", 0)),
                        modified=datetime.fromisoformat(item["modifiedTime"].replace("Z", "+00:00")),
                        mime_type=item["mimeType"],
                        path=f"/{item['name']}",
                        provider="google_drive"
                    ))
                
                return files
        
        except Exception as e:
            logger.error(f"Failed to search Google Drive: {e}")
            raise
    
    async def get_file_info(self, file_id: str) -> CloudFile:
        """Get file info from Google Drive."""
        try:
            import httpx
            
            headers = {"Authorization": f"Bearer {self.auth.access_token}"}
            params = {"fields": "id,name,size,modifiedTime,mimeType,parents"}
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.api_base}/files/{file_id}",
                    headers=headers,
                    params=params
                )
                response.raise_for_status()
                item = response.json()
                
                return CloudFile(
                    id=item["id"],
                    name=item["name"],
                    size=int(item.get("size", 0)),
                    modified=datetime.fromisoformat(item["modifiedTime"].replace("Z", "+00:00")),
                    mime_type=item["mimeType"],
                    path=f"/{item['name']}",
                    provider="google_drive",
                    is_folder=item["mimeType"] == "application/vnd.google-apps.folder"
                )
        
        except Exception as e:
            logger.error(f"Failed to get Google Drive file info: {e}")
            raise
    
    async def refresh_token(self) -> CloudAuth:
        """Refresh Google Drive access token."""
        # Implementation would use OAuth2 refresh token flow
        # This is a placeholder - actual implementation needs OAuth2 client
        logger.warning("Token refresh not implemented for Google Drive")
        return self.auth


class DropboxProvider(CloudStorageProvider):
    """Dropbox integration."""
    
    def __init__(self, auth: CloudAuth):
        super().__init__(auth)
        self.api_base = "https://api.dropboxapi.com/2"
    
    async def list_files(self, folder_id: Optional[str] = None) -> List[CloudFile]:
        """List files in Dropbox."""
        try:
            import httpx
            
            headers = {
                "Authorization": f"Bearer {self.auth.access_token}",
                "Content-Type": "application/json"
            }
            
            payload = {"path": folder_id or ""}
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.api_base}/files/list_folder",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
                
                files = []
                for item in data.get("entries", []):
                    files.append(CloudFile(
                        id=item["id"],
                        name=item["name"],
                        size=item.get("size", 0),
                        modified=datetime.fromisoformat(item.get("client_modified", item.get("server_modified", datetime.now().isoformat())).replace("Z", "+00:00")),
                        mime_type="application/octet-stream",
                        path=item["path_display"],
                        provider="dropbox",
                        is_folder=item[".tag"] == "folder"
                    ))
                
                return files
        
        except Exception as e:
            logger.error(f"Failed to list Dropbox files: {e}")
            raise
    
    async def upload_file(self, local_path: Path, remote_folder_id: Optional[str] = None) -> CloudFile:
        """Upload file to Dropbox."""
        try:
            import httpx
            
            remote_path = f"{remote_folder_id or ''}/{local_path.name}"
            
            headers = {
                "Authorization": f"Bearer {self.auth.access_token}",
                "Content-Type": "application/octet-stream",
                "Dropbox-API-Arg": str({
                    "path": remote_path,
                    "mode": "add",
                    "autorename": True
                })
            }
            
            with open(local_path, "rb") as f:
                async with httpx.AsyncClient(timeout=300.0) as client:
                    response = await client.post(
                        "https://content.dropboxapi.com/2/files/upload",
                        headers=headers,
                        content=f.read()
                    )
                    response.raise_for_status()
                    data = response.json()
                    
                    return CloudFile(
                        id=data["id"],
                        name=data["name"],
                        size=data["size"],
                        modified=datetime.fromisoformat(data["server_modified"].replace("Z", "+00:00")),
                        mime_type="application/octet-stream",
                        path=data["path_display"],
                        provider="dropbox"
                    )
        
        except Exception as e:
            logger.error(f"Failed to upload to Dropbox: {e}")
            raise
    
    async def download_file(self, file_id: str, local_path: Path) -> Path:
        """Download file from Dropbox."""
        try:
            import httpx
            
            headers = {
                "Authorization": f"Bearer {self.auth.access_token}",
                "Dropbox-API-Arg": str({"path": file_id})
            }
            
            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.post(
                    "https://content.dropboxapi.com/2/files/download",
                    headers=headers
                )
                response.raise_for_status()
                
                local_path.parent.mkdir(parents=True, exist_ok=True)
                with open(local_path, "wb") as f:
                    f.write(response.content)
                
                return local_path
        
        except Exception as e:
            logger.error(f"Failed to download from Dropbox: {e}")
            raise
    
    async def delete_file(self, file_id: str) -> bool:
        """Delete file from Dropbox."""
        try:
            import httpx
            
            headers = {
                "Authorization": f"Bearer {self.auth.access_token}",
                "Content-Type": "application/json"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.api_base}/files/delete_v2",
                    headers=headers,
                    json={"path": file_id}
                )
                response.raise_for_status()
                return True
        
        except Exception as e:
            logger.error(f"Failed to delete from Dropbox: {e}")
            return False
    
    async def create_folder(self, name: str, parent_id: Optional[str] = None) -> CloudFile:
        """Create folder in Dropbox."""
        try:
            import httpx
            
            folder_path = f"{parent_id or ''}/{name}"
            
            headers = {
                "Authorization": f"Bearer {self.auth.access_token}",
                "Content-Type": "application/json"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.api_base}/files/create_folder_v2",
                    headers=headers,
                    json={"path": folder_path}
                )
                response.raise_for_status()
                data = response.json()["metadata"]
                
                return CloudFile(
                    id=data["id"],
                    name=data["name"],
                    size=0,
                    modified=datetime.now(),
                    mime_type="application/vnd.dropbox.folder",
                    path=data["path_display"],
                    provider="dropbox",
                    is_folder=True
                )
        
        except Exception as e:
            logger.error(f"Failed to create Dropbox folder: {e}")
            raise
    
    async def search_files(self, query: str) -> List[CloudFile]:
        """Search files in Dropbox."""
        try:
            import httpx
            
            headers = {
                "Authorization": f"Bearer {self.auth.access_token}",
                "Content-Type": "application/json"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.api_base}/files/search_v2",
                    headers=headers,
                    json={"query": query}
                )
                response.raise_for_status()
                data = response.json()
                
                files = []
                for match in data.get("matches", []):
                    item = match["metadata"]["metadata"]
                    files.append(CloudFile(
                        id=item["id"],
                        name=item["name"],
                        size=item.get("size", 0),
                        modified=datetime.fromisoformat(item.get("server_modified", datetime.now().isoformat()).replace("Z", "+00:00")),
                        mime_type="application/octet-stream",
                        path=item["path_display"],
                        provider="dropbox"
                    ))
                
                return files
        
        except Exception as e:
            logger.error(f"Failed to search Dropbox: {e}")
            raise
    
    async def get_file_info(self, file_id: str) -> CloudFile:
        """Get file info from Dropbox."""
        try:
            import httpx
            
            headers = {
                "Authorization": f"Bearer {self.auth.access_token}",
                "Content-Type": "application/json"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.api_base}/files/get_metadata",
                    headers=headers,
                    json={"path": file_id}
                )
                response.raise_for_status()
                item = response.json()
                
                return CloudFile(
                    id=item["id"],
                    name=item["name"],
                    size=item.get("size", 0),
                    modified=datetime.fromisoformat(item.get("server_modified", datetime.now().isoformat()).replace("Z", "+00:00")),
                    mime_type="application/octet-stream",
                    path=item["path_display"],
                    provider="dropbox",
                    is_folder=item[".tag"] == "folder"
                )
        
        except Exception as e:
            logger.error(f"Failed to get Dropbox file info: {e}")
            raise
    
    async def refresh_token(self) -> CloudAuth:
        """Refresh Dropbox access token."""
        logger.warning("Token refresh not implemented for Dropbox")
        return self.auth


class OneDriveProvider(CloudStorageProvider):
    """OneDrive integration using Microsoft Graph API."""
    
    def __init__(self, auth: CloudAuth):
        super().__init__(auth)
        self.api_base = "https://graph.microsoft.com/v1.0"
    
    async def list_files(self, folder_id: Optional[str] = None) -> List[CloudFile]:
        """List files in OneDrive."""
        try:
            import httpx
            
            headers = {"Authorization": f"Bearer {self.auth.access_token}"}
            
            endpoint = f"{self.api_base}/me/drive/items/{folder_id}/children" if folder_id else f"{self.api_base}/me/drive/root/children"
            
            async with httpx.AsyncClient() as client:
                response = await client.get(endpoint, headers=headers)
                response.raise_for_status()
                data = response.json()
                
                files = []
                for item in data.get("value", []):
                    files.append(CloudFile(
                        id=item["id"],
                        name=item["name"],
                        size=item.get("size", 0),
                        modified=datetime.fromisoformat(item["lastModifiedDateTime"].replace("Z", "+00:00")),
                        mime_type=item.get("file", {}).get("mimeType", "application/octet-stream"),
                        path=item.get("parentReference", {}).get("path", "/") + "/" + item["name"],
                        provider="onedrive",
                        is_folder="folder" in item
                    ))
                
                return files
        
        except Exception as e:
            logger.error(f"Failed to list OneDrive files: {e}")
            raise
    
    async def upload_file(self, local_path: Path, remote_folder_id: Optional[str] = None) -> CloudFile:
        """Upload file to OneDrive."""
        try:
            import httpx
            
            headers = {
                "Authorization": f"Bearer {self.auth.access_token}",
                "Content-Type": "application/octet-stream"
            }
            
            endpoint = f"{self.api_base}/me/drive/items/{remote_folder_id}:/{local_path.name}:/content" if remote_folder_id else f"{self.api_base}/me/drive/root:/{local_path.name}:/content"
            
            with open(local_path, "rb") as f:
                async with httpx.AsyncClient(timeout=300.0) as client:
                    response = await client.put(
                        endpoint,
                        headers=headers,
                        content=f.read()
                    )
                    response.raise_for_status()
                    data = response.json()
                    
                    return CloudFile(
                        id=data["id"],
                        name=data["name"],
                        size=data["size"],
                        modified=datetime.fromisoformat(data["lastModifiedDateTime"].replace("Z", "+00:00")),
                        mime_type=data.get("file", {}).get("mimeType", "application/octet-stream"),
                        path=data.get("parentReference", {}).get("path", "/") + "/" + data["name"],
                        provider="onedrive"
                    )
        
        except Exception as e:
            logger.error(f"Failed to upload to OneDrive: {e}")
            raise
    
    async def download_file(self, file_id: str, local_path: Path) -> Path:
        """Download file from OneDrive."""
        try:
            import httpx
            
            headers = {"Authorization": f"Bearer {self.auth.access_token}"}
            
            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.get(
                    f"{self.api_base}/me/drive/items/{file_id}/content",
                    headers=headers
                )
                response.raise_for_status()
                
                local_path.parent.mkdir(parents=True, exist_ok=True)
                with open(local_path, "wb") as f:
                    f.write(response.content)
                
                return local_path
        
        except Exception as e:
            logger.error(f"Failed to download from OneDrive: {e}")
            raise
    
    async def delete_file(self, file_id: str) -> bool:
        """Delete file from OneDrive."""
        try:
            import httpx
            
            headers = {"Authorization": f"Bearer {self.auth.access_token}"}
            
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"{self.api_base}/me/drive/items/{file_id}",
                    headers=headers
                )
                response.raise_for_status()
                return True
        
        except Exception as e:
            logger.error(f"Failed to delete from OneDrive: {e}")
            return False
    
    async def create_folder(self, name: str, parent_id: Optional[str] = None) -> CloudFile:
        """Create folder in OneDrive."""
        try:
            import httpx
            
            headers = {
                "Authorization": f"Bearer {self.auth.access_token}",
                "Content-Type": "application/json"
            }
            
            endpoint = f"{self.api_base}/me/drive/items/{parent_id}/children" if parent_id else f"{self.api_base}/me/drive/root/children"
            
            payload = {
                "name": name,
                "folder": {},
                "@microsoft.graph.conflictBehavior": "rename"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    endpoint,
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
                
                return CloudFile(
                    id=data["id"],
                    name=data["name"],
                    size=0,
                    modified=datetime.fromisoformat(data["lastModifiedDateTime"].replace("Z", "+00:00")),
                    mime_type="application/vnd.onedrive.folder",
                    path=data.get("parentReference", {}).get("path", "/") + "/" + data["name"],
                    provider="onedrive",
                    is_folder=True
                )
        
        except Exception as e:
            logger.error(f"Failed to create OneDrive folder: {e}")
            raise
    
    async def search_files(self, query: str) -> List[CloudFile]:
        """Search files in OneDrive."""
        try:
            import httpx
            
            headers = {"Authorization": f"Bearer {self.auth.access_token}"}
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.api_base}/me/drive/root/search(q='{query}')",
                    headers=headers
                )
                response.raise_for_status()
                data = response.json()
                
                files = []
                for item in data.get("value", []):
                    files.append(CloudFile(
                        id=item["id"],
                        name=item["name"],
                        size=item.get("size", 0),
                        modified=datetime.fromisoformat(item["lastModifiedDateTime"].replace("Z", "+00:00")),
                        mime_type=item.get("file", {}).get("mimeType", "application/octet-stream"),
                        path=item.get("parentReference", {}).get("path", "/") + "/" + item["name"],
                        provider="onedrive"
                    ))
                
                return files
        
        except Exception as e:
            logger.error(f"Failed to search OneDrive: {e}")
            raise
    
    async def get_file_info(self, file_id: str) -> CloudFile:
        """Get file info from OneDrive."""
        try:
            import httpx
            
            headers = {"Authorization": f"Bearer {self.auth.access_token}"}
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.api_base}/me/drive/items/{file_id}",
                    headers=headers
                )
                response.raise_for_status()
                item = response.json()
                
                return CloudFile(
                    id=item["id"],
                    name=item["name"],
                    size=item.get("size", 0),
                    modified=datetime.fromisoformat(item["lastModifiedDateTime"].replace("Z", "+00:00")),
                    mime_type=item.get("file", {}).get("mimeType", "application/octet-stream"),
                    path=item.get("parentReference", {}).get("path", "/") + "/" + item["name"],
                    provider="onedrive",
                    is_folder="folder" in item
                )
        
        except Exception as e:
            logger.error(f"Failed to get OneDrive file info: {e}")
            raise
    
    async def refresh_token(self) -> CloudAuth:
        """Refresh OneDrive access token."""
        logger.warning("Token refresh not implemented for OneDrive")
        return self.auth


class CloudStorageService:
    """Main service for cloud storage operations."""
    
    def __init__(self):
        self.providers: Dict[str, CloudStorageProvider] = {}
    
    def add_provider(self, auth: CloudAuth) -> None:
        """Add a cloud storage provider."""
        provider_class = {
            "google_drive": GoogleDriveProvider,
            "dropbox": DropboxProvider,
            "onedrive": OneDriveProvider
        }.get(auth.provider)
        
        if not provider_class:
            raise ValueError(f"Unknown provider: {auth.provider}")
        
        self.providers[auth.provider] = provider_class(auth)
        logger.info(f"Added {auth.provider} provider")
    
    def get_provider(self, provider_name: str) -> CloudStorageProvider:
        """Get a provider by name."""
        if provider_name not in self.providers:
            raise ValueError(f"Provider not configured: {provider_name}")
        return self.providers[provider_name]
    
    async def list_all_files(self) -> Dict[str, List[CloudFile]]:
        """List files from all providers."""
        result = {}
        for name, provider in self.providers.items():
            try:
                result[name] = await provider.list_files()
            except Exception as e:
                logger.error(f"Failed to list files from {name}: {e}")
                result[name] = []
        return result
    
    async def sync_to_cloud(self, local_path: Path, provider_name: str, remote_folder: Optional[str] = None) -> CloudFile:
        """Upload a file to cloud storage."""
        provider = self.get_provider(provider_name)
        return await provider.upload_file(local_path, remote_folder)
    
    async def sync_from_cloud(self, file_id: str, provider_name: str, local_path: Path) -> Path:
        """Download a file from cloud storage."""
        provider = self.get_provider(provider_name)
        return await provider.download_file(file_id, local_path)


# Singleton instance
_cloud_service: Optional[CloudStorageService] = None


def get_cloud_service() -> CloudStorageService:
    """Get the global cloud storage service."""
    global _cloud_service
    if _cloud_service is None:
        _cloud_service = CloudStorageService()
    return _cloud_service
