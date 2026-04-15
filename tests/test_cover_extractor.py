"""
Tests for CoverExtractor class.

Tests cover image extraction from CBZ/PDF/EPUB formats,
thumbnail generation, perceptual hashing, and batch processing.
"""

import asyncio
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pytest

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

from comic_sorter.extractors.covers import CoverExtractor, extract_covers_batch


pytestmark = pytest.mark.skipif(not PIL_AVAILABLE, reason="Pillow not installed")


@pytest.fixture
def extractor():
    """Create a CoverExtractor instance."""
    return CoverExtractor(
        thumbnail_size=(200, 300),
        thumbnail_format="jpeg",
        thumbnail_quality=85
    )


@pytest.fixture
def sample_image():
    """Create a sample PIL image."""
    img = Image.new('RGB', (600, 900), color='blue')
    return img


@pytest.fixture
def cbz_with_cover(tmp_path):
    """Create a CBZ file with a cover image."""
    cbz_path = tmp_path / "test_comic.cbz"
    
    # Create sample images
    img1 = Image.new('RGB', (600, 900), color='red')
    img2 = Image.new('RGB', (600, 900), color='green')
    
    with ZipFile(cbz_path, 'w') as zf:
        # Add cover (first image)
        img1_bytes = BytesIO()
        img1.save(img1_bytes, format='JPEG')
        zf.writestr('001.jpg', img1_bytes.getvalue())
        
        # Add second page
        img2_bytes = BytesIO()
        img2.save(img2_bytes, format='JPEG')
        zf.writestr('002.jpg', img2_bytes.getvalue())
    
    return cbz_path


@pytest.fixture
def empty_cbz(tmp_path):
    """Create an empty CBZ file (no images)."""
    cbz_path = tmp_path / "empty.cbz"
    with ZipFile(cbz_path, 'w') as zf:
        zf.writestr('readme.txt', 'No images here')
    return cbz_path


@pytest.fixture
def epub_with_cover(tmp_path):
    """Create an EPUB file with a cover image."""
    epub_path = tmp_path / "test_book.epub"
    
    img = Image.new('RGB', (600, 900), color='blue')
    
    with ZipFile(epub_path, 'w') as zf:
        # Add cover image
        img_bytes = BytesIO()
        img.save(img_bytes, format='JPEG')
        zf.writestr('OEBPS/Images/cover.jpg', img_bytes.getvalue())
    
    return epub_path


class TestCoverExtractorInitialization:
    """Test CoverExtractor initialization."""
    
    def test_init_default_settings(self):
        """Test initialization with default settings."""
        extractor = CoverExtractor()
        assert extractor.thumbnail_size == (300, 450)
        assert extractor.thumbnail_format == 'webp'
        assert extractor.thumbnail_quality == 85
    
    def test_init_custom_settings(self):
        """Test initialization with custom settings."""
        extractor = CoverExtractor(
            thumbnail_size=(400, 600),
            thumbnail_format='jpeg',
            thumbnail_quality=95
        )
        assert extractor.thumbnail_size == (400, 600)
        assert extractor.thumbnail_format == 'jpeg'
        assert extractor.thumbnail_quality == 95


class TestCBZCoverExtraction:
    """Test CBZ cover extraction."""
    
    def test_extract_cbz_cover_success(self, extractor, cbz_with_cover):
        """Test successful cover extraction from CBZ."""
        cover = extractor.extract_cover(cbz_with_cover)
        
        assert cover is not None
        assert isinstance(cover, Image.Image)
        assert cover.size == (600, 900)
        # Check it's the red image (first one) - allow JPEG compression tolerance
        pixel = cover.getpixel((300, 450))
        assert pixel[0] >= 250  # Red channel (JPEG compression may cause slight variations)
        assert pixel[1] <= 5    # Green channel
        assert pixel[2] <= 5    # Blue channel
    
    def test_extract_cbz_empty_archive(self, extractor, empty_cbz):
        """Test CBZ with no images returns None."""
        cover = extractor.extract_cover(empty_cbz)
        assert cover is None
    
    def test_extract_cbz_corrupted_file(self, extractor, tmp_path):
        """Test corrupted CBZ file returns None."""
        corrupted = tmp_path / "corrupted.cbz"
        corrupted.write_bytes(b'not a zip file')
        
        cover = extractor.extract_cover(corrupted)
        assert cover is None
    
    def test_extract_cbz_nonexistent_file(self, extractor, tmp_path):
        """Test nonexistent file returns None."""
        nonexistent = tmp_path / "does_not_exist.cbz"
        cover = extractor.extract_cover(nonexistent)
        assert cover is None


class TestEPUBCoverExtraction:
    """Test EPUB cover extraction."""
    
    def test_extract_epub_cover_success(self, extractor, epub_with_cover):
        """Test successful cover extraction from EPUB."""
        cover = extractor.extract_cover(epub_with_cover)
        
        assert cover is not None
        assert isinstance(cover, Image.Image)
        assert cover.size == (600, 900)
    
    def test_extract_epub_no_cover(self, extractor, tmp_path):
        """Test EPUB without cover returns None."""
        epub_path = tmp_path / "no_cover.epub"
        with ZipFile(epub_path, 'w') as zf:
            zf.writestr('content.opf', '<package></package>')
        
        cover = extractor.extract_cover(epub_path)
        assert cover is None


class TestUnsupportedFormats:
    """Test unsupported format handling."""
    
    def test_unsupported_format_returns_none(self, extractor, tmp_path):
        """Test unsupported format returns None."""
        unsupported = tmp_path / "file.txt"
        unsupported.write_text("Not a comic")
        
        cover = extractor.extract_cover(unsupported)
        assert cover is None
    
    def test_unknown_extension_returns_none(self, extractor, tmp_path):
        """Test unknown extension returns None."""
        unknown = tmp_path / "file.xyz"
        unknown.write_bytes(b'unknown format')
        
        cover = extractor.extract_cover(unknown)
        assert cover is None


class TestThumbnailGeneration:
    """Test thumbnail generation."""
    
    def test_create_thumbnail_size(self, extractor, sample_image):
        """Test thumbnail has correct size."""
        thumb = extractor.create_thumbnail(sample_image)
        
        assert thumb is not None
        # Should maintain aspect ratio and fit within thumbnail_size
        assert thumb.width <= 200
        assert thumb.height <= 300
    
    def test_create_thumbnail_aspect_ratio(self, extractor):
        """Test thumbnail maintains aspect ratio."""
        # Wide image
        wide_img = Image.new('RGB', (1200, 600), color='red')
        thumb = extractor.create_thumbnail(wide_img)
        
        # Width should be at limit, height proportional
        assert thumb.width == 200
        assert thumb.height == 100  # 600/1200 * 200
    
    def test_create_thumbnail_doesnt_modify_original(self, extractor, sample_image):
        """Test original image is not modified."""
        original_size = sample_image.size
        extractor.create_thumbnail(sample_image)
        
        assert sample_image.size == original_size


class TestCoverSaving:
    """Test cover saving functionality."""
    
    def test_save_cover_creates_file(self, extractor, sample_image, tmp_path):
        """Test save_cover creates output file."""
        output_path = tmp_path / "cover.jpg"
        
        result = extractor.save_cover(sample_image, output_path, create_thumbnail=False)
        
        assert result == output_path
        assert output_path.exists()
        assert output_path.stat().st_size > 0
    
    def test_save_cover_with_thumbnail(self, extractor, sample_image, tmp_path):
        """Test save_cover with thumbnail creation."""
        output_path = tmp_path / "thumbnail.jpg"
        
        result = extractor.save_cover(sample_image, output_path, create_thumbnail=True)
        
        assert result == output_path
        assert output_path.exists()
        
        # Verify it's a thumbnail (smaller)
        saved_img = Image.open(output_path)
        assert saved_img.width <= 200
        assert saved_img.height <= 300
    
    def test_save_cover_creates_directories(self, extractor, sample_image, tmp_path):
        """Test save_cover creates parent directories."""
        output_path = tmp_path / "subdir" / "nested" / "cover.jpg"
        
        result = extractor.save_cover(sample_image, output_path)
        
        assert output_path.exists()
        assert output_path.parent.exists()
    
    def test_save_cover_rgba_to_jpeg(self, extractor, tmp_path):
        """Test RGBA image conversion to JPEG."""
        # Create RGBA image
        rgba_img = Image.new('RGBA', (600, 900), color=(255, 0, 0, 128))
        output_path = tmp_path / "rgba_cover.jpg"
        
        result = extractor.save_cover(rgba_img, output_path)
        
        assert result == output_path
        assert output_path.exists()
        
        # Verify it's RGB
        saved_img = Image.open(output_path)
        assert saved_img.mode == 'RGB'


class TestPerceptualHashing:
    """Test perceptual hash computation."""
    
    def test_compute_phash_returns_string(self, extractor, sample_image):
        """Test phash returns hex string."""
        try:
            import imagehash
            phash = extractor.compute_phash(sample_image)
            
            # Should return hex string
            if phash is not None:
                assert isinstance(phash, str)
                assert len(phash) == 16  # 64-bit hash = 16 hex chars
        except ImportError:
            pytest.skip("imagehash not installed")
    
    def test_compute_phash_similar_images(self, extractor):
        """Test similar images have similar hashes."""
        try:
            import imagehash
            
            # Create two similar images
            img1 = Image.new('RGB', (100, 100), color='red')
            img2 = Image.new('RGB', (100, 100), color=(250, 0, 0))  # Slightly different red
            
            phash1 = extractor.compute_phash(img1)
            phash2 = extractor.compute_phash(img2)
            
            if phash1 and phash2:
                # Convert to imagehash objects for comparison
                hash1 = imagehash.hex_to_hash(phash1)
                hash2 = imagehash.hex_to_hash(phash2)
                
                # Hamming distance should be small
                distance = hash1 - hash2
                assert distance < 10  # Similar images
        except ImportError:
            pytest.skip("imagehash not installed")


class TestAsyncOperations:
    """Test async cover extraction."""
    
    @pytest.mark.asyncio
    async def test_extract_cover_async(self, extractor, cbz_with_cover):
        """Test async cover extraction."""
        cover = await extractor.extract_cover_async(cbz_with_cover)
        
        assert cover is not None
        assert isinstance(cover, Image.Image)
    
    @pytest.mark.asyncio
    async def test_process_file_async_success(self, extractor, cbz_with_cover, tmp_path):
        """Test async file processing."""
        output_dir = tmp_path / "output"
        
        result = await extractor.process_file_async(cbz_with_cover, output_dir)
        
        assert result['file'] == cbz_with_cover
        assert result['cover_extracted'] is True
        assert result['thumbnail_path'] is not None
        assert result['thumbnail_path'].exists()
        assert result['error'] is None
    
    @pytest.mark.asyncio
    async def test_process_file_async_no_cover(self, extractor, empty_cbz, tmp_path):
        """Test async processing with no cover."""
        output_dir = tmp_path / "output"
        
        result = await extractor.process_file_async(empty_cbz, output_dir)
        
        assert result['cover_extracted'] is False
        assert result['thumbnail_path'] is None
        assert result['error'] == "No cover found"


class TestBatchProcessing:
    """Test batch cover extraction."""
    
    @pytest.mark.asyncio
    async def test_extract_covers_batch(self, tmp_path):
        """Test batch extraction from multiple files."""
        # Create multiple CBZ files
        files = []
        for i in range(3):
            cbz_path = tmp_path / f"comic_{i}.cbz"
            img = Image.new('RGB', (600, 900), color='red')
            
            with ZipFile(cbz_path, 'w') as zf:
                img_bytes = BytesIO()
                img.save(img_bytes, format='JPEG')
                zf.writestr('cover.jpg', img_bytes.getvalue())
            
            files.append(cbz_path)
        
        output_dir = tmp_path / "covers"
        
        results = await extract_covers_batch(files, output_dir, max_concurrent=2)
        
        assert len(results) == 3
        for result in results:
            assert result['cover_extracted'] is True
            assert result['thumbnail_path'] is not None
            assert result['thumbnail_path'].exists()
    
    @pytest.mark.asyncio
    async def test_extract_covers_batch_mixed_results(self, tmp_path):
        """Test batch extraction with some failures."""
        files = []
        
        # Valid CBZ
        cbz_path = tmp_path / "valid.cbz"
        img = Image.new('RGB', (600, 900), color='red')
        with ZipFile(cbz_path, 'w') as zf:
            img_bytes = BytesIO()
            img.save(img_bytes, format='JPEG')
            zf.writestr('cover.jpg', img_bytes.getvalue())
        files.append(cbz_path)
        
        # Empty CBZ
        empty_path = tmp_path / "empty.cbz"
        with ZipFile(empty_path, 'w') as zf:
            zf.writestr('readme.txt', 'No images')
        files.append(empty_path)
        
        output_dir = tmp_path / "covers"
        
        results = await extract_covers_batch(files, output_dir)
        
        assert len(results) == 2
        assert results[0]['cover_extracted'] is True
        assert results[1]['cover_extracted'] is False
    
    @pytest.mark.asyncio
    async def test_extract_covers_batch_creates_output_dir(self, tmp_path):
        """Test batch extraction creates output directory."""
        cbz_path = tmp_path / "comic.cbz"
        img = Image.new('RGB', (600, 900), color='red')
        with ZipFile(cbz_path, 'w') as zf:
            img_bytes = BytesIO()
            img.save(img_bytes, format='JPEG')
            zf.writestr('cover.jpg', img_bytes.getvalue())
        
        output_dir = tmp_path / "nested" / "covers"
        
        results = await extract_covers_batch([cbz_path], output_dir)
        
        assert output_dir.exists()
        assert len(results) == 1
