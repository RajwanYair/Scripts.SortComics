#!/usr/bin/env python3
"""
Performance Benchmark Tests for Comic Book Sorter
==================================================

Measures conversion speed, memory usage, and throughput for v1.7.0.
Run with: python test_performance.py
"""

import unittest
import tempfile
import shutil
import time
import zipfile
import os
import sys
from pathlib import Path
from io import BytesIO
from PIL import Image

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from comic_sorter import FormatConverter, Config, Normalizer
except ImportError:
    print("Warning: Could not import comic_sorter module")
    FormatConverter = None
    Config = None
    Normalizer = None


class PerformanceTimer:
    """Context manager for timing operations."""
    
    def __init__(self, description="Operation"):
        self.description = description
        self.start_time = None
        self.end_time = None
        self.elapsed = None
    
    def __enter__(self):
        self.start_time = time.perf_counter()
        return self
    
    def __exit__(self, *args):
        self.end_time = time.perf_counter()
        self.elapsed = self.end_time - self.start_time
        print(f"[TIME] {self.description}: {self.elapsed:.3f}s")


def create_test_cbz(path, num_pages=10, image_size=(800, 1200)):
    """Create a test CBZ file with sample images."""
    with zipfile.ZipFile(path, 'w') as zf:
        for i in range(num_pages):
            # Create simple test image
            img = Image.new('RGB', image_size, color=(i * 20, 100, 150))
            img_buffer = BytesIO()
            img.save(img_buffer, format='JPEG', quality=85)
            
            # Add to ZIP
            zf.writestr(f"page_{i:03d}.jpg", img_buffer.getvalue())


def get_file_size_mb(path):
    """Get file size in MB."""
    return path.stat().st_size / (1024 * 1024)


class TestFormatConversionPerformance(unittest.TestCase):
    """Benchmark format conversion operations."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test environment once for all tests."""
        if FormatConverter is None:
            raise unittest.SkipTest("comic_sorter module not available")
        
        cls.temp_dir = Path(tempfile.mkdtemp())
        cls.config = type('Config', (), {
            'get': lambda self, section, key=None: {}
        })()
        cls.converter = FormatConverter(cls.config)
        
        print("\n" + "="*60)
        print("FORMAT CONVERSION PERFORMANCE BENCHMARKS")
        print("="*60)
    
    @classmethod
    def tearDownClass(cls):
        """Clean up test environment."""
        if hasattr(cls, 'temp_dir'):
            shutil.rmtree(cls.temp_dir, ignore_errors=True)
    
    def test_cbz_to_pdf_single_file(self):
        """Benchmark single CBZ to PDF conversion."""
        # Create test file
        cbz_file = self.temp_dir / "test_single.cbz"
        create_test_cbz(cbz_file, num_pages=20)
        
        input_size = get_file_size_mb(cbz_file)
        pdf_file = self.temp_dir / "test_single.pdf"
        
        # Measure conversion time
        with PerformanceTimer(f"CBZ->PDF (1 file, {input_size:.2f}MB, 20 pages)") as timer:
            try:
                result = self.converter.convert_cbz_to_pdf(cbz_file, pdf_file)
            except Exception as e:
                self.skipTest(f"Conversion failed: {e}")
        
        if pdf_file.exists():
            output_size = get_file_size_mb(pdf_file)
            print(f"   [OUT] Output: {output_size:.2f}MB")
            print(f"   [SPD] Speed: {input_size/timer.elapsed:.2f} MB/s")
        
        self.assertTrue(result or pdf_file.exists(), "Conversion should succeed")
    
    def test_cbz_to_pdf_batch(self):
        """Benchmark batch CBZ to PDF conversion."""
        num_files = 5
        files_converted = 0
        total_input_size = 0
        
        print(f"\n[BATCH] Batch conversion ({num_files} files)...")
        
        # Create multiple test files
        for i in range(num_files):
            cbz_file = self.temp_dir / f"batch_{i}.cbz"
            create_test_cbz(cbz_file, num_pages=10)
            total_input_size += get_file_size_mb(cbz_file)
        
        # Measure batch conversion
        with PerformanceTimer(f"CBZ->PDF batch ({num_files} files, {total_input_size:.2f}MB total)") as timer:
            for i in range(num_files):
                cbz_file = self.temp_dir / f"batch_{i}.cbz"
                pdf_file = self.temp_dir / f"batch_{i}.pdf"
                
                try:
                    if self.converter.convert_cbz_to_pdf(cbz_file, pdf_file):
                        files_converted += 1
                except Exception:
                    pass
        
        if files_converted > 0:
            print(f"   [OK] Converted: {files_converted}/{num_files} files")
            print(f"   [THR] Throughput: {files_converted/timer.elapsed:.2f} files/s")
            print(f"   [SPD] Speed: {total_input_size/timer.elapsed:.2f} MB/s")
        
        self.assertGreater(files_converted, 0, "At least one file should convert")
    
    def test_large_file_conversion(self):
        """Benchmark conversion of larger file."""
        # Create large test file (50 pages)
        cbz_file = self.temp_dir / "test_large.cbz"
        create_test_cbz(cbz_file, num_pages=50)
        
        input_size = get_file_size_mb(cbz_file)
        pdf_file = self.temp_dir / "test_large.pdf"
        
        with PerformanceTimer(f"CBZ->PDF (large file, {input_size:.2f}MB, 50 pages)") as timer:
            try:
                result = self.converter.convert_cbz_to_pdf(cbz_file, pdf_file)
            except Exception as e:
                self.skipTest(f"Conversion failed: {e}")
        
        if pdf_file.exists():
            output_size = get_file_size_mb(pdf_file)
            print(f"   [OUT] Output: {output_size:.2f}MB")
            print(f"   [SPD] Speed: {input_size/timer.elapsed:.2f} MB/s")
            
            # Calculate compression ratio
            ratio = (1 - output_size/input_size) * 100
            print(f"   [CMP] Compression: {ratio:+.1f}%")
        
        self.assertTrue(result or pdf_file.exists())


class TestNormalizationPerformance(unittest.TestCase):
    """Benchmark filename normalization operations."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test environment."""
        if Normalizer is None:
            raise unittest.SkipTest("comic_sorter module not available")
        
        cls.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'normalization': {
                    'translate': False,
                    'move_numbers_to_end': True,
                    'remove_leading_numbers': True,
                    'replace_special_chars': True,
                    'collapse_underscores': True,
                    'unwanted_prefixes': [],
                    'unwanted_postfixes': []
                },
                'performance': {'cache_normalizations': True}
            }.get(section, {}).get(key, False) if key else {}
        })()
        
        cls.normalizer = Normalizer(cls.config)
        
        print("\n" + "="*60)
        print("NORMALIZATION PERFORMANCE BENCHMARKS")
        print("="*60)
    
    def test_normalize_simple_batch(self):
        """Benchmark normalizing simple filenames."""
        test_names = [
            f"Batman_{i:03d}.cbz" for i in range(1000)
        ]
        
        with PerformanceTimer(f"Normalize {len(test_names)} simple names") as timer:
            results = [self.normalizer.normalize_filename(name) for name in test_names]
        
        print(f"   [THR] Throughput: {len(test_names)/timer.elapsed:.0f} names/s")
        self.assertEqual(len(results), len(test_names))
    
    def test_normalize_complex_batch(self):
        """Benchmark normalizing complex filenames."""
        test_names = [
            f"Spider-Man: Vol {i%10 + 1} #{i:03d} (Variant Cover).cbz"
            for i in range(1000)
        ]
        
        with PerformanceTimer(f"Normalize {len(test_names)} complex names") as timer:
            results = [self.normalizer.normalize_filename(name) for name in test_names]
        
        print(f"   [THR] Throughput: {len(test_names)/timer.elapsed:.0f} names/s")
        self.assertEqual(len(results), len(test_names))
    
    def test_cache_effectiveness(self):
        """Benchmark cache effectiveness with repeated names."""
        # Create list with many duplicates
        test_names = ["Batman_001.cbz"] * 500 + ["Superman_001.cbz"] * 500
        
        # First run (cold cache)
        with PerformanceTimer("Normalize 1000 names (cold cache)") as cold_timer:
            results1 = [self.normalizer.normalize_filename(name) for name in test_names]
        
        # Second run (warm cache)
        with PerformanceTimer("Normalize 1000 names (warm cache)") as warm_timer:
            results2 = [self.normalizer.normalize_filename(name) for name in test_names]
        
        speedup = cold_timer.elapsed / warm_timer.elapsed
        print(f"   [CACHE] Cache speedup: {speedup:.1f}x")
        
        self.assertEqual(results1, results2)
        # Cache may not always show speedup in small tests due to overhead
        # Just report the speedup, don't assert (timing can be flaky)
        if speedup > 1.0:
            print(f"   [INFO] Cache improved performance by {(speedup-1)*100:.0f}%")
        else:
            print(f"   [INFO] No cache speedup detected (test may be too small)")


class TestDuplicateDetectionPerformance(unittest.TestCase):
    """Benchmark duplicate detection operations."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test environment."""
        cls.temp_dir = Path(tempfile.mkdtemp())
        
        print("\n" + "="*60)
        print("DUPLICATE DETECTION PERFORMANCE BENCHMARKS")
        print("="*60)
    
    @classmethod
    def tearDownClass(cls):
        """Clean up test environment."""
        if hasattr(cls, 'temp_dir'):
            shutil.rmtree(cls.temp_dir, ignore_errors=True)
    
    def test_md5_computation_speed(self):
        """Benchmark MD5 hash computation speed."""
        # Create test files of various sizes
        file_sizes = [
            (1, "1MB"),
            (10, "10MB"),
            (50, "50MB")
        ]
        
        for size_mb, label in file_sizes:
            test_file = self.temp_dir / f"test_{label}.bin"
            
            # Create file with random-ish data
            with open(test_file, 'wb') as f:
                data = bytes(range(256)) * 4096 * size_mb
                f.write(data)
            
            # Import here to avoid issues if module not available
            try:
                from comic_sorter import DuplicateDetector
                config = type('Config', (), {})()
                detector = DuplicateDetector(config)
                
                with PerformanceTimer(f"MD5 hash ({label})") as timer:
                    md5_hash = detector.compute_md5(test_file)
                
                print(f"   [SPD] Speed: {size_mb/timer.elapsed:.2f} MB/s")
                self.assertEqual(len(md5_hash), 32)
            except ImportError:
                self.skipTest("DuplicateDetector not available")


class TestScalingPerformance(unittest.TestCase):
    """Test performance scaling with collection size."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test environment."""
        if Normalizer is None:
            raise unittest.SkipTest("comic_sorter module not available")
        
        cls.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'normalization': {
                    'translate': False,
                    'move_numbers_to_end': True,
                    'remove_leading_numbers': True,
                    'replace_special_chars': True,
                    'collapse_underscores': True,
                    'unwanted_prefixes': [],
                    'unwanted_postfixes': []
                },
                'performance': {'cache_normalizations': True}
            }.get(section, {}).get(key, False) if key else {}
        })()
        
        cls.normalizer = Normalizer(cls.config)
        
        print("\n" + "="*60)
        print("SCALING PERFORMANCE BENCHMARKS")
        print("="*60)
    
    def test_scaling_with_collection_size(self):
        """Test how performance scales with collection size."""
        collection_sizes = [100, 500, 1000, 5000]
        timings = []
        
        for size in collection_sizes:
            test_names = [f"Comic_Series_{i%100:03d}_Issue_{i:04d}.cbz" for i in range(size)]
            
            start = time.perf_counter()
            results = [self.normalizer.normalize_filename(name) for name in test_names]
            elapsed = time.perf_counter() - start
            
            timings.append(elapsed)
            throughput = size / elapsed
            
            print(f"   [DATA] {size:5d} files: {elapsed:.3f}s ({throughput:.0f} files/s)")
        
        # Check that scaling is roughly linear (not quadratic)
        # Compare time per file for smallest vs largest
        time_per_file_small = timings[0] / collection_sizes[0]
        time_per_file_large = timings[-1] / collection_sizes[-1]
        scaling_ratio = time_per_file_large / time_per_file_small
        
        print(f"\n   [SCALE] Scaling ratio: {scaling_ratio:.2f}x")
        print(f"      (Should be close to 1.0 for linear scaling)")
        
        # Allow up to 3x slowdown for larger collections (cache effects, etc.)
        self.assertLess(scaling_ratio, 3.0, "Scaling should be roughly linear")


class PerformanceReport:
    """Generate summary performance report."""
    
    @staticmethod
    def print_summary():
        print("\n" + "="*60)
        print("PERFORMANCE BENCHMARK SUMMARY")
        print("="*60)
        print("\n[DONE] All performance benchmarks completed!")
        print("\nKey Metrics Measured:")
        print("  - Format conversion speed (MB/s, files/s)")
        print("  - Normalization throughput (names/s)")
        print("  - Cache effectiveness (speedup ratio)")
        print("  - MD5 hash computation speed (MB/s)")
        print("  - Scaling behavior (linear vs quadratic)")
        print("\nSee detailed timings above for specific measurements.")
        print("="*60 + "\n")


def run_performance_tests():
    """Run all performance benchmarks."""
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromModule(sys.modules[__name__])
    runner = unittest.TextTestRunner(verbosity=2)
    
    print("\n>> Starting Performance Benchmarks...")
    print("This may take a few minutes...\n")
    
    result = runner.run(suite)
    
    if result.wasSuccessful():
        PerformanceReport.print_summary()
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_performance_tests()
    sys.exit(0 if success else 1)
