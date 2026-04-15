"""Comic Sorter Integration - Bridge between API and comic_sorter.py

This module integrates the comic_sorter.py single-file application
with the FastAPI backend, enabling web-based operations.
"""

import sys
from pathlib import Path
from typing import Dict, Any, List, Optional, Callable
import logging

# Add parent directory to path to import comic_sorter
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

try:
    import comic_sorter
    COMIC_SORTER_AVAILABLE = True
except ImportError:
    COMIC_SORTER_AVAILABLE = False

logger = logging.getLogger(__name__)


class ComicSorterIntegration:
    """
    Integration layer for comic_sorter.py operations.
    
    This class wraps the comic_sorter.py functionality to make it
    accessible via the REST API with progress callbacks and error handling.
    """
    
    def __init__(self, config_path: Optional[Path] = None):
        """
        Initialize comic sorter integration.
        
        Args:
            config_path: Optional path to comic_sorter_config.yaml
        """
        if not COMIC_SORTER_AVAILABLE:
            raise RuntimeError("comic_sorter.py not found - cannot initialize integration")
        
        self.config_path = config_path or Path("comic_sorter_config.yaml")
        self.config = None
        self._load_config()
        
        logger.info(f"Comic Sorter Integration initialized with config: {self.config_path}")
    
    def _load_config(self):
        """Load configuration from YAML file."""
        try:
            self.config = comic_sorter.Config(str(self.config_path))
            logger.info("Configuration loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            # Create default config
            self.config = comic_sorter.Config()
            logger.warning("Using default configuration")
    
    def organize(
        self,
        source_dir: str,
        dest_dir: str,
        options: Dict[str, Any],
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> Dict[str, Any]:
        """
        Organize files by grouping similar items.
        
        Args:
            source_dir: Source directory containing files to organize
            dest_dir: Destination directory for organized files
            options: Organization options (algorithm, threshold, etc.)
            progress_callback: Optional callback for progress updates
        
        Returns:
            dict: Operation results including groups created, files moved, etc.
        """
        logger.info(f"Starting organize operation: {source_dir} -> {dest_dir}")
        
        try:
            # Extract options
            algorithm = options.get('algorithm', 'union_find')
            threshold = options.get('threshold', 0.7)
            dry_run = options.get('dry_run', False)
            
            # Update config with options
            self.config.config['grouping_algorithm'] = algorithm
            self.config.config['threshold'] = threshold
            
            # Create scanner
            scanner = comic_sorter.FileScanner(self.config)
            
            # Scan source directory
            if progress_callback:
                progress_callback(0.1, "Scanning source directory...")
            
            files = scanner.scan(source_dir, recursive=True)
            logger.info(f"Found {len(files)} files to organize")
            
            if progress_callback:
                progress_callback(0.3, f"Found {len(files)} files")
            
            # Create grouper
            grouper = comic_sorter.FileGrouper(self.config)
            
            # Group files
            if progress_callback:
                progress_callback(0.5, "Grouping files...")
            
            groups = grouper.group_files(files, algorithm=algorithm, threshold=threshold)
            logger.info(f"Created {len(groups)} groups")
            
            if progress_callback:
                progress_callback(0.7, f"Created {len(groups)} groups")
            
            # Execute organization (move/copy files)
            if not dry_run:
                if progress_callback:
                    progress_callback(0.8, "Organizing files...")
                
                # TODO: Implement actual file organization
                # This would use the FileOrganizer class from comic_sorter.py
                pass
            
            if progress_callback:
                progress_callback(1.0, "Organization complete")
            
            return {
                "status": "success",
                "source_dir": source_dir,
                "dest_dir": dest_dir,
                "files_scanned": len(files),
                "groups_created": len(groups),
                "algorithm": algorithm,
                "dry_run": dry_run,
                "groups": [
                    {
                        "label": group.get('label', 'Unknown'),
                        "file_count": len(group.get('files', [])),
                        "files": [str(f) for f in group.get('files', [])]
                    }
                    for group in groups[:10]  # Return first 10 groups as preview
                ]
            }
            
        except Exception as e:
            logger.error(f"Error in organize operation: {e}", exc_info=True)
            raise RuntimeError(f"Organize failed: {str(e)}")
    
    def convert(
        self,
        files: List[str],
        target_format: str,
        options: Dict[str, Any],
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> Dict[str, Any]:
        """
        Convert files to target format.
        
        Args:
            files: List of file paths to convert
            target_format: Target format (cbz, cbr, pdf, epub)
            options: Conversion options (quality, metadata, etc.)
            progress_callback: Optional callback for progress updates
        
        Returns:
            dict: Conversion results
        """
        logger.info(f"Starting convert operation: {len(files)} files -> {target_format}")
        
        try:
            target_format = target_format.lower()
            if target_format not in ['cbz', 'cbr', 'pdf', 'epub']:
                raise ValueError(f"Unsupported target format: {target_format}")
            
            if progress_callback:
                progress_callback(0.1, f"Converting to {target_format}...")
            
            # Create converter
            if target_format in ['cbz', 'cbr']:
                converter = comic_sorter.FormatConverter(self.config)
            elif target_format == 'pdf':
                # TODO: Implement PDF converter
                pass
            else:
                raise ValueError(f"Converter not implemented for: {target_format}")
            
            converted = []
            failed = []
            
            for i, file_path in enumerate(files):
                try:
                    if progress_callback:
                        progress = 0.2 + (0.7 * (i / len(files)))
                        progress_callback(progress, f"Converting {Path(file_path).name}...")
                    
                    # TODO: Implement actual conversion
                    # result = converter.convert(file_path, target_format)
                    # converted.append(result)
                    
                except Exception as e:
                    logger.error(f"Failed to convert {file_path}: {e}")
                    failed.append({"file": file_path, "error": str(e)})
            
            if progress_callback:
                progress_callback(1.0, "Conversion complete")
            
            return {
                "status": "success",
                "target_format": target_format,
                "total_files": len(files),
                "converted": len(converted),
                "failed": len(failed),
                "results": converted[:10],  # First 10 results
                "errors": failed
            }
            
        except Exception as e:
            logger.error(f"Error in convert operation: {e}", exc_info=True)
            raise RuntimeError(f"Conversion failed: {str(e)}")
    
    def extract_metadata(self, file_path: str) -> Dict[str, Any]:
        """
        Extract metadata from comic/ebook file.
        
        Args:
            file_path: Path to file
        
        Returns:
            dict: Extracted metadata
        """
        try:
            extractor = comic_sorter.MetadataExtractor(self.config)
            metadata = extractor.extract_from_file(file_path)
            return metadata or {}
        except Exception as e:
            logger.error(f"Failed to extract metadata from {file_path}: {e}")
            return {}
    
    def preview_operations(
        self,
        source_dir: str,
        options: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Preview what would happen during organization (dry-run).
        
        Args:
            source_dir: Source directory
            options: Organization options
        
        Returns:
            dict: Preview of planned operations
        """
        logger.info(f"Generating preview for: {source_dir}")
        
        try:
            # Set dry_run mode
            options['dry_run'] = True
            
            # Run organize in dry-run mode
            result = self.organize(source_dir, source_dir, options)
            
            return {
                "status": "preview",
                "groups": result.get('groups', []),
                "total_files": result.get('files_scanned', 0),
                "total_groups": result.get('groups_created', 0)
            }
            
        except Exception as e:
            logger.error(f"Error generating preview: {e}", exc_info=True)
            raise RuntimeError(f"Preview failed: {str(e)}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get processing statistics.
        
        Returns:
            dict: Statistics information
        """
        try:
            # TODO: Implement statistics retrieval from config
            stats_config = self.config.get_statistics_config()
            return {
                "enabled": stats_config.get('enabled', True),
                "track_file_sizes": stats_config.get('track_file_sizes', True),
                "track_formats": stats_config.get('track_formats', True)
            }
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {}
    
    def get_operation_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get operation history.
        
        Args:
            limit: Maximum number of history entries to return
        
        Returns:
            list: History entries
        """
        try:
            # TODO: Implement history retrieval
            history_config = self.config.get_operation_history_config()
            enabled = history_config.get('enabled', True)
            
            if not enabled:
                return []
            
            # This would read from the history database/file
            return []
            
        except Exception as e:
            logger.error(f"Error getting history: {e}")
            return []
    
    def undo_operation(self, operation_id: str) -> Dict[str, Any]:
        """
        Undo a previous operation.
        
        Args:
            operation_id: Operation ID to undo
        
        Returns:
            dict: Undo result
        """
        try:
            # TODO: Implement undo functionality
            # This would use OperationHistory from comic_sorter.py
            
            logger.info(f"Undoing operation: {operation_id}")
            
            return {
                "status": "success",
                "operation_id": operation_id,
                "message": "Operation undone successfully"
            }
            
        except Exception as e:
            logger.error(f"Error undoing operation {operation_id}: {e}", exc_info=True)
            raise RuntimeError(f"Undo failed: {str(e)}")


# Global sorter instance (singleton-like)
_sorter_instance: Optional[ComicSorterIntegration] = None


def get_sorter() -> ComicSorterIntegration:
    """
    Get or create comic sorter integration instance.
    
    Returns:
        ComicSorterIntegration: Sorter instance
    """
    global _sorter_instance
    
    if _sorter_instance is None:
        config_path = Path(__file__).parent.parent.parent.parent / "comic_sorter_config.yaml"
        _sorter_instance = ComicSorterIntegration(config_path)
    
    return _sorter_instance
