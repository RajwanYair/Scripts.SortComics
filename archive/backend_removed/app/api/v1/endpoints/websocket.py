"""
Comic Sorter Backend API - WebSocket Endpoint

Real-time progress updates via WebSocket for operations.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, Set
import asyncio
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter()

# Active WebSocket connections
active_connections: Set[WebSocket] = set()

# Progress tracking
operation_progress: Dict[str, Dict] = {}


class ConnectionManager:
    """Manage WebSocket connections for real-time updates."""
    
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
    
    async def connect(self, websocket: WebSocket):
        """Accept new WebSocket connection."""
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"WebSocket connected. Total: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        """Remove WebSocket connection."""
        self.active_connections.discard(websocket)
        logger.info(f"WebSocket disconnected. Total: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """Send message to specific connection."""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Failed to send personal message: {e}")
            self.disconnect(websocket)
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients."""
        disconnected = set()
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Failed to broadcast to connection: {e}")
                disconnected.add(connection)
        
        # Clean up disconnected clients
        for connection in disconnected:
            self.disconnect(connection)


# Global connection manager
manager = ConnectionManager()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time updates.
    
    Message Types:
    - progress: Operation progress updates
    - status: Operation status changes
    - log: Real-time log messages
    - complete: Operation completion
    - error: Error notifications
    
    Example:
        ```javascript
        const ws = new WebSocket('ws://localhost:8000/api/v1/ws');
        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            console.log(`Type: ${data.type}, Message: ${data.message}`);
        };
        ```
    """
    await manager.connect(websocket)
    
    try:
        # Send welcome message
        await manager.send_personal_message({
            "type": "connected",
            "message": "WebSocket connected successfully",
            "timestamp": datetime.now().isoformat()
        }, websocket)
        
        # Keep connection alive and handle incoming messages
        while True:
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                await handle_client_message(message, websocket)
            except json.JSONDecodeError:
                await manager.send_personal_message({
                    "type": "error",
                    "message": "Invalid JSON format"
                }, websocket)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info("Client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)


async def handle_client_message(message: dict, websocket: WebSocket):
    """Handle incoming messages from clients."""
    msg_type = message.get("type")
    
    if msg_type == "ping":
        # Respond to ping with pong
        await manager.send_personal_message({
            "type": "pong",
            "timestamp": datetime.now().isoformat()
        }, websocket)
    
    elif msg_type == "subscribe":
        # Subscribe to specific operation updates
        operation_id = message.get("operation_id")
        await manager.send_personal_message({
            "type": "subscribed",
            "operation_id": operation_id,
            "message": f"Subscribed to operation {operation_id}"
        }, websocket)
    
    elif msg_type == "get_progress":
        # Request current progress
        operation_id = message.get("operation_id")
        progress = operation_progress.get(operation_id, {"status": "not_found"})
        await manager.send_personal_message({
            "type": "progress",
            "operation_id": operation_id,
            "data": progress
        }, websocket)


async def send_progress_update(operation_id: str, progress_data: dict):
    """
    Send progress update for an operation.
    
    Args:
        operation_id: Unique operation identifier
        progress_data: Progress information dict
    """
    operation_progress[operation_id] = progress_data
    
    message = {
        "type": "progress",
        "operation_id": operation_id,
        "data": progress_data,
        "timestamp": datetime.now().isoformat()
    }
    
    await manager.broadcast(message)


async def send_operation_status(operation_id: str, status: str, details: dict = None):
    """
    Send operation status change.
    
    Args:
        operation_id: Unique operation identifier
        status: Status string (started, running, completed, failed)
        details: Additional status details
    """
    message = {
        "type": "status",
        "operation_id": operation_id,
        "status": status,
        "details": details or {},
        "timestamp": datetime.now().isoformat()
    }
    
    await manager.broadcast(message)


async def send_log_message(level: str, message: str, operation_id: str = None):
    """
    Send log message to clients.
    
    Args:
        level: Log level (info, warning, error)
        message: Log message
        operation_id: Optional operation ID
    """
    msg = {
        "type": "log",
        "level": level,
        "message": message,
        "timestamp": datetime.now().isoformat()
    }
    
    if operation_id:
        msg["operation_id"] = operation_id
    
    await manager.broadcast(msg)


async def send_completion(operation_id: str, success: bool, summary: dict):
    """
    Send operation completion message.
    
    Args:
        operation_id: Unique operation identifier
        success: Whether operation succeeded
        summary: Operation summary data
    """
    message = {
        "type": "complete",
        "operation_id": operation_id,
        "success": success,
        "summary": summary,
        "timestamp": datetime.now().isoformat()
    }
    
    await manager.broadcast(message)
    
    # Clean up progress data
    if operation_id in operation_progress:
        del operation_progress[operation_id]


async def send_error(operation_id: str, error_message: str, error_details: dict = None):
    """
    Send error notification.
    
    Args:
        operation_id: Unique operation identifier
        error_message: Error description
        error_details: Additional error details
    """
    message = {
        "type": "error",
        "operation_id": operation_id,
        "error": error_message,
        "details": error_details or {},
        "timestamp": datetime.now().isoformat()
    }
    
    await manager.broadcast(message)
