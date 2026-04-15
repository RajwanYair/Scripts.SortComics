"""
Operation tracking and progress monitoring service.
Tracks async operations and provides status updates.
"""
import asyncio
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class OperationState(str, Enum):
    """Operation states."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class Operation:
    """Represents a tracked operation."""
    operation_id: str
    operation_type: str
    state: OperationState = OperationState.PENDING
    progress: float = 0.0
    message: str = ""
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for API response."""
        return {
            'operation_id': self.operation_id,
            'operation_type': self.operation_type,
            'status': self.state.value,
            'progress': self.progress,
            'message': self.message,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'result': self.result,
            'error': self.error,
            'metadata': self.metadata
        }


class OperationTracker:
    """
    Central tracker for all operations.
    Thread-safe operation tracking with progress updates.
    """
    
    def __init__(self, max_history: int = 1000):
        """
        Initialize operation tracker.
        
        Args:
            max_history: Maximum number of completed operations to keep
        """
        self.max_history = max_history
        self._operations: Dict[str, Operation] = {}
        self._lock = asyncio.Lock()
        self._subscribers: Dict[str, List[Callable]] = {}
        
    def generate_operation_id(self) -> str:
        """Generate unique operation ID."""
        return str(uuid.uuid4())
    
    async def create_operation(
        self,
        operation_type: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Create and track a new operation.
        
        Args:
            operation_type: Type of operation (scan, group, convert, etc.)
            metadata: Optional metadata dictionary
            
        Returns:
            Operation ID
        """
        operation_id = self.generate_operation_id()
        
        operation = Operation(
            operation_id=operation_id,
            operation_type=operation_type,
            metadata=metadata or {}
        )
        
        async with self._lock:
            self._operations[operation_id] = operation
            
        logger.info(f"Created operation {operation_id} of type {operation_type}")
        return operation_id
    
    async def start_operation(self, operation_id: str, message: str = "") -> None:
        """Mark operation as started."""
        async with self._lock:
            if operation_id in self._operations:
                op = self._operations[operation_id]
                op.state = OperationState.RUNNING
                op.started_at = datetime.now()
                op.message = message
                logger.info(f"Started operation {operation_id}")
                await self._notify_subscribers(operation_id)
    
    async def update_progress(
        self,
        operation_id: str,
        progress: float,
        message: str = ""
    ) -> None:
        """
        Update operation progress.
        
        Args:
            operation_id: Operation ID
            progress: Progress percentage (0.0 to 100.0)
            message: Optional progress message
        """
        async with self._lock:
            if operation_id in self._operations:
                op = self._operations[operation_id]
                op.progress = min(100.0, max(0.0, progress))
                if message:
                    op.message = message
                await self._notify_subscribers(operation_id)
    
    async def complete_operation(
        self,
        operation_id: str,
        result: Optional[Dict[str, Any]] = None,
        message: str = "Completed successfully"
    ) -> None:
        """Mark operation as completed."""
        async with self._lock:
            if operation_id in self._operations:
                op = self._operations[operation_id]
                op.state = OperationState.COMPLETED
                op.progress = 100.0
                op.completed_at = datetime.now()
                op.result = result
                op.message = message
                logger.info(f"Completed operation {operation_id}")
                await self._notify_subscribers(operation_id)
                await self._cleanup_old_operations()
    
    async def fail_operation(
        self,
        operation_id: str,
        error: str,
        message: str = "Operation failed"
    ) -> None:
        """Mark operation as failed."""
        async with self._lock:
            if operation_id in self._operations:
                op = self._operations[operation_id]
                op.state = OperationState.FAILED
                op.completed_at = datetime.now()
                op.error = error
                op.message = message
                logger.error(f"Failed operation {operation_id}: {error}")
                await self._notify_subscribers(operation_id)
    
    async def cancel_operation(self, operation_id: str) -> bool:
        """
        Cancel a pending or running operation.
        
        Returns:
            True if cancelled, False if not found or already completed
        """
        async with self._lock:
            if operation_id in self._operations:
                op = self._operations[operation_id]
                if op.state in (OperationState.PENDING, OperationState.RUNNING):
                    op.state = OperationState.CANCELLED
                    op.completed_at = datetime.now()
                    op.message = "Cancelled by user"
                    logger.info(f"Cancelled operation {operation_id}")
                    await self._notify_subscribers(operation_id)
                    return True
        return False
    
    async def get_operation(self, operation_id: str) -> Optional[Operation]:
        """Get operation by ID."""
        async with self._lock:
            return self._operations.get(operation_id)
    
    async def get_all_operations(self) -> List[Operation]:
        """Get all tracked operations."""
        async with self._lock:
            return list(self._operations.values())
    
    async def get_active_operations(self) -> List[Operation]:
        """Get all active (pending/running) operations."""
        async with self._lock:
            return [
                op for op in self._operations.values()
                if op.state in (OperationState.PENDING, OperationState.RUNNING)
            ]
    
    async def subscribe(
        self,
        operation_id: str,
        callback: Callable[[Operation], Any]
    ) -> None:
        """
        Subscribe to operation updates.
        
        Args:
            operation_id: Operation ID to subscribe to
            callback: Async callback function called on updates
        """
        if operation_id not in self._subscribers:
            self._subscribers[operation_id] = []
        self._subscribers[operation_id].append(callback)
    
    async def unsubscribe(self, operation_id: str, callback: Callable) -> None:
        """Unsubscribe from operation updates."""
        if operation_id in self._subscribers:
            self._subscribers[operation_id].remove(callback)
    
    async def _notify_subscribers(self, operation_id: str) -> None:
        """Notify all subscribers of operation update."""
        # Notify WebSocket connections
        await self._notify_websocket_clients(operation_id)
        
        # Notify callback subscribers
        if operation_id in self._subscribers:
            operation = self._operations[operation_id]
            for callback in self._subscribers[operation_id]:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(operation)
                    else:
                        callback(operation)
                except Exception as e:
                    logger.error(f"Error notifying subscriber: {e}")
    
    async def _notify_websocket_clients(self, operation_id: str) -> None:
        """Notify WebSocket clients of operation update."""
        try:
            from backend.services.websocket_manager import get_connection_manager
            
            if operation_id in self._operations:
                operation = self._operations[operation_id]
                connection_manager = get_connection_manager()
                
                await connection_manager.broadcast_operation_update(
                    operation_id,
                    operation.to_dict()
                )
        except Exception as e:
            logger.error(f"Error notifying WebSocket clients: {e}")
    
    async def _cleanup_old_operations(self) -> None:
        """Remove old completed operations to prevent memory growth."""
        completed = [
            (op_id, op) for op_id, op in self._operations.items()
            if op.state in (OperationState.COMPLETED, OperationState.FAILED, OperationState.CANCELLED)
        ]
        
        if len(completed) > self.max_history:
            # Sort by completion time and remove oldest
            completed.sort(key=lambda x: x[1].completed_at or datetime.min)
            to_remove = len(completed) - self.max_history
            
            for op_id, _ in completed[:to_remove]:
                del self._operations[op_id]
                if op_id in self._subscribers:
                    del self._subscribers[op_id]
                logger.debug(f"Removed old operation {op_id}")


# Global tracker instance
_tracker: Optional[OperationTracker] = None


def get_tracker() -> OperationTracker:
    """Get or create global operation tracker."""
    global _tracker
    if _tracker is None:
        _tracker = OperationTracker()
    return _tracker
