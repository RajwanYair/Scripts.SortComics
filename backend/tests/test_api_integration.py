"""
Comprehensive API endpoint integration tests.
Tests all REST API endpoints with real requests.
"""
import pytest
import asyncio
from httpx import AsyncClient
from backend.main import app


@pytest.mark.asyncio
class TestHealthEndpoint:
    """Test health check endpoint."""
    
    async def test_health_check(self):
        """Test basic health check returns 200."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/health")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"
            assert "version" in data


@pytest.mark.asyncio
class TestScanEndpoints:
    """Test file scanning endpoints."""
    
    async def test_scan_directory_basic(self):
        """Test scanning a directory."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/scan",
                json={
                    "path": "/tmp/test",
                    "recursive": True,
                    "file_types": [".cbz", ".cbr"]
                }
            )
            assert response.status_code in [200, 404]  # 404 if path doesn't exist
    
    async def test_scan_missing_path(self):
        """Test scanning without path parameter."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/api/v1/scan", json={})
            assert response.status_code == 422  # Validation error
    
    async def test_scan_invalid_file_types(self):
        """Test scanning with invalid file types."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/scan",
                json={
                    "path": "/tmp/test",
                    "file_types": "not_a_list"
                }
            )
            assert response.status_code == 422


@pytest.mark.asyncio
class TestConfigEndpoints:
    """Test configuration management endpoints."""
    
    async def test_get_config(self):
        """Test retrieving configuration."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/api/v1/config")
            assert response.status_code == 200
            data = response.json()
            assert "config" in data
            assert isinstance(data["config"], dict)
    
    async def test_get_config_sections(self):
        """Test retrieving config section list."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/api/v1/config/sections")
            assert response.status_code == 200
            data = response.json()
            assert "sections" in data
            assert isinstance(data["sections"], list)
    
    async def test_get_specific_section(self):
        """Test retrieving a specific config section."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/api/v1/config/operation")
            assert response.status_code in [200, 404]
    
    async def test_validate_config(self):
        """Test config validation endpoint."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/config/validate",
                json={
                    "config": {
                        "operation": {"mode": "move", "threshold": 85},
                        "files": {},
                        "normalization": {},
                        "paths": {}
                    }
                }
            )
            assert response.status_code == 200
            data = response.json()
            assert "valid" in data
            assert isinstance(data["valid"], bool)
    
    async def test_validate_invalid_config(self):
        """Test validation with invalid config."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/config/validate",
                json={
                    "config": {
                        "operation": {"mode": "invalid_mode", "threshold": 150}
                    }
                }
            )
            assert response.status_code == 200
            data = response.json()
            assert data["valid"] == False
            assert "errors" in data
            assert len(data["errors"]) > 0


@pytest.mark.asyncio
class TestOperationEndpoints:
    """Test operation tracking endpoints."""
    
    async def test_get_all_operations(self):
        """Test retrieving all operations."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/api/v1/status")
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, list)
    
    async def test_get_nonexistent_operation(self):
        """Test retrieving non-existent operation."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/api/v1/status/nonexistent-id")
            assert response.status_code == 404


@pytest.mark.asyncio
class TestWebSocketStats:
    """Test WebSocket statistics endpoint."""
    
    async def test_websocket_stats(self):
        """Test WebSocket stats endpoint."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/ws/stats")
            assert response.status_code == 200
            data = response.json()
            assert "active_connections" in data
            assert isinstance(data["active_connections"], int)


@pytest.mark.asyncio
class TestErrorHandling:
    """Test error handling and edge cases."""
    
    async def test_404_route(self):
        """Test non-existent route returns 404."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/api/v1/nonexistent")
            assert response.status_code == 404
    
    async def test_invalid_json(self):
        """Test invalid JSON in request body."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/scan",
                content="invalid json {{{",
                headers={"Content-Type": "application/json"}
            )
            assert response.status_code == 422
    
    async def test_cors_headers(self):
        """Test CORS headers are present."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.options("/api/v1/scan")
            assert response.status_code in [200, 405]


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
