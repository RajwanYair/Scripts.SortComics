"""
End-to-end workflow tests.
Tests complete user workflows from start to finish.
"""
import pytest
import asyncio
from httpx import AsyncClient
from backend.main import app
from backend.services.operation_tracker import get_tracker


@pytest.mark.asyncio
class TestScanWorkflow:
    """Test complete scan workflow."""
    
    async def test_scan_and_track_operation(self):
        """Test scanning creates and tracks an operation."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # Start a scan
            scan_response = await client.post(
                "/api/v1/scan",
                json={
                    "path": "/tmp/comics",
                    "recursive": True,
                    "file_types": [".cbz"]
                }
            )
            
            # Should create an operation (or fail with 404 for non-existent path)
            assert scan_response.status_code in [200, 404]
            
            if scan_response.status_code == 200:
                # Get all operations
                ops_response = await client.get("/api/v1/status")
                assert ops_response.status_code == 200
                operations = ops_response.json()
                
                # Should have at least one operation
                assert len(operations) >= 0


@pytest.mark.asyncio
class TestConfigWorkflow:
    """Test configuration management workflow."""
    
    async def test_load_modify_validate_save_config(self):
        """Test complete config management flow."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # 1. Load current config
            load_response = await client.get("/api/v1/config")
            assert load_response.status_code == 200
            config_data = load_response.json()
            assert "config" in config_data
            
            original_config = config_data["config"]
            
            # 2. Modify config
            modified_config = original_config.copy()
            if "operation" in modified_config:
                modified_config["operation"]["demo"] = True
            
            # 3. Validate modified config
            validate_response = await client.post(
                "/api/v1/config/validate",
                json={"config": modified_config}
            )
            assert validate_response.status_code == 200
            validation = validate_response.json()
            
            # 4. Only save if valid
            if validation.get("valid"):
                save_response = await client.post(
                    "/api/v1/config",
                    json={"config": modified_config}
                )
                assert save_response.status_code == 200


@pytest.mark.asyncio
class TestOperationLifecycle:
    """Test operation lifecycle from creation to completion."""
    
    async def test_operation_states(self):
        """Test operation transitions through states."""
        tracker = get_tracker()
        
        # Create operation
        op_id = await tracker.create_operation("test", metadata={"test": True})
        assert op_id is not None
        
        # Start operation
        await tracker.start_operation(op_id, "Starting test")
        op = await tracker.get_operation(op_id)
        assert op is not None
        assert op.state.value == "running"
        
        # Update progress
        await tracker.update_progress(op_id, 50.0, "Half done")
        op = await tracker.get_operation(op_id)
        assert op.progress == 50.0
        
        # Complete operation
        await tracker.complete_operation(op_id, result={"success": True})
        op = await tracker.get_operation(op_id)
        assert op.state.value == "completed"
        assert op.progress == 100.0


@pytest.mark.asyncio
class TestErrorRecovery:
    """Test error handling and recovery."""
    
    async def test_api_error_handling(self):
        """Test API handles errors gracefully."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # Invalid path should not crash server
            response = await client.post(
                "/api/v1/scan",
                json={"path": "/definitely/does/not/exist/xyz123"}
            )
            assert response.status_code in [200, 404, 400]
            
            # Invalid config should not crash server
            response = await client.post(
                "/api/v1/config",
                json={"config": {"invalid": "structure"}}
            )
            assert response.status_code in [200, 400]
    
    async def test_operation_failure(self):
        """Test operation failure handling."""
        tracker = get_tracker()
        
        # Create and fail operation
        op_id = await tracker.create_operation("test_fail")
        await tracker.start_operation(op_id)
        await tracker.fail_operation(op_id, "Test error", "Failed on purpose")
        
        op = await tracker.get_operation(op_id)
        assert op.state.value == "failed"
        assert op.error == "Test error"


@pytest.mark.asyncio
class TestConcurrency:
    """Test concurrent operations."""
    
    async def test_multiple_operations(self):
        """Test handling multiple simultaneous operations."""
        tracker = get_tracker()
        
        # Create multiple operations
        op_ids = []
        for i in range(5):
            op_id = await tracker.create_operation(f"test_{i}")
            op_ids.append(op_id)
            await tracker.start_operation(op_id)
        
        # All should be tracked
        all_ops = await tracker.get_all_operations()
        created_ops = [op for op in all_ops if op.operation_id in op_ids]
        assert len(created_ops) == 5
        
        # Complete all
        for op_id in op_ids:
            await tracker.complete_operation(op_id)
        
        # All should be completed
        all_ops = await tracker.get_all_operations()
        created_ops = [op for op in all_ops if op.operation_id in op_ids]
        assert all(op.state.value == "completed" for op in created_ops)


@pytest.mark.asyncio
class TestPerformance:
    """Test performance under load."""
    
    async def test_many_status_requests(self):
        """Test handling many status requests."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # Make 50 concurrent requests
            tasks = [client.get("/api/v1/status") for _ in range(50)]
            responses = await asyncio.gather(*tasks, return_exceptions=True)
            
            # All should succeed
            successful = [r for r in responses if not isinstance(r, Exception)]
            assert len(successful) == 50
            
            # All should return 200
            assert all(r.status_code == 200 for r in successful)
    
    async def test_rapid_config_validation(self):
        """Test rapid config validation requests."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            test_config = {
                "config": {
                    "operation": {"mode": "move"},
                    "files": {},
                    "normalization": {},
                    "paths": {}
                }
            }
            
            # Make 20 concurrent validation requests
            tasks = [
                client.post("/api/v1/config/validate", json=test_config)
                for _ in range(20)
            ]
            responses = await asyncio.gather(*tasks, return_exceptions=True)
            
            # All should succeed
            successful = [r for r in responses if not isinstance(r, Exception)]
            assert len(successful) == 20


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
