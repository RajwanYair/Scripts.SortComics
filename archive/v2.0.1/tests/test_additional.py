#!/usr/bin/env python3
"""
Additional comprehensive tests for Comic Book Sorter - Utility Functions
=========================================================================

Tests for helper functions and edge cases not fully covered:
- temp_directory context manager
- ensure_directory function
- compute_file_hash with various algorithms
- PathComponents dataclass
- Auto-install utilities (limited testing)
- Config deep copy and merging
- get_all_extensions with complex scenarios

Run with: python test_additional.py
"""

import unittest
import tempfile
import shutil
from pathlib import Path
import sys
import os
import hashlib

# Add parent directory to path
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, parent_dir)

try:
    from comic_sorter import (
        temp_directory, ensure_directory, compute_file_hash,
        PathComponents, Config, load_default_config
    )
    IMPORTS_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Could not import modules: {e}")
    IMPORTS_AVAILABLE = False


class TestUtilityFunctions(unittest.TestCase):
    """Test utility helper functions."""
    
    def setUp(self):
        """Set up test environment."""
        if not IMPORTS_AVAILABLE:
            self.skipTest("Required modules not available")
        self.test_dir = Path(tempfile.mkdtemp(prefix="util_test_"))
    
    def tearDown(self):
        """Clean up test environment."""
        if self.test_dir.exists():
            shutil.rmtree(str(self.test_dir), ignore_errors=True)
    
    def test_temp_directory_creation_and_cleanup(self):
        """Test temp_directory context manager creates and cleans up."""
        test_file = self.test_dir / "test.cbz"
        temp_dir_path = None
        
        with temp_directory(test_file, 'cbz') as temp_dir:
            temp_dir_path = temp_dir
            # Directory should exist during context
            self.assertTrue(temp_dir.exists())
            self.assertTrue(temp_dir.is_dir())
            # Should be in same parent as test_file
            self.assertEqual(temp_dir.parent, test_file.parent)
            # Should have prefix
            self.assertTrue(temp_dir.name.startswith('.cbz_'))
        
        # Directory should be deleted after context
        self.assertFalse(temp_dir_path.exists())
    
    def test_temp_directory_cleanup_on_exception(self):
        """Test temp_directory cleans up even on exception."""
        test_file = self.test_dir / "test.cbz"
        temp_dir_path = None
        
        try:
            with temp_directory(test_file) as temp_dir:
                temp_dir_path = temp_dir
                # Create some files
                (temp_dir / "file.txt").write_text("test")
                # Raise exception
                raise ValueError("Test exception")
        except ValueError:
            pass
        
        # Directory should still be cleaned up
        self.assertFalse(temp_dir_path.exists())
    
    def test_ensure_directory_creates_nested_dirs(self):
        """Test ensure_directory creates nested directory structure."""
        nested_path = self.test_dir / "level1" / "level2" / "level3"
        
        result = ensure_directory(nested_path)
        
        self.assertTrue(nested_path.exists())
        self.assertTrue(nested_path.is_dir())
        self.assertEqual(result, nested_path)  # Returns same path
    
    def test_ensure_directory_idempotent(self):
        """Test ensure_directory is idempotent (can run multiple times)."""
        test_path = self.test_dir / "test_dir"
        
        result1 = ensure_directory(test_path)
        result2 = ensure_directory(test_path)
        
        self.assertTrue(test_path.exists())
        self.assertEqual(result1, result2)
    
    def test_compute_file_hash_md5(self):
        """Test MD5 hash computation."""
        test_file = self.test_dir / "test.txt"
        content = b"Test content for hashing"
        test_file.write_bytes(content)
        
        # Compute expected MD5
        expected_md5 = hashlib.md5(content).hexdigest()
        
        result = compute_file_hash(test_file, algorithm='md5')
        
        self.assertEqual(result, expected_md5)
    
    def test_compute_file_hash_sha256(self):
        """Test SHA256 hash computation."""
        test_file = self.test_dir / "test.txt"
        content = b"Test content for SHA256"
        test_file.write_bytes(content)
        
        # Compute expected SHA256
        expected_sha256 = hashlib.sha256(content).hexdigest()
        
        result = compute_file_hash(test_file, algorithm='sha256')
        
        self.assertEqual(result, expected_sha256)
    
    def test_compute_file_hash_sha1(self):
        """Test SHA1 hash computation."""
        test_file = self.test_dir / "test.txt"
        content = b"Test content for SHA1"
        test_file.write_bytes(content)
        
        expected_sha1 = hashlib.sha1(content).hexdigest()
        
        result = compute_file_hash(test_file, algorithm='sha1')
        
        self.assertEqual(result, expected_sha1)
    
    def test_compute_file_hash_empty_file(self):
        """Test hash computation on empty file."""
        test_file = self.test_dir / "empty.txt"
        test_file.touch()
        
        result = compute_file_hash(test_file)
        
        # MD5 of empty file
        self.assertEqual(result, hashlib.md5(b"").hexdigest())
    
    def test_compute_file_hash_large_file(self):
        """Test hash computation on larger file (10MB)."""
        test_file = self.test_dir / "large.bin"
        # Create 10MB file
        content = b"X" * (10 * 1024 * 1024)
        test_file.write_bytes(content)
        
        result = compute_file_hash(test_file)
        expected = hashlib.md5(content).hexdigest()
        
        self.assertEqual(result, expected)
    
    def test_compute_file_hash_nonexistent_file(self):
        """Test hash computation on nonexistent file returns None."""
        nonexistent = self.test_dir / "nonexistent.txt"
        
        result = compute_file_hash(nonexistent)
        
        self.assertIsNone(result)


class TestPathComponents(unittest.TestCase):
    """Test PathComponents dataclass."""
    
    def test_path_components_basic(self):
        """Test PathComponents extracts components correctly."""
        test_path = Path("/test/dir/filename.cbz")
        
        pc = PathComponents(test_path)
        
        self.assertEqual(pc.path, test_path)
        self.assertEqual(pc.name, "filename.cbz")
        self.assertEqual(pc.stem, "filename")
        self.assertEqual(pc.suffix, ".cbz")
        self.assertEqual(pc.parent, Path("/test/dir"))
    
    def test_path_components_no_extension(self):
        """Test PathComponents with file without extension."""
        test_path = Path("/test/filename")
        
        pc = PathComponents(test_path)
        
        self.assertEqual(pc.stem, "filename")
        self.assertEqual(pc.suffix, "")
    
    def test_path_components_multiple_dots(self):
        """Test PathComponents with multiple dots in filename."""
        test_path = Path("/test/file.tar.gz")
        
        pc = PathComponents(test_path)
        
        self.assertEqual(pc.stem, "file.tar")
        self.assertEqual(pc.suffix, ".gz")
    
    def test_path_components_windows_path(self):
        """Test PathComponents with Windows-style path."""
        if os.name == 'nt':
            test_path = Path("C:\\Users\\test\\file.cbz")
        else:
            test_path = Path("/c/Users/test/file.cbz")
        
        pc = PathComponents(test_path)
        
        self.assertEqual(pc.name, "file.cbz")
        self.assertEqual(pc.suffix, ".cbz")


class TestConfigAdvanced(unittest.TestCase):
    """Test advanced Config functionality."""
    
    def setUp(self):
        """Set up test environment."""
        if not IMPORTS_AVAILABLE:
            self.skipTest("Required modules not available")
        self.test_dir = Path(tempfile.mkdtemp(prefix="config_test_"))
    
    def tearDown(self):
        """Clean up."""
        if self.test_dir.exists():
            shutil.rmtree(str(self.test_dir), ignore_errors=True)
    
    def test_get_all_extensions_combined(self):
        """Test get_all_extensions combines all format extensions."""
        config = Config()  # Create Config object, not dict
        
        extensions = config.get_all_extensions()
        
        # Should include at least: cbz, cbr, pdf, epub
        self.assertIsInstance(extensions, set)
        self.assertIn('.cbz', extensions)
        self.assertIn('.pdf', extensions)
        self.assertGreater(len(extensions), 0)
    
    def test_get_all_extensions_case_insensitive(self):
        """Test extensions are lowercase."""
        config = Config()  # Create Config object, not dict
        
        extensions = config.get_all_extensions()
        
        # All should be lowercase
        for ext in extensions:
            self.assertEqual(ext, ext.lower())
    
    def test_config_deep_copy_nested_dict(self):
        """Test _deep_copy handles nested dictionaries."""
        config = Config()
        
        original = {
            'level1': {
                'level2': {
                    'level3': ['value1', 'value2']
                }
            }
        }
        
        copied = config._deep_copy(original)
        
        # Modify copy shouldn't affect original
        copied['level1']['level2']['level3'].append('value3')
        
        self.assertEqual(len(original['level1']['level2']['level3']), 2)
        self.assertEqual(len(copied['level1']['level2']['level3']), 3)
    
    def test_config_deep_copy_with_lists(self):
        """Test _deep_copy handles lists properly."""
        config = Config()
        
        original = {
            'items': [1, 2, {'nested': 'value'}]
        }
        
        copied = config._deep_copy(original)
        copied['items'][2]['nested'] = 'modified'
        
        self.assertEqual(original['items'][2]['nested'], 'value')
        self.assertEqual(copied['items'][2]['nested'], 'modified')
    
    def test_config_merge_overrides_values(self):
        """Test _merge_config overrides base values."""
        config = Config()
        
        base = {'key1': 'base_value', 'key2': 'keep'}
        override = {'key1': 'override_value'}
        
        # _merge_config modifies base in place and doesn't return
        config._merge_config(base, override)
        
        self.assertEqual(base['key1'], 'override_value')
        self.assertEqual(base['key2'], 'keep')
    
    def test_config_merge_nested_dicts(self):
        """Test _merge_config merges nested dictionaries."""
        config = Config()
        
        base = {
            'section': {
                'key1': 'base1',
                'key2': 'base2'
            }
        }
        override = {
            'section': {
                'key1': 'override1'
            }
        }
        
        # _merge_config modifies base in place
        config._merge_config(base, override)
        
        self.assertEqual(base['section']['key1'], 'override1')
        self.assertEqual(base['section']['key2'], 'base2')


class TestEdgeCasesAdvanced(unittest.TestCase):
    """Test additional edge cases."""
    
    def setUp(self):
        """Set up test environment."""
        if not IMPORTS_AVAILABLE:
            self.skipTest("Required modules not available")
        self.test_dir = Path(tempfile.mkdtemp(prefix="edge_test_"))
    
    def tearDown(self):
        """Clean up."""
        if self.test_dir.exists():
            shutil.rmtree(str(self.test_dir), ignore_errors=True)
    
    def test_compute_file_hash_binary_content(self):
        """Test hash on binary file with null bytes."""
        test_file = self.test_dir / "binary.bin"
        content = bytes([0, 1, 2, 255, 0, 0, 128])
        test_file.write_bytes(content)
        
        result = compute_file_hash(test_file)
        expected = hashlib.md5(content).hexdigest()
        
        self.assertEqual(result, expected)
    
    def test_ensure_directory_with_file_in_path(self):
        """Test ensure_directory when file exists in path."""
        # Create a file first
        file_path = self.test_dir / "existing_file"
        file_path.touch()
        
        # Try to create directory with same name
        try:
            result = ensure_directory(file_path)
            # Should either succeed (if it can) or raise exception
            self.assertTrue(file_path.exists())
        except (OSError, FileExistsError):
            # Expected if file blocks directory creation
            pass


def run_tests():
    """Run all tests and return success status."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestUtilityFunctions))
    suite.addTests(loader.loadTestsFromTestCase(TestPathComponents))
    suite.addTests(loader.loadTestsFromTestCase(TestConfigAdvanced))
    suite.addTests(loader.loadTestsFromTestCase(TestEdgeCasesAdvanced))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
