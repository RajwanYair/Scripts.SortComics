"""
Tests for AI-powered series detection with ML embeddings.
"""

import asyncio
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from comic_sorter.operations.series_detection import (
    MLSeriesDetector,
    RuleBasedSeriesDetector,
    SeriesCluster,
    detect_series,
)


class TestMLSeriesDetector(unittest.TestCase):
    """Test ML-based series detection."""
    
    def setUp(self):
        """Set up test fixtures."""
        try:
            self.detector = MLSeriesDetector(
                model_name='all-MiniLM-L6-v2',
                distance_threshold=0.5,
                min_cluster_size=2
            )
            self.ml_available = True
        except ImportError:
            self.ml_available = False
            self.skipTest("sentence-transformers not available")
    
    def test_preprocess_filename(self):
        """Test filename preprocessing."""
        cases = [
            ("Batman #1 (1940).cbz", "Batman"),
            ("Batman_01_c2c.cbr", "Batman"),
            ("Spider-Man - 001 (2018) (Digital).cbz", "Spider Man"),
            ("The Amazing Spider-Man v2 #523.pdf", "The Amazing Spider Man"),
        ]
        
        for filename, expected in cases:
            result = self.detector.preprocess_filename(Path(filename))
            self.assertIn(expected.lower(), result.lower())
    
    def test_compute_embedding(self):
        """Test embedding computation."""
        text = "Batman Detective Comics"
        embedding = self.detector.compute_embedding(text)
        
        # Check shape (all-MiniLM-L6-v2 uses 384 dimensions)
        self.assertEqual(len(embedding), 384)
        
        # Check type
        self.assertIsInstance(embedding[0], (float, int))
    
    def test_detect_series_single_series(self):
        """Test detection with single series."""
        files = [
            Path(f"Batman_{i:03d}.cbz") for i in range(1, 6)
        ]
        
        clusters = self.detector.detect_series(files)
        
        # Should detect single cluster
        self.assertGreaterEqual(len(clusters), 1)
        self.assertEqual(len(clusters[0].files), 5)
        self.assertIn("batman", clusters[0].series_name.lower())
    
    def test_detect_series_multiple_series(self):
        """Test detection with multiple series."""
        files = []
        
        # Add Batman issues
        for i in range(1, 6):
            files.append(Path(f"Batman_{i:03d}.cbz"))
        
        # Add Spider-Man issues
        for i in range(1, 6):
            files.append(Path(f"Spider-Man_{i:03d}.cbz"))
        
        # Add Superman issues
        for i in range(1, 6):
            files.append(Path(f"Superman_{i:03d}.cbz"))
        
        clusters = self.detector.detect_series(files)
        
        # Should detect 3 clusters
        self.assertEqual(len(clusters), 3)
        
        # Each cluster should have 5 files
        for cluster in clusters:
            self.assertEqual(len(cluster.files), 5)
    
    def test_detect_series_with_noise(self):
        """Test detection with noisy filenames."""
        files = [
            Path("Batman #001 (2016) (Digital-Empire).cbz"),
            Path("Batman #002 (2016) (Digital-Empire).cbz"),
            Path("Batman #003 (2016) (Digital-Empire).cbz"),
            Path("Superman v2 #001 (c2c) (Glorith-HD).cbz"),
            Path("Superman v2 #002 (c2c) (Glorith-HD).cbz"),
            Path("Superman v2 #003 (c2c) (Glorith-HD).cbz"),
        ]
        
        clusters = self.detector.detect_series(files)
        
        # Should detect 2 series despite noise
        self.assertEqual(len(clusters), 2)
    
    def test_extract_series_name(self):
        """Test series name extraction."""
        files = [
            Path("The Amazing Spider-Man #001.cbz"),
            Path("The Amazing Spider-Man #002.cbz"),
            Path("The Amazing Spider-Man #003.cbz"),
        ]
        
        series_name = self.detector.extract_series_name(files)
        self.assertIn("spider", series_name.lower())
    
    def test_async_detect_series(self):
        """Test async series detection."""
        files = [
            Path(f"Batman_{i:03d}.cbz") for i in range(1, 6)
        ]
        
        loop = asyncio.get_event_loop()
        clusters = loop.run_until_complete(
            self.detector.detect_series_async(files)
        )
        
        self.assertGreaterEqual(len(clusters), 1)


class TestRuleBasedSeriesDetector(unittest.TestCase):
    """Test rule-based series detection."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.detector = RuleBasedSeriesDetector(min_cluster_size=2)
    
    def test_extract_series_name_pattern1(self):
        """Test extraction with 'Series #123' pattern."""
        filename = "Batman #1"
        series = self.detector.extract_series_name(filename)
        self.assertEqual(series, "Batman")
    
    def test_extract_series_name_pattern2(self):
        """Test extraction with 'Series - 123' pattern."""
        filename = "Spider-Man - 001"
        series = self.detector.extract_series_name(filename)
        self.assertEqual(series, "Spider-Man")
    
    def test_extract_series_name_pattern3(self):
        """Test extraction with 'Series v2 #123' pattern."""
        filename = "Superman v2 #50"
        series = self.detector.extract_series_name(filename)
        self.assertIn("Superman", series)
    
    def test_detect_series_basic(self):
        """Test basic series detection."""
        files = [
            Path("Batman #1.cbz"),
            Path("Batman #2.cbz"),
            Path("Batman #3.cbz"),
            Path("Superman #1.cbz"),
            Path("Superman #2.cbz"),
            Path("Superman #3.cbz"),
        ]
        
        clusters = self.detector.detect_series(files)
        
        # Should detect 2 series
        self.assertEqual(len(clusters), 2)
    
    def test_detect_series_min_cluster_size(self):
        """Test minimum cluster size enforcement."""
        files = [
            Path("Batman #1.cbz"),  # Only 1 file
            Path("Superman #1.cbz"),
            Path("Superman #2.cbz"),
            Path("Superman #3.cbz"),  # 3 files
        ]
        
        clusters = self.detector.detect_series(files)
        
        # Should only detect Superman (3 files >= min_cluster_size)
        self.assertEqual(len(clusters), 1)
        self.assertEqual(len(clusters[0].files), 3)
    
    def test_detect_series_uncategorized(self):
        """Test handling of uncategorized files."""
        files = [
            Path("random_file_1.cbz"),
            Path("another_file_2.cbz"),
            Path("weird_name_3.cbz"),
        ]
        
        detector = RuleBasedSeriesDetector(min_cluster_size=3)
        clusters = detector.detect_series(files)
        
        # Should create 'Uncategorized' cluster
        self.assertEqual(len(clusters), 1)
        self.assertEqual(clusters[0].series_name, "Uncategorized")


class TestDetectSeriesFunction(unittest.TestCase):
    """Test high-level detect_series function."""
    
    def test_ml_method(self):
        """Test ML method."""
        try:
            files = [
                Path(f"Batman_{i:03d}.cbz") for i in range(1, 6)
            ]
            
            loop = asyncio.get_event_loop()
            clusters = loop.run_until_complete(
                detect_series(files, method='ml')
            )
            
            self.assertGreaterEqual(len(clusters), 1)
        except ImportError:
            self.skipTest("ML libraries not available")
    
    def test_rules_method(self):
        """Test rules method."""
        files = [
            Path("Batman #1.cbz"),
            Path("Batman #2.cbz"),
            Path("Batman #3.cbz"),
        ]
        
        loop = asyncio.get_event_loop()
        clusters = loop.run_until_complete(
            detect_series(files, method='rules')
        )
        
        self.assertEqual(len(clusters), 1)
    
    def test_invalid_method(self):
        """Test invalid method raises error."""
        files = [Path("test.cbz")]
        
        loop = asyncio.get_event_loop()
        with self.assertRaises(ValueError):
            loop.run_until_complete(
                detect_series(files, method='invalid')
            )
    
    def test_ml_fallback_to_rules(self):
        """Test fallback from ML to rules when ML unavailable."""
        # This test ensures graceful degradation
        files = [
            Path("Batman #1.cbz"),
            Path("Batman #2.cbz"),
        ]
        
        loop = asyncio.get_event_loop()
        clusters = loop.run_until_complete(
            detect_series(files, method='ml')
        )
        
        # Should get results even if ML unavailable (fallback to rules)
        self.assertIsInstance(clusters, list)


class TestSeriesCluster(unittest.TestCase):
    """Test SeriesCluster dataclass."""
    
    def test_create_cluster(self):
        """Test cluster creation."""
        files = [Path("Batman_001.cbz"), Path("Batman_002.cbz")]
        
        cluster = SeriesCluster(
            series_id=1,
            series_name="Batman",
            files=files,
            confidence=0.95,
            metadata={'method': 'ml'}
        )
        
        self.assertEqual(cluster.series_id, 1)
        self.assertEqual(cluster.series_name, "Batman")
        self.assertEqual(len(cluster.files), 2)
        self.assertEqual(cluster.confidence, 0.95)
        self.assertEqual(cluster.metadata['method'], 'ml')


if __name__ == '__main__':
    unittest.main()
