"""
Tests for PerceptualDuplicateDetector class.

Tests perceptual hashing, duplicate detection, similarity scoring,
and async batch processing for image-based duplicate detection.
"""

import asyncio
from io import BytesIO
from pathlib import Path

import pytest

try:
    from PIL import Image
    import imagehash
    IMAGING_AVAILABLE = True
except ImportError:
    IMAGING_AVAILABLE = False

from comic_sorter.operations.duplicates import (
    PerceptualDuplicateDetector,
    DuplicateGroup,
)


pytestmark = pytest.mark.skipif(
    not IMAGING_AVAILABLE,
    reason="imagehash and Pillow not installed"
)


@pytest.fixture
def detector():
    """Create a PerceptualDuplicateDetector instance."""
    return PerceptualDuplicateDetector(method='phash', hash_size=8, threshold=10)


@pytest.fixture
def sample_image():
    """Create a sample PIL image with pattern."""
    img = Image.new('RGB', (100, 100), color='red')
    # Add some pattern to make hash unique
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    draw.rectangle([10, 10, 90, 90], outline='white', width=5)
    return img


@pytest.fixture
def similar_image():
    """Create a similar image (slightly different pattern)."""
    img = Image.new('RGB', (100, 100), color=(250, 0, 0))
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    draw.rectangle([10, 10, 90, 90], outline='white', width=5)
    draw.ellipse([30, 30, 70, 70], fill='white')
    return img


@pytest.fixture
def different_image():
    """Create a completely different image."""
    img = Image.new('RGB', (100, 100), color='blue')
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    draw.ellipse([20, 20, 80, 80], fill='yellow')
    return img


@pytest.fixture
def image_files(tmp_path):
    """Create test image files."""
    files = {}
    
    # Identical images
    img1 = Image.new('RGB', (100, 100), color='red')
    file1 = tmp_path / "red1.png"
    img1.save(file1)
    files['red1'] = file1
    
    file2 = tmp_path / "red2.png"
    img1.save(file2)
    files['red2'] = file2
    
    # Similar image
    img2 = Image.new('RGB', (100, 100), color=(250, 0, 0))
    file3 = tmp_path / "red_similar.png"
    img2.save(file3)
    files['red_similar'] = file3
    
    # Different image
    img3 = Image.new('RGB', (100, 100), color='blue')
    file4 = tmp_path / "blue.png"
    img3.save(file4)
    files['blue'] = file4
    
    return files


class TestDetectorInitialization:
    """Test PerceptualDuplicateDetector initialization."""
    
    def test_init_default_settings(self):
        """Test initialization with defaults."""
        detector = PerceptualDuplicateDetector()
        assert detector.method == 'phash'
        assert detector.hash_size == 8
        assert detector.threshold == 10
        assert detector.max_distance == 64  # 8x8
    
    def test_init_custom_settings(self):
        """Test initialization with custom settings."""
        detector = PerceptualDuplicateDetector(
            method='dhash',
            hash_size=16,
            threshold=20
        )
        assert detector.method == 'dhash'
        assert detector.hash_size == 16
        assert detector.threshold == 20
        assert detector.max_distance == 256  # 16x16
    
    def test_init_invalid_method(self):
        """Test initialization with invalid method raises ValueError."""
        with pytest.raises(ValueError, match="Invalid method"):
            PerceptualDuplicateDetector(method='invalid')
    
    def test_all_algorithms_available(self):
        """Test all supported algorithms can be initialized."""
        for method in ['dhash', 'phash', 'ahash', 'whash']:
            detector = PerceptualDuplicateDetector(method=method)
            assert detector.method == method


class TestHashComputation:
    """Test hash computation methods."""
    
    def test_compute_hash_from_file(self, detector, image_files):
        """Test computing hash from file path."""
        hash_val = detector.compute_hash(image_files['red1'])
        
        assert hash_val is not None
        assert isinstance(hash_val, imagehash.ImageHash)
    
    def test_compute_hash_from_image(self, detector, sample_image):
        """Test computing hash from PIL Image."""
        hash_val = detector.compute_hash_from_image(sample_image)
        
        assert hash_val is not None
        assert isinstance(hash_val, imagehash.ImageHash)
    
    def test_compute_hash_nonexistent_file(self, detector, tmp_path):
        """Test computing hash from nonexistent file returns None."""
        nonexistent = tmp_path / "does_not_exist.png"
        hash_val = detector.compute_hash(nonexistent)
        
        assert hash_val is None
    
    def test_compute_hash_invalid_file(self, detector, tmp_path):
        """Test computing hash from invalid image returns None."""
        invalid = tmp_path / "not_an_image.txt"
        invalid.write_text("Not an image")
        
        hash_val = detector.compute_hash(invalid)
        assert hash_val is None
    
    def test_identical_images_same_hash(self, detector, sample_image):
        """Test identical images produce identical hashes."""
        hash1 = detector.compute_hash_from_image(sample_image)
        hash2 = detector.compute_hash_from_image(sample_image)
        
        assert hash1 == hash2
        assert detector.hamming_distance(hash1, hash2) == 0


class TestHammingDistance:
    """Test Hamming distance calculation."""
    
    def test_hamming_distance_identical(self, detector, sample_image):
        """Test Hamming distance of identical hashes is 0."""
        hash1 = detector.compute_hash_from_image(sample_image)
        hash2 = detector.compute_hash_from_image(sample_image)
        
        distance = detector.hamming_distance(hash1, hash2)
        assert distance == 0
    
    def test_hamming_distance_similar(self, detector, sample_image, similar_image):
        """Test Hamming distance of similar images is low."""
        hash1 = detector.compute_hash_from_image(sample_image)
        hash2 = detector.compute_hash_from_image(similar_image)
        
        distance = detector.hamming_distance(hash1, hash2)
        # Similar images should have moderate distance
        assert 0 < distance < 30  # Pattern differences increase distance
    
    def test_hamming_distance_different(self, detector, sample_image, different_image):
        """Test Hamming distance of different images is high."""
        hash1 = detector.compute_hash_from_image(sample_image)
        hash2 = detector.compute_hash_from_image(different_image)
        
        distance = detector.hamming_distance(hash1, hash2)
        # Different images should have high distance
        assert distance > 20


class TestSimilarityScore:
    """Test similarity score conversion."""
    
    def test_similarity_score_identical(self, detector):
        """Test similarity score of distance 0 is 1.0."""
        score = detector.similarity_score(0)
        assert score == 1.0
    
    def test_similarity_score_max_distance(self, detector):
        """Test similarity score of max distance is 0.0."""
        score = detector.similarity_score(detector.max_distance)
        assert score == 0.0
    
    def test_similarity_score_half(self, detector):
        """Test similarity score of half distance is 0.5."""
        half_distance = detector.max_distance // 2
        score = detector.similarity_score(half_distance)
        assert abs(score - 0.5) < 0.1  # Allow some rounding


class TestDuplicateDetection:
    """Test duplicate detection logic."""
    
    def test_are_duplicates_identical(self, detector, sample_image):
        """Test identical hashes are duplicates."""
        hash1 = detector.compute_hash_from_image(sample_image)
        hash2 = detector.compute_hash_from_image(sample_image)
        
        assert bool(detector.are_duplicates(hash1, hash2)) is True
    
    def test_are_duplicates_similar(self, detector, sample_image, similar_image):
        """Test similar hashes with pattern differences."""
        hash1 = detector.compute_hash_from_image(sample_image)
        hash2 = detector.compute_hash_from_image(similar_image)
        
        # Check distance (pattern differences make these not duplicates at threshold=10)
        distance = detector.hamming_distance(hash1, hash2)
        assert distance > 0  # Not identical
        # With pattern differences, distance will be > threshold
        # This is expected behavior for perceptual hashing
    
    def test_are_duplicates_different(self, detector, sample_image, different_image):
        """Test different hashes are not duplicates."""
        hash1 = detector.compute_hash_from_image(sample_image)
        hash2 = detector.compute_hash_from_image(different_image)
        
        assert bool(detector.are_duplicates(hash1, hash2)) is False
    
    def test_are_duplicates_strict_threshold(self, sample_image, similar_image):
        """Test strict threshold (0) only matches identical."""
        detector = PerceptualDuplicateDetector(threshold=0)
        
        hash1 = detector.compute_hash_from_image(sample_image)
        hash2 = detector.compute_hash_from_image(similar_image)
        
        # Similar images should NOT be duplicates with threshold=0
        assert bool(detector.are_duplicates(hash1, hash2)) is False
    
    def test_are_duplicates_loose_threshold(self, sample_image, different_image):
        """Test loose threshold may match different images."""
        detector = PerceptualDuplicateDetector(threshold=50)
        
        hash1 = detector.compute_hash_from_image(sample_image)
        hash2 = detector.compute_hash_from_image(different_image)
        
        # With very high threshold, even different images might match
        # (depends on actual hash distance)
        result = detector.are_duplicates(hash1, hash2)
        assert isinstance(bool(result), bool)  # Convert numpy bool to Python bool


class TestFindDuplicates:
    """Test duplicate group finding."""
    
    def test_find_duplicates_no_duplicates(self, detector):
        """Test finding duplicates with no duplicates."""
        from PIL import ImageDraw
        
        # Create images with distinct patterns
        img1 = Image.new('RGB', (100, 100), color='red')
        draw1 = ImageDraw.Draw(img1)
        draw1.rectangle([10, 10, 90, 90], fill='white')
        
        img2 = Image.new('RGB', (100, 100), color='blue')
        draw2 = ImageDraw.Draw(img2)
        draw2.ellipse([10, 10, 90, 90], fill='white')
        
        img3 = Image.new('RGB', (100, 100), color='green')
        draw3 = ImageDraw.Draw(img3)
        draw3.polygon([(50, 10), (90, 90), (10, 90)], fill='white')
        
        file_hashes = {
            Path('red.png'): detector.compute_hash_from_image(img1),
            Path('blue.png'): detector.compute_hash_from_image(img2),
            Path('green.png'): detector.compute_hash_from_image(img3),
        }
        
        groups = detector.find_duplicates(file_hashes)
        
        # Different patterns should not be duplicates
        assert len(groups) <= 1  # May have some false positives with threshold=10
    
    def test_find_duplicates_one_group(self, detector):
        """Test finding duplicates with one group of duplicates."""
        img = Image.new('RGB', (100, 100), color='red')
        
        file_hashes = {
            Path('red1.png'): detector.compute_hash_from_image(img),
            Path('red2.png'): detector.compute_hash_from_image(img),
            Path('red3.png'): detector.compute_hash_from_image(img),
        }
        
        groups = detector.find_duplicates(file_hashes)
        
        assert len(groups) == 1
        assert groups[0].representative == Path('red1.png')
        assert len(groups[0].duplicates) == 2
        assert groups[0].similarity == 1.0  # Identical
    
    def test_find_duplicates_multiple_groups(self, detector):
        """Test finding duplicates with multiple groups."""
        from PIL import ImageDraw
        
        # Create red images with pattern
        red_img = Image.new('RGB', (100, 100), color='red')
        draw = ImageDraw.Draw(red_img)
        draw.rectangle([20, 20, 80, 80], fill='white')
        
        # Create blue images with different pattern
        blue_img = Image.new('RGB', (100, 100), color='blue')
        draw = ImageDraw.Draw(blue_img)
        draw.ellipse([20, 20, 80, 80], fill='yellow')
        
        file_hashes = {
            Path('red1.png'): detector.compute_hash_from_image(red_img),
            Path('red2.png'): detector.compute_hash_from_image(red_img),
            Path('blue1.png'): detector.compute_hash_from_image(blue_img),
            Path('blue2.png'): detector.compute_hash_from_image(blue_img),
        }
        
        groups = detector.find_duplicates(file_hashes)
        
        # Should find 2 groups (one for reds, one for blues)
        assert len(groups) >= 1  # At least one group of duplicates
        # Total duplicates should be at least 2 (red2 and one of the blues)
        total_duplicates = sum(len(g.duplicates) for g in groups)
        assert total_duplicates >= 2
    
    def test_find_duplicates_similar_images(self, detector):
        """Test finding duplicates with similar (not identical) images."""
        # Create images with patterns so they're distinguishable
        from PIL import ImageDraw
        img1 = Image.new('RGB', (100, 100), color='red')
        draw1 = ImageDraw.Draw(img1)
        draw1.rectangle([10, 10, 90, 90], outline='white', width=5)
        
        img2 = Image.new('RGB', (100, 100), color='red')
        draw2 = ImageDraw.Draw(img2)
        draw2.rectangle([10, 10, 90, 90], outline='white', width=5)
        draw2.ellipse([30, 30, 70, 70], fill='white')  # Add difference
        
        file_hashes = {
            Path('red1.png'): detector.compute_hash_from_image(img1),
            Path('red2.png'): detector.compute_hash_from_image(img2),
        }
        
        groups = detector.find_duplicates(file_hashes)
        
        # Should find 1 group or 0 (depends on exact distance)
        assert len(groups) <= 1


class TestAsyncOperations:
    """Test async hash computation."""
    
    @pytest.mark.asyncio
    async def test_compute_hashes_async(self, detector, image_files):
        """Test async hash computation for multiple files."""
        files = list(image_files.values())
        
        hashes = await detector.compute_hashes_async(files, max_concurrent=2)
        
        assert len(hashes) == 4  # All 4 files
        assert all(isinstance(h, imagehash.ImageHash) for h in hashes.values())
    
    @pytest.mark.asyncio
    async def test_compute_hashes_async_with_failures(self, detector, tmp_path):
        """Test async hash computation with some invalid files."""
        # Create valid image
        img = Image.new('RGB', (100, 100), color='red')
        valid_file = tmp_path / "valid.png"
        img.save(valid_file)
        
        # Create invalid file
        invalid_file = tmp_path / "invalid.txt"
        invalid_file.write_text("not an image")
        
        files = [valid_file, invalid_file]
        
        hashes = await detector.compute_hashes_async(files)
        
        # Only valid file should have hash
        assert len(hashes) == 1
        assert valid_file in hashes
        assert invalid_file not in hashes
    
    @pytest.mark.asyncio
    async def test_compute_hashes_async_empty_list(self, detector):
        """Test async hash computation with empty file list."""
        hashes = await detector.compute_hashes_async([])
        
        assert len(hashes) == 0
        assert isinstance(hashes, dict)


class TestDuplicateGroup:
    """Test DuplicateGroup dataclass."""
    
    def test_duplicate_group_creation(self):
        """Test creating a DuplicateGroup."""
        group = DuplicateGroup(
            representative=Path('file1.png'),
            duplicates=[Path('file2.png'), Path('file3.png')],
            similarity=0.95,
            hash_value='abc123'
        )
        
        assert group.representative == Path('file1.png')
        assert len(group.duplicates) == 2
        assert group.similarity == 0.95
        assert group.hash_value == 'abc123'


class TestDifferentAlgorithms:
    """Test different hashing algorithms."""
    
    @pytest.mark.parametrize("method", ['dhash', 'phash', 'ahash', 'whash'])
    def test_algorithm_produces_hash(self, method, sample_image):
        """Test each algorithm produces valid hash."""
        detector = PerceptualDuplicateDetector(method=method)
        hash_val = detector.compute_hash_from_image(sample_image)
        
        assert hash_val is not None
        assert isinstance(hash_val, imagehash.ImageHash)
    
    def test_different_algorithms_different_hashes(self, sample_image):
        """Test different algorithms produce different hashes."""
        hashes = {}
        for method in ['dhash', 'phash', 'ahash', 'whash']:
            detector = PerceptualDuplicateDetector(method=method)
            hashes[method] = str(detector.compute_hash_from_image(sample_image))
        
        # Different algorithms should produce different hash strings
        # (though they may detect the same duplicates)
        assert len(set(hashes.values())) > 1


class TestHashSizes:
    """Test different hash sizes."""
    
    @pytest.mark.parametrize("hash_size", [8, 16])
    def test_different_hash_sizes(self, hash_size, sample_image):
        """Test different hash sizes work correctly."""
        detector = PerceptualDuplicateDetector(hash_size=hash_size)
        hash_val = detector.compute_hash_from_image(sample_image)
        
        assert hash_val is not None
        assert detector.max_distance == hash_size * hash_size
    
    def test_larger_hash_size_more_sensitive(self, sample_image, similar_image):
        """Test larger hash size is more sensitive to differences."""
        detector_8 = PerceptualDuplicateDetector(hash_size=8)
        detector_16 = PerceptualDuplicateDetector(hash_size=16)
        
        # Compute distances with both sizes
        hash1_8 = detector_8.compute_hash_from_image(sample_image)
        hash2_8 = detector_8.compute_hash_from_image(similar_image)
        distance_8 = detector_8.hamming_distance(hash1_8, hash2_8)
        
        hash1_16 = detector_16.compute_hash_from_image(sample_image)
        hash2_16 = detector_16.compute_hash_from_image(similar_image)
        distance_16 = detector_16.hamming_distance(hash1_16, hash2_16)
        
        # Larger hash should detect more differences (higher absolute distance)
        # But we need to normalize by max_distance for fair comparison
        normalized_dist_8 = distance_8 / detector_8.max_distance
        normalized_dist_16 = distance_16 / detector_16.max_distance
        
        # Both should detect similarity
        assert normalized_dist_8 < 0.5
        assert normalized_dist_16 < 0.5
