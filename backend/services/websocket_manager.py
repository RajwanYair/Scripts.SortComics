"""
WebSocket connection manager for real-time updates.
Manages WebSocket connections and broadcasts operation updates.
"""
import asyncio
import json
import logging
from typing import Dict, Set, Any
from fastapi import WebSocket, WebSocketDisconnect
from datetime import datetime

logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    Manages WebSocket connections for real-time updates.
    Supports multiple concurrent connections with operation filtering.
    """
    
    def __init__(self):
        """Initialize connection manager."""
        # Active WebSocket connections
        self.active_connections: Set[WebSocket] = set()
        
        # Map operation_id to interested connections
        self.operation_subscribers: Dict[str, Set[WebSocket]] = {}
        
        # Connection metadata
        self.connection_metadata: Dict[WebSocket, Dict[str, Any]] = {}
        
        # Lock for thread-safe operations
        self._lock = asyncio.Lock()
        
    async def connect(self, websocket: WebSocket, client_id: str = None) -> None:
        """
        Accept and register a new WebSocket connection.
        
        Args:
            websocket: WebSocket connection
            client_id: Optional client identifier
        """
        await websocket.accept()
        
        async with self._lock:
            self.active_connections.add(websocket)
            self.connection_metadata[websocket] = {
                'client_id': client_id,
                'connected_at': datetime.now().isoformat(),
                'subscriptions': set()
            }
            
        logger.info(f"WebSocket connection established. Total connections: {len(self.active_connections)}")
        
        # Send welcome message
        await self.send_personal_message(websocket, {
            'type': 'connected',
            'message': 'Connected to Comic Sorter API',
            'timestamp': datetime.now().isoformat()
        })
    
    async def disconnect(self, websocket: WebSocket) -> None:
        """
        Remove a WebSocket connection.
        
        Args:
            websocket: WebSocket connection to remove
        """
        async with self._lock:
            # Remove from active connections
            self.active_connections.discard(websocket)
            
            # Remove from all operation subscriptions
            for operation_id, subscribers in self.operation_subscribers.items():
                subscribers.discard(websocket)
            
            # Clean up empty subscriptions
            self.operation_subscribers = {
                op_id: subs for op_id, subs in self.operation_subscribers.items()
                if subs
            }
            
            # Remove metadata
            self.connection_metadata.pop(websocket, None)
            
        logger.info(f"WebSocket connection closed. Total connections: {len(self.active_connections)}")
    
    async def subscribe_to_operation(
        self,
        websocket: WebSocket,
        operation_id: str
    ) -> None:
        """
        Subscribe a connection to operation updates.
        
        Args:
            websocket: WebSocket connection
            operation_id: Operation ID to subscribe to
        """
        async with self._lock:
            if operation_id not in self.operation_subscribers:
                self.operation_subscribers[operation_id] = set()
            
            self.operation_subscribers[operation_id].add(websocket)
            
            if websocket in self.connection_metadata:
                self.connection_metadata[websocket]['subscriptions'].add(operation_id)
        
        logger.debug(f"Client subscribed to operation {operation_id}")
    
    async def unsubscribe_from_operation(
        self,
        websocket: WebSocket,
        operation_id: str
    ) -> None:
        """
        Unsubscribe a connection from operation updates.
        
        Args:
            websocket: WebSocket connection
            operation_id: Operation ID to unsubscribe from
        """
        async with self._lock:
            if operation_id in self.operation_subscribers:
                self.operation_subscribers[operation_id].discard(websocket)
                
                if not self.operation_subscribers[operation_id]:
                    del self.operation_subscribers[operation_id]
            
            if websocket in self.connection_metadata:
                self.connection_metadata[websocket]['subscriptions'].discard(operation_id)
        
        logger.debug(f"Client unsubscribed from operation {operation_id}")
    
    async def send_personal_message(
        self,
        websocket: WebSocket,
        message: Dict[str, Any]
    ) -> None:
        """
        Send a message to a specific connection.
        
        Args:
            websocket: Target WebSocket connection
            message: Message dictionary to send
        """
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending message to client: {e}")
            await self.disconnect(websocket)
    
    async def broadcast_to_all(self, message: Dict[str, Any]) -> None:
        """
        Broadcast a message to all connected clients.
        
        Args:
            message: Message dictionary to broadcast
        """
        disconnected = []
        
        for connection in self.active_connections.copy():
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")
                disconnected.append(connection)
        
        # Clean up disconnected clients
        for connection in disconnected:
            await self.disconnect(connection)
    
    async def broadcast_operation_update(
        self,
        operation_id: str,
        update: Dict[str, Any]
    ) -> None:
        """
        Broadcast an operation update to subscribed clients.
        
        Args:
            operation_id: Operation ID
            update: Update data dictionary
        """
        message = {
            'type': 'operation_update',
            'operation_id': operation_id,
            'timestamp': datetime.now().isoformat(),
            **update
        }
        
        # Get subscribers for this operation
        subscribers = self.operation_subscribers.get(operation_id, set()).copy()
        
        # Also send to clients subscribed to all operations
        subscribers.update(
            ws for ws, meta in self.connection_metadata.items()
            if 'all' in meta.get('subscriptions', set())
        )
        
        disconnected = []
        
        for connection in subscribers:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error sending operation update: {e}")
                disconnected.append(connection)
        
        # Clean up disconnected clients
        for connection in disconnected:
            await self.disconnect(connection)
    
    async def get_connection_count(self) -> int:
        """Get the number of active connections."""
        return len(self.active_connections)
    
    async def get_operation_subscriber_count(self, operation_id: str) -> int:
        """Get the number of subscribers for an operation."""
        return len(self.operation_subscribers.get(operation_id, set()))
    
    async def handle_client_message(
        self,
        websocket: WebSocket,
        message: Dict[str, Any]
    ) -> None:
        """
        Handle incoming client messages.
        
        Args:
            websocket: WebSocket connection
            message: Message from client
        """
        message_type = message.get('type')
        
        if message_type == 'subscribe':
            operation_id = message.get('operation_id')
            if operation_id:
                await self.subscribe_to_operation(websocket, operation_id)
                await self.send_personal_message(websocket, {
                    'type': 'subscribed',
                    'operation_id': operation_id
                })
        
        elif message_type == 'unsubscribe':
            operation_id = message.get('operation_id')
            if operation_id:
                await self.unsubscribe_from_operation(websocket, operation_id)
                await self.send_personal_message(websocket, {
                    'type': 'unsubscribed',
                    'operation_id': operation_id
                })
        
        elif message_type == 'subscribe_all':
            if websocket in self.connection_metadata:
                self.connection_metadata[websocket]['subscriptions'].add('all')
            await self.send_personal_message(websocket, {
                'type': 'subscribed',
                'operation_id': 'all'
            })
        
        elif message_type == 'ping':
            await self.send_personal_message(websocket, {
                'type': 'pong',
                'timestamp': datetime.now().isoformat()
            })


# Global connection manager instance
_connection_manager: ConnectionManager = None


def get_connection_manager() -> ConnectionManager:
    """Get or create the global connection manager instance."""
    global _connection_manager
    if _connection_manager is None:
        _connection_manager = ConnectionManager()
    return _connection_manager
