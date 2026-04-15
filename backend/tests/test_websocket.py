"""
WebSocket connection manager tests.
"""
import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from backend.services.websocket_manager import ConnectionManager


@pytest.mark.asyncio
async def test_connection_manager_connect():
    """Test WebSocket connection."""
    manager = ConnectionManager()
    websocket = AsyncMock()
    
    await manager.connect(websocket, "test-client")
    
    assert websocket in manager.active_connections
    assert websocket in manager.connection_metadata
    websocket.accept.assert_called_once()
    websocket.send_json.assert_called_once()


@pytest.mark.asyncio
async def test_connection_manager_disconnect():
    """Test WebSocket disconnection."""
    manager = ConnectionManager()
    websocket = AsyncMock()
    
    await manager.connect(websocket, "test-client")
    await manager.disconnect(websocket)
    
    assert websocket not in manager.active_connections
    assert websocket not in manager.connection_metadata


@pytest.mark.asyncio
async def test_subscribe_to_operation():
    """Test subscribing to operation updates."""
    manager = ConnectionManager()
    websocket = AsyncMock()
    
    await manager.connect(websocket, "test-client")
    await manager.subscribe_to_operation(websocket, "op-123")
    
    assert "op-123" in manager.operation_subscribers
    assert websocket in manager.operation_subscribers["op-123"]


@pytest.mark.asyncio
async def test_broadcast_operation_update():
    """Test broadcasting operation updates."""
    manager = ConnectionManager()
    ws1 = AsyncMock()
    ws2 = AsyncMock()
    
    await manager.connect(ws1, "client-1")
    await manager.connect(ws2, "client-2")
    await manager.subscribe_to_operation(ws1, "op-123")
    await manager.subscribe_to_operation(ws2, "op-123")
    
    update = {"status": "running", "progress": 50}
    await manager.broadcast_operation_update("op-123", update)
    
    assert ws1.send_json.call_count >= 2  # connect + update
    assert ws2.send_json.call_count >= 2  # connect + update


@pytest.mark.asyncio
async def test_handle_client_message_subscribe():
    """Test handling subscribe message."""
    manager = ConnectionManager()
    websocket = AsyncMock()
    
    await manager.connect(websocket, "test-client")
    await manager.handle_client_message(websocket, {
        'type': 'subscribe',
        'operation_id': 'op-456'
    })
    
    assert websocket in manager.operation_subscribers.get("op-456", set())


@pytest.mark.asyncio
async def test_handle_client_message_ping():
    """Test handling ping message."""
    manager = ConnectionManager()
    websocket = AsyncMock()
    
    await manager.connect(websocket, "test-client")
    websocket.send_json.reset_mock()  # Reset after connect
    
    await manager.handle_client_message(websocket, {'type': 'ping'})
    
    # Should send pong response
    calls = websocket.send_json.call_args_list
    assert any('pong' in str(call) for call in calls)


@pytest.mark.asyncio
async def test_get_connection_count():
    """Test getting connection count."""
    manager = ConnectionManager()
    ws1 = AsyncMock()
    ws2 = AsyncMock()
    
    assert await manager.get_connection_count() == 0
    
    await manager.connect(ws1, "client-1")
    assert await manager.get_connection_count() == 1
    
    await manager.connect(ws2, "client-2")
    assert await manager.get_connection_count() == 2
    
    await manager.disconnect(ws1)
    assert await manager.get_connection_count() == 1


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
