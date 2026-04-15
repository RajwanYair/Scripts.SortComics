"""
Service layer that wraps comic_sorter.py functionality.
Provides async interfaces to the core comic sorter library.
"""
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
import asyncio
from datetime import datetime

# Import the main comic_sorter module
# Add parent directory to path to import comic_sorter.py
root_dir = Path(__file__).parent.parent.parent
sys.path.insert(0, str(root_dir))

try:
    import comic_sorter
except ImportError as e:
    raise ImportError(
        f"Could not import comic_sorter.py. Ensure it exists in {root_dir}. Error: {e}"
    )


class ComicSorterService:
    """
    Service wrapper around comic_sorter.py classes.
    Provides async interfaces for web API usage.
    """
    
    def __init__(self, config_path: Optional[Path] = None):
        """
        Initialize the service with a config file.
        
        Args:
            config_path: Path to comic_sorter_config.yaml. If None, uses default.
        """
        self.config_path = config_path or (root_dir / "comic_sorter_config.yaml")
        self._config: Optional[comic_sorter.Config] = None
        self._scanner: Optional[comic_sorter.FileScanner] = None
        self._grouper: Optional[comic_sorter.FileGrouper] = None
        self._converter: Optional[comic_sorter.FormatConverter] = None
        
    @property
    def config(self) -> comic_sorter.Config:
        """Lazy load configuration."""
        if self._config is None:
            self._config = comic_sorter.Config(str(self.config_path))
        return self._config
    
    @property
    def scanner(self) -> comic_sorter.FileScanner:
        """Lazy load file scanner."""
        if self._scanner is None:
            self._scanner = comic_sorter.FileScanner(self.config)
        return self._scanner
    
    @property
    def grouper(self) -> comic_sorter.FileGrouper:
        """Lazy load file grouper."""
        if self._grouper is None:
            self._grouper = comic_sorter.FileGrouper(self.config)
        return self._grouper
    
    @property
    def converter(self) -> comic_sorter.FormatConverter:
        """Lazy load format converter."""
        if self._converter is None:
            self._converter = comic_sorter.FormatConverter(self.config)
        return self._converter
    
    async def scan_directory(
        self,
        directory: str,
        recursive: bool = True,
        file_types: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Scan a directory for comic files asynchronously.
        
        Args:
            directory: Directory path to scan
            recursive: Whether to scan subdirectories
            file_types: List of file extensions to scan for
            
        Returns:
            Dictionary with scan results
        """
        start_time = datetime.now()
        
        # Run the blocking scan operation in executor
        loop = asyncio.get_event_loop()
        files = await loop.run_in_executor(
            None,
            self.scanner.scan,
            directory,
            recursive,
            file_types or ['.cbz', '.cbr', '.pdf', '.epub']
        )
        
        end_time = datetime.now()
        scan_time = (end_time - start_time).total_seconds()
        
        # Format results
        file_info = []
        for file_path in files:
            path_obj = Path(file_path)
            stat = path_obj.stat()
            file_info.append({
                'path': str(file_path),
                'size': stat.st_size,
                'modified': datetime.fromtimestamp(stat.st_mtime),
                'format': path_obj.suffix[1:].upper()
            })
        
        return {
            'success': True,
            'total_files': len(files),
            'files': file_info,
            'scan_time': scan_time
        }
    
    async def group_files(
        self,
        files: List[str],
        algorithm: str = 'simple',
        threshold: float = 0.7,
        preview: bool = False
    ) -> Dict[str, Any]:
        """
        Group files by series asynchronously.
        
        Args:
            files: List of file paths to group
            algorithm: Grouping algorithm to use
            threshold: Similarity threshold
            preview: If True, don't modify files
            
        Returns:
            Dictionary with grouping results
        """
        start_time = datetime.now()
        
        # Run grouping in executor
        loop = asyncio.get_event_loop()
        groups = await loop.run_in_executor(
            None,
            self.grouper.group_files,
            files,
            algorithm,
            threshold
        )
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        
        # Format results
        group_info = []
        for group_id, group_files in enumerate(groups):
            # Try to extract series name from first file
            normalizer = comic_sorter.Normalizer(self.config)
            series_name = normalizer.extract_series_name(group_files[0]) if group_files else None
            
            group_info.append({
                'group_id': group_id,
                'files': group_files,
                'series_name': series_name,
                'issue_count': len(group_files)
            })
        
        return {
            'success': True,
            'total_groups': len(groups),
            'groups': group_info,
            'processing_time': processing_time
        }
    
    async def convert_files(
        self,
        files: List[str],
        target_format: str,
        output_dir: Optional[str] = None,
        preview: bool = False,
        overwrite: bool = False
    ) -> Dict[str, Any]:
        """
        Convert files to target format asynchronously.
        
        Args:
            files: List of file paths to convert
            target_format: Target format (cbz, cbr, pdf, epub)
            output_dir: Output directory (None = same as source)
            preview: If True, don't actually convert
            overwrite: If True, overwrite existing files
            
        Returns:
            Dictionary with conversion results
        """
        start_time = datetime.now()
        
        if preview:
            # Just return what would be converted
            output_files = [
                str(Path(f).with_suffix(f'.{target_format}'))
                for f in files
            ]
            return {
                'success': True,
                'converted_files': 0,
                'failed_files': 0,
                'output_files': output_files,
                'processing_time': 0.0,
                'message': 'Preview mode - no files converted'
            }
        
        # Run conversion in executor
        loop = asyncio.get_event_loop()
        results = await loop.run_in_executor(
            None,
            self._convert_files_sync,
            files,
            target_format,
            output_dir,
            overwrite
        )
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        
        results['processing_time'] = processing_time
        return results
    
    def _convert_files_sync(
        self,
        files: List[str],
        target_format: str,
        output_dir: Optional[str],
        overwrite: bool
    ) -> Dict[str, Any]:
        """Synchronous file conversion helper."""
        output_files = []
        failed_files = 0
        errors = []
        
        for file_path in files:
            try:
                output_path = self.converter.convert(
                    file_path,
                    target_format,
                    output_dir,
                    overwrite
                )
                output_files.append(str(output_path))
            except Exception as e:
                failed_files += 1
                errors.append(f"{file_path}: {str(e)}")
        
        return {
            'success': failed_files == 0,
            'converted_files': len(output_files),
            'failed_files': failed_files,
            'output_files': output_files,
            'errors': errors if errors else None
        }
    
    async def get_config(self) -> Dict[str, Any]:
        """Get current configuration."""
        return {
            'success': True,
            'config': self.config.config,
            'profiles': list(self.config.config.get('profiles', {}).keys()),
            'current_profile': self.config.current_profile
        }
    
    async def update_config(
        self,
        config_updates: Dict[str, Any],
        profile: Optional[str] = None
    ) -> Dict[str, Any]:
        """Update configuration."""
        try:
            if profile:
                # Update specific profile
                if 'profiles' not in self.config.config:
                    self.config.config['profiles'] = {}
                self.config.config['profiles'][profile] = config_updates
            else:
                # Update main config
                self.config.config.update(config_updates)
            
            # Save to file
            self.config.save()
            
            return {
                'success': True,
                'message': f'Configuration updated successfully'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


# Global service instance
_service: Optional[ComicSorterService] = None


def get_service(config_path: Optional[Path] = None) -> ComicSorterService:
    """Get or create the global service instance."""
    global _service
    if _service is None:
        _service = ComicSorterService(config_path)
    return _service
