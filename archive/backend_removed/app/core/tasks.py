"""
Background task runner for comic sorter operations.

Executes comic_sorter.py operations with progress tracking and WebSocket updates.
"""

import sys
from pathlib import Path
import asyncio
import logging
from typing import Dict, Optional
from datetime import datetime
import uuid

# Add parent directory to import comic_sorter
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

try:
    import comic_sorter
    COMIC_SORTER_AVAILABLE = True
except ImportError:
    COMIC_SORTER_AVAILABLE = False
    logging.warning("comic_sorter.py not available - operations will be simulated")

from app.models import OperationStatus
from app.api.v1.endpoints import websocket

logger = logging.getLogger(__name__)


class OperationRunner:
    """Runs comic sorter operations with progress tracking."""
    
    def __init__(self):
        self.active_operations: Dict[str, Dict] = {}
    
    async def run_organize(
        self,
        operation_id: str,
        source_dir: str,
        dest_dir: Optional[str] = None,
        grouping_method: str = "word_based",
        threshold: int = 85,
        dry_run: bool = False
    ) -> Dict:
        """
        Run organize operation.
        
        Args:
            operation_id: Unique operation ID
            source_dir: Source directory path
            dest_dir: Destination directory path
            grouping_method: Grouping algorithm to use
            threshold: Similarity threshold (0-100)
            dry_run: Preview mode without making changes
            
        Returns:
            Operation result dict
        """
        logger.info(f"Starting organize operation: {operation_id}")
        
        # Send started status
        await websocket.send_operation_status(
            operation_id, 
            OperationStatus.RUNNING,
            {"source": source_dir, "destination": dest_dir}
        )
        
        try:
            if not COMIC_SORTER_AVAILABLE:
                # Simulate operation for demo
                await self._simulate_organize(operation_id, source_dir, dest_dir)
                return {"status": "completed", "files_processed": 0, "groups_created": 0}
            
            # Create config
            config = comic_sorter.Config()
            config.config['operation']['grouping_method'] = grouping_method
            config.config['operation']['threshold'] = threshold
            config.config['operation']['demo'] = dry_run
            
            # Stage 1: Scan files (20% progress)
            await websocket.send_progress_update(operation_id, {
                "stage": "scanning",
                "progress": 10,
                "message": "Scanning files..."
            })
            
            scanner = comic_sorter.FileScanner(config)
            files = scanner.scan(Path(source_dir))
            
            await websocket.send_progress_update(operation_id, {
                "stage": "scanning",
                "progress": 20,
                "message": f"Found {len(files)} files"
            })
            
            # Stage 2: Normalize filenames (40% progress)
            await websocket.send_progress_update(operation_id, {
                "stage": "normalizing",
                "progress": 30,
                "message": "Normalizing filenames..."
            })
            
            normalizer = comic_sorter.Normalizer(config)
            
            await websocket.send_progress_update(operation_id, {
                "stage": "normalizing",
                "progress": 40,
                "message": "Normalization complete"
            })
            
            # Stage 3: Group files (70% progress)
            await websocket.send_progress_update(operation_id, {
                "stage": "grouping",
                "progress": 50,
                "message": f"Grouping files using {grouping_method}..."
            })
            
            grouper = comic_sorter.FileGrouper(config, normalizer)
            groups = grouper.group_files(files)
            
            await websocket.send_progress_update(operation_id, {
                "stage": "grouping",
                "progress": 70,
                "message": f"Created {len(groups)} groups"
            })
            
            # Stage 4: Organize files (100% progress)
            await websocket.send_progress_update(operation_id, {
                "stage": "organizing",
                "progress": 85,
                "message": "Organizing files..."
            })
            
            organizer = comic_sorter.FileOrganizer(config, normalizer)
            dest_path = Path(dest_dir) if dest_dir else Path(source_dir)
            result = organizer.organize(groups, dest_path)
            
            await websocket.send_progress_update(operation_id, {
                "stage": "complete",
                "progress": 100,
                "message": "Organization complete"
            })
            
            # Send completion
            summary = {
                "files_scanned": len(files),
                "groups_created": len(groups),
                "files_organized": result.get("files_moved", 0),
                "dry_run": dry_run
            }
            
            await websocket.send_completion(operation_id, True, summary)
            
            return summary
            
        except Exception as e:
            logger.error(f"Organize operation failed: {e}", exc_info=True)
            await websocket.send_error(operation_id, str(e), {"traceback": str(e)})
            raise
    
    async def run_convert(
        self,
        operation_id: str,
        source_dir: str,
        target_format: str,
        dest_dir: Optional[str] = None
    ) -> Dict:
        """
        Run convert operation.
        
        Args:
            operation_id: Unique operation ID
            source_dir: Source directory path
            target_format: Target format (.cbz, .pdf, etc.)
            dest_dir: Destination directory path
            
        Returns:
            Operation result dict
        """
        logger.info(f"Starting convert operation: {operation_id}")
        
        await websocket.send_operation_status(
            operation_id,
            OperationStatus.RUNNING,
            {"source": source_dir, "target_format": target_format}
        )
        
        try:
            if not COMIC_SORTER_AVAILABLE:
                await self._simulate_convert(operation_id, source_dir, target_format)
                return {"status": "completed", "files_converted": 0}
            
            # Implementation would use comic_sorter conversion features
            await websocket.send_progress_update(operation_id, {
                "stage": "converting",
                "progress": 50,
                "message": f"Converting to {target_format}..."
            })
            
            # Simulate work
            await asyncio.sleep(2)
            
            summary = {
                "files_converted": 0,
                "target_format": target_format
            }
            
            await websocket.send_completion(operation_id, True, summary)
            
            return summary
            
        except Exception as e:
            logger.error(f"Convert operation failed: {e}", exc_info=True)
            await websocket.send_error(operation_id, str(e))
            raise
    
    async def _simulate_organize(self, operation_id: str, source: str, dest: str):
        """Simulate organize operation for demo."""
        stages = [
            (10, "Scanning files..."),
            (20, "Found 25 files"),
            (40, "Normalizing filenames..."),
            (60, "Grouping files..."),
            (80, "Created 8 groups"),
            (100, "Organization complete")
        ]
        
        for progress, message in stages:
            await websocket.send_progress_update(operation_id, {
                "stage": "simulated",
                "progress": progress,
                "message": message
            })
            await asyncio.sleep(0.5)
    
    async def _simulate_convert(self, operation_id: str, source: str, format: str):
        """Simulate convert operation for demo."""
        for progress in range(0, 101, 20):
            await websocket.send_progress_update(operation_id, {
                "stage": "converting",
                "progress": progress,
                "message": f"Converting to {format}... {progress}%"
            })
            await asyncio.sleep(0.3)


# Global operation runner
runner = OperationRunner()


async def execute_organize_operation(
    operation_id: str,
    source_dir: str,
    dest_dir: Optional[str] = None,
    grouping_method: str = "word_based",
    threshold: int = 85,
    dry_run: bool = False
):
    """Execute organize operation in background."""
    try:
        result = await runner.run_organize(
            operation_id, source_dir, dest_dir, 
            grouping_method, threshold, dry_run
        )
        return result
    except Exception as e:
        logger.error(f"Organize operation {operation_id} failed: {e}")
        return {"status": "failed", "error": str(e)}


async def execute_convert_operation(
    operation_id: str,
    source_dir: str,
    target_format: str,
    dest_dir: Optional[str] = None
):
    """Execute convert operation in background."""
    try:
        result = await runner.run_convert(
            operation_id, source_dir, target_format, dest_dir
        )
        return result
    except Exception as e:
        logger.error(f"Convert operation {operation_id} failed: {e}")
        return {"status": "failed", "error": str(e)}
