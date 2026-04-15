"""
Unit tests for cover extraction functionality.
"""

import asyncio
from pathlib import Path
from zipfile import ZipFile

import pytest
from PIL import Image

from comic_sorter.extractors.covers import CoverExtractor, extract_covers_batch


class TestCoverExtractor:
    """Test CoverExtractor class."""
    
    def test_init(self):
        """Test CoverExtractor initialization."""
        extractor = CoverExtractor()
        assert extractor.thumbnail_size == (300, 450)
        assert extractor.thumbnail_format == "webp"
        assert extractor.thumbnail_quality == 85
    
    def test_init_custom_params(self):
        """Test CoverExtractor with custom parameters."""
        extractor = CoverExtractor(
            thumbnail_size=(200, 300),
            thumbnail_format="jpeg",
            thumbnail_quality=90
        )
        assert extractor.thumbnail_size == (200, 300)
        assert extractor.thumbnail_format == "jpeg"
        assert extractor.thumbnail_quality == 90
    
    def test_extract_cbz_cover(self, temp_dir: Path, test_image_bytes: bytes):
        """Test extracting cover from CBZ file."""
        # Create test CBZ
        cbz_path = temp_dir / "test.cbz"
        with ZipFile(cbz_path, 'w') as zf:
            zf.writestr('page_001.jpg', test_image_bytes)
            zf.writestr('page_002.jpg', test_image_bytes)
        
        extractor = CoverExtractor()
        cover = extractor.extract_cover(cbz_path)
        
        assert cover is not None
        assert isinstance(cover, Image.Image)
        assert cover.size == (800, 1200)  # Original size
    
    def test_extract_unsupported_format(self, temp_dir: Path):
        """Test extracting from unsupported format."""
        txt_path = temp_dir / "test.txt"
        txt_path.write_text("Not a comic")
        
        extractor = CoverExtractor()
        cover = extractor.extract_cover(txt_path)
        
        assert cover is None
    
    def test_create_thumbnail(self, test_image: Image.Image):
        """Test thumbnail creation."""
        extractor = CoverExtractor(thumbnail_size=(300, 450))
        thumb = extractor.create_thumbnail(test_image)
        
        assert thumb is not None
        # Thumbnail should be smaller or equal
        assert thumb.size[0] <= 300
        assert thumb.size[1] <= 450
        # Aspect ratio should be preserved
        original_ratio = test_image.size[0] / test_image.size[1]
        thumb_ratio = thumb.size[0] / thumb.size[1]
        assert abs(original_ratio - thumb_ratio) < 0.01
    
    def test_save_cover_webp(self, temp_dir: Path, test_image: Image.Image):
        """Test saving cover as WebP."""
        extractor = CoverExtractor(thumbnail_format="webp")
        output_path = temp_dir / "cover.webp"
        
        result = extractor.save_cover(test_image, output_path, create_thumbnail=True)
        
        assert result == output_path
        assert output_path.exists()
        assert output_path.suffix == ".webp"
        
        # Verify saved image
        saved_img = Image.open(output_path)
        assert saved_img.size[0] <= 300
        assert saved_img.size[1] <= 450
    
    def test_save_cover_jpeg(self, temp_dir: Path, test_image: Image.Image):
        """Test saving cover as JPEG."""
        extractor = CoverExtractor(thumbnail_format="jpeg")
        output_path = temp_dir / "cover.jpg"
        
        result = extractor.save_cover(test_image, output_path, create_thumbnail=True)
        
        assert result == output_path
        assert output_path.exists()
        assert output_path.suffix == ".jpg"
    
    def test_save_cover_creates_directory(self, temp_dir: Path, test_image: Image.Image):
        """Test that save_cover creates parent directories."""
        extractor = CoverExtractor()
        output_path = temp_dir / "subdir" / "nested" / "cover.webp"
        
        result = extractor.save_cover(test_image, output_path)
        
        assert result == output_path
        assert output_path.exists()
        assert output_path.parent.exists()
    
    def test_compute_phash(self, test_image: Image.Image):
        """Test perceptual hash computation."""
        try:
            import imagehash
        except ImportError:
            pytest.skip("imagehash not installed")
        
        extractor = CoverExtractor()
        phash = extractor.compute_phash(test_image)
        
        assert phash is not None
        assert isinstance(phash, str)
        assert len(phash) == 16  # 8x8 hash = 16 hex chars
    
    def test_compute_phash_same_image(self, test_image: Image.Image):
        """Test that same image produces same hash."""
        try:
            import imagehash
        except ImportError:
            pytest.skip("imagehash not installed")
        
        extractor = CoverExtractor()
        phash1 = extractor.compute_phash(test_image)
        phash2 = extractor.compute_phash(test_image)
        
        assert phash1 == phash2
    
    @pytest.mark.asyncio
    async def test_extract_cover_async(self, temp_dir: Path, test_image_bytes: bytes):
        """Test async cover extraction."""
        # Create test CBZ
        cbz_path = temp_dir / "test.cbz"
        with ZipFile(cbz_path, 'w') as zf:
            zf.writestr('page_001.jpg', test_image_bytes)
        
        extractor = CoverExtractor()
        cover = await extractor.extract_cover_async(cbz_path)
        
        assert cover is not None
        assert isinstance(cover, Image.Image)
    
    @pytest.mark.asyncio
    async def test_process_file_async(self, temp_dir: Path, test_image_bytes: bytes):
        """Test async file processing."""
        # Create test CBZ
        cbz_path = temp_dir / "test.cbz"
        with ZipFile(cbz_path, 'w') as zf:
            zf.writestr('page_001.jpg', test_image_bytes)
        
        output_dir = temp_dir / "output"
        output_dir.mkdir()
        
        extractor = CoverExtractor()
        result = await extractor.process_file_async(cbz_path, output_dir)
        
        assert result['file'] == cbz_path
        assert result['cover_extracted'] is True
        assert result['thumbnail_path'] is not None
        assert result['thumbnail_path'].exists()
        assert result['error'] is None
    
    @pytest.mark.asyncio
    async def test_process_file_async_no_cover(self, temp_dir: Path):
        """Test async processing of file with no cover."""
        # Create empty CBZ
        cbz_path = temp_dir / "empty.cbz"
        with ZipFile(cbz_path, 'w') as zf:
            zf.writestr('readme.txt', 'Empty comic')
        
        output_dir = temp_dir / "output"
        output_dir.mkdir()
        
        extractor = CoverExtractor()
        result = await extractor.process_file_async(cbz_path, output_dir)
        
        assert result['file'] == cbz_path
        assert result['cover_extracted'] is False
        assert result['error'] == "No cover found"


class TestExtractCoversBatch:
    """Test batch cover extraction."""
    
    @pytest.mark.asyncio
    async def test_extract_covers_batch(self, temp_dir: Path, test_image_bytes: bytes):
        """Test batch cover extraction."""
        # Create multiple test CBZ files
        files = []
        for i in range(3):
            cbz_path = temp_dir / f"comic_{i}.cbz"
            with ZipFile(cbz_path, 'w') as zf:
                zf.writestr('page_001.jpg', test_image_bytes)
            files.append(cbz_path)
        
        output_dir = temp_dir / "covers"
        
        results = await extract_covers_batch(files, output_dir, max_concurrent=2)
        
        assert len(results) == 3
        assert all(r['cover_extracted'] for r in results)
        assert all(r['thumbnail_path'].exists() for r in results)
    
    @pytest.mark.asyncio
    async def test_extract_covers_batch_empty_list(self, temp_dir: Path):
        """Test batch extraction with empty file list."""
        output_dir = temp_dir / "covers"
        
        results = await extract_covers_batch([], output_dir)
        
        assert len(results) == 0
    
    @pytest.mark.asyncio
    async def test_extract_covers_batch_mixed_results(self, temp_dir: Path, test_image_bytes: bytes):
        """Test batch extraction with some failures."""
        # Create valid and invalid files
        valid_cbz = temp_dir / "valid.cbz"
        with ZipFile(valid_cbz, 'w') as zf:
            zf.writestr('page_001.jpg', test_image_bytes)
        
        empty_cbz = temp_dir / "empty.cbz"
        with ZipFile(empty_cbz, 'w') as zf:
            zf.writestr('readme.txt', 'No images')
        
        files = [valid_cbz, empty_cbz]
        output_dir = temp_dir / "covers"
        
        results = await extract_covers_batch(files, output_dir)
        
        assert len(results) == 2
        assert results[0]['cover_extracted'] is True
        assert results[1]['cover_extracted'] is False
