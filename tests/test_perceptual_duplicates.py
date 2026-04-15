"""
Tests for perceptual duplicate detection using image hashing.
"""

import asyncio
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from comic_sorter.operations.duplicates import (
    PerceptualDuplicateDetector,
    ContentDuplicateDetector,
    DuplicateGroup,
    detect_duplicates,
)

# Check if optional dependencies are available
try:
    import imagehash
    from PIL import Image
    IMAGEHASH_AVAILABLE = True
except ImportError:
    IMAGEHASH_AVAILABLE = False


class TestPerceptualDuplicateDetector(unittest.TestCase):
    """Test perceptual duplicate detection."""
    
    def setUp(self):
        """Set up test fixtures."""
        if not IMAGEHASH_AVAILABLE:
            self.skipTest("imagehash/PIL not available")
        
        self.detector = PerceptualDuplicateDetector(
            method='phash',
            hash_size=8,
            threshold=10
        )
        
        # Create temp directory for test images
        self.temp_dir = TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)
    
    def tearDown(self):
        """Clean up test fixtures."""
        if hasattr(self, 'temp_dir'):
            self.temp_dir.cleanup()
    
    def _create_test_image(self, path: Path, color: tuple = (255, 0, 0), size: tuple = (100, 100)):
        """Create a simple test image."""
        from PIL import Image
        img = Image.new('RGB', size, color)
        img.save(path)
        return path
    
    def test_algorithms_available(self):
        """Test that all hash algorithms are available."""
        expected_algorithms = ['dhash', 'phash', 'ahash', 'whash']
        self.assertEqual(
            set(self.detector.ALGORITHMS.keys()),
            set(expected_algorithms)
        )
    
    def test_invalid_algorithm(self):
        """Test invalid algorithm raises error."""
        with self.assertRaises(ValueError):
            PerceptualDuplicateDetector(method='invalid')
    
    def test_compute_hash(self):
        """Test hash computation."""
        # Create test image
        img_path = self._create_test_image(self.temp_path / "test.png")
        
        # Compute hash
        hash_val = self.detector.compute_hash(img_path)
        
        self.assertIsNotNone(hash_val)
        self.assertIsInstance(str(hash_val), str)
    
    def test_compute_hash_same_image(self):
        """Test that same image produces same hash."""
        # Create test image
        img_path = self._create_test_image(self.temp_path / "test.png")
        
        hash1 = self.detector.compute_hash(img_path)
        hash2 = self.detector.compute_hash(img_path)
        
        self.assertEqual(hash1, hash2)
    
    def test_compute_hash_different_images(self):
        """Test that different images produce different hashes."""
        # Create two different images
        img1_path = self._create_test_image(self.temp_path / "red.png", color=(255, 0, 0))
        img2_path = self._create_test_image(self.temp_path / "blue.png", color=(0, 0, 255))
        
        hash1 = self.detector.compute_hash(img1_path)
        hash2 = self.detector.compute_hash(img2_path)
        
        self.assertNotEqual(hash1, hash2)
    
    def test_hamming_distance(self):
        """Test Hamming distance calculation."""
        img1_path = self._create_test_image(self.temp_path / "img1.png")
        img2_path = self._create_test_image(self.temp_path / "img2.png")
        
        hash1 = self.detector.compute_hash(img1_path)
        hash2 = self.detector.compute_hash(img2_path)
        
        distance = self.detector.hamming_distance(hash1, hash2)
        
        # Distance should be >= 0 and <= max_distance
        self.assertGreaterEqual(distance, 0)
        self.assertLessEqual(distance, self.detector.max_distance)
    
    def test_similarity_score(self):
        """Test similarity score conversion."""
        # Test boundary values
        self.assertEqual(self.detector.similarity_score(0), 1.0)  # Identical
        self.assertEqual(self.detector.similarity_score(self.detector.max_distance), 0.0)  # Completely different
        
        # Test middle value
        mid_distance = self.detector.max_distance // 2
        mid_score = self.detector.similarity_score(mid_distance)
        self.assertAlmostEqual(mid_score, 0.5, places=1)
    
    def test_are_duplicates_identical(self):
        """Test duplicate detection for identical images."""
        img_path = self._create_test_image(self.temp_path / "test.png")
        
        hash1 = self.detector.compute_hash(img_path)
        hash2 = self.detector.compute_hash(img_path)
        
        self.assertTrue(self.detector.are_duplicates(hash1, hash2))
    
    def test_find_duplicates_no_duplicates(self):
        """Test finding duplicates when none exist."""
        # Create different images
        files = []
        for i in range(3):
            img_path = self._create_test_image(
                self.temp_path / f"img{i}.png",
                color=(i * 80, 0, 0)
            )
            files.append(img_path)
        
        # Compute hashes
        file_hashes = {}
        for f in files:
            file_hashes[f] = self.detector.compute_hash(f)
        
        # Find duplicates
        groups = self.detector.find_duplicates(file_hashes)
        
        # Should find no duplicates (images are very different)
        self.assertEqual(len(groups), 0)
    
    def test_find_duplicates_with_duplicates(self):
        """Test finding actual duplicates."""
        # Create original image
        original = self._create_test_image(self.temp_path / "original.png")
        
        # Create exact copies with different names
        dup1 = self._create_test_image(self.temp_path / "dup1.png")
        dup2 = self._create_test_image(self.temp_path / "dup2.png")
        
        files = [original, dup1, dup2]
        
        # Compute hashes
        file_hashes = {}
        for f in files:
            file_hashes[f] = self.detector.compute_hash(f)
        
        # Find duplicates
        groups = self.detector.find_duplicates(file_hashes)
        
        # Should find 1 group with 2 duplicates
        self.assertEqual(len(groups), 1)
        self.assertEqual(len(groups[0].duplicates), 2)
    
    def test_async_compute_hashes(self):
        """Test async hash computation."""
        # Create test images
        files = []
        for i in range(3):
            img_path = self._create_test_image(self.temp_path / f"img{i}.png")
            files.append(img_path)
        
        # Compute hashes async
        loop = asyncio.get_event_loop()
        file_hashes = loop.run_until_complete(
            self.detector.compute_hashes_async(files)
        )
        
        # Check all files were hashed
        self.assertEqual(len(file_hashes), 3)
    
    def test_async_find_duplicates(self):
        """Test async duplicate detection."""
        # Create test images (2 identical, 1 different)
        img1 = self._create_test_image(self.temp_path / "img1.png")
        img2 = self._create_test_image(self.temp_path / "img2.png")  # Same as img1
        img3 = self._create_test_image(self.temp_path / "img3.png", color=(0, 255, 0))
        
        files = [img1, img2, img3]
        
        # Find duplicates async
        loop = asyncio.get_event_loop()
        groups = loop.run_until_complete(
            self.detector.find_duplicates_async(files)
        )
        
        self.assertIsInstance(groups, list)


class TestContentDuplicateDetector(unittest.TestCase):
    """Test content-based duplicate detection."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.detector = ContentDuplicateDetector()
        self.temp_dir = TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)
    
    def tearDown(self):
        """Clean up."""
        self.temp_dir.cleanup()
    
    def _create_test_file(self, path: Path, content: bytes) -> Path:
        """Create a test file with given content."""
        path.write_bytes(content)
        return path
    
    def test_compute_file_hash(self):
        """Test file hash computation."""
        # Create test file
        file_path = self._create_test_file(
            self.temp_path / "test.txt",
            b"test content"
        )
        
        # Compute hash
        loop = asyncio.get_event_loop()
        hash_val = loop.run_until_complete(
            self.detector.compute_file_hash(file_path)
        )
        
        self.assertIsNotNone(hash_val)
        self.assertIsInstance(hash_val, str)
        self.assertEqual(len(hash_val), 64)  # SHA256 produces 64-char hex string
    
    def test_compute_hash_identical_files(self):
        """Test that identical files produce same hash."""
        content = b"test content"
        file1 = self._create_test_file(self.temp_path / "file1.txt", content)
        file2 = self._create_test_file(self.temp_path / "file2.txt", content)
        
        loop = asyncio.get_event_loop()
        hash1 = loop.run_until_complete(self.detector.compute_file_hash(file1))
        hash2 = loop.run_until_complete(self.detector.compute_file_hash(file2))
        
        self.assertEqual(hash1, hash2)
    
    def test_compute_hash_different_files(self):
        """Test that different files produce different hashes."""
        file1 = self._create_test_file(self.temp_path / "file1.txt", b"content1")
        file2 = self._create_test_file(self.temp_path / "file2.txt", b"content2")
        
        loop = asyncio.get_event_loop()
        hash1 = loop.run_until_complete(self.detector.compute_file_hash(file1))
        hash2 = loop.run_until_complete(self.detector.compute_file_hash(file2))
        
        self.assertNotEqual(hash1, hash2)
    
    def test_find_duplicates_no_duplicates(self):
        """Test finding no duplicates."""
        files = []
        for i in range(3):
            file_path = self._create_test_file(
                self.temp_path / f"file{i}.txt",
                f"content{i}".encode()
            )
            files.append(file_path)
        
        loop = asyncio.get_event_loop()
        groups = loop.run_until_complete(
            self.detector.find_duplicates_async(files)
        )
        
        # No duplicates expected
        self.assertEqual(len(groups), 0)
    
    def test_find_duplicates_with_duplicates(self):
        """Test finding actual duplicates."""
        content = b"duplicate content"
        
        files = []
        for i in range(3):
            file_path = self._create_test_file(
                self.temp_path / f"file{i}.txt",
                content
            )
            files.append(file_path)
        
        loop = asyncio.get_event_loop()
        groups = loop.run_until_complete(
            self.detector.find_duplicates_async(files)
        )
        
        # Should find 1 group with 2 duplicates (3 files total)
        self.assertEqual(len(groups), 1)
        self.assertEqual(len(groups[0].duplicates), 2)
        self.assertEqual(groups[0].similarity, 1.0)  # Exact match


class TestDetectDuplicatesFunction(unittest.TestCase):
    """Test high-level detect_duplicates function."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)
    
    def tearDown(self):
        """Clean up."""
        self.temp_dir.cleanup()
    
    def test_perceptual_method(self):
        """Test perceptual method."""
        if not IMAGEHASH_AVAILABLE:
            self.skipTest("imagehash not available")
        
        # Create test images
        from PIL import Image
        files = []
        for i in range(2):
            img_path = self.temp_path / f"img{i}.png"
            img = Image.new('RGB', (100, 100), (255, 0, 0))
            img.save(img_path)
            files.append(img_path)
        
        loop = asyncio.get_event_loop()
        groups = loop.run_until_complete(
            detect_duplicates(files, method='perceptual')
        )
        
        self.assertIsInstance(groups, list)
    
    def test_content_method(self):
        """Test content method."""
        # Create test files
        files = []
        for i in range(2):
            file_path = self.temp_path / f"file{i}.txt"
            file_path.write_text("same content")
            files.append(file_path)
        
        loop = asyncio.get_event_loop()
        groups = loop.run_until_complete(
            detect_duplicates(files, method='content')
        )
        
        # Should find 1 duplicate group
        self.assertEqual(len(groups), 1)
    
    def test_invalid_method(self):
        """Test invalid method raises error."""
        files = [Path("test.txt")]
        
        loop = asyncio.get_event_loop()
        with self.assertRaises(ValueError):
            loop.run_until_complete(
                detect_duplicates(files, method='invalid')
            )


class TestDuplicateGroup(unittest.TestCase):
    """Test DuplicateGroup dataclass."""
    
    def test_create_group(self):
        """Test group creation."""
        group = DuplicateGroup(
            representative=Path("original.cbz"),
            duplicates=[Path("dup1.cbz"), Path("dup2.cbz")],
            similarity=0.95,
            hash_value="abc123"
        )
        
        self.assertEqual(group.representative, Path("original.cbz"))
        self.assertEqual(len(group.duplicates), 2)
        self.assertEqual(group.similarity, 0.95)
        self.assertEqual(group.hash_value, "abc123")


if __name__ == '__main__':
    unittest.main()
