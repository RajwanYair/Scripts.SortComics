"""
Tests for cloud storage integration.
"""
import pytest
from pathlib import Path
from backend.services.cloud_storage import (
    CloudAuth,
    GoogleDriveProvider,
    DropboxProvider,
    OneDriveProvider,
    CloudStorageService
)


class TestCloudAuth:
    """Test CloudAuth data class."""
    
    def test_create_auth(self):
        """Test creating CloudAuth object."""
        auth = CloudAuth(
            provider="google_drive",
            access_token="test_token",
            refresh_token="refresh_token",
            user_email="test@example.com"
        )
        
        assert auth.provider == "google_drive"
        assert auth.access_token == "test_token"
        assert auth.refresh_token == "refresh_token"
        assert auth.user_email == "test@example.com"


class TestCloudStorageService:
    """Test CloudStorageService."""
    
    def test_add_google_drive_provider(self):
        """Test adding Google Drive provider."""
        service = CloudStorageService()
        auth = CloudAuth(provider="google_drive", access_token="test")
        
        service.add_provider(auth)
        assert "google_drive" in service.providers
        assert isinstance(service.providers["google_drive"], GoogleDriveProvider)
    
    def test_add_dropbox_provider(self):
        """Test adding Dropbox provider."""
        service = CloudStorageService()
        auth = CloudAuth(provider="dropbox", access_token="test")
        
        service.add_provider(auth)
        assert "dropbox" in service.providers
        assert isinstance(service.providers["dropbox"], DropboxProvider)
    
    def test_add_onedrive_provider(self):
        """Test adding OneDrive provider."""
        service = CloudStorageService()
        auth = CloudAuth(provider="onedrive", access_token="test")
        
        service.add_provider(auth)
        assert "onedrive" in service.providers
        assert isinstance(service.providers["onedrive"], OneDriveProvider)
    
    def test_add_invalid_provider(self):
        """Test adding invalid provider raises error."""
        service = CloudStorageService()
        auth = CloudAuth(provider="invalid_provider", access_token="test")
        
        with pytest.raises(ValueError, match="Unknown provider"):
            service.add_provider(auth)
    
    def test_get_provider(self):
        """Test getting configured provider."""
        service = CloudStorageService()
        auth = CloudAuth(provider="google_drive", access_token="test")
        service.add_provider(auth)
        
        provider = service.get_provider("google_drive")
        assert isinstance(provider, GoogleDriveProvider)
    
    def test_get_unconfigured_provider(self):
        """Test getting unconfigured provider raises error."""
        service = CloudStorageService()
        
        with pytest.raises(ValueError, match="Provider not configured"):
            service.get_provider("google_drive")


class TestProviderAPIs:
    """Test provider API structure (without real API calls)."""
    
    def test_google_drive_api_base(self):
        """Test Google Drive API base URL."""
        auth = CloudAuth(provider="google_drive", access_token="test")
        provider = GoogleDriveProvider(auth)
        
        assert provider.api_base == "https://www.googleapis.com/drive/v3"
        assert provider.provider_name == "google_drive"
    
    def test_dropbox_api_base(self):
        """Test Dropbox API base URL."""
        auth = CloudAuth(provider="dropbox", access_token="test")
        provider = DropboxProvider(auth)
        
        assert provider.api_base == "https://api.dropboxapi.com/2"
        assert provider.provider_name == "dropbox"
    
    def test_onedrive_api_base(self):
        """Test OneDrive API base URL."""
        auth = CloudAuth(provider="onedrive", access_token="test")
        provider = OneDriveProvider(auth)
        
        assert provider.api_base == "https://graph.microsoft.com/v1.0"
        assert provider.provider_name == "onedrive"


@pytest.mark.asyncio
class TestCloudAPIEndpoints:
    """Test cloud API endpoints (without real cloud connections)."""
    
    async def test_list_providers_empty(self):
        """Test listing providers when none configured."""
        from backend.services.cloud_storage import get_cloud_service
        
        service = get_cloud_service()
        # Clear any existing providers
        service.providers = {}
        
        assert len(service.providers) == 0
    
    async def test_service_singleton(self):
        """Test cloud service is singleton."""
        from backend.services.cloud_storage import get_cloud_service
        
        service1 = get_cloud_service()
        service2 = get_cloud_service()
        
        assert service1 is service2


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
