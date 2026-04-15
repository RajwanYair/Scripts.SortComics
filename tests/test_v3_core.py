#!/usr/bin/env python3
"""Quick test for Comic Book Sorter v3.0.0 core functionality."""

import sys
import asyncio
from pathlib import Path
import tempfile
import zipfile

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from comic_sorter import (
    Config, AsyncFileScanner, Normalizer, FileGrouper,
    AsyncMetadataExtractor, AsyncDatabase, ComicSorter,
    VERSION
)


async def test_config():
    """Test Config class."""
    print("Testing Config...")
    config = Config()
    assert config.get_threshold() == 0.7
    assert config.get_operation_mode() == 'move'
    assert config.get_grouping_algorithm() == 'word_based'
    print("  ✓ Config working")


async def test_normalizer():
    """Test Normalizer class."""
    print("Testing Normalizer...")
    config = Config()
    normalizer = Normalizer(config)
    
    # Test normalization
    result = normalizer.normalize("Batman_001_2020.cbz")
    assert "Batman" in result
    assert "001" in result or "1" in result
    print(f"  ✓ Normalized: Batman_001_2020.cbz -> {result}")
    
    # Test caching
    result2 = normalizer.normalize("Batman_001_2020.cbz")
    assert result == result2
    print("  ✓ Cache working")


async def test_async_file_scanner():
    """Test AsyncFileScanner class."""
    print("Testing AsyncFileScanner...")
    config = Config()
    scanner = AsyncFileScanner(config)
    
    # Create temp directory with test files
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Create test files
        (tmpdir / "test1.cbz").write_text("test")
        (tmpdir / "test2.pdf").write_text("test")
        (tmpdir / "test3.txt").write_text("test")  # Should be ignored
        
        # Scan
        files = []
        async for file in scanner.scan(tmpdir, progress=False):
            files.append(file)
        
        assert len(files) == 2  # Only .cbz and .pdf
        print(f"  ✓ Found {len(files)} files (expected 2)")


async def test_file_grouper():
    """Test FileGrouper class."""
    print("Testing FileGrouper...")
    config = Config()
    grouper = FileGrouper(config)
    
    # Create temp files
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        files = [
            tmpdir / "Batman 001.cbz",
            tmpdir / "Batman 002.cbz",
            tmpdir / "Superman 001.cbz",
            tmpdir / "Wonder Woman 001.cbz"
        ]
        
        for file in files:
            file.write_text("test")
        
        # Group files
        groups = await grouper.group_files(files)
        
        # Should have at least 2 groups (Batman, Superman/Wonder Woman)
        assert len(groups) >= 2
        print(f"  ✓ Created {len(groups)} groups")
        for series, series_files in groups.items():
            print(f"    - {series}: {len(series_files)} files")


async def test_metadata_extractor():
    """Test AsyncMetadataExtractor class."""
    print("Testing AsyncMetadataExtractor...")
    config = Config()
    extractor = AsyncMetadataExtractor(config)
    
    # Create a fake CBZ file
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        cbz_file = tmpdir / "test.cbz"
        
        # Create valid CBZ with ComicInfo.xml
        with zipfile.ZipFile(cbz_file, 'w') as zf:
            comic_info = """<?xml version="1.0"?>
<ComicInfo>
    <Title>Test Comic</Title>
    <Series>Test Series</Series>
    <Number>1</Number>
    <PageCount>20</PageCount>
</ComicInfo>"""
            zf.writestr("ComicInfo.xml", comic_info)
        
        # Extract metadata
        metadata = await extractor.extract(cbz_file)
        
        assert metadata.title == "Test Comic"
        assert metadata.series == "Test Series"
        assert metadata.issue == 1
        assert metadata.pages == 20
        print(f"  ✓ Extracted metadata: {metadata.series} #{metadata.issue}")


async def test_async_database():
    """Test AsyncDatabase class."""
    print("Testing AsyncDatabase...")
    config = Config()
    
    # Use temp database
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        config.set('database.path', str(tmpdir / 'test.db'))
        
        db = AsyncDatabase(config)
        await db.initialize()
        
        # Test insert
        await db.execute(
            "INSERT INTO files (path, normalized_name, size) VALUES (?, ?, ?)",
            ("/test/file.cbz", "Test File.cbz", 1024)
        )
        
        # Test fetch
        result = await db.fetch_one("SELECT * FROM files WHERE path = ?", ("/test/file.cbz",))
        assert result is not None
        assert result['path'] == "/test/file.cbz"
        print(f"  ✓ Database operations working")
        
        # Test bulk insert
        records = [
            {'path': f'/test/file{i}.cbz', 'normalized_name': f'File {i}.cbz', 'size': 1024}
            for i in range(10)
        ]
        count = await db.bulk_insert('files', records)
        assert count == 10
        print(f"  ✓ Bulk insert: {count} records")
        
        await db.close()


async def test_comic_sorter_dry_run():
    """Test ComicSorter orchestrator (dry-run mode)."""
    print("Testing ComicSorter (dry-run)...")
    config = Config()
    config.set('dry_run', True)
    
    sorter = ComicSorter(config)
    await sorter.initialize()
    
    # Create temp directories with test files
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        source = tmpdir / "source"
        dest = tmpdir / "dest"
        source.mkdir()
        dest.mkdir()
        
        # Create test comic files
        files = [
            "Batman 001.cbz",
            "Batman 002.cbz",
            "Superman 001.cbz"
        ]
        
        for filename in files:
            (source / filename).write_text("test")
        
        # Run organize
        stats = await sorter.organize(source, dest, dry_run=True)
        
        assert stats['files_found'] == 3
        assert stats['groups_created'] >= 1
        print(f"  ✓ Organized {stats['files_found']} files into {stats['groups_created']} groups (dry-run)")
        
        await sorter.cleanup()


async def main():
    """Run all tests."""
    print(f"=" * 60)
    print(f"Comic Book Sorter v{VERSION} - Core Functionality Tests")
    print(f"=" * 60)
    print()
    
    tests = [
        test_config,
        test_normalizer,
        test_async_file_scanner,
        test_file_grouper,
        test_metadata_extractor,
        test_async_database,
        test_comic_sorter_dry_run,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            await test()
            passed += 1
        except Exception as e:
            print(f"  ✗ FAILED: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
        print()
    
    print("=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)
    
    return failed == 0


if __name__ == '__main__':
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
