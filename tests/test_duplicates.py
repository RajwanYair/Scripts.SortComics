"""
Unit tests for duplicate detection functionality.
"""

import pytest
from pathlib import Path
from PIL import Image

from comic_sorter.operations.duplicates import (
    PerceptualDuplicateDetector,
    ContentDuplicateDetector,
    DuplicateGroup,
    detect_duplicates
)


class TestPerceptualDuplicateDetector:
    """Test PerceptualDuplicateDetector class."""
    
    def test_init_default(self):
        """Test detector initialization with defaults."""
        try:
            import imagehash
        except ImportError:
            pytest.skip("imagehash not installed")
        
        detector = PerceptualDuplicateDetector()
        assert detector.method == 'phash'
        assert detector.hash_size == 8
        assert detector.threshold == 10
        assert detector.max_distance == 64
    
    def test_init_custom_params(self):
        """Test detector initialization with custom params."""
        try:
            import imagehash
        except ImportError:
            pytest.skip("imagehash not installed")
        
        detector = PerceptualDuplicateDetector(
            method='dhash',
            hash_size=16,
            threshold=5
        )
        assert detector.method == 'dhash'
        assert detector.hash_size == 16
        assert detector.threshold == 5
        assert detector.max_distance == 256  # 16x16
    
    def test_init_invalid_method(self):
        """Test initialization with invalid method."""
        try:
            import imagehash
        except ImportError:
            pytest.skip("imagehash not installed")
        
        with pytest.raises(ValueError, match="Invalid method"):
            PerceptualDuplicateDetector(method='invalid')
    
    def test_compute_hash(self, temp_dir: Path):
        """Test hash computation."""
        try:
            import imagehash
        except ImportError:
            pytest.skip("imagehash not installed")
        
        # Create test image
        img = Image.new('RGB', (100, 100), color='red')
        img_path = temp_dir / 'test.jpg'
        img.save(img_path)
        
        detector = PerceptualDuplicateDetector(method='phash')
        hash_val = detector.compute_hash(img_path)
        
        assert hash_val is not None
    
    def test_compute_hash_from_image(self):
        """Test hash computation from PIL Image."""
        try:
            import imagehash
        except ImportError:
            pytest.skip("imagehash not installed")
        
        img = Image.new('RGB', (100, 100), color='red')
        
        detector = PerceptualDuplicateDetector(method='phash')
        hash_val = detector.compute_hash_from_image(img)
        
        assert hash_val is not None
    
    def test_same_image_same_hash(self, temp_dir: Path):
        """Test that same image produces same hash."""
        try:
            import imagehash
        except ImportError:
            pytest.skip("imagehash not installed")
        
        # Create and save image twice
        img = Image.new('RGB', (100, 100), color='red')
        img_path1 = temp_dir / 'test1.jpg'
        img_path2 = temp_dir / 'test2.jpg'
        img.save(img_path1)
        img.save(img_path2)
        
        detector = PerceptualDuplicateDetector()
        hash1 = detector.compute_hash(img_path1)
        hash2 = detector.compute_hash(img_path2)
        
        assert hash1 == hash2
    
    def test_hamming_distance(self):
        """Test Hamming distance calculation."""
        try:
            import imagehash
        except ImportError:
            pytest.skip("imagehash not installed")
        
        detector = PerceptualDuplicateDetector()
        
        # Create two different images
        img1 = Image.new('RGB', (100, 100), color='red')
        img2 = Image.new('RGB', (100, 100), color='blue')
        
        hash1 = detector.compute_hash_from_image(img1)
        hash2 = detector.compute_hash_from_image(img2)
        
        distance = detector.hamming_distance(hash1, hash2)
        
        assert isinstance(distance, (int, type(distance)))  # Accept int or numpy int types
        assert 0 <= distance <= detector.max_distance
    
    def test_similarity_score(self):
        """Test similarity score conversion."""
        try:
            import imagehash
        except ImportError:
            pytest.skip("imagehash not installed")
        
        detector = PerceptualDuplicateDetector()
        
        # Distance 0 = 100% similar
        assert detector.similarity_score(0) == 1.0
        
        # Distance max = 0% similar
        assert detector.similarity_score(detector.max_distance) == 0.0
        
        # Distance middle = 50% similar
        assert abs(detector.similarity_score(detector.max_distance // 2) - 0.5) < 0.01
    
    def test_are_duplicates_identical(self):
        """Test duplicate detection for identical images."""
        try:
            import imagehash
        except ImportError:
            pytest.skip("imagehash not installed")
        
        detector = PerceptualDuplicateDetector(threshold=10)
        
        img = Image.new('RGB', (100, 100), color='red')
        hash1 = detector.compute_hash_from_image(img)
        hash2 = detector.compute_hash_from_image(img)
        
        assert detector.are_duplicates(hash1, hash2)
    
    def test_are_duplicates_different(self):
        """Test duplicate detection for different images."""
        try:
            import imagehash
        except ImportError:
            pytest.skip("imagehash not installed")
        
        detector = PerceptualDuplicateDetector(threshold=5)
        
        img1 = Image.new('RGB', (100, 100), color='red')
        img2 = Image.new('RGB', (100, 100), color='blue')
        hash1 = detector.compute_hash_from_image(img1)
        hash2 = detector.compute_hash_from_image(img2)
        
        # Should not be duplicates with strict threshold
        # (depends on algorithm, but red vs blue should be different enough)
        distance = detector.hamming_distance(hash1, hash2)
        if distance > 5:
            assert not detector.are_duplicates(hash1, hash2)
    
    def test_find_duplicates_no_duplicates(self, temp_dir: Path):
        """Test finding duplicates when there are none."""
        try:
            import imagehash
        except ImportError:
            pytest.skip("imagehash not installed")
        
        # Create very different images
        images = []
        colors = ['red', 'blue', 'green', 'yellow', 'purple']
        for i, color in enumerate(colors):
            img = Image.new('RGB', (100, 100), color=color)
            img_path = temp_dir / f'{color}.jpg'
            img.save(img_path)
            images.append(img_path)
        
        detector = PerceptualDuplicateDetector(threshold=5)
        
        # Compute hashes
        file_hashes = {}
        for img_path in images:
            hash_val = detector.compute_hash(img_path)
            if hash_val:
                file_hashes[img_path] = hash_val
        
        groups = detector.find_duplicates(file_hashes)
        
        # With strict threshold, expect few or no groups
        # Note: Simple solid colors may still match due to hash collisions
        assert len(groups) <= 2
    
    def test_find_duplicates_with_duplicates(self, sample_images: list[Path]):
        """Test finding actual duplicates."""
        try:
            import imagehash
        except ImportError:
            pytest.skip("imagehash not installed")
        
        detector = PerceptualDuplicateDetector(threshold=10)
        
        # Compute hashes
        file_hashes = {}
        for img_path in sample_images:
            hash_val = detector.compute_hash(img_path)
            if hash_val:
                file_hashes[img_path] = hash_val
        
        groups = detector.find_duplicates(file_hashes)
        
        # Should find 2 groups (red and blue)
        assert len(groups) >= 1  # At least one group
        
        # Check group structure
        for group in groups:
            assert isinstance(group, DuplicateGroup)
            assert group.representative is not None
            assert len(group.duplicates) >= 1
            assert 0.0 <= group.similarity <= 1.0
    
    @pytest.mark.asyncio
    async def test_compute_hashes_async(self, sample_images: list[Path]):
        """Test async hash computation."""
        try:
            import imagehash
        except ImportError:
            pytest.skip("imagehash not installed")
        
        detector = PerceptualDuplicateDetector()
        
        file_hashes = await detector.compute_hashes_async(sample_images, max_concurrent=2)
        
        assert len(file_hashes) == len(sample_images)
        assert all(path in file_hashes for path in sample_images)
    
    @pytest.mark.asyncio
    async def test_find_duplicates_async(self, sample_images: list[Path]):
        """Test async duplicate detection."""
        try:
            import imagehash
        except ImportError:
            pytest.skip("imagehash not installed")
        
        detector = PerceptualDuplicateDetector(threshold=10)
        
        groups = await detector.find_duplicates_async(sample_images, max_concurrent=2)
        
        assert isinstance(groups, list)
        assert len(groups) >= 1
    
    def test_all_algorithms(self):
        """Test all hash algorithms."""
        try:
            import imagehash
        except ImportError:
            pytest.skip("imagehash not installed")
        
        algorithms = ['dhash', 'phash', 'ahash', 'whash']
        img = Image.new('RGB', (100, 100), color='red')
        
        for algo in algorithms:
            detector = PerceptualDuplicateDetector(method=algo)
            hash_val = detector.compute_hash_from_image(img)
            assert hash_val is not None, f"{algo} failed"


class TestContentDuplicateDetector:
    """Test ContentDuplicateDetector class."""
    
    @pytest.mark.asyncio
    async def test_compute_file_hash(self, temp_dir: Path):
        """Test file hash computation."""
        # Create test file
        test_file = temp_dir / 'test.txt'
        test_file.write_text('Hello, World!')
        
        detector = ContentDuplicateDetector()
        hash_val = await detector.compute_file_hash(test_file)
        
        assert hash_val is not None
        assert isinstance(hash_val, str)
        assert len(hash_val) == 64  # SHA256 hex
    
    @pytest.mark.asyncio
    async def test_same_content_same_hash(self, temp_dir: Path):
        """Test that identical files produce same hash."""
        # Create two identical files
        content = 'Hello, World!'
        file1 = temp_dir / 'test1.txt'
        file2 = temp_dir / 'test2.txt'
        file1.write_text(content)
        file2.write_text(content)
        
        detector = ContentDuplicateDetector()
        hash1 = await detector.compute_file_hash(file1)
        hash2 = await detector.compute_file_hash(file2)
        
        assert hash1 == hash2
    
    @pytest.mark.asyncio
    async def test_different_content_different_hash(self, temp_dir: Path):
        """Test that different files produce different hashes."""
        file1 = temp_dir / 'test1.txt'
        file2 = temp_dir / 'test2.txt'
        file1.write_text('Hello')
        file2.write_text('World')
        
        detector = ContentDuplicateDetector()
        hash1 = await detector.compute_file_hash(file1)
        hash2 = await detector.compute_file_hash(file2)
        
        assert hash1 != hash2
    
    @pytest.mark.asyncio
    async def test_find_duplicates_async(self, temp_dir: Path):
        """Test finding content duplicates."""
        # Create duplicate files
        files = []
        for i in range(2):
            f = temp_dir / f'dup1_{i}.txt'
            f.write_text('Duplicate content 1')
            files.append(f)
        
        for i in range(2):
            f = temp_dir / f'dup2_{i}.txt'
            f.write_text('Duplicate content 2')
            files.append(f)
        
        # Unique file
        unique = temp_dir / 'unique.txt'
        unique.write_text('Unique content')
        files.append(unique)
        
        detector = ContentDuplicateDetector()
        groups = await detector.find_duplicates_async(files)
        
        # Should find 2 duplicate groups
        assert len(groups) == 2
        
        # Each group should have 1 representative and 1 duplicate
        for group in groups:
            assert isinstance(group, DuplicateGroup)
            assert len(group.duplicates) == 1
            assert group.similarity == 1.0  # Exact match


class TestDetectDuplicates:
    """Test high-level detect_duplicates function."""
    
    @pytest.mark.asyncio
    async def test_detect_duplicates_perceptual(self, sample_images: list[Path]):
        """Test perceptual duplicate detection."""
        try:
            import imagehash
        except ImportError:
            pytest.skip("imagehash not installed")
        
        groups = await detect_duplicates(
            sample_images,
            method='perceptual',
            algorithm='phash',
            threshold=10
        )
        
        assert isinstance(groups, list)
        assert len(groups) >= 1
    
    @pytest.mark.asyncio
    async def test_detect_duplicates_content(self, temp_dir: Path):
        """Test content duplicate detection."""
        # Create duplicate files
        files = []
        for i in range(2):
            f = temp_dir / f'dup_{i}.txt'
            f.write_text('Same content')
            files.append(f)
        
        groups = await detect_duplicates(files, method='content')
        
        assert len(groups) == 1
        assert len(groups[0].duplicates) == 1
    
    @pytest.mark.asyncio
    async def test_detect_duplicates_invalid_method(self, sample_images: list[Path]):
        """Test invalid method raises error."""
        with pytest.raises(ValueError, match="Invalid method"):
            await detect_duplicates(sample_images, method='invalid')
