"""History and undo endpoints."""

from fastapi import APIRouter, HTTPException
from app.models import HistoryResponse, HistoryEntry
from datetime import datetime, timedelta
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Mock history storage
history_entries = [
    {
        "operation_id": "test-001",
        "operation_type": "organize",
        "timestamp": datetime.utcnow() - timedelta(hours=2),
        "files_affected": 150,
        "can_undo": True
    },
    {
        "operation_id": "test-002",
        "operation_type": "convert",
        "timestamp": datetime.utcnow() - timedelta(hours=1),
        "files_affected": 50,
        "can_undo": True
    }
]


@router.get("/", response_model=HistoryResponse)
async def get_history(limit: int = 50, offset: int = 0):
    """
    Get operation history.
    
    Returns list of past operations with undo capability.
    """
    entries = [HistoryEntry(**entry) for entry in history_entries[offset:offset+limit]]
    
    return HistoryResponse(
        entries=entries,
        total=len(history_entries)
    )


@router.post("/{operation_id}/undo")
async def undo_operation(operation_id: str):
    """
    Undo an operation.
    
    Reverses a previous operation if possible.
    """
    # Find operation in history
    entry = next((e for e in history_entries if e["operation_id"] == operation_id), None)
    
    if not entry:
        raise HTTPException(status_code=404, detail="Operation not found in history")
    
    if not entry["can_undo"]:
        raise HTTPException(status_code=400, detail="Operation cannot be undone")
    
    # In real implementation, this would call comic_sorter.py undo functionality
    logger.info(f"Undoing operation: {operation_id}")
    
    entry["can_undo"] = False  # Mark as undone
    
    return {
        "message": "Operation undone successfully",
        "operation_id": operation_id,
        "files_restored": entry["files_affected"]
    }


@router.delete("/")
async def clear_history():
    """
    Clear operation history.
    
    Removes all entries from history (cannot undo after this).
    """
    count = len(history_entries)
    history_entries.clear()
    
    logger.info(f"Cleared history: {count} entries removed")
    
    return {
        "message": "History cleared",
        "entries_removed": count
    }
