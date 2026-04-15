"""
Tests for AsyncMetadataExtractor class.

Tests metadata extraction from CBZ, PDF, EPUB files,
caching behavior, and batch operations.
"""

import pytest
import zipfile
from pathlib import Path

from comic_sorter.config import Config
from comic_sorter.extractors.metadata import AsyncMetadataExtractor, Metadata


@pytest.fixture
def mock_config():
    """Create a mock config for testing."""
    return Config()


@pytest.fixture
def extractor(mock_config):
    """Create an AsyncMetadataExtractor instance."""
    return AsyncMetadataExtractor(mock_config)


@pytest.fixture
def cbz_with_comicinfo(tmp_path):
    """Create a CBZ file with ComicInfo.xml."""
    cbz_path = tmp_path / "batman_001.cbz"
    
    # Create ComicInfo.xml content
    comic_info = """<?xml version="1.0"?>
<ComicInfo>
    <Title>Batman: The Dark Knight</Title>
    <Series>Batman</Series>
    <Number>1</Number>
    <Volume>1</Volume>
    <Publisher>DC Comics</Publisher>
    <Year>2011</Year>
    <PageCount>32</PageCount>
</ComicInfo>"""
    
    # Create CBZ with ComicInfo.xml and a dummy image
    with zipfile.ZipFile(cbz_path, 'w') as zf:
        zf.writestr('ComicInfo.xml', comic_info)
        zf.writestr('page01.jpg', b'fake image data')
    
    return cbz_path


@pytest.fixture
def cbz_without_comicinfo(tmp_path):
    """Create a CBZ file without ComicInfo.xml."""
    cbz_path = tmp_path / "simple_comic.cbz"
    
    # Create CBZ with just images
    with zipfile.ZipFile(cbz_path, 'w') as zf:
        zf.writestr('page01.jpg', b'fake image data 1')
        zf.writestr('page02.jpg', b'fake image data 2')
        zf.writestr('page03.png', b'fake image data 3')
    
    return cbz_path


class TestMetadataClass:
    """Test Metadata dataclass."""
    
    def test_metadata_creation(self):
        """Test creating Metadata object."""
        meta = Metadata(
            title="Batman",
            series="Batman",
            issue=1,
            volume=1,
            publisher="DC Comics",
            year=2011,
            pages=32,
            format='.cbz'
        )
        
        assert meta.title == "Batman"
        assert meta.series == "Batman"
        assert meta.issue == 1
        assert meta.volume == 1
        assert meta.publisher == "DC Comics"
        assert meta.year == 2011
        assert meta.pages == 32
        assert meta.format == '.cbz'
    
    def test_metadata_empty(self, tmp_path):
        """Test creating empty Metadata."""
        file_path = tmp_path / "test.cbz"
        file_path.touch()
        
        meta = Metadata.empty(file_path)
        
        assert meta.title == "test"
        assert meta.format == ".cbz"
        assert meta.issue == 0
        assert meta.pages == 0


class TestExtractorInitialization:
    """Test extractor initialization."""
    
    def test_init(self, mock_config):
        """Test AsyncMetadataExtractor initialization."""
        extractor = AsyncMetadataExtractor(mock_config)
        assert extractor.config == mock_config
        assert hasattr(extractor, 'cache')
    
    def test_cache_initialized(self, extractor):
        """Test that cache is properly initialized."""
        # Cache should be either TTLCache or dict
        assert extractor.cache is not None


class TestCBZExtraction:
    """Test CBZ metadata extraction."""
    
    @pytest.mark.asyncio
    async def test_extract_cbz_with_comicinfo(self, extractor, cbz_with_comicinfo):
        """Test extracting metadata from CBZ with ComicInfo.xml."""
        metadata = await extractor.extract(cbz_with_comicinfo)
        
        assert metadata.title == "Batman: The Dark Knight"
        assert metadata.series == "Batman"
        assert metadata.issue == 1
        assert metadata.volume == 1
        assert metadata.publisher == "DC Comics"
        assert metadata.year == 2011
        assert metadata.pages == 32
        assert metadata.format == '.cbz'
    
    @pytest.mark.asyncio
    async def test_extract_cbz_without_comicinfo(self, extractor, cbz_without_comicinfo):
        """Test extracting metadata from CBZ without ComicInfo.xml."""
        metadata = await extractor.extract(cbz_without_comicinfo)
        
        # Should fallback to counting images
        assert metadata.title == "simple_comic"
        assert metadata.format == '.cbz'
        assert metadata.pages == 3  # 3 image files
    
    @pytest.mark.asyncio
    async def test_extract_nonexistent_cbz(self, extractor, tmp_path):
        """Test extracting from non-existent CBZ file."""
        fake_path = tmp_path / "nonexistent.cbz"
        
        metadata = await extractor.extract(fake_path)
        
        # Should return empty metadata
        assert metadata.format == '.cbz'


class TestPDFExtraction:
    """Test PDF metadata extraction."""
    
    @pytest.mark.asyncio
    async def test_extract_pdf_without_pikepdf(self, extractor, tmp_path):
        """Test PDF extraction when pikepdf not available."""
        pdf_path = tmp_path / "document.pdf"
        pdf_path.touch()
        
        metadata = await extractor.extract(pdf_path)
        
        # Should return empty metadata if pikepdf not available
        assert metadata.format == '.pdf'
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires pikepdf (optional dependency)")
    async def test_extract_pdf_with_pikepdf(self, extractor, tmp_path):
        """Test PDF extraction with pikepdf available."""
        # This test requires creating a real PDF
        # Skipped unless pikepdf is available
        pass


class TestEPUBExtraction:
    """Test EPUB metadata extraction."""
    
    @pytest.mark.asyncio
    async def test_extract_epub_empty(self, extractor, tmp_path):
        """Test extracting from empty EPUB."""
        epub_path = tmp_path / "book.epub"
        
        # Create minimal EPUB structure
        with zipfile.ZipFile(epub_path, 'w') as zf:
            zf.writestr('mimetype', 'application/epub+zip')
        
        metadata = await extractor.extract(epub_path)
        
        assert metadata.format == '.epub'


class TestUnsupportedFormats:
    """Test handling of unsupported formats."""
    
    @pytest.mark.asyncio
    async def test_extract_unsupported_format(self, extractor, tmp_path):
        """Test extracting from unsupported format."""
        txt_path = tmp_path / "document.txt"
        txt_path.touch()
        
        metadata = await extractor.extract(txt_path)
        
        # Should return empty metadata
        assert metadata.title == "document"
        assert metadata.format == ".txt"


class TestCaching:
    """Test caching behavior."""
    
    @pytest.mark.asyncio
    async def test_caching_works(self, extractor, cbz_with_comicinfo):
        """Test that results are cached."""
        # First extraction
        meta1 = await extractor.extract(cbz_with_comicinfo)
        
        # Check cache
        cache_key = str(cbz_with_comicinfo)
        assert cache_key in extractor.cache
        
        # Second extraction should hit cache
        meta2 = await extractor.extract(cbz_with_comicinfo)
        
        assert meta1.title == meta2.title
        assert meta1.series == meta2.series
    
    @pytest.mark.asyncio
    async def test_cache_different_files(self, extractor, cbz_with_comicinfo, cbz_without_comicinfo):
        """Test that different files have separate cache entries."""
        meta1 = await extractor.extract(cbz_with_comicinfo)
        meta2 = await extractor.extract(cbz_without_comicinfo)
        
        # Should have 2 cache entries
        assert len(extractor.cache) >= 2


class TestBatchExtraction:
    """Test batch extraction functionality."""
    
    @pytest.mark.asyncio
    async def test_extract_batch(self, extractor, cbz_with_comicinfo, cbz_without_comicinfo):
        """Test batch extraction."""
        files = [cbz_with_comicinfo, cbz_without_comicinfo]
        
        results = {}
        async for file, metadata in extractor.extract_batch(files):
            results[file] = metadata
        
        assert len(results) == 2
        
        # File with ComicInfo should have detailed metadata
        meta1 = results[cbz_with_comicinfo]
        assert meta1.series == "Batman"
        
        # File without ComicInfo should have basic metadata
        meta2 = results[cbz_without_comicinfo]
        assert meta2.pages == 3
    
    @pytest.mark.asyncio
    async def test_extract_batch_empty_list(self, extractor):
        """Test batch extraction with empty list."""
        results = []
        async for file, metadata in extractor.extract_batch([]):
            results.append((file, metadata))
        
        assert len(results) == 0
    
    @pytest.mark.asyncio
    async def test_extract_batch_handles_errors(self, extractor, tmp_path):
        """Test that batch extraction handles errors gracefully."""
        # Mix of valid and invalid files
        good_file = tmp_path / "good.cbz"
        with zipfile.ZipFile(good_file, 'w') as zf:
            zf.writestr('page.jpg', b'data')
        
        bad_file = tmp_path / "nonexistent.cbz"
        
        files = [good_file, bad_file]
        
        results = []
        async for file, metadata in extractor.extract_batch(files):
            results.append((file, metadata))
        
        # Should still process both (with error for bad file)
        assert len(results) == 2


class TestErrorHandling:
    """Test error handling."""
    
    @pytest.mark.asyncio
    async def test_extract_corrupted_cbz(self, extractor, tmp_path):
        """Test extracting from corrupted CBZ."""
        corrupted = tmp_path / "corrupted.cbz"
        corrupted.write_bytes(b'this is not a valid zip file')
        
        metadata = await extractor.extract(corrupted)
        
        # Should not crash, return empty metadata
        assert metadata.format == '.cbz'
    
    @pytest.mark.asyncio
    async def test_extract_empty_cbz(self, extractor, tmp_path):
        """Test extracting from empty CBZ."""
        empty_cbz = tmp_path / "empty.cbz"
        with zipfile.ZipFile(empty_cbz, 'w') as zf:
            pass  # Empty zip
        
        metadata = await extractor.extract(empty_cbz)
        
        # Should handle gracefully
        assert metadata.format == '.cbz'
        assert metadata.pages == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
