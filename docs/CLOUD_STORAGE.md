# Cloud Storage Integration

## Overview

Comic Book Sorter v2.1.0 includes cloud storage integration for **Google Drive**, **Dropbox**, and **OneDrive**. Store and access your comic collections across multiple cloud providers.

## Features

- ✅ Multi-provider support (Google Drive, Dropbox, OneDrive)
- ✅ File upload/download
- ✅ Folder management
- ✅ File search
- ✅ File deletion
- ✅ OAuth2 authentication
- ✅ Batch operations
- ✅ Real-time progress tracking

## Setup

### 1. Install Dependencies

```bash
cd backend
pip install httpx
```

### 2. Get API Credentials

#### Google Drive
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable Google Drive API
4. Create OAuth 2.0 credentials
5. Copy the access token

#### Dropbox
1. Go to [Dropbox App Console](https://www.dropbox.com/developers/apps)
2. Create a new app
3. Generate an access token
4. Copy the token

#### OneDrive
1. Go to [Azure Portal](https://portal.azure.com/)
2. Register an application
3. Add Microsoft Graph API permissions
4. Generate access token
5. Copy the token

### 3. Add Provider via Web UI

1. Navigate to **Cloud Storage** page
2. Click **Add Provider**
3. Select provider (Google Drive/Dropbox/OneDrive)
4. Paste your access token
5. Click **Add Provider**

## Usage

### Web Interface

#### Browse Files
```
1. Select provider tab (Google Drive/Dropbox/OneDrive)
2. View file list with sizes and dates
3. Use search to filter files
4. Select files with checkboxes
```

#### Upload Files
```
1. Click Upload button
2. Select local files
3. Choose destination folder (optional)
4. Files upload with progress tracking
```

#### Download Files
```
1. Find file in list
2. Click download icon
3. File saves to local downloads/ folder
```

#### Delete Files
```
1. Select files with checkboxes
2. Click delete button (trash icon)
3. Confirm deletion
4. Files removed from cloud
```

#### Create Folders
```
1. Click Create Folder button
2. Enter folder name
3. Select parent folder (optional)
4. Folder created in cloud
```

#### Search Files
```
1. Enter search query in search box
2. Results filter in real-time
3. Works across all files in current provider
```

### REST API

#### Add Provider
```bash
curl -X POST http://localhost:8000/api/v1/cloud/providers \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "google_drive",
    "access_token": "YOUR_ACCESS_TOKEN"
  }'
```

#### List Files
```bash
curl -X POST http://localhost:8000/api/v1/cloud/files/list \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "google_drive",
    "folder_id": null
  }'
```

#### Upload File
```bash
curl -X POST http://localhost:8000/api/v1/cloud/files/upload \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "google_drive",
    "local_path": "/path/to/file.cbz",
    "remote_folder_id": null
  }'
```

#### Download File
```bash
curl -X POST http://localhost:8000/api/v1/cloud/files/download \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "google_drive",
    "file_id": "FILE_ID",
    "local_path": "./downloads/file.cbz"
  }'
```

#### Search Files
```bash
curl -X POST http://localhost:8000/api/v1/cloud/files/search \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "google_drive",
    "query": "Batman"
  }'
```

#### Delete File
```bash
curl -X POST http://localhost:8000/api/v1/cloud/files/delete \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "google_drive",
    "file_id": "FILE_ID"
  }'
```

#### Create Folder
```bash
curl -X POST http://localhost:8000/api/v1/cloud/folders/create \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "google_drive",
    "name": "Comics",
    "parent_id": null
  }'
```

## Architecture

### Backend Structure

```
backend/services/cloud_storage.py
├── CloudFile (dataclass)
├── CloudAuth (dataclass)
├── CloudStorageProvider (ABC)
│   ├── GoogleDriveProvider
│   ├── DropboxProvider
│   └── OneDriveProvider
└── CloudStorageService (singleton)
```

### Frontend Structure

```
frontend/src/pages/Cloud.tsx
├── Provider tabs
├── File browser
├── Upload/download UI
├── Search functionality
└── File management
```

## API Reference

### CloudFile
```python
@dataclass
class CloudFile:
    id: str              # Provider-specific file ID
    name: str            # File name
    size: int            # Size in bytes
    modified: datetime   # Last modified timestamp
    mime_type: str       # File MIME type
    path: str            # Full path in cloud
    provider: str        # Provider name
    is_folder: bool      # Is this a folder?
```

### CloudAuth
```python
@dataclass
class CloudAuth:
    provider: str              # google_drive/dropbox/onedrive
    access_token: str          # OAuth2 access token
    refresh_token: Optional[str]  # OAuth2 refresh token
    expires_at: Optional[datetime]  # Token expiration
    user_email: Optional[str]   # User email
```

### Provider Methods
All providers implement:
- `list_files(folder_id)` - List files in folder
- `upload_file(local_path, remote_folder)` - Upload file
- `download_file(file_id, local_path)` - Download file
- `delete_file(file_id)` - Delete file
- `create_folder(name, parent_id)` - Create folder
- `search_files(query)` - Search files
- `get_file_info(file_id)` - Get file metadata
- `refresh_token()` - Refresh access token

## Security

### Token Storage
⚠️ **Important**: Access tokens are stored in memory only. They are NOT persisted to disk.

For production use:
1. Implement secure token storage (encrypted database)
2. Use OAuth2 refresh tokens
3. Implement token expiration handling
4. Add user authentication

### Best Practices
- Never commit access tokens to version control
- Use environment variables for tokens
- Rotate tokens regularly
- Implement rate limiting
- Add request logging

## Limitations

### Current Version (v2.1.0)
- Token refresh not implemented (manual re-auth required)
- No batch upload UI (API supports it)
- File preview not available
- Large file uploads (>100MB) may timeout

### Future Enhancements (v2.2.0)
- OAuth2 refresh token flow
- Batch operations UI
- File preview/thumbnails
- Large file upload with chunking
- Conflict resolution
- Offline sync

## Troubleshooting

### "Provider not configured"
**Solution**: Add provider via UI or API first

### "Failed to upload"
**Causes**:
1. Invalid access token → Get new token
2. Insufficient permissions → Check API scopes
3. File too large → Use chunked upload
4. Network timeout → Retry with smaller file

### "Failed to list files"
**Causes**:
1. Expired token → Re-authenticate
2. Invalid folder ID → Use null for root
3. API rate limit → Wait and retry

### "Download failed"
**Causes**:
1. File not found → Check file ID
2. Permission denied → Verify sharing settings
3. Disk space → Free up space

## Testing

Run cloud storage tests:
```bash
cd backend
pytest tests/test_cloud_storage.py -v
```

Tests cover:
- Provider configuration
- Auth management
- API structure validation
- Service singleton pattern

## Examples

### Sync Comics to Google Drive
```python
from pathlib import Path
from backend.services.cloud_storage import get_cloud_service, CloudAuth

# Setup
service = get_cloud_service()
auth = CloudAuth(provider="google_drive", access_token="YOUR_TOKEN")
service.add_provider(auth)

# Upload all comics
comics_dir = Path("/comics")
for file in comics_dir.glob("*.cbz"):
    await service.sync_to_cloud(file, "google_drive")
```

### Download from Dropbox
```python
# Download specific file
local_path = Path("./downloads/Batman_001.cbz")
await service.sync_from_cloud("FILE_ID", "dropbox", local_path)
```

### Search Across All Providers
```python
# Search all configured providers
service = get_cloud_service()
all_files = await service.list_all_files()

for provider, files in all_files.items():
    print(f"{provider}: {len(files)} files")
```

## Support

- GitHub Issues: [Report bugs](https://github.com/yourusername/comic-sorter/issues)
- Documentation: [Full docs](docs/)
- API Reference: `http://localhost:8000/docs`

---

**Version**: 2.1.0  
**Last Updated**: December 30, 2025
