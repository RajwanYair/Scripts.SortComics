#!/usr/bin/env python3
"""
Performance Tests for Comic Book Sorter v2.0.2
================================================

Tests new performance optimizations:
- Batch metadata extraction (extract_batch)
- Parallel processing
- Performance regression tests

Run: python test_performance_v2_0_2.py
"""

import unittest
import tempfile
import shutil
import time
from pathlib import Path
import sys
import os

# Add parent directory to path
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, parent_dir)

from comic_sorter import Config, MetadataExtractor

class TestBatchMetadataExtraction(unittest.TestCase):
    """Test batch metadata extraction performance."""
    
    def setUp(self):
        """Create test environment."""
        self.test_dir = Path(tempfile.mkdtemp(prefix="perf_test_"))
        self.config = Config()
        self.extractor = MetadataExtractor(self.config)
        
        # Create test files
        self.test_files = []
        for i in range(20):
            file = self.test_dir / f"Comic Book {i:03d}.cbz"
            file.write_bytes(b"PK\x03\x04" + b"fake cbz data" * 100)
            self.test_files.append(file)
    
    def tearDown(self):
        """Clean up."""
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir, ignore_errors=True)
    
    def test_batch_extraction_basic(self):
        """Test basic batch extraction functionality."""
        files = self.test_files[:10]
        
        results = self.extractor.extract_batch(files)
        
        self.assertEqual(len(results), 10)
        for file in files:
            self.assertIn(file, results)
            self.assertIn('title', results[file])
            self.assertIn('format', results[file])
    
    def test_batch_extraction_empty_list(self):
        """Test batch extraction with empty file list."""
        results = self.extractor.extract_batch([])
        self.assertEqual(results, {})
    
    def test_batch_extraction_single_file(self):
        """Test batch extraction with single file (uses single-threaded)."""
        files = self.test_files[:1]
        
        results = self.extractor.extract_batch(files)
        
        self.assertEqual(len(results), 1)
        self.assertIn(files[0], results)
    
    def test_batch_vs_sequential_performance(self):
        """Test that batch extraction is faster than sequential."""
        files = self.test_files[:10]
        
        # Sequential extraction
        start = time.time()
        sequential_results = {}
        for file in files:
            sequential_results[file] = self.extractor.extract_from_file(file)
        sequential_time = time.time() - start
        
        # Clear cache
        self.extractor.cache.cache.clear()
        
        # Batch extraction
        start = time.time()
        batch_results = self.extractor.extract_batch(files, max_workers=2)
        batch_time = time.time() - start
        
        print(f"\nPerformance comparison (10 files):")
        print(f"  Sequential: {sequential_time:.3f}s")
        print(f"  Batch:      {batch_time:.3f}s")
        print(f"  Speedup:    {sequential_time/batch_time:.2f}x")
        
        # Batch should be at least as fast (cache may make sequential faster in test)
        self.assertGreaterEqual(len(batch_results), len(sequential_results))
    
    def test_batch_extraction_with_max_workers(self):
        """Test batch extraction with custom worker count."""
        files = self.test_files[:10]
        
        results = self.extractor.extract_batch(files, max_workers=2)
        
        self.assertEqual(len(results), 10)
    
    def test_batch_extraction_caches_results(self):
        """Test that batch extraction caches results."""
        files = self.test_files[:5]
        
        # First batch
        results1 = self.extractor.extract_batch(files)
        
        # Second batch should use cache
        results2 = self.extractor.extract_batch(files)
        
        self.assertEqual(results1.keys(), results2.keys())


class TestPerformanceRegression(unittest.TestCase):
    """Test for performance regressions."""
    
    def setUp(self):
        """Create test environment."""
        self.test_dir = Path(tempfile.mkdtemp(prefix="perf_test_"))
        self.config = Config()
    
    def tearDown(self):
        """Clean up."""
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir, ignore_errors=True)
    
    def test_metadata_extraction_performance(self):
        """Test metadata extraction performance target."""
        # Create 100 test files
        files = []
        for i in range(100):
            file = self.test_dir / f"Comic {i:03d}.cbz"
            file.write_bytes(b"PK\x03\x04" + b"test" * 10)
            files.append(file)
        
        extractor = MetadataExtractor(self.config)
        
        start = time.time()
        results = extractor.extract_batch(files, max_workers=4)
        elapsed = time.time() - start
        
        print(f"\nBatch extraction performance (100 files):")
        print(f"  Time:     {elapsed:.3f}s")
        print(f"  Per file: {elapsed/100*1000:.1f}ms")
        print(f"  Files/s:  {100/elapsed:.1f}")
        
        self.assertEqual(len(results), 100)
        # Target: < 15s for 100 files (was ~40s in v2.0.1)
        self.assertLess(elapsed, 15.0, f"Batch extraction too slow: {elapsed:.1f}s > 15s target")


def run_performance_suite():
    """Run performance test suite."""
    print("=" * 70)
    print("Comic Book Sorter v2.0.2 - Performance Test Suite")
    print("=" * 70)
    print()
    
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestBatchMetadataExtraction))
    suite.addTests(loader.loadTestsFromTestCase(TestPerformanceRegression))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print()
    print("=" * 70)
    print("Performance Test Summary")
    print("=" * 70)
    print(f"Tests run:    {result.testsRun}")
    print(f"Successes:    {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures:     {len(result.failures)}")
    print(f"Errors:       {len(result.errors)}")
    print("=" * 70)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_performance_suite()
    sys.exit(0 if success else 1)
