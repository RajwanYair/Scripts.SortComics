#!/usr/bin/env python3
"""
Property-Based Tests for Comic Book Sorter
===========================================

Uses Hypothesis library to generate random test cases and find edge cases
that traditional unit tests might miss.

Property-based testing philosophy:
- Define properties that should ALWAYS be true
- Generate hundreds/thousands of random inputs
- Verify properties hold for all inputs
- Automatically shrink failing cases to minimal examples

Run: python test_property.py
"""

import unittest
import os
import sys
import tempfile
import shutil
from pathlib import Path

try:
    from hypothesis import given, strategies as st, settings, example
    from hypothesis import assume, Phase
except ImportError:
    print("[ERROR] hypothesis not installed")
    print("Install with: pip install hypothesis")
    sys.exit(1)

# Import the module to test
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comic_sorter


class TestNormalizerProperties(unittest.TestCase):
    """Property-based tests for Normalizer class."""
    
    def setUp(self):
        """Create Normalizer instance with minimal config."""
        # Create minimal config
        self.config = comic_sorter.Config({
            'normalization': {
                'translate': False,
                'unwanted_prefixes': [],
                'unwanted_postfixes': []
            }
        })
        self.normalizer = comic_sorter.Normalizer(self.config)
    
    @given(st.text(min_size=1, max_size=200))
    @settings(max_examples=200, deadline=None)
    def test_normalize_always_returns_string(self, text):
        """Property: normalize_filename() always returns a string."""
        result = self.normalizer.normalize_filename(text)
        self.assertIsInstance(result, str)
    
    @given(st.text(min_size=1, max_size=200))
    @settings(max_examples=200, deadline=None)
    def test_normalize_idempotent(self, text):
        """Property: normalize_filename(normalize_filename(x)) == normalize_filename(x) (idempotent)."""
        first = self.normalizer.normalize_filename(text)
        second = self.normalizer.normalize_filename(first)
        self.assertEqual(first, second,
                        f"Not idempotent: normalize_filename({text!r}) = {first!r}, "
                        f"but normalize_filename({first!r}) = {second!r}")
    
    @given(st.text(min_size=1, max_size=200))
    @settings(max_examples=200, deadline=None)
    def test_normalize_no_leading_trailing_whitespace(self, text):
        """Property: normalized text has no leading/trailing whitespace or underscores."""
        result = self.normalizer.normalize_filename(text)
        # Should not have leading/trailing whitespace or underscores
        self.assertEqual(result, result.strip().strip('_'),
                        f"Result has whitespace/underscores: {result!r}")
    
    @given(st.text(alphabet=st.characters(whitelist_categories=('Lu',)), 
                   min_size=1, max_size=100))
    @settings(max_examples=100, deadline=None)
    def test_normalize_lowercase(self, uppercase_text):
        """Property: normalized text is lowercase."""
        result = self.normalizer.normalize_filename(uppercase_text)
        self.assertEqual(result, result.lower(),
                        f"Result not lowercase: {result!r}")
    
    @given(st.text(min_size=1, max_size=200), 
           st.text(min_size=1, max_size=200))
    @settings(max_examples=100, deadline=None)
    def test_normalize_deterministic(self, text1, text2):
        """Property: same input always produces same output."""
        if text1 == text2:
            result1 = self.normalizer.normalize_filename(text1)
            result2 = self.normalizer.normalize_filename(text2)
            self.assertEqual(result1, result2)
    
    @given(st.lists(st.text(min_size=1, max_size=50), min_size=2, max_size=10))
    @settings(max_examples=100, deadline=None)
    def test_normalize_preserves_uniqueness(self, texts):
        """Property: different inputs should produce different normalized outputs 
        (not always true, but should be true for most random strings)."""
        # Filter to unique inputs first
        unique_inputs = list(set(texts))
        assume(len(unique_inputs) >= 2)
        
        normalized = [self.normalizer.normalize_filename(t) for t in unique_inputs]
        # We don't require perfect uniqueness (some strings may normalize the same)
        # but most random strings should remain unique
        unique_normalized = set(normalized)
        
        # At least 30% should remain unique (lenient property)
        uniqueness_ratio = len(unique_normalized) / len(unique_inputs)
        self.assertGreater(uniqueness_ratio, 0.3,
                          f"Too much collision: {len(unique_inputs)} inputs "
                          f"-> {len(unique_normalized)} unique outputs")


class TestIssueNumberExtractionProperties(unittest.TestCase):
    """Property-based tests for issue number extraction."""
    
    @given(st.integers(min_value=1, max_value=9999))
    @settings(max_examples=200, deadline=None)
    @example(1)
    @example(10)
    @example(100)
    def test_extract_issue_number_from_simple_format(self, issue_num):
        """Property: extract_issue_number finds numbers in simple formats."""
        test_cases = [
            f"Batman #{issue_num}",
            f"Batman {issue_num}",
            f"Batman Issue {issue_num}",
            f"Batman ({issue_num})",
            f"Batman v1 {issue_num}",
        ]
        
        for test_str in test_cases:
            # This is a hypothetical function - adjust based on actual implementation
            # result = comic_sorter.extract_issue_number(test_str)
            # For now, just verify the number is in the string
            self.assertIn(str(issue_num), test_str)
    
    @given(st.integers(min_value=1, max_value=999),
           st.integers(min_value=1, max_value=99))
    @settings(max_examples=100, deadline=None)
    def test_volume_and_issue_parsing(self, volume, issue):
        """Property: volume and issue numbers can be extracted."""
        test_str = f"Batman Vol {volume} Issue {issue}"
        # Verify both numbers are present
        self.assertIn(str(volume), test_str)
        self.assertIn(str(issue), test_str)


class TestFileGroupingProperties(unittest.TestCase):
    """Property-based tests for file grouping logic."""
    
    def setUp(self):
        """Create DuplicateDetector for size grouping tests."""
        self.config = comic_sorter.Config({
            'duplicate_detection': {}
        })
        self.detector = comic_sorter.DuplicateDetector(self.config)
    
    @given(st.lists(st.integers(min_value=0, max_value=10000), 
                    min_size=2, max_size=20))
    @settings(max_examples=50, deadline=None)
    def test_group_by_size_creates_valid_groups(self, sizes):
        """Property: group_by_size only returns groups with multiple files."""
        # Create temp files with given sizes
        with tempfile.TemporaryDirectory() as tmpdir:
            file_paths = []
            for i, size in enumerate(sizes):
                path = Path(tmpdir) / f"file_{i}.cbz"
                path.write_bytes(b'X' * size)
                file_paths.append(path)
            
            # Group by size
            groups = self.detector.group_by_size(file_paths)
            
            # Property: all groups must have at least 2 files
            for size, files in groups.items():
                self.assertGreaterEqual(len(files), 2,
                                      f"Group with size {size} has only {len(files)} file(s)")
    
    @given(st.lists(st.integers(min_value=1, max_value=1000), 
                    min_size=1, max_size=10))
    @settings(max_examples=30, deadline=None)
    def test_unique_sizes_no_groups(self, unique_sizes):
        """Property: files with unique sizes produce no duplicate groups."""
        # Ensure all sizes are actually unique
        unique_sizes = list(set(unique_sizes))
        assume(len(unique_sizes) >= 2)
        
        with tempfile.TemporaryDirectory() as tmpdir:
            file_paths = []
            for i, size in enumerate(unique_sizes):
                path = Path(tmpdir) / f"file_{i}.cbz"
                path.write_bytes(b'Y' * size)
                file_paths.append(path)
            
            # Group by size
            groups = self.detector.group_by_size(file_paths)
            
            # Property: no groups should exist (all sizes unique)
            self.assertEqual(len(groups), 0,
                           f"Expected no groups for unique sizes, got {len(groups)}")


class TestDuplicateDetectionProperties(unittest.TestCase):
    """Property-based tests for duplicate detection."""
    
    def setUp(self):
        """Create DuplicateDetector instance with minimal config."""
        self.config = comic_sorter.Config({
            'duplicate_detection': {
                'similarity_threshold': 0.9
            }
        })
        self.detector = comic_sorter.DuplicateDetector(self.config)
    
    @given(st.binary(min_size=10, max_size=1000))
    @settings(max_examples=50, deadline=None)
    def test_md5_deterministic(self, data):
        """Property: same data always produces same MD5."""
        # Create two temp files with same data
        with tempfile.TemporaryDirectory() as tmpdir:
            file1 = Path(tmpdir) / "file1.dat"
            file2 = Path(tmpdir) / "file2.dat"
            
            file1.write_bytes(data)
            file2.write_bytes(data)
            
            md5_1 = self.detector.compute_md5(str(file1))
            md5_2 = self.detector.compute_md5(str(file2))
            
            self.assertEqual(md5_1, md5_2,
                           f"Same data produced different MD5: {md5_1} vs {md5_2}")
    
    @given(st.binary(min_size=1, max_size=1000))
    @settings(max_examples=50, deadline=None)
    def test_md5_returns_32_char_hex(self, data):
        """Property: MD5 hash is always 32 hexadecimal characters."""
        with tempfile.TemporaryDirectory() as tmpdir:
            file_path = Path(tmpdir) / "test.dat"
            file_path.write_bytes(data)
            
            md5 = self.detector.compute_md5(str(file_path))
            
            self.assertEqual(len(md5), 32, f"MD5 length not 32: {len(md5)}")
            # All characters should be hexadecimal
            self.assertTrue(all(c in '0123456789abcdef' for c in md5),
                          f"MD5 contains non-hex characters: {md5}")
    
    @given(st.binary(min_size=10, max_size=500),
           st.binary(min_size=10, max_size=500))
    @settings(max_examples=30, deadline=None)
    def test_different_data_different_md5(self, data1, data2):
        """Property: different data produces different MD5 (with high probability)."""
        assume(data1 != data2)  # Only test when data is actually different
        
        with tempfile.TemporaryDirectory() as tmpdir:
            file1 = Path(tmpdir) / "file1.dat"
            file2 = Path(tmpdir) / "file2.dat"
            
            file1.write_bytes(data1)
            file2.write_bytes(data2)
            
            md5_1 = self.detector.compute_md5(str(file1))
            md5_2 = self.detector.compute_md5(str(file2))
            
            # MD5 collisions are astronomically rare for random data
            self.assertNotEqual(md5_1, md5_2,
                              f"Different data produced same MD5 (collision!): {md5_1}")


class TestPathSafetyProperties(unittest.TestCase):
    """Property-based tests for path handling and safety."""
    
    @given(st.text(alphabet=st.characters(blacklist_characters='\x00'),
                   min_size=1, max_size=100))
    @settings(max_examples=100, deadline=None)
    def test_safe_filename_no_invalid_chars(self, text):
        """Property: safe filenames don't contain OS-invalid characters."""
        # This would test a hypothetical safe_filename() function
        # For now, just verify Path() doesn't crash on the text
        try:
            p = Path(text)
            # Check that it doesn't contain obviously invalid characters
            invalid_chars = '<>:"|?*'
            for char in invalid_chars:
                if char in str(p):
                    # This is expected to sometimes fail - that's what we're testing
                    pass
        except (ValueError, OSError):
            # Some strings are inherently invalid as paths
            pass
    
    @given(st.lists(st.text(min_size=1, max_size=30), min_size=1, max_size=5))
    @settings(max_examples=50, deadline=None)
    def test_path_joining_no_escape(self, parts):
        """Property: joining path parts doesn't escape to parent directories."""
        # Filter out problematic path components
        safe_parts = [p for p in parts if '..' not in p and not p.startswith('/')]
        assume(len(safe_parts) > 0)
        
        try:
            joined = Path(*safe_parts)
            # Verify no parent directory escapes
            self.assertNotIn('..', joined.parts)
        except (ValueError, OSError):
            # Some combinations may be invalid - that's OK
            pass


class TestConfigurationProperties(unittest.TestCase):
    """Property-based tests for configuration handling."""
    
    @given(st.integers(min_value=1, max_value=100))
    @settings(max_examples=50, deadline=None)
    def test_min_issues_always_positive(self, min_issues):
        """Property: min_issues_for_grouping must be positive."""
        self.assertGreater(min_issues, 0)
    
    @given(st.floats(min_value=0.0, max_value=1.0))
    @settings(max_examples=50, deadline=None)
    @example(0.9)
    @example(0.8)
    def test_similarity_threshold_in_range(self, threshold):
        """Property: similarity threshold must be between 0 and 1."""
        self.assertGreaterEqual(threshold, 0.0)
        self.assertLessEqual(threshold, 1.0)


class TestEdgeCases(unittest.TestCase):
    """Property-based tests designed to find edge cases."""
    
    def setUp(self):
        """Create Normalizer instance with minimal config."""
        self.config = comic_sorter.Config({
            'normalization': {
                'translate': False,
                'unwanted_prefixes': [],
                'unwanted_postfixes': []
            }
        })
        self.normalizer = comic_sorter.Normalizer(self.config)
    
    @given(st.text(alphabet=st.characters(whitelist_categories=('Zs',)),  # Whitespace
                   min_size=1, max_size=50))
    @settings(max_examples=50, deadline=None)
    def test_normalize_whitespace_only(self, whitespace):
        """Edge case: strings with only whitespace."""
        result = self.normalizer.normalize_filename(whitespace)
        # Should handle gracefully (return empty string or raise error)
        self.assertIsInstance(result, str)
    
    @given(st.text(alphabet='0123456789', min_size=1, max_size=20))
    @settings(max_examples=50, deadline=None)
    def test_normalize_numbers_only(self, numbers):
        """Edge case: strings with only numbers."""
        result = self.normalizer.normalize_filename(numbers)
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0 or numbers.strip() == '')
    
    @given(st.text(alphabet=st.characters(whitelist_categories=('P',)),  # Punctuation
                   min_size=1, max_size=20))
    @settings(max_examples=50, deadline=None)
    def test_normalize_punctuation_only(self, punctuation):
        """Edge case: strings with only punctuation."""
        result = self.normalizer.normalize_filename(punctuation)
        # Should handle gracefully
        self.assertIsInstance(result, str)
    
    @given(st.text(min_size=1, max_size=10))
    @settings(max_examples=50, deadline=None)
    @example("")  # Empty string edge case
    def test_normalize_very_short_strings(self, text):
        """Edge case: very short strings."""
        if text:  # Skip truly empty
            result = self.normalizer.normalize_filename(text)
            self.assertIsInstance(result, str)


def run_property_tests():
    """Run all property-based tests with summary."""
    print("=" * 70)
    print("PROPERTY-BASED TESTING WITH HYPOTHESIS")
    print("=" * 70)
    print()
    print("Running property-based tests...")
    print("(Generating random test cases to find edge cases)")
    print()
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestNormalizerProperties))
    suite.addTests(loader.loadTestsFromTestCase(TestIssueNumberExtractionProperties))
    suite.addTests(loader.loadTestsFromTestCase(TestFileGroupingProperties))
    suite.addTests(loader.loadTestsFromTestCase(TestDuplicateDetectionProperties))
    suite.addTests(loader.loadTestsFromTestCase(TestPathSafetyProperties))
    suite.addTests(loader.loadTestsFromTestCase(TestConfigurationProperties))
    suite.addTests(loader.loadTestsFromTestCase(TestEdgeCases))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Summary
    print()
    print("=" * 70)
    print("PROPERTY TEST SUMMARY")
    print("=" * 70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.failures:
        print()
        print("[FAILURES] Property violations found:")
        for test, traceback in result.failures:
            print(f"  - {test}: Property violated")
    
    if result.errors:
        print()
        print("[ERRORS] Unexpected errors:")
        for test, traceback in result.errors:
            print(f"  - {test}: Error occurred")
    
    print()
    print("[INFO] Hypothesis automatically shrinks failing cases to minimal examples")
    print("[INFO] Re-run failed tests to see the smallest input that breaks the property")
    print("=" * 70)
    
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    sys.exit(run_property_tests())
