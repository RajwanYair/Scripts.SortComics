"""
Cloud storage integration for Google Drive, Dropbox, and OneDrive.

Provides unified API for uploading, downloading, and syncing comic files
with popular cloud storage providers using OAuth authentication.
"""

import asyncio
import logging
import mimetypes
from dataclasses import dataclass
from pathlib import Path
from typing import AsyncIterator, Dict, List, Optional, Protocol
from abc import ABC, abstractmethod
from datetime import datetime

# Lazy imports for cloud SDKs
try:
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload
except ImportError:
    Credentials = None
    build = None
    MediaFileUpload = None
    MediaIoBaseDownload = None

try:
    import dropbox
    from dropbox.files import WriteMode
except ImportError:
    dropbox = None
    WriteMode = None

try:
    from msal import ConfidentialClientApplication
    import requests
except ImportError:
    ConfidentialClientApplication = None
    requests = None


@dataclass
class CloudFile:
    """Cloud file metadata."""
    id: str
    name: str
    path: str
    size: int
    modified: datetime
    mimetype: str
    provider: str  # 'google_drive', 'dropbox', 'onedrive'
    
    def is_comic(self) -> bool:
        """Check if file is a comic format."""
        comic_extensions = {'.cbz', '.cbr', '.cb7', '.pdf', '.epub'}
        return Path(self.name).suffix.lower() in comic_extensions


class CloudStorageProvider(Protocol):
    """Protocol for cloud storage providers."""
    
    async def authenticate(self) -> bool:
        """Authenticate with cloud provider."""
        ...
    
    async def list_files(self, folder_path: str = '/') -> AsyncIterator[CloudFile]:
        """List files in folder."""
        ...
    
    async def upload_file(self, local_path: Path, remote_path: str) -> CloudFile:
        """Upload file to cloud."""
        ...
    
    async def download_file(self, remote_path: str, local_path: Path) -> Path:
        """Download file from cloud."""
        ...
    
    async def delete_file(self, remote_path: str) -> bool:
        """Delete file from cloud."""
        ...


class GoogleDriveProvider:
    """Google Drive storage provider."""
    
    def __init__(
        self,
        credentials_file: Path,
        token_file: Optional[Path] = None,
        folder_id: Optional[str] = None
    ):
        """Initialize Google Drive provider.
        
        Args:
            credentials_file: Path to OAuth credentials JSON
            token_file: Path to store/load access token
            folder_id: Default folder ID (optional)
        
        Raises:
            ImportError: If google-api-python-client not installed
        """
        if Credentials is None or build is None:
            raise ImportError(
                "Google Drive API required: "
                "pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib"
            )
        
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.folder_id = folder_id
        self._service = None
        self._authenticated = False
    
    async def authenticate(self) -> bool:
        """Authenticate with Google Drive using OAuth2.
        
        Returns:
            True if authentication successful
        """
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        
        SCOPES = ['https://www.googleapis.com/auth/drive']
        
        creds = None
        
        # Load existing token
        if self.token_file and self.token_file.exists():
            creds = Credentials.from_authorized_user_file(str(self.token_file), SCOPES)
        
        # Refresh or get new token
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(self.credentials_file),
                    SCOPES
                )
                creds = await asyncio.get_event_loop().run_in_executor(
                    None,
                    flow.run_local_server,
                    {'port': 0}
                )
            
            # Save token
            if self.token_file:
                self.token_file.parent.mkdir(parents=True, exist_ok=True)
                with open(self.token_file, 'w') as f:
                    f.write(creds.to_json())
        
        self._service = build('drive', 'v3', credentials=creds)
        self._authenticated = True
        
        logging.info("Google Drive authentication successful")
        return True
    
    async def list_files(self, folder_path: str = '/') -> AsyncIterator[CloudFile]:
        """List files in Google Drive folder.
        
        Args:
            folder_path: Folder path or ID
        
        Yields:
            CloudFile objects
        """
        if not self._authenticated:
            await self.authenticate()
        
        # Build query
        folder_id = self.folder_id if folder_path == '/' else folder_path
        query = f"'{folder_id}' in parents" if folder_id else None
        
        # List files
        page_token = None
        while True:
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self._service.files().list(
                    q=query,
                    pageSize=100,
                    pageToken=page_token,
                    fields="nextPageToken, files(id, name, size, modifiedTime, mimeType)"
                ).execute()
            )
            
            for file_meta in response.get('files', []):
                yield CloudFile(
                    id=file_meta['id'],
                    name=file_meta['name'],
                    path=f"/{file_meta['name']}",
                    size=int(file_meta.get('size', 0)),
                    modified=datetime.fromisoformat(file_meta['modifiedTime'].replace('Z', '+00:00')),
                    mimetype=file_meta.get('mimeType', ''),
                    provider='google_drive'
                )
            
            page_token = response.get('nextPageToken')
            if not page_token:
                break
    
    async def upload_file(self, local_path: Path, remote_path: str) -> CloudFile:
        """Upload file to Google Drive.
        
        Args:
            local_path: Local file path
            remote_path: Remote file name
        
        Returns:
            CloudFile object for uploaded file
        """
        if not self._authenticated:
            await self.authenticate()
        
        # Prepare file metadata
        file_metadata = {
            'name': Path(remote_path).name,
        }
        
        if self.folder_id:
            file_metadata['parents'] = [self.folder_id]
        
        # Determine MIME type
        mimetype, _ = mimetypes.guess_type(str(local_path))
        
        # Upload
        media = MediaFileUpload(
            str(local_path),
            mimetype=mimetype,
            resumable=True
        )
        
        file = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: self._service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id, name, size, modifiedTime, mimeType'
            ).execute()
        )
        
        logging.info(f"Uploaded {local_path.name} to Google Drive")
        
        return CloudFile(
            id=file['id'],
            name=file['name'],
            path=f"/{file['name']}",
            size=int(file.get('size', 0)),
            modified=datetime.fromisoformat(file['modifiedTime'].replace('Z', '+00:00')),
            mimetype=file.get('mimeType', ''),
            provider='google_drive'
        )
    
    async def download_file(self, remote_path: str, local_path: Path) -> Path:
        """Download file from Google Drive.
        
        Args:
            remote_path: Remote file ID or path
            local_path: Local destination path
        
        Returns:
            Path to downloaded file
        """
        if not self._authenticated:
            await self.authenticate()
        
        # Ensure parent directory exists
        local_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Download
        request = self._service.files().get_media(fileId=remote_path)
        
        with open(local_path, 'wb') as fh:
            downloader = MediaIoBaseDownload(fh, request)
            done = False
            while not done:
                status, done = await asyncio.get_event_loop().run_in_executor(
                    None,
                    downloader.next_chunk
                )
                if status:
                    progress = int(status.progress() * 100)
                    logging.debug(f"Download progress: {progress}%")
        
        logging.info(f"Downloaded {local_path.name} from Google Drive")
        return local_path
    
    async def delete_file(self, remote_path: str) -> bool:
        """Delete file from Google Drive.
        
        Args:
            remote_path: Remote file ID
        
        Returns:
            True if deletion successful
        """
        if not self._authenticated:
            await self.authenticate()
        
        try:
            await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self._service.files().delete(fileId=remote_path).execute()
            )
            logging.info(f"Deleted file {remote_path} from Google Drive")
            return True
        except Exception as e:
            logging.error(f"Failed to delete {remote_path}: {e}")
            return False


class DropboxProvider:
    """Dropbox storage provider."""
    
    def __init__(self, access_token: str, folder_path: str = '/'):
        """Initialize Dropbox provider.
        
        Args:
            access_token: Dropbox OAuth access token
            folder_path: Default folder path
        
        Raises:
            ImportError: If dropbox SDK not installed
        """
        if dropbox is None:
            raise ImportError("Dropbox SDK required: pip install dropbox")
        
        self.access_token = access_token
        self.folder_path = folder_path
        self._client = None
        self._authenticated = False
    
    async def authenticate(self) -> bool:
        """Authenticate with Dropbox."""
        self._client = dropbox.Dropbox(self.access_token)
        
        # Verify authentication
        try:
            await asyncio.get_event_loop().run_in_executor(
                None,
                self._client.users_get_current_account
            )
            self._authenticated = True
            logging.info("Dropbox authentication successful")
            return True
        except Exception as e:
            logging.error(f"Dropbox authentication failed: {e}")
            return False
    
    async def list_files(self, folder_path: str = '/') -> AsyncIterator[CloudFile]:
        """List files in Dropbox folder."""
        if not self._authenticated:
            await self.authenticate()
        
        folder = folder_path if folder_path != '/' else self.folder_path
        
        # List folder
        result = await asyncio.get_event_loop().run_in_executor(
            None,
            self._client.files_list_folder,
            folder
        )
        
        for entry in result.entries:
            if isinstance(entry, dropbox.files.FileMetadata):
                yield CloudFile(
                    id=entry.id,
                    name=entry.name,
                    path=entry.path_display,
                    size=entry.size,
                    modified=entry.server_modified,
                    mimetype=mimetypes.guess_type(entry.name)[0] or '',
                    provider='dropbox'
                )
    
    async def upload_file(self, local_path: Path, remote_path: str) -> CloudFile:
        """Upload file to Dropbox."""
        if not self._authenticated:
            await self.authenticate()
        
        # Prepare remote path
        if not remote_path.startswith('/'):
            remote_path = f"{self.folder_path}/{remote_path}"
        
        # Upload
        with open(local_path, 'rb') as f:
            metadata = await asyncio.get_event_loop().run_in_executor(
                None,
                self._client.files_upload,
                f.read(),
                remote_path,
                WriteMode.overwrite
            )
        
        logging.info(f"Uploaded {local_path.name} to Dropbox")
        
        return CloudFile(
            id=metadata.id,
            name=metadata.name,
            path=metadata.path_display,
            size=metadata.size,
            modified=metadata.server_modified,
            mimetype=mimetypes.guess_type(metadata.name)[0] or '',
            provider='dropbox'
        )
    
    async def download_file(self, remote_path: str, local_path: Path) -> Path:
        """Download file from Dropbox."""
        if not self._authenticated:
            await self.authenticate()
        
        local_path.parent.mkdir(parents=True, exist_ok=True)
        
        metadata, response = await asyncio.get_event_loop().run_in_executor(
            None,
            self._client.files_download,
            remote_path
        )
        
        with open(local_path, 'wb') as f:
            f.write(response.content)
        
        logging.info(f"Downloaded {local_path.name} from Dropbox")
        return local_path
    
    async def delete_file(self, remote_path: str) -> bool:
        """Delete file from Dropbox."""
        if not self._authenticated:
            await self.authenticate()
        
        try:
            await asyncio.get_event_loop().run_in_executor(
                None,
                self._client.files_delete_v2,
                remote_path
            )
            logging.info(f"Deleted {remote_path} from Dropbox")
            return True
        except Exception as e:
            logging.error(f"Failed to delete {remote_path}: {e}")
            return False


class CloudSyncManager:
    """Manage syncing with multiple cloud providers."""
    
    def __init__(self):
        """Initialize sync manager."""
        self.providers: Dict[str, CloudStorageProvider] = {}
    
    def add_provider(self, name: str, provider: CloudStorageProvider):
        """Add cloud provider.
        
        Args:
            name: Provider identifier
            provider: CloudStorageProvider instance
        """
        self.providers[name] = provider
        logging.info(f"Added cloud provider: {name}")
    
    async def sync_to_cloud(
        self,
        local_dir: Path,
        provider_name: str,
        remote_dir: str = '/',
        extensions: Optional[List[str]] = None
    ) -> Dict[str, int]:
        """Sync local directory to cloud.
        
        Args:
            local_dir: Local directory to sync
            provider_name: Name of cloud provider
            remote_dir: Remote directory path
            extensions: File extensions to sync (default: all comics)
        
        Returns:
            Dict with sync statistics
        """
        if provider_name not in self.providers:
            raise ValueError(f"Unknown provider: {provider_name}")
        
        provider = self.providers[provider_name]
        
        # Default to comic extensions
        if extensions is None:
            extensions = ['.cbz', '.cbr', '.cb7', '.pdf', '.epub']
        
        # Find files to upload
        files_to_upload = []
        for ext in extensions:
            files_to_upload.extend(local_dir.rglob(f'*{ext}'))
        
        logging.info(f"Found {len(files_to_upload)} files to sync")
        
        # Upload files
        uploaded = 0
        failed = 0
        
        for local_file in files_to_upload:
            try:
                # Compute relative path
                rel_path = local_file.relative_to(local_dir)
                remote_path = f"{remote_dir}/{rel_path}".replace('\\', '/')
                
                await provider.upload_file(local_file, remote_path)
                uploaded += 1
            except Exception as e:
                logging.error(f"Failed to upload {local_file.name}: {e}")
                failed += 1
        
        return {
            'total': len(files_to_upload),
            'uploaded': uploaded,
            'failed': failed
        }
    
    async def sync_from_cloud(
        self,
        provider_name: str,
        remote_dir: str,
        local_dir: Path,
        extensions: Optional[List[str]] = None
    ) -> Dict[str, int]:
        """Sync cloud directory to local.
        
        Args:
            provider_name: Name of cloud provider
            remote_dir: Remote directory path
            local_dir: Local directory
            extensions: File extensions to sync
        
        Returns:
            Dict with sync statistics
        """
        if provider_name not in self.providers:
            raise ValueError(f"Unknown provider: {provider_name}")
        
        provider = self.providers[provider_name]
        
        if extensions is None:
            extensions = ['.cbz', '.cbr', '.cb7', '.pdf', '.epub']
        
        # List remote files
        files_to_download = []
        async for cloud_file in provider.list_files(remote_dir):
            if any(cloud_file.name.endswith(ext) for ext in extensions):
                files_to_download.append(cloud_file)
        
        logging.info(f"Found {len(files_to_download)} files to download")
        
        # Download files
        downloaded = 0
        failed = 0
        
        for cloud_file in files_to_download:
            try:
                local_path = local_dir / cloud_file.name
                await provider.download_file(cloud_file.id, local_path)
                downloaded += 1
            except Exception as e:
                logging.error(f"Failed to download {cloud_file.name}: {e}")
                failed += 1
        
        return {
            'total': len(files_to_download),
            'downloaded': downloaded,
            'failed': failed
        }


__all__ = [
    "CloudFile",
    "CloudStorageProvider",
    "GoogleDriveProvider",
    "DropboxProvider",
    "CloudSyncManager",
]
