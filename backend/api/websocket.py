"""
WebSocket endpoints for real-time updates.
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import logging
import json

from backend.services.websocket_manager import get_connection_manager

logger = logging.getLogger(__name__)

router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time operation updates.
    
    Clients can:
    - Subscribe to specific operation updates
    - Subscribe to all operations
    - Receive real-time progress updates
    - Ping/pong for connection health
    
    Message format:
    ```json
    {
        "type": "subscribe|unsubscribe|subscribe_all|ping",
        "operation_id": "uuid-string"  // optional, for subscribe/unsubscribe
    }
    ```
    
    Update format:
    ```json
    {
        "type": "operation_update|connected|subscribed|pong",
        "operation_id": "uuid-string",
        "timestamp": "ISO8601",
        "operation_type": "scan|group|convert",
        "status": "pending|running|completed|failed",
        "progress": 0.0-100.0,
        "message": "Status message"
    }
    ```
    """
    connection_manager = get_connection_manager()
    client_id = websocket.client.host if websocket.client else "unknown"
    
    try:
        # Accept and register connection
        await connection_manager.connect(websocket, client_id)
        
        # Auto-subscribe to all operations
        await connection_manager.handle_client_message(websocket, {
            'type': 'subscribe_all'
        })
        
        # Message loop
        while True:
            try:
                # Receive message from client
                data = await websocket.receive_text()
                message = json.loads(data)
                
                # Handle message
                await connection_manager.handle_client_message(websocket, message)
                
            except json.JSONDecodeError as e:
                logger.warning(f"Invalid JSON from client: {e}")
                await connection_manager.send_personal_message(websocket, {
                    'type': 'error',
                    'message': 'Invalid JSON format'
                })
                
    except WebSocketDisconnect:
        logger.info(f"Client {client_id} disconnected normally")
        await connection_manager.disconnect(websocket)
        
    except Exception as e:
        logger.error(f"WebSocket error for client {client_id}: {e}", exc_info=True)
        await connection_manager.disconnect(websocket)


@router.get("/ws/stats")
async def websocket_stats():
    """
    Get WebSocket connection statistics.
    
    Returns:
        Connection count and subscriber information
    """
    connection_manager = get_connection_manager()
    
    return {
        "active_connections": await connection_manager.get_connection_count(),
        "subscribed_operations": len(connection_manager.operation_subscribers)
    }
