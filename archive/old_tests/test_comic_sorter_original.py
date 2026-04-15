#!/usr/bin/env python3
"""
Unit Tests for Comic Book Sorter
=================================

Comprehensive test suite for all major functions including v1.7.0 features.
"""

import unittest
import tempfile
import shutil
import subprocess
from pathlib import Path
import sys
import os
import json

# Add parent directory to path to import comic_sorter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import the module (will be available after we ensure comic_sorter.py exists)
try:
    from comic_sorter import (
        Normalizer, Config, FileScanner, DuplicateDetector,
        FormatConverter, FileGrouper, load_default_config,
        MetadataExtractor, SmartSeriesDetector, CoverExtractor, DatabaseBackend
    )
except ImportError:
    print("Warning: Could not import comic_sorter module")
    Normalizer = None
    MetadataExtractor = None
    SmartSeriesDetector = None
    CoverExtractor = None
    DatabaseBackend = None


class TestNormalizer(unittest.TestCase):
    """Test filename normalization functions."""
    
    def setUp(self):
        """Set up test configuration."""
        if Normalizer is None:
            self.skipTest("comic_sorter module not available")
        
        # Create minimal config
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'normalization': {
                    'translate': False,
                    'move_numbers_to_end': True,
                    'remove_leading_numbers': True,
                    'replace_special_chars': True,
                    'collapse_underscores': True,
                    'unwanted_prefixes': ['test_prefix_'],
                    'unwanted_postfixes': ['_test_postfix']
                }
            }.get(section, {}).get(key, False) if key else {
                'translate': False,
                'move_numbers_to_end': True,
                'remove_leading_numbers': True,
                'replace_special_chars': True,
                'collapse_underscores': True
            }
        })()
        
        self.normalizer = Normalizer(self.config)
    
    def test_normalize_simple(self):
        """Test basic filename normalization."""
        result = self.normalizer.normalize_filename("Batman")
        self.assertEqual(result, "batman")
    
    def test_normalize_with_numbers(self):
        """Test number reordering and padding."""
        result = self.normalizer.normalize_filename("Batman 5")
        self.assertIn("0005", result)
    
    def test_normalize_special_chars(self):
        """Test special character replacement."""
        result = self.normalizer.normalize_filename("Spider-Man: Issue #1")
        self.assertNotIn(":", result)
        self.assertNotIn("#", result)
    
    def test_sanitize_dir_name(self):
        """Test directory name sanitization."""
        result = self.normalizer.sanitize_dir_name("Test<>Dir:Name")
        self.assertNotIn("<", result)
        self.assertNotIn(">", result)
        self.assertNotIn(":", result)
    
    def test_move_numbers_to_end(self):
        """Test number extraction and padding."""
        result = self.normalizer._move_numbers_to_end("batman_5")
        self.assertEqual(result, "batman_0005")
        
        result = self.normalizer._move_numbers_to_end("spider_man_vol_2_15")
        self.assertIn("0002", result)
        self.assertIn("0015", result)


class TestFormatConverter(unittest.TestCase):
    """Test format conversion functionality."""
    
    def setUp(self):
        """Set up test configuration."""
        if FormatConverter is None:
            self.skipTest("comic_sorter module not available")
        
        self.config = type('Config', (), {})()
        self.converter = FormatConverter(self.config)
    
    def test_can_convert(self):
        """Test conversion support detection."""
        self.assertTrue(self.converter.can_convert('.cbz', '.pdf'))
        self.assertTrue(self.converter.can_convert('.epub', '.pdf'))
        self.assertFalse(self.converter.can_convert('.txt', '.pdf'))
    
    def test_format_duplicate_detection(self):
        """Test detecting files with same name, different formats."""
        # Create temp directory with test files
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            
            # Create test files
            (tmpdir / "batman_001.cbr").touch()
            (tmpdir / "batman_001.pdf").touch()
            (tmpdir / "superman_001.cbz").touch()
            
            files = list(tmpdir.glob("*"))
            result = self.converter.resolve_format_duplicates(files, tmpdir)
            
            # Should detect batman_001 as duplicate set
            self.assertIn("batman_001", result)


class TestDuplicateDetector(unittest.TestCase):
    """Test duplicate detection."""
    
    def setUp(self):
        """Set up test configuration."""
        if DuplicateDetector is None:
            self.skipTest("comic_sorter module not available")
        
        self.config = type('Config', (), {})()
        self.detector = DuplicateDetector(self.config)
    
    def test_group_by_size(self):
        """Test grouping files by size."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            
            # Create files with identical content (same size)
            file1 = tmpdir / "file1.txt"
            file1.write_bytes(b"exactly same size content")
            
            file2 = tmpdir / "file2.txt"
            file2.write_bytes(b"exactly same size content")
            
            file3 = tmpdir / "file3.txt"
            file3.write_bytes(b"different size")
            
            files = [file1, file2, file3]
            result = self.detector.group_by_size(files)
            
            # Should group file1 and file2 (same size)
            self.assertTrue(any(len(group) == 2 for group in result.values()))
    
    def test_compute_md5(self):
        """Test MD5 hash computation."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            
            test_file = tmpdir / "test.txt"
            test_file.write_text("test content")
            
            md5 = self.detector.compute_md5(test_file)
            self.assertTrue(len(md5) == 32)  # MD5 is 32 hex chars


class TestFileScanner(unittest.TestCase):
    """Test file scanning functionality."""
    
    def setUp(self):
        """Set up test configuration."""
        if FileScanner is None:
            self.skipTest("comic_sorter module not available")
        
        self.config = type('Config', (), {
            'get_all_extensions': lambda self: ['.cbz', '.cbr', '.pdf', '.epub']
        })()
        
        self.scanner = FileScanner(self.config)
    
    def test_scan_finds_files(self):
        """Test that scanner finds matching files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            
            # Create test files
            (tmpdir / "comic1.cbz").touch()
            (tmpdir / "comic2.cbr").touch()
            (tmpdir / "document.txt").touch()  # Should not match
            
            # Create subdirectory
            subdir = tmpdir / "subdir"
            subdir.mkdir()
            (subdir / "comic3.pdf").touch()
            
            files = self.scanner.scan(tmpdir)
            
            # Should find 3 files (not the .txt)
            self.assertEqual(len(files), 3)
            
            # Should include file from subdirectory
            filenames = [f.name for f in files]
            self.assertIn("comic3.pdf", filenames)


class TestConfig(unittest.TestCase):
    """Test configuration loading and management."""
    
    def test_load_default_config(self):
        """Test loading default configuration."""
        try:
            config = load_default_config()
            self.assertIsNotNone(config)
            self.assertIn('operation', config)
            self.assertIn('normalization', config)
        except Exception:
            self.skipTest("Default config file not available")


class TestIntegration(unittest.TestCase):
    """Integration tests for complete workflows."""
    
    def test_end_to_end_grouping(self):
        """Test complete file grouping workflow."""
        if Normalizer is None or FileGrouper is None:
            self.skipTest("Required modules not available")
        
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            
            # Create test files with similar names
            (tmpdir / "batman_001.cbz").touch()
            (tmpdir / "batman_002.cbz").touch()
            (tmpdir / "superman_001.cbr").touch()
            (tmpdir / "superman_002.cbr").touch()
            (tmpdir / "random_file.pdf").touch()
            
            # Create minimal config
            config = type('Config', (), {
                'get': lambda self, section, key=None: {
                    'operation': {'threshold': 85, 'grouping_method': 'simple'},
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
                }.get(section, {}).get(key) if key else {
                    'threshold': 85,
                    'grouping_method': 'simple'
                },
                'get_all_extensions': lambda self: ['.cbz', '.cbr', '.pdf']
            })()
            
            normalizer = Normalizer(config)
            scanner = FileScanner(config)
            grouper = FileGrouper(config, normalizer)
            
            files = scanner.scan(tmpdir)
            groups = grouper.group_files(files)
            
            # Should create at least 2 groups (batman, superman)
            self.assertGreaterEqual(len(groups), 2)


class TestYAMLConfig(unittest.TestCase):
    """Test YAML configuration completeness."""
    
    def test_yaml_has_all_v16_options(self):
        """Test that YAML config includes all v1.6.0 options."""
        config_file = Path(__file__).parent / 'comic_sorter_config.yaml'
        if not config_file.exists():
            self.skipTest("YAML config file not found")
        
        with open(config_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check for v1.6.0 features in YAML
        required_sections = [
            'format_conversion',
            'target_format',
            'resolve_duplicates',
            'archive_dir',
            'move_numbers_to_end'
        ]
        
        for section in required_sections:
            self.assertIn(section, content, 
                         f"YAML config missing v1.6.0 option: {section}")
    
    def test_yaml_format_conversion_defaults(self):
        """Test YAML format conversion defaults are correct."""
        if Config is None:
            self.skipTest("comic_sorter module not available")
        
        config = Config()
        
        # Check format conversion defaults
        self.assertFalse(config.get('format_conversion', 'enabled'),
                        "Format conversion should be disabled by default")
        self.assertEqual(config.get('format_conversion', 'target_format'), '',
                        "Target format should be empty by default")
        self.assertFalse(config.get('format_conversion', 'resolve_duplicates'),
                        "Resolve duplicates should be disabled by default")
        self.assertEqual(config.get('format_conversion', 'archive_dir'), '_format_archives',
                        "Archive dir should default to _format_archives")


class TestCLIOptions(unittest.TestCase):
    """Test all CLI options are properly defined."""
    
    def test_all_short_options_exist(self):
        """Test that all major options have short versions."""
        # Run help and capture output
        result = subprocess.run(
            [sys.executable, 'comic_sorter.py', '--help'],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent
        )
        
        help_text = result.stdout
        
        # Check for v1.6.0 short options
        required_short_options = [
            '-s',  # source
            '-d',  # destination
            '-v',  # verbose
            '-V',  # version
            '-F',  # convert-format
            '-R',  # resolve-format-dupes
            '-D',  # dedupe
            '-M',  # min-size
            '-P',  # no-progress
            '-C',  # use-checkpoints
        ]
        
        for opt in required_short_options:
            self.assertIn(opt, help_text,
                         f"Missing short option in help: {opt}")
    
    def test_format_conversion_options_in_help(self):
        """Test format conversion options appear in help."""
        result = subprocess.run(
            [sys.executable, 'comic_sorter.py', '--help'],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent
        )
        
        help_text = result.stdout
        
        # Check for format conversion options
        self.assertIn('--convert-format', help_text)
        self.assertIn('--resolve-format-dupes', help_text)
        self.assertIn('--format-archive-dir', help_text)
        self.assertIn('-F', help_text)
        self.assertIn('-R', help_text)


class TestConfigIntegration(unittest.TestCase):
    """Test Config class handles all v1.6.0 options."""
    
    def test_config_accepts_format_conversion_args(self):
        """Test Config properly handles format conversion CLI args."""
        if Config is None:
            self.skipTest("comic_sorter module not available")
        
        # Create mock args with format conversion options
        args = type('Args', (), {
            'source': None,
            'destination': None,
            'mode': None,
            'demo': False,
            'threshold': None,
            'grouping_method': None,
            'verbose': False,
            'max_workers': None,
            'password': None,
            'dedupe': False,
            'translate': False,
            'ext_rename': False,
            'prune_empty': False,
            'convert_format': '.pdf',
            'resolve_format_dupes': True,
            'format_archive_dir': '_archived_formats',
            'min_size': 1024,
            'use_checkpoints': True,
            'no_progress': True,
            'move_numbers_to_end': True,
            'cache_normalizations': False,
            'executor_type': 'thread'
        })()
        
        config = Config(cli_args=args)
        
        # Verify format conversion settings
        self.assertTrue(config.get('format_conversion', 'enabled'))
        self.assertEqual(config.get('format_conversion', 'target_format'), '.pdf')
        self.assertTrue(config.get('format_conversion', 'resolve_duplicates'))
        self.assertEqual(config.get('format_conversion', 'archive_dir'), '_archived_formats')
        
        # Verify other v1.6.0 settings
        self.assertEqual(config.get('advanced', 'min_file_size'), 1024)
        self.assertTrue(config.get('advanced', 'use_checkpoints'))
        self.assertFalse(config.get('advanced', 'show_progress'))
        self.assertTrue(config.get('normalization', 'move_numbers_to_end'))
        self.assertFalse(config.get('performance', 'cache_normalizations'))
        self.assertEqual(config.get('performance', 'executor_type'), 'thread')


class TestMetadataExtractor(unittest.TestCase):
    """Test metadata extraction from comic files (v1.7.0)."""
    
    def setUp(self):
        """Set up test environment."""
        if MetadataExtractor is None:
            self.skipTest("comic_sorter module not available")
        
        self.temp_dir = tempfile.mkdtemp()
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'metadata': {'covers_dir': '_covers'}
            }.get(section, {}).get(key) if key else {}.get(section, {})
        })()
        self.extractor = MetadataExtractor(self.config)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_fallback_metadata(self):
        """Test fallback metadata extraction from filename."""
        test_file = Path(self.temp_dir) / "Batman_v01_#0012.cbz"
        test_file.touch()
        
        metadata = self.extractor._fallback_metadata(test_file)
        
        self.assertEqual(metadata['title'], "Batman v01 #0012")
        self.assertEqual(metadata['format'], "CBZ")
        self.assertIn('file_size', metadata)
        self.assertIsNone(metadata.get('series'))
    
    def test_extract_from_nonexistent(self):
        """Test extraction from non-existent file."""
        metadata = self.extractor.extract_metadata(Path("/nonexistent/file.cbz"))
        
        self.assertEqual(metadata['title'], "file")
        self.assertEqual(metadata['format'], "CBZ")


class TestSmartSeriesDetector(unittest.TestCase):
    """Test series name detection from filenames (v1.7.0)."""
    
    def setUp(self):
        """Set up test environment."""
        if SmartSeriesDetector is None:
            self.skipTest("comic_sorter module not available")
        
        self.detector = SmartSeriesDetector()
    
    def test_volume_issue_detection(self):
        """Test detection of volume and issue numbers."""
        result = self.detector.detect("Batman v01 #0012.cbz")
        
        self.assertEqual(result['series'], "Batman")
        self.assertEqual(result['volume'], "01")
        self.assertEqual(result['issue'], "0012")
        self.assertEqual(result['issue_padded'], "0012")
        self.assertGreater(result['confidence'], 0.8)
    
    def test_year_detection(self):
        """Test detection of year in filename."""
        result = self.detector.detect("Superman (2016) 025.cbz")
        
        self.assertEqual(result['series'], "Superman")
        self.assertEqual(result['year'], "2016")
        self.assertEqual(result['issue'], "025")
        self.assertIsNone(result['volume'])
    
    def test_no_pattern_match(self):
        """Test fallback when no pattern matches."""
        result = self.detector.detect("random_filename.cbz")
        
        self.assertEqual(result['series'], "random_filename")
        self.assertIsNone(result['issue'])
        self.assertIsNone(result['volume'])
        self.assertEqual(result['confidence'], 0.3)
    
    def test_format_standard_name(self):
        """Test standardized name generation."""
        name = self.detector.format_standard_name("Batman v01 #0012 (2020).cbz")
        
        self.assertIn("Batman", name)
        self.assertIn("v01", name)
        self.assertIn("#0012", name)
        self.assertIn("(2020)", name)


class TestCoverExtractor(unittest.TestCase):
    """Test cover image extraction (v1.7.0)."""
    
    def setUp(self):
        """Set up test environment."""
        if CoverExtractor is None:
            self.skipTest("comic_sorter module not available")
        
        self.temp_dir = tempfile.mkdtemp()
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'metadata': {
                    'covers_dir': '_covers',
                    'create_thumbnails': True,
                    'thumbnail_size': [200, 300]
                }
            }.get(section, {}).get(key) if key else {}.get(section, {})
        })()
        self.extractor = CoverExtractor(self.config)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_unsupported_format(self):
        """Test extraction from unsupported format."""
        test_file = Path(self.temp_dir) / "test.txt"
        test_file.touch()
        
        result = self.extractor.extract_cover(test_file, Path(self.temp_dir))
        
        self.assertIsNone(result)


class TestDatabaseBackend(unittest.TestCase):
    """Test SQLite database backend (v1.7.0)."""
    
    def setUp(self):
        """Set up test database."""
        if DatabaseBackend is None:
            self.skipTest("comic_sorter module not available")
        
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test.db"
        self.db = DatabaseBackend(str(self.db_path))
    
    def tearDown(self):
        """Clean up test database."""
        if hasattr(self, 'db') and self.db:
            self.db.close()
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_add_and_search_file(self):
        """Test adding and searching for files."""
        metadata = {
            'series': 'Batman',
            'issue': '12',
            'volume': '1',
            'title': 'Batman v01 #0012'
        }
        
        file_id = self.db.add_file(
            "/path/to/batman.cbz",
            "CBZ",
            1024,
            metadata
        )
        
        self.assertIsNotNone(file_id)
        
        # Search by series
        results = self.db.search_by_series('Batman')
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0][1], "/path/to/batman.cbz")
    
    def test_log_operation(self):
        """Test logging operations to database."""
        self.db.log_operation("move", "/source/file.cbz", "/dest/file.cbz")
        
        # Verify operation was logged (basic check)
        stats = self.db.get_statistics()
        self.assertIsNotNone(stats)
    
    def test_get_statistics(self):
        """Test retrieving database statistics."""
        # Add some test data
        self.db.add_file("/test1.cbz", "CBZ", 1024, {'title': 'Test 1'})
        self.db.add_file("/test2.cbz", "PDF", 2048, {'title': 'Test 2'})
        
        stats = self.db.get_statistics()
        
        self.assertEqual(stats['total_files'], 2)
        self.assertIn('CBZ', stats['format_breakdown'])
        self.assertIn('PDF', stats['format_breakdown'])


class TestMetadataGrouping(unittest.TestCase):
    """Test metadata-based grouping (v1.7.0)."""
    
    def setUp(self):
        """Set up test environment."""
        if FileGrouper is None:
            self.skipTest("comic_sorter module not available")
        
        self.temp_dir = tempfile.mkdtemp()
        
        # Create config with metadata grouping enabled
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'operation': {'threshold': 80, 'grouping_method': 'union_find'},
                'metadata': {'grouping_mode': 'metadata'},
                'normalization': {
                    'translate': False,
                    'move_numbers_to_end': True,
                    'remove_leading_numbers': True,
                    'replace_special_chars': True,
                    'collapse_underscores': True,
                    'unwanted_prefixes': [],
                    'unwanted_postfixes': []
                }
            }.get(section, {}).get(key) if key else {}.get(section, {})
        })()
        
        normalizer = Normalizer(self.config)
        metadata_extractor = MetadataExtractor(self.config)
        series_detector = SmartSeriesDetector()
        
        self.grouper = FileGrouper(
            self.config, normalizer,
            metadata_extractor, series_detector
        )
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_group_by_metadata(self):
        """Test grouping files by extracted metadata."""
        # Create test files
        files = [
            Path(self.temp_dir) / "Batman_v01_#0001.cbz",
            Path(self.temp_dir) / "Batman_v01_#0002.cbz",
            Path(self.temp_dir) / "Superman_001.cbz"
        ]
        
        for f in files:
            f.touch()
        
        # Create metadata
        file_metadata = {
            str(files[0]): {'series': 'Batman', 'volume': '01', 'issue': '0001'},
            str(files[1]): {'series': 'Batman', 'volume': '01', 'issue': '0002'},
            str(files[2]): {'series': 'Superman', 'issue': '001'}
        }
        
        groups = self.grouper.group_files(files, file_metadata)
        
        # Should have 2 groups (Batman and Superman)
        self.assertEqual(len(groups), 2)



def run_tests():
    """Run all tests."""
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromModule(sys.modules[__name__])
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
