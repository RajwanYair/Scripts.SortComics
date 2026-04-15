"""
Main comic organizer orchestrator.

Coordinates all components to perform comic organization workflows.
"""

import asyncio
import logging
import shutil
import time
from collections import defaultdict
from pathlib import Path
from typing import Optional

from ..config import Config
from ..core.scanner import AsyncFileScanner
from ..core.normalizer import Normalizer
from ..core.grouper import FileGrouper
from ..extractors.metadata import AsyncMetadataExtractor
from ..storage.database import AsyncDatabase
from ..utils import ensure_directory


def lazy_import_tqdm():
    """Lazy import tqdm for progress bars."""
    try:
        import tqdm
        return tqdm
    except ImportError:
        return None


def compute_file_hash(file_path: Path) -> Optional[str]:
    """Compute SHA256 hash of file content."""
    import hashlib
    try:
        sha256 = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                sha256.update(chunk)
        return sha256.hexdigest()
    except Exception as e:
        logging.error(f"Failed to hash {file_path}: {e}")
        return None


class ComicSorter:
    """Main application orchestrator (v3.0.0).
    
    Coordinates all components to perform comic organization.
    
    Features:
        - Async workflow orchestration
        - Progress tracking
        - Error handling
        - Dry-run support
        - Undo/rollback (via history)
        
    Example:
        >>> config = Config()
        >>> sorter = ComicSorter(config)
        >>> await sorter.initialize()
        >>> await sorter.organize(Path('/comics'), Path('/organized'))
    """
    
    def __init__(self, config: Config):
        """Initialize comic sorter.
        
        Args:
            config: Configuration object
        """
        self.config = config
        self.scanner = AsyncFileScanner(config)
        self.normalizer = Normalizer(config)
        self.grouper = FileGrouper(config)
        self.extractor = AsyncMetadataExtractor(config)
        self.database = None  # Database optional for now
    
    async def initialize(self) -> None:
        """Initialize all components."""
        if self.database:
            await self.database.initialize()
        logging.info("ComicSorter initialized successfully")
    
    async def organize(self, source: Path, dest: Path, dry_run: bool = None) -> dict:
        """Organize comics from source to destination.
        
        Args:
            source: Source directory
            dest: Destination directory
            dry_run: Preview mode (uses config default if None)
            
        Returns:
            Statistics dictionary
        """
        dry_run = dry_run if dry_run is not None else False  # Default to live mode
        
        logging.info(f"Organizing comics from {source} to {dest}")
        logging.info(f"Mode: {'DRY RUN' if dry_run else 'LIVE'}")
        
        # Step 1: Scan files
        print("\n📂 Scanning files...")
        files = []
        async for file in self.scanner.scan(source, progress=True):
            files.append(file)
        
        print(f"   Found {len(files)} files")
        
        if not files:
            logging.warning("No files found")
            return {'files_found': 0}
        
        # Step 2: Group files
        print("\n🔗 Grouping files by series...")
        groups = await self.grouper.group_files(files)
        print(f"   Created {len(groups)} groups")
        
        # Step 3: Extract metadata (async)
        print("\n📝 Extracting metadata...")
        metadata_map = {}
        tqdm = lazy_import_tqdm()
        if tqdm:
            pbar = tqdm.tqdm(total=len(files), desc="Extracting", unit="file")
        else:
            pbar = None
        
        async for file, metadata in self.extractor.extract_batch(files):
            metadata_map[file] = metadata
            if pbar:
                pbar.update(1)
        
        if pbar:
            pbar.close()
        
        # Step 4: Organize files
        print("\n📁 Organizing files...")
        stats = {
            'files_found': len(files),
            'groups_created': len(groups),
            'files_moved': 0,
            'files_skipped': 0,
            'errors': 0
        }
        
        for series, series_files in groups.items():
            series_dir = dest / series
            
            if not dry_run:
                ensure_directory(series_dir)
            
            for file in series_files:
                try:
                    normalized = self.normalizer.normalize(file.name)
                    dest_file = series_dir / normalized
                    
                    if dry_run:
                        print(f"   [DRY RUN] {file.name} -> {series}/{normalized}")
                        stats['files_moved'] += 1
                    else:
                        # Perform move/copy based on config
                        mode = 'move'  # Default operation mode
                        if mode == 'move':
                            shutil.move(str(file), str(dest_file))
                        elif mode == 'copy':
                            shutil.copy2(str(file), str(dest_file))
                        
                        stats['files_moved'] += 1
                        
                        # Store in database
                        if self.database:
                            await self.database.execute(
                                "INSERT OR REPLACE INTO operations (operation_type, source_path, dest_path, status, timestamp) VALUES (?, ?, ?, ?, ?)",
                                (mode, str(file), str(dest_file), 'completed', time.time())
                            )
                
                except Exception as e:
                    logging.error(f"Failed to process {file}: {e}")
                    stats['errors'] += 1
        
        # Summary
        print("\n✅ Organization complete!")
        print(f"   Files found: {stats['files_found']}")
        print(f"   Groups: {stats['groups_created']}")
        print(f"   Files processed: {stats['files_moved']}")
        print(f"   Errors: {stats['errors']}")
        
        return stats
    
    async def cleanup(self) -> None:
        """Cleanup resources."""
        if self.database:
            await self.database.close()


__all__ = [
    "ComicSorter",
]
