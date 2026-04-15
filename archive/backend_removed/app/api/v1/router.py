"""API v1 router configuration."""

from fastapi import APIRouter
from app.api.v1.endpoints import status, operations, config_endpoint, history, files, websocket

router = APIRouter()

# Include endpoint routers
router.include_router(status.router, prefix="/status", tags=["Status"])
router.include_router(files.router, prefix="/files", tags=["Files"])
router.include_router(operations.router, prefix="/operations", tags=["Operations"])
router.include_router(config_endpoint.router, prefix="/config", tags=["Configuration"])
router.include_router(history.router, prefix="/history", tags=["History"])
router.include_router(websocket.router, tags=["WebSocket"])
