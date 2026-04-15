"""
Tests for AsyncFileScanner class.

Tests async file scanning, recursive mode, format filtering,
and error handling.
"""

import pytest
from pathlib import Path

from comic_sorter.config import Config
from comic_sorter.core.scanner import AsyncFileScanner, FileInfo


@pytest.fixture
def mock_config():
    """Create a mock config for testing."""
    config = Config()
    return config


@pytest.fixture
def scanner(mock_config):
    """Create an AsyncFileScanner instance."""
    return AsyncFileScanner(mock_config)


@pytest.fixture
def test_files(tmp_path):
    """Create test files in temp directory."""
    # Create comic files
    (tmp_path / "batman_001.cbz").touch()
    (tmp_path / "batman_002.cbz").touch()
    (tmp_path / "superman_001.cbr").touch()
    (tmp_path / "spiderman_001.pdf").touch()
    
    # Create non-comic files
    (tmp_path / "readme.txt").touch()
    (tmp_path / "cover.jpg").touch()
    
    # Create subdirectory with files
    subdir = tmp_path / "series1"
    subdir.mkdir()
    (subdir / "issue_001.cbz").touch()
    (subdir / "issue_002.cbz").touch()
    
    return tmp_path


class TestScannerInitialization:
    """Test scanner initialization."""
    
    def test_init(self, mock_config):
        """Test AsyncFileScanner initialization."""
        scanner = AsyncFileScanner(mock_config)
        assert scanner.config == mock_config
        assert isinstance(scanner.supported_formats, set)
        assert len(scanner.supported_formats) > 0
        
    def test_supported_formats(self, scanner):
        """Test that common formats are supported."""
        assert '.cbz' in scanner.supported_formats
        assert '.cbr' in scanner.supported_formats
        assert '.pdf' in scanner.supported_formats


class TestBasicScanning:
    """Test basic scanning functionality."""
    
    @pytest.mark.asyncio
    async def test_scan_finds_files(self, scanner, test_files):
        """Test that scan finds comic files."""
        files = []
        async for file in scanner.scan(test_files, progress=False):
            files.append(file)
        
        # Should find at least 4 comic files (not txt/jpg)
        assert len(files) >= 4
        
        # All should be Path objects
        assert all(isinstance(f, Path) for f in files)
        
    @pytest.mark.asyncio
    async def test_scan_filters_by_format(self, scanner, test_files):
        """Test that scan filters by supported formats."""
        files = []
        async for file in scanner.scan(test_files, progress=False):
            files.append(file)
        
        # Should not include txt or jpg files
        assert not any(f.suffix == '.txt' for f in files)
        assert not any(f.suffix == '.jpg' for f in files)
        
    @pytest.mark.asyncio
    async def test_scan_empty_directory(self, scanner, tmp_path):
        """Test scanning empty directory."""
        empty_dir = tmp_path / "empty"
        empty_dir.mkdir()
        
        files = []
        async for file in scanner.scan(empty_dir, progress=False):
            files.append(file)
        
        assert len(files) == 0
        
    @pytest.mark.asyncio
    async def test_scan_nonexistent_directory(self, scanner, tmp_path):
        """Test scanning non-existent directory."""
        nonexistent = tmp_path / "does_not_exist"
        
        files = []
        async for file in scanner.scan(nonexistent, progress=False):
            files.append(file)
        
        # Should return empty (not crash)
        assert len(files) == 0


class TestRecursiveScanning:
    """Test recursive directory scanning."""
    
    @pytest.mark.asyncio
    async def test_recursive_finds_subdirs(self, scanner, test_files):
        """Test that recursive scan finds files in subdirectories."""
        scanner.recursive = True  # Override default
        
        files = []
        async for file in scanner.scan(test_files, progress=False):
            files.append(file)
        
        # Should find files in subdirectory
        subdir_files = [f for f in files if 'series1' in str(f)]
        assert len(subdir_files) >= 2
        
    @pytest.mark.asyncio
    async def test_non_recursive_ignores_subdirs(self, scanner, test_files):
        """Test that non-recursive scan ignores subdirectories."""
        scanner.recursive = False  # Override default
        
        files = []
        async for file in scanner.scan(test_files, progress=False):
            files.append(file)
        
        # Should not find files in subdirectory
        subdir_files = [f for f in files if 'series1' in str(f)]
        assert len(subdir_files) == 0


class TestScanWithStats:
    """Test scanning with file statistics."""
    
    @pytest.mark.asyncio
    async def test_scan_with_stats(self, scanner, test_files):
        """Test scan_with_stats returns FileInfo objects."""
        file_infos = await scanner.scan_with_stats(test_files)
        
        assert len(file_infos) > 0
        assert all(isinstance(fi, FileInfo) for fi in file_infos)
        
    @pytest.mark.asyncio
    async def test_file_info_has_path(self, scanner, test_files):
        """Test that FileInfo contains path."""
        file_infos = await scanner.scan_with_stats(test_files)
        
        for fi in file_infos:
            assert isinstance(fi.path, Path)
            assert fi.path.exists()
            
    @pytest.mark.asyncio
    async def test_file_info_has_size(self, scanner, test_files):
        """Test that FileInfo contains size."""
        file_infos = await scanner.scan_with_stats(test_files)
        
        for fi in file_infos:
            assert isinstance(fi.size, int)
            assert fi.size >= 0
            
    @pytest.mark.asyncio
    async def test_file_info_has_metadata(self, scanner, test_files):
        """Test that FileInfo contains metadata."""
        file_infos = await scanner.scan_with_stats(test_files)
        
        for fi in file_infos:
            assert isinstance(fi.metadata, dict)
            assert 'mtime' in fi.metadata


class TestProgressTracking:
    """Test progress bar functionality."""
    
    @pytest.mark.asyncio
    async def test_scan_with_progress_enabled(self, scanner, test_files):
        """Test that progress=True doesn't crash."""
        files = []
        async for file in scanner.scan(test_files, progress=True):
            files.append(file)
        
        # Should work (tqdm may or may not be installed)
        assert len(files) > 0
        
    @pytest.mark.asyncio
    async def test_scan_with_progress_disabled(self, scanner, test_files):
        """Test that progress=False works."""
        files = []
        async for file in scanner.scan(test_files, progress=False):
            files.append(file)
        
        assert len(files) > 0


class TestErrorHandling:
    """Test error handling and edge cases."""
    
    @pytest.mark.asyncio
    async def test_scan_handles_permission_errors(self, scanner, tmp_path):
        """Test that scan handles permission errors gracefully."""
        # This test may not work on all platforms
        restricted = tmp_path / "restricted"
        restricted.mkdir()
        (restricted / "file.cbz").touch()
        
        # Try to make it unreadable (may not work on Windows)
        try:
            restricted.chmod(0o000)
            
            files = []
            async for file in scanner.scan(tmp_path, progress=False):
                files.append(file)
            
            # Should not crash
            assert isinstance(files, list)
            
        finally:
            # Restore permissions for cleanup
            try:
                restricted.chmod(0o755)
            except:
                pass
    
    @pytest.mark.asyncio
    async def test_scan_handles_deleted_files(self, scanner, tmp_path):
        """Test that scan handles files deleted during scan."""
        test_file = tmp_path / "temp.cbz"
        test_file.touch()
        
        files = []
        async for file in scanner.scan(tmp_path, progress=False):
            files.append(file)
            # Delete file during iteration
            if test_file.exists():
                test_file.unlink()
        
        # Should not crash
        assert isinstance(files, list)


class TestFormatFiltering:
    """Test format filtering functionality."""
    
    @pytest.mark.asyncio
    async def test_filters_cbz_files(self, mock_config, tmp_path):
        """Test filtering for .cbz files only."""
        (tmp_path / "file1.cbz").touch()
        (tmp_path / "file2.cbr").touch()
        (tmp_path / "file3.pdf").touch()
        
        scanner = AsyncFileScanner(mock_config)
        scanner.supported_formats = {'.cbz'}  # Override default
        
        files = []
        async for file in scanner.scan(tmp_path, progress=False):
            files.append(file)
        
        assert len(files) == 1
        assert files[0].suffix == '.cbz'
        
    @pytest.mark.asyncio
    async def test_case_insensitive_filtering(self, scanner, tmp_path):
        """Test that format filtering is case-insensitive."""
        # Use different filenames (Windows treats same name with different case as same file)
        (tmp_path / "file1.CBZ").touch()
        (tmp_path / "file2.cbz").touch()
        
        files = []
        async for file in scanner.scan(tmp_path, progress=False):
            files.append(file)
        
        # Should find both despite different case
        assert len(files) == 2


class TestPerformance:
    """Test performance characteristics."""
    
    @pytest.mark.asyncio
    async def test_handles_many_files(self, scanner, tmp_path):
        """Test scanning directory with many files."""
        # Create 100 files
        for i in range(100):
            (tmp_path / f"file_{i:03d}.cbz").touch()
        
        files = []
        async for file in scanner.scan(tmp_path, progress=False):
            files.append(file)
        
        assert len(files) == 100
        
    @pytest.mark.asyncio
    async def test_scan_is_async(self, scanner, tmp_path):
        """Test that scan is truly async (doesn't block)."""
        # Create some files
        for i in range(10):
            (tmp_path / f"file_{i:03d}.cbz").touch()
        
        # Should be able to start iteration without blocking
        iterator = scanner.scan(tmp_path, progress=False)
        
        # Get first item - should not block for all files
        first_file = await iterator.__anext__()
        assert isinstance(first_file, Path)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
