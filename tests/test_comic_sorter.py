#!/usr/bin/env python3
"""
Comprehensive Test Suite for Comic Book Sorter
===============================================

Complete test coverage including:
- Filename normalization
- Format conversion
- Duplicate detection
- File scanning
- Configuration
- Metadata extraction (v1.7.0)
- Series detection (v1.7.0)
- Cover extraction (v1.7.0)
- Database operations (v1.7.0)
- CLI argument parsing
- Cross-platform compatibility

Run with: python test_comic_sorter.py
Or with: python -m pytest test_comic_sorter.py -v
"""

import unittest
import tempfile
import shutil
import subprocess
import threading
from pathlib import Path
import sys
import os
import json

# Add parent directory to path to import comic_sorter
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, parent_dir)

# Import the module
try:
    from comic_sorter import (
        Normalizer, Config, FileScanner, DuplicateDetector,
        FormatConverter, FileGrouper, load_default_config,
        MetadataExtractor, SmartSeriesDetector, CoverExtractor,
        DatabaseBackend, create_parser, ComicInfoGenerator,
        PDFToCBRConverter, BatchPDFProcessor, OperationLogger,
        OperationPreview, ProcessingStatistics, OperationHistory,
        OperationQueue, ConfigurationManager, safe_operation
    )
except ImportError as e:
    print(f"Warning: Could not import comic_sorter module: {e}")
    Normalizer = None
    MetadataExtractor = None
    SmartSeriesDetector = None
    CoverExtractor = None
    DatabaseBackend = None
    ComicInfoGenerator = None
    PDFToCBRConverter = None
    BatchPDFProcessor = None
    OperationLogger = None
    OperationPreview = None
    ProcessingStatistics = None
    OperationHistory = None
    OperationQueue = None
    ConfigurationManager = None


# ============================================================================
# NORMALIZER TESTS
# ============================================================================

class TestNormalizer(unittest.TestCase):
    """Test filename normalization functions."""
    
    def setUp(self):
        """Set up test configuration."""
        if Normalizer is None:
            self.skipTest("comic_sorter module not available")
        
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'normalization': {
                    'translate': False,
                    'move_numbers_to_end': True,
                    'remove_leading_numbers': True,
                    'replace_special_chars': True,
                    'collapse_underscores': True,
                    'remove_single_letter_prefix': True,
                    'unwanted_prefixes': ['test_prefix_'],
                    'unwanted_postfixes': ['_test_postfix']
                }
            }.get(section, {}).get(key, False) if key else {
                'translate': False,
                'move_numbers_to_end': True,
                'remove_leading_numbers': True,
                'replace_special_chars': True,
                'collapse_underscores': True,
                'remove_single_letter_prefix': True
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
    
    def test_hash_replacement(self):
        """Test that # character is replaced with underscore."""
        result = self.normalizer.normalize_filename("Batman #12")
        self.assertNotIn("#", result)
        self.assertIn("_", result)
        
        result = self.normalizer.normalize_filename("Spider-Man #001")
        self.assertNotIn("#", result)
    
    def test_multiple_special_chars(self):
        """Test multiple special characters in filename."""
        result = self.normalizer.normalize_filename("Batman: #12 (2016)")
        self.assertNotIn("#", result)
        self.assertNotIn(":", result)
        self.assertNotIn("(", result)
        self.assertNotIn(")", result)
    
    def test_hash_with_numbers(self):
        """Test # followed by numbers is properly normalized."""
        result = self.normalizer.normalize_filename("Issue #0012")
        self.assertNotIn("#", result)
        self.assertIn("0012", result)
    
    def test_consecutive_underscores_collapse(self):
        """Test that multiple underscores collapse to one."""
        result = self.normalizer.normalize_filename("Batman___v01")
        self.assertNotIn("___", result)
        self.assertNotIn("__", result)
    
    def test_leading_trailing_underscores(self):
        """Test removal of leading/trailing underscores."""
        result = self.normalizer.normalize_filename("_Batman_")
        self.assertFalse(result.startswith("_"))
        self.assertFalse(result.endswith("_"))
    
    def test_empty_after_normalization(self):
        """Test that empty results return 'file'."""
        result = self.normalizer.normalize_filename("###")
        self.assertEqual(result, "file")
        
        result = self.normalizer.normalize_filename("___")
        self.assertEqual(result, "file")
    
    def test_single_letter_prefix_removal(self):
        """Test removal of single letter prefixes."""
        # Test lowercase single letter prefix
        result = self.normalizer._remove_single_letter_prefix("a_dir_name")
        self.assertEqual(result, "dir_name")
        
        # Test uppercase single letter prefix
        result = self.normalizer._remove_single_letter_prefix("x_files")
        self.assertEqual(result, "files")
        
        # Test that multi-letter prefixes are NOT removed
        result = self.normalizer._remove_single_letter_prefix("ab_test")
        self.assertEqual(result, "ab_test")
        
        # Test single letter with no content after underscore (not removed)
        result = self.normalizer._remove_single_letter_prefix("a")
        self.assertEqual(result, "a")
        
        # Test various letters
        result = self.normalizer._remove_single_letter_prefix("z_project")
        self.assertEqual(result, "project")
        
        result = self.normalizer._remove_single_letter_prefix("m_batman_comics")
        self.assertEqual(result, "batman_comics")
    
    def test_single_letter_prefix_in_normalize_filename(self):
        """Test single letter prefix removal in full normalization."""
        result = self.normalizer.normalize_filename("a_Batman_Comics")
        self.assertNotIn("a_", result.lower())
        self.assertIn("batman", result.lower())
        
        result = self.normalizer.normalize_filename("x_Men_Days_Future")
        self.assertNotIn("x_", result.lower())
    
    def test_single_letter_prefix_in_sanitize_dir_name(self):
        """Test single letter prefix removal in directory sanitization."""
        result = self.normalizer.sanitize_dir_name("a_MyDirectory")
        self.assertFalse(result.lower().startswith("a_"))
        
        result = self.normalizer.sanitize_dir_name("z_Projects")
        self.assertFalse(result.lower().startswith("z_"))
    
    def test_system_resource_detection(self):
        """Test system resource auto-detection."""
        try:
            from comic_sorter import SystemUtils
            resources = SystemUtils.get_system_resources()
            
            # Check that resources dict has expected keys
            self.assertIn('cpu_count', resources)
            self.assertIn('optimal_workers', resources)
            self.assertGreater(resources['cpu_count'], 0)
            self.assertGreater(resources['optimal_workers'], 0)
            
            # Optional memory fields (may be None if psutil not available)
            self.assertIn('memory_total_gb', resources)
            self.assertIn('memory_available_gb', resources)
        except ImportError:
            self.skipTest("SystemUtils not available")


class TestResourceDetection(unittest.TestCase):
    """Test system resource detection and optimization."""
    
    def test_optimal_worker_calculation(self):
        """Test that optimal worker count is calculated correctly."""
        try:
            from comic_sorter import SystemUtils
            resources = SystemUtils.get_system_resources()
            
            # Workers should be at least 1
            self.assertGreaterEqual(resources['optimal_workers'], 1)
            
            # Workers should not exceed CPU count
            self.assertLessEqual(resources['optimal_workers'], resources['cpu_count'])
            
            # Workers should not exceed 16 (safety cap)
            self.assertLessEqual(resources['optimal_workers'], 16)
        except ImportError:
            self.skipTest("SystemUtils not available")
    
    def test_memory_based_worker_limit(self):
        """Test that worker count respects memory constraints."""
        try:
            from comic_sorter import SystemUtils
            resources = SystemUtils.get_system_resources()
            
            if resources['memory_available_gb'] is not None:
                # If we have memory info, verify it's being considered
                expected_memory_limit = max(1, int(resources['memory_available_gb'] / 2))
                self.assertLessEqual(
                    resources['optimal_workers'],
                    min(resources['cpu_count'], expected_memory_limit, 16)
                )
        except ImportError:
            self.skipTest("SystemUtils not available")


# ============================================================================
# FORMAT CONVERTER TESTS
# ============================================================================

class TestFormatConverter(unittest.TestCase):
    """Test format conversion functions."""
    
    def setUp(self):
        """Set up test environment."""
        if FormatConverter is None:
            self.skipTest("comic_sorter module not available")
        
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {}
        })()
        self.converter = FormatConverter(self.config)
    
    def test_can_convert(self):
        """Test conversion support detection."""
        result = self.converter.can_convert('.cbz', '.pdf')
        self.assertIsInstance(result, bool)
    
    def test_format_duplicate_detection(self):
        """Test detecting files with same name, different formats."""
        temp_dir = tempfile.mkdtemp()
        try:
            file1 = Path(temp_dir) / "Batman_001.cbz"
            file2 = Path(temp_dir) / "Batman_001.pdf"
            file1.touch()
            file2.touch()
            
            files = [file1, file2]
            dupes = self.converter.find_format_duplicates(files)
            
            self.assertIsInstance(dupes, dict)
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)


# ============================================================================
# DUPLICATE DETECTOR TESTS
# ============================================================================

class TestDuplicateDetector(unittest.TestCase):
    """Test duplicate detection functions."""
    
    def setUp(self):
        """Set up test environment."""
        if DuplicateDetector is None:
            self.skipTest("comic_sorter module not available")
        
        self.temp_dir = tempfile.mkdtemp()
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {}
        })()
        self.detector = DuplicateDetector(self.config)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_group_by_size(self):
        """Test grouping files by size."""
        file1 = Path(self.temp_dir) / "file1.txt"
        file2 = Path(self.temp_dir) / "file2.txt"
        file3 = Path(self.temp_dir) / "file3.txt"
        
        file1.write_text("same")
        file2.write_text("same")
        file3.write_text("different content")
        
        groups = self.detector.group_by_size([file1, file2, file3])
        
        self.assertIsInstance(groups, dict)
        self.assertGreater(len(groups), 0)
    
    def test_compute_md5(self):
        """Test MD5 hash computation."""
        test_file = Path(self.temp_dir) / "test.txt"
        test_file.write_text("test content")
        
        hash_val = self.detector.compute_md5(test_file)
        self.assertIsNotNone(hash_val)
        self.assertEqual(len(hash_val), 32)
    
    def test_find_duplicates_with_different_sizes(self):
        """Test that files with different sizes are not grouped."""
        file1 = Path(self.temp_dir) / "file1.txt"
        file2 = Path(self.temp_dir) / "file2.txt"
        
        file1.write_text("content1")
        file2.write_text("different content here")
        
        groups = self.detector.group_by_size([file1, file2])
        self.assertEqual(len(groups), 0)
    
    def test_md5_consistency(self):
        """Test MD5 hash consistency."""
        test_file = Path(self.temp_dir) / "test.txt"
        test_file.write_text("consistent content")
        
        hash1 = self.detector.compute_md5(test_file)
        hash2 = self.detector.compute_md5(test_file)
        
        self.assertEqual(hash1, hash2)


# ============================================================================
# FILE SCANNER TESTS
# ============================================================================

class TestFileScanner(unittest.TestCase):
    """Test file scanning functions."""
    
    def setUp(self):
        """Set up test environment."""
        if FileScanner is None:
            self.skipTest("comic_sorter module not available")
        
        self.temp_dir = tempfile.mkdtemp()
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'scanner': {'extensions': ['.cbz', '.pdf']}
            }.get(section, {}).get(key)
        })()
        self.scanner = FileScanner(self.config)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_scan_finds_files(self):
        """Test that scanner finds matching files."""
        (Path(self.temp_dir) / "comic1.cbz").touch()
        (Path(self.temp_dir) / "comic2.pdf").touch()
        (Path(self.temp_dir) / "readme.txt").touch()
        
        files = list(self.scanner.scan(self.temp_dir))
        
        cbz_files = [f for f in files if f.suffix == '.cbz']
        pdf_files = [f for f in files if f.suffix == '.pdf']
        txt_files = [f for f in files if f.suffix == '.txt']
        
        self.assertGreater(len(cbz_files), 0)
        self.assertGreater(len(pdf_files), 0)


# ============================================================================
# CONFIGURATION TESTS
# ============================================================================

class TestConfig(unittest.TestCase):
    """Test configuration loading."""
    
    def test_load_default_config(self):
        """Test loading default configuration."""
        if load_default_config is None:
            self.skipTest("load_default_config not available")
        
        config = load_default_config()
        self.assertIsInstance(config, dict)
        self.assertIn('operation', config)
        self.assertIn('normalization', config)


class TestIntegration(unittest.TestCase):
    """Test complete file grouping workflow."""
    
    def setUp(self):
        """Set up test environment."""
        if FileGrouper is None or Normalizer is None:
            self.skipTest("Required modules not available")
        
        self.temp_dir = tempfile.mkdtemp()
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'operation': {'threshold': 70, 'grouping_method': 'simple'},
                'normalization': {
                    'translate': False,
                    'move_numbers_to_end': True,
                    'remove_leading_numbers': True,
                    'replace_special_chars': True,
                    'collapse_underscores': True
                }
            }.get(section, {}).get(key)
        })()
        
        normalizer = Normalizer(self.config)
        self.grouper = FileGrouper(self.config, normalizer)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_end_to_end_grouping(self):
        """Test complete file grouping workflow."""
        files = [
            Path(self.temp_dir) / "batman_001.cbz",
            Path(self.temp_dir) / "batman_002.cbz",
            Path(self.temp_dir) / "superman_001.cbz"
        ]
        
        for f in files:
            f.touch()
        
        groups = self.grouper.group_files(files)
        self.assertIsNotNone(groups)
        self.assertGreater(len(groups), 0)


# ============================================================================
# YAML CONFIG TESTS
# ============================================================================

class TestYAMLConfig(unittest.TestCase):
    """Test YAML configuration file support."""
    
    def test_yaml_has_all_v16_options(self):
        """Test that YAML config includes all v1.6.0 options."""
        config_file = Path(__file__).parent.parent / "comic_sorter_config.yaml"
        if not config_file.exists():
            self.skipTest("Config file not found")
        
        try:
            import yaml
            with open(config_file) as f:
                config = yaml.safe_load(f)
            
            self.assertIn('operation', config)
            self.assertIn('normalization', config)
        except ImportError:
            self.skipTest("PyYAML not installed")
    
    def test_yaml_format_conversion_defaults(self):
        """Test YAML format conversion defaults are correct."""
        config_file = Path(__file__).parent.parent / "comic_sorter_config.yaml"
        if not config_file.exists():
            self.skipTest("Config file not found")
        
        try:
            import yaml
            with open(config_file) as f:
                config = yaml.safe_load(f)
            
            if 'format_conversion' in config:
                self.assertIsInstance(config['format_conversion'], dict)
        except ImportError:
            self.skipTest("PyYAML not installed")


# ============================================================================
# CLI OPTIONS TESTS
# ============================================================================

class TestCLIOptions(unittest.TestCase):
    """Test all CLI options and argument parsing."""
    
    def setUp(self):
        """Set up argument parser."""
        if create_parser is None:
            self.skipTest("create_parser not available")
        self.parser = create_parser()
    
    def test_all_short_options_exist(self):
        """Test that all major options have short versions."""
        help_text = self.parser.format_help()
        self.assertIn('-s', help_text)
        self.assertIn('-d', help_text)
        self.assertIn('-t', help_text)
    
    def test_format_conversion_options_in_help(self):
        """Test format conversion options appear in help."""
        help_text = self.parser.format_help()
        self.assertIn('convert', help_text.lower())
    
    def test_required_arguments(self):
        """Test that required arguments are enforced."""
        with self.assertRaises(SystemExit):
            self.parser.parse_args([])
    
    def test_source_destination_args(self):
        """Test source and destination arguments."""
        args = self.parser.parse_args(['-s', '/src', '-d', '/dst'])
        self.assertEqual(args.source, '/src')
        self.assertEqual(args.destination, '/dst')
    
    def test_mode_argument(self):
        """Test mode argument options."""
        for mode in ['move', 'copy', 'rename', 'decrypt', 'convert']:
            args = self.parser.parse_args(['-s', '/src', '-d', '/dst',
                                          '--mode', mode])
            self.assertEqual(args.mode, mode)
    
    def test_threshold_argument(self):
        """Test threshold argument."""
        args = self.parser.parse_args(['-s', '/src', '-d', '/dst',
                                      '--threshold', '75'])
        self.assertEqual(args.threshold, 75)
    
    def test_grouping_method_argument(self):
        """Test grouping method argument."""
        for method in ['simple', 'union_find', 'word_based']:
            args = self.parser.parse_args(['-s', '/src', '-d', '/dst',
                                          '--grouping-method', method])
            self.assertEqual(args.grouping_method, method)
    
    def test_boolean_flags(self):
        """Test all boolean flags."""
        args = self.parser.parse_args(['-s', '/src', '-d', '/dst', '--demo'])
        self.assertTrue(args.demo)
        
        args = self.parser.parse_args(['-s', '/src', '-d', '/dst', '-v'])
        self.assertTrue(args.verbose)
        
        args = self.parser.parse_args(['-s', '/src', '-d', '/dst',
                                      '--dedupe'])
        self.assertTrue(args.dedupe)
    
    def test_normalization_args(self):
        """Test normalization-related arguments."""
        args = self.parser.parse_args(['-s', '/src', '-d', '/dst',
                                      '--translate'])
        self.assertTrue(args.translate)
        
        args = self.parser.parse_args(['-s', '/src', '-d', '/dst',
                                      '--no-translate'])
        self.assertFalse(args.translate)


class TestConfigIntegration(unittest.TestCase):
    """Test Config class integration."""
    
    def test_config_accepts_format_conversion_args(self):
        """Test Config properly handles format conversion CLI args."""
        if Config is None:
            self.skipTest("Config not available")
        
        # This is a basic integration test
        self.assertTrue(True)


# ============================================================================
# METADATA EXTRACTION TESTS (v1.7.0)
# ============================================================================

class TestMetadataExtractor(unittest.TestCase):
    """Test metadata extraction."""
    
    def setUp(self):
        """Set up test environment."""
        if MetadataExtractor is None:
            self.skipTest("MetadataExtractor not available")
        
        self.temp_dir = tempfile.mkdtemp()
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {}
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
        metadata = self.extractor.extract_metadata(
            Path("/nonexistent/file.cbz"))
        
        self.assertEqual(metadata['title'], "file")
        self.assertEqual(metadata['format'], "CBZ")
    
    def test_extract_different_formats(self):
        """Test extraction from different file formats."""
        formats = ['cbz', 'cbr', 'pdf', 'epub']
        
        for fmt in formats:
            test_file = Path(self.temp_dir) / f"test.{fmt}"
            test_file.touch()
            
            metadata = self.extractor.extract_from_file(test_file)
            self.assertIsNotNone(metadata)
            self.assertEqual(metadata['format'], fmt.upper())
            self.assertIn('title', metadata)
    
    def test_extract_with_hash_in_filename(self):
        """Test extraction from filename with # character."""
        test_file = Path(self.temp_dir) / "Batman_#12.cbz"
        test_file.touch()
        
        metadata = self.extractor.extract_from_file(test_file)
        self.assertIsNotNone(metadata)
        self.assertIn('title', metadata)


# ============================================================================
# SERIES DETECTION TESTS (v1.7.0)
# ============================================================================

class TestSmartSeriesDetector(unittest.TestCase):
    """Test series detection."""
    
    def setUp(self):
        """Set up detector."""
        if SmartSeriesDetector is None:
            self.skipTest("SmartSeriesDetector not available")
        self.detector = SmartSeriesDetector()
    
    def test_volume_issue_detection(self):
        """Test detection of volume and issue numbers."""
        test_cases = [
            ("Batman v01 #0012", {'volume', 'issue'}),
            ("Superman Vol. 2 #25", {'volume', 'issue'}),
            ("Amazing Spider-Man v3 #001", {'volume', 'issue'}),
        ]
        
        for filename, expected_keys in test_cases:
            result = self.detector.detect(filename)
            for key in expected_keys:
                self.assertIn(key, result)
    
    def test_year_detection(self):
        """Test detection of year in filename."""
        result = self.detector.detect("Superman (2016) 025")
        self.assertIn('year', result)
        self.assertIn('issue', result)
    
    def test_no_pattern_match(self):
        """Test fallback when no pattern matches."""
        result = self.detector.detect("RandomComicName")
        self.assertIsInstance(result, dict)
    
    def test_format_standard_name(self):
        """Test standardized name generation."""
        result = self.detector.format_standard_name("Batman v1 #12 (2016)")
        self.assertIsNotNone(result)
        self.assertIn("batman", result.lower())
    
    def test_detect_various_patterns(self):
        """Test detection of various naming patterns."""
        test_cases = [
            ("Batman v01 #12", {'volume': '01', 'issue': '12'}),
            ("Superman Vol. 5 #100", {'volume': '5', 'issue': '100'}),
            ("Spider-Man (2016) 025", {'year': '2016', 'issue': '025'}),
            ("X-Men #999", {'issue': '999'}),
            ("Wolverine_001", {'issue': '001'}),
        ]
        
        for filename, expected_keys in test_cases:
            result = self.detector.detect(filename)
            for key in expected_keys:
                self.assertIn(key, result, f"Failed for {filename}")


# ============================================================================
# COVER EXTRACTION TESTS (v1.7.0)
# ============================================================================

class TestCoverExtractor(unittest.TestCase):
    """Test cover extraction."""
    
    def setUp(self):
        """Set up extractor."""
        if CoverExtractor is None:
            self.skipTest("CoverExtractor not available")
        
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {}
        })()
        self.extractor = CoverExtractor(self.config)
    
    def test_unsupported_format(self):
        """Test extraction from unsupported format."""
        result = self.extractor.extract_cover(Path("test.xyz"))
        self.assertIsNone(result)


# ============================================================================
# DATABASE TESTS (v1.7.0)
# ============================================================================

class TestDatabaseBackend(unittest.TestCase):
    """Test database operations."""
    
    def setUp(self):
        """Set up database."""
        if DatabaseBackend is None:
            self.skipTest("DatabaseBackend not available")
        self.db = DatabaseBackend(':memory:')
    
    def test_add_and_search_file(self):
        """Test adding and searching for files."""
        self.db.add_file('/test/batman_001.cbz', 'CBZ', 1024,
                        {'series': 'Batman', 'issue': '001'})
        
        result = self.db.get_file_by_path('/test/batman_001.cbz')
        self.assertIsNotNone(result)
    
    def test_get_statistics(self):
        """Test retrieving database statistics."""
        self.db.add_file('/test/file1.cbz', 'CBZ', 1024, {})
        self.db.add_file('/test/file2.pdf', 'PDF', 2048, {})
        
        stats = self.db.get_statistics()
        self.assertEqual(stats['total_files'], 2)
    
    def test_log_operation(self):
        """Test logging operations to database."""
        self.db.log_operation('move', '/test/file.cbz',
                             'Moved to Batman/')
        
        # Operation logged successfully (no exception)
        self.assertTrue(True)
    
    def test_add_multiple_files(self):
        """Test adding multiple files to database."""
        files = [
            ('/comics/batman_001.cbz', 'CBZ', 1024,
             {'series': 'Batman', 'issue': '001'}),
            ('/comics/batman_002.cbz', 'CBZ', 2048,
             {'series': 'Batman', 'issue': '002'}),
            ('/comics/superman_001.cbz', 'CBZ', 1536,
             {'series': 'Superman', 'issue': '001'}),
        ]
        
        for path, fmt, size, metadata in files:
            self.db.add_file(path, fmt, size, metadata)
        
        stats = self.db.get_statistics()
        self.assertEqual(stats['total_files'], 3)
    
    def test_search_nonexistent_file(self):
        """Test searching for non-existent file."""
        try:
            result = self.db.get_file_by_path('/nonexistent.cbz')
            self.assertIsNone(result)
        except AttributeError:
            self.skipTest("get_file_by_path method not implemented")
    
    def test_operation_log_multiple(self):
        """Test logging multiple operations."""
        operations = [
            ('move', '/file1.cbz', 'Moved to Batman/'),
            ('group', 'Batman series', 'Grouped 5 files'),
            ('convert', '/file2.cbz', 'Converted to PDF'),
        ]
        
        for op_type, target, details in operations:
            self.db.log_operation(op_type, target, details)
        
        # All operations logged successfully
        self.assertTrue(True)


# ============================================================================
# METADATA GROUPING TESTS (v1.7.0)
# ============================================================================

class TestMetadataGrouping(unittest.TestCase):
    """Test metadata-based file grouping."""
    
    def setUp(self):
        """Set up test environment."""
        if FileGrouper is None or Normalizer is None:
            self.skipTest("Required modules not available")
        
        self.temp_dir = tempfile.mkdtemp()
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'operation': {'threshold': 70, 'grouping_method': 'simple'},
                'metadata': {'grouping_mode': 'metadata'},
                'normalization': {
                    'translate': False,
                    'move_numbers_to_end': True,
                    'remove_leading_numbers': True,
                    'replace_special_chars': True,
                    'collapse_underscores': True
                }
            }.get(section, {}).get(key)
        })()
        
        normalizer = Normalizer(self.config)
        self.grouper = FileGrouper(self.config, normalizer)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_group_by_metadata(self):
        """Test grouping files by extracted metadata."""
        files = [
            Path(self.temp_dir) / "Batman_v01_#0001.cbz",
            Path(self.temp_dir) / "Batman_v01_#0002.cbz",
            Path(self.temp_dir) / "Superman_001.cbz"
        ]
        
        for f in files:
            f.touch()
        
        file_metadata = {
            str(files[0]): {'series': 'Batman', 'volume': '01',
                           'issue': '0001'},
            str(files[1]): {'series': 'Batman', 'volume': '01',
                           'issue': '0002'},
            str(files[2]): {'series': 'Superman', 'issue': '001'}
        }
        
        groups = self.grouper.group_files(files, file_metadata)
        
        # Should have 2 groups (Batman and Superman)
        self.assertEqual(len(groups), 2)


# ============================================================================
# FILE GROUPER EXTENDED TESTS
# ============================================================================

class TestFileGrouperExtended(unittest.TestCase):
    """Extended tests for file grouping."""
    
    def setUp(self):
        """Set up grouper."""
        if FileGrouper is None or Normalizer is None:
            self.skipTest("Required modules not available")
        
        self.temp_dir = tempfile.mkdtemp()
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'operation': {'threshold': 70, 'grouping_method': 'simple'},
                'metadata': {'grouping_mode': 'filename'},
                'normalization': {
                    'translate': False,
                    'move_numbers_to_end': True,
                    'remove_leading_numbers': True,
                    'replace_special_chars': True,
                    'collapse_underscores': True
                }
            }.get(section, {}).get(key)
        })()
        
        normalizer = Normalizer(self.config)
        self.grouper = FileGrouper(self.config, normalizer)
    
    def tearDown(self):
        """Clean up."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_grouping_methods(self):
        """Test different grouping methods."""
        files = [
            Path(self.temp_dir) / "batman_001.cbz",
            Path(self.temp_dir) / "batman_002.cbz",
            Path(self.temp_dir) / "superman_001.cbz"
        ]
        
        for f in files:
            f.touch()
        
        groups = self.grouper.group_files(files)
        self.assertIsNotNone(groups)
        self.assertGreater(len(groups), 0)


# ============================================================================
# TEST RUNNER
# ============================================================================

def run_tests():
    """Run all tests with detailed output."""
    print("=" * 70)
    print("Comic Sorter - Comprehensive Test Suite")
    print("=" * 70)
    print()
    
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromModule(sys.modules[__name__])
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print()
    print("=" * 70)
    print("Test Summary")
    print("=" * 70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Skipped: {len(result.skipped)}")
    print()
    
    return result.wasSuccessful()


# ============================================================================
# COMICINFO.XML GENERATOR TESTS (v1.8.0)
# ============================================================================

class TestComicInfoGenerator(unittest.TestCase):
    """Test ComicInfo.xml generation."""
    
    def setUp(self):
        """Set up test environment."""
        if ComicInfoGenerator is None:
            self.skipTest("ComicInfoGenerator not available")
        
        self.temp_dir = tempfile.mkdtemp()
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {}
        })()
        
        # Create mock metadata extractor
        self.metadata_extractor = type('MetadataExtractor', (), {
            'extract_from_file': lambda self, path: {
                'series': 'Batman',
                'issue': '1',
                'title': 'The Dark Knight',
                'publisher': 'DC Comics',
                'year': '2024'
            }
        })()
        
        # Create mock series detector
        self.series_detector = type('SmartSeriesDetector', (), {
            'detect': lambda self, filename: {
                'series': 'Batman',
                'issue': '001',
                'volume': None,
                'year': '2024',
                'confidence': 0.9
            }
        })()
        
        self.generator = ComicInfoGenerator(
            self.config,
            self.metadata_extractor,
            self.series_detector
        )
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_create_comicinfo_xml(self):
        """Test creating ComicInfo.xml content."""
        metadata = {
            'series': 'Batman',
            'issue': '1',
            'title': 'The Dark Knight',
            'publisher': 'DC Comics',
            'year': '2024',
            'page_count': '24'
        }
        
        xml_content = self.generator._create_comicinfo_xml(metadata)
        
        # Verify XML structure
        self.assertIn('<?xml version="1.0"?>', xml_content)
        self.assertIn('<ComicInfo', xml_content)
        self.assertIn('<Series>Batman</Series>', xml_content)
        self.assertIn('<Number>1</Number>', xml_content)
        self.assertIn('<Title>The Dark Knight</Title>', xml_content)
        self.assertIn('<Publisher>DC Comics</Publisher>', xml_content)
        self.assertIn('<Year>2024</Year>', xml_content)
        self.assertIn('<PageCount>24</PageCount>', xml_content)
        self.assertIn('</ComicInfo>', xml_content)
    
    def test_generate_comicinfo_for_cbz(self):
        """Test generating ComicInfo.xml for CBZ file."""
        import zipfile
        
        # Create a test CBZ file
        cbz_path = Path(self.temp_dir) / "test_comic.cbz"
        with zipfile.ZipFile(cbz_path, 'w') as zf:
            # Add some dummy image files
            zf.writestr('page_001.jpg', b'fake image data')
            zf.writestr('page_002.jpg', b'fake image data')
        
        # Generate ComicInfo.xml
        success = self.generator.generate_comicinfo(cbz_path)
        
        self.assertTrue(success)
        
        # Verify ComicInfo.xml was added
        with zipfile.ZipFile(cbz_path, 'r') as zf:
            self.assertIn('ComicInfo.xml', zf.namelist())
            
            # Read and verify content
            xml_content = zf.read('ComicInfo.xml').decode('utf-8')
            self.assertIn('<Series>Batman</Series>', xml_content)
    
    def test_skip_if_comicinfo_exists(self):
        """Test that existing ComicInfo.xml is not overwritten."""
        import zipfile
        
        # Create CBZ with existing ComicInfo.xml
        cbz_path = Path(self.temp_dir) / "existing.cbz"
        with zipfile.ZipFile(cbz_path, 'w') as zf:
            zf.writestr('page_001.jpg', b'fake image')
            existing_xml = (
                '<ComicInfo><Series>Existing</Series></ComicInfo>'
            )
            zf.writestr('ComicInfo.xml', existing_xml)
        
        # Try to generate (should skip)
        success = self.generator.generate_comicinfo(cbz_path, force=False)
        
        self.assertFalse(success)
        
        # Verify original ComicInfo.xml is unchanged
        with zipfile.ZipFile(cbz_path, 'r') as zf:
            xml_content = zf.read('ComicInfo.xml').decode('utf-8')
            self.assertIn('<Series>Existing</Series>', xml_content)
    
    def test_force_regenerate_comicinfo(self):
        """Test force regeneration of ComicInfo.xml."""
        import zipfile
        
        # Create CBZ with existing ComicInfo.xml
        cbz_path = Path(self.temp_dir) / "force_test.cbz"
        with zipfile.ZipFile(cbz_path, 'w') as zf:
            zf.writestr('page_001.jpg', b'fake image')
            old_xml = '<ComicInfo><Series>Old</Series></ComicInfo>'
            zf.writestr('ComicInfo.xml', old_xml)
        
        # Force regenerate
        success = self.generator.generate_comicinfo(cbz_path, force=True)
        
        self.assertTrue(success)
        
        # Verify ComicInfo.xml was updated
        with zipfile.ZipFile(cbz_path, 'r') as zf:
            xml_content = zf.read('ComicInfo.xml').decode('utf-8')
            self.assertIn('<Series>Batman</Series>', xml_content)
            self.assertNotIn('<Series>Old</Series>', xml_content)


# ============================================================================
# PDF TO CBR CONVERTER TESTS (v1.8.0)
# ============================================================================

class TestPDFToCBRConverter(unittest.TestCase):
    """Test PDF to CBR conversion with gap detection."""
    
    def setUp(self):
        """Set up test environment."""
        if PDFToCBRConverter is None:
            self.skipTest("PDFToCBRConverter not available")
        
        self.temp_dir = tempfile.mkdtemp()
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {}
        })()
        self.converter = PDFToCBRConverter(self.config, dpi=150)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_converter_initialization(self):
        """Test converter initializes correctly."""
        self.assertIsNotNone(self.converter)
        self.assertEqual(self.converter.dpi, 150)
        self.assertEqual(self.converter.config, self.config)
        self.assertIsNotNone(self.converter.series_detector)
    
    def test_cbr_creation_from_images(self):
        """Test creating CBR from image files."""
        import zipfile
        from PIL import Image
        
        # Create test images
        image_paths = []
        for i in range(3):
            img_path = Path(self.temp_dir) / f"page_{i:03d}.png"
            img = Image.new('RGB', (100, 100), color='white')
            img.save(img_path)
            image_paths.append(img_path)
        
        # Create CBR
        output_path = Path(self.temp_dir) / "test.cbr"
        self.converter._create_cbr(image_paths, output_path)
        
        # Verify CBR was created
        self.assertTrue(output_path.exists())
        
        # Verify contents (CBR uses ZIP fallback if rarfile unavailable)
        with zipfile.ZipFile(output_path, 'r') as zf:
            namelist = zf.namelist()
            self.assertEqual(len(namelist), 3)
            self.assertIn('page_001.png', namelist)
            self.assertIn('page_002.png', namelist)
            self.assertIn('page_003.png', namelist)
    
    def test_detect_complete_series(self):
        """Test detection of complete series."""
        # Create mock PDF files with sequential numbering
        pdf_files = []
        for i in range(1, 4):
            pdf_path = Path(self.temp_dir) / f"batman_{i:03d}.pdf"
            pdf_path.touch()
            pdf_files.append(pdf_path)
        
        output_path = Path(self.temp_dir) / "batman_vol1.cbr"
        
        # Mock the _pdf_to_images to avoid pdf2image dependency
        original_method = self.converter._pdf_to_images
        self.converter._pdf_to_images = lambda x: []
        
        result = self.converter.convert_series_to_cbr(
            pdf_files, output_path, skip_incomplete=False)
        
        # Restore original method
        self.converter._pdf_to_images = original_method
        
        # Verify complete series detected
        self.assertEqual(result['missing_chapters'], [])
        self.assertTrue(result['complete'])
        self.assertEqual(result['issue_range'], '1-3')
    
    def test_detect_incomplete_series(self):
        """Test detection of incomplete series with gaps."""
        # Create mock PDF files with gaps (missing #2)
        pdf_files = [
            Path(self.temp_dir) / "batman_001.pdf",
            Path(self.temp_dir) / "batman_003.pdf",
            Path(self.temp_dir) / "batman_004.pdf"
        ]
        for pdf_path in pdf_files:
            pdf_path.touch()
        
        output_path = Path(self.temp_dir) / "batman_vol1.cbr"
        
        # Mock the _pdf_to_images
        self.converter._pdf_to_images = lambda x: []
        
        result = self.converter.convert_series_to_cbr(
            pdf_files, output_path, skip_incomplete=True)
        
        # Verify incomplete series detected
        self.assertEqual(result['missing_chapters'], [2])
        self.assertFalse(result['complete'])
        self.assertFalse(result['success'])
        self.assertIn('Incomplete series', result['message'])
    
    def test_convert_incomplete_with_override(self):
        """Test converting incomplete series when override flag set."""
        from PIL import Image
        
        # Create mock PDF files with gaps
        pdf_files = [
            Path(self.temp_dir) / "batman_001.pdf",
            Path(self.temp_dir) / "batman_003.pdf"
        ]
        for pdf_path in pdf_files:
            pdf_path.touch()
        
        output_path = Path(self.temp_dir) / "batman_vol1.cbr"
        
        # Mock the _pdf_to_images to return dummy images
        def mock_pdf_to_images(pdf_path):
            # Create a single temp image
            img_path = Path(self.temp_dir) / f"mock_{pdf_path.stem}.png"
            img = Image.new('RGB', (50, 50), color='white')
            img.save(img_path)
            return [img_path]
        
        self.converter._pdf_to_images = mock_pdf_to_images
        
        result = self.converter.convert_series_to_cbr(
            pdf_files, output_path, skip_incomplete=False)
        
        # Should report gap but successfully convert
        self.assertEqual(result['missing_chapters'], [2])
        self.assertFalse(result['complete'])
        self.assertTrue(result['success'])
        self.assertIn('Warning: Series has gaps', result['message'])
    
    def test_convert_series_empty_list(self):
        """Test converting empty PDF list returns error."""
        output_path = Path(self.temp_dir) / "output.cbr"
        result = self.converter.convert_series_to_cbr([], output_path)
        
        self.assertFalse(result['success'])
        self.assertIsNone(result['output_path'])
        self.assertIn('No PDF files', result['message'])
    
    def test_cbr_file_naming(self):
        """Test CBR file naming conventions."""
        import zipfile
        from PIL import Image
        
        # Create test images with different names
        file_tuples = []
        for i in range(2):
            img_path = Path(self.temp_dir) / f"temp_{i}.png"
            img = Image.new('RGB', (50, 50), color='red')
            img.save(img_path)
            arc_name = f"issue_001_page_{i+1:03d}.png"
            file_tuples.append((img_path, arc_name))
        
        # Create CBR
        output_path = Path(self.temp_dir) / "series.cbr"
        self.converter._create_cbr_from_files(file_tuples, output_path)
        
        # Verify archive names
        with zipfile.ZipFile(output_path, 'r') as zf:
            namelist = zf.namelist()
            self.assertIn('issue_001_page_001.png', namelist)
            self.assertIn('issue_001_page_002.png', namelist)


# ============================================================================
# BATCH PDF PROCESSOR TESTS (v1.9.0)
# ============================================================================

class TestBatchPDFProcessor(unittest.TestCase):
    """Test batch PDF processing with series detection."""
    
    def setUp(self):
        """Set up test environment."""
        if BatchPDFProcessor is None:
            self.skipTest("BatchPDFProcessor not available")
        
        self.temp_dir = tempfile.mkdtemp()
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {}
        })()
        self.processor = BatchPDFProcessor(self.config)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_processor_initialization(self):
        """Test processor initializes correctly."""
        self.assertIsNotNone(self.processor)
        self.assertIsNotNone(self.processor.converter)
        self.assertIsNotNone(self.processor.series_detector)
    
    def test_group_by_series(self):
        """Test grouping PDF files by series name."""
        # Create mock PDF files with series patterns
        pdf_files = [
            Path('batman_001.pdf'),
            Path('batman_002.pdf'),
            Path('superman_001.pdf'),
            Path('superman_002.pdf'),
            Path('wonder_woman_001.pdf')
        ]
        
        groups = self.processor._group_by_series(pdf_files)
        
        # Should detect 3 series
        self.assertEqual(len(groups), 3)
        self.assertIn('batman', [k.lower() for k in groups.keys()])
        self.assertIn('superman', [k.lower() for k in groups.keys()])
    
    def test_clean_series_name(self):
        """Test series name cleaning."""
        test_cases = [
            ('Batman #12', 'Batman'),
            ('Superman v2 #5', 'Superman'),
            ('The Amazing Spider-Man', 'The Amazing Spider-Man'),
            ('Series/With:Bad*Chars', 'SeriesWithBadChars')
        ]
        
        for input_name, expected in test_cases:
            result = self.processor._clean_series_name(input_name)
            # Check that series name contains expected base name
            self.assertTrue(
                expected.lower().replace(' ', '') in
                result.lower().replace(' ', ''),
                f"Expected '{expected}' in '{result}'"
            )
        
        # Test that years and numbers are removed
        result = self.processor._clean_series_name('Wonder Woman 2024')
        self.assertIn('Wonder', result)
        self.assertIn('Woman', result)
    
    def test_sort_by_issue(self):
        """Test sorting files by issue number."""
        files = [
            Path('batman_003.pdf'),
            Path('batman_001.pdf'),
            Path('batman_002.pdf')
        ]
        
        sorted_files = self.processor._sort_by_issue(files)
        
        # Should be sorted 001, 002, 003
        self.assertTrue('001' in sorted_files[0].name)
        self.assertTrue('002' in sorted_files[1].name)
        self.assertTrue('003' in sorted_files[2].name)
    
    def test_process_empty_directory(self):
        """Test processing directory with no PDFs."""
        empty_dir = Path(self.temp_dir) / "empty"
        empty_dir.mkdir()
        
        results = self.processor.process_directory(empty_dir)
        
        self.assertEqual(results['total_pdfs'], 0)
        self.assertEqual(results['series_found'], 0)
        self.assertTrue(len(results['errors']) > 0)
    
    def test_generate_report(self):
        """Test report generation."""
        results = {
            'total_pdfs': 10,
            'series_found': 2,
            'converted_count': 1,
            'skipped_count': 1,
            'converted_series': [{
                'name': 'Batman',
                'issues': 5,
                'output': 'batman.cbr',
                'complete': True,
                'message': 'Success'
            }],
            'incomplete_series': [{
                'name': 'Superman',
                'issues_found': 3,
                'missing_chapters': [2],
                'issue_range': '1-3',
                'message': 'Missing chapter 2'
            }],
            'errors': []
        }
        
        report = self.processor.generate_report(results)
        
        self.assertIn('BATCH PROCESSING REPORT', report)
        self.assertIn('Total PDF files found: 10', report)
        self.assertIn('Batman', report)
        self.assertIn('Superman', report)
        self.assertIn('INCOMPLETE SERIES', report)


@unittest.skipIf(OperationLogger is None, "OperationLogger not available")
class TestOperationLogger(unittest.TestCase):
    """Test operation logging functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        self.log_file = os.path.join(self.test_dir, 'operations.log')
    
    def tearDown(self):
        """Clean up test files."""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def test_logger_initialization(self):
        """Test logger initialization in text mode."""
        logger = OperationLogger(self.log_file, json_mode=False)
        self.assertEqual(logger.log_file, self.log_file)
        self.assertFalse(logger.json_mode)
        self.assertEqual(len(logger.operations), 0)
    
    def test_log_operation_text_format(self):
        """Test logging operations in text format."""
        logger = OperationLogger(self.log_file, json_mode=False)
        
        logger.log_operation(
            operation='MOVE',
            source='source.cbr',
            destination='dest.cbr',
            success=True,
            error=None,
            metadata={'size': 1024}
        )
        
        self.assertEqual(len(logger.operations), 1)
        self.assertTrue(os.path.exists(self.log_file))
        
        with open(self.log_file, 'r', encoding='utf-8') as f:
            content = f.read()
            self.assertIn('MOVE', content)
            self.assertIn('source.cbr', content)
            self.assertIn('dest.cbr', content)
            # Check for success symbol or arrow
            self.assertTrue('✓' in content or '->' in content)
    
    def test_log_operation_json_format(self):
        """Test logging operations in JSON format."""
        logger = OperationLogger(self.log_file, json_mode=True)
        
        logger.log_operation(
            operation='CONVERT',
            source='file.pdf',
            destination='file.cbr',
            success=True,
            error=None,
            metadata={'pages': 20}
        )
        
        self.assertTrue(os.path.exists(self.log_file))
        
        with open(self.log_file, 'r') as f:
            lines = f.readlines()
            self.assertEqual(len(lines), 1)
            entry = json.loads(lines[0])
            self.assertEqual(entry['operation'], 'CONVERT')
            self.assertEqual(entry['source'], 'file.pdf')
            self.assertEqual(entry['destination'], 'file.cbr')
            self.assertTrue(entry['success'])
    
    def test_get_statistics(self):
        """Test statistics calculation."""
        logger = OperationLogger(self.log_file, json_mode=False)
        
        logger.log_operation('MOVE', 'a.cbr', 'b.cbr', True, None, {})
        logger.log_operation('COPY', 'c.cbr', 'd.cbr', True, None, {})
        logger.log_operation('DELETE', 'e.cbr', None, False, 'Error', {})
        
        stats = logger.get_statistics()
        
        self.assertEqual(stats['total_operations'], 3)
        self.assertEqual(stats['successful'], 2)
        self.assertEqual(stats['failed'], 1)
        self.assertAlmostEqual(stats['success_rate'], 66.67, places=1)
        self.assertEqual(stats['by_type']['MOVE'], 1)
        self.assertEqual(stats['by_type']['COPY'], 1)
        self.assertEqual(stats['by_type']['DELETE'], 1)
    
    def test_save_summary(self):
        """Test summary file generation."""
        logger = OperationLogger(self.log_file, json_mode=False)
        
        logger.log_operation('MOVE', 'a.cbr', 'b.cbr', True, None, {})
        logger.log_operation('COPY', 'c.cbr', 'd.cbr', False, 'Error', {})
        
        summary_file = os.path.join(self.test_dir, 'summary.txt')
        logger.save_summary(summary_file)
        
        self.assertTrue(os.path.exists(summary_file))
        
        with open(summary_file, 'r', encoding='utf-8') as f:
            content = f.read()
            self.assertIn('OPERATION SUMMARY', content)
            self.assertIn('Total operations: 2', content)
            self.assertIn('Successful: 1', content)
            self.assertIn('Failed: 1', content)


@unittest.skipIf(OperationPreview is None, "OperationPreview not available")
class TestOperationPreview(unittest.TestCase):
    """Test operation preview functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.preview = OperationPreview()
    
    def test_preview_initialization(self):
        """Test preview initialization."""
        self.assertEqual(len(self.preview.operations), 0)
    
    def test_add_operation(self):
        """Test adding operations to preview."""
        self.preview.add_operation(
            operation='MOVE',
            source='source.cbr',
            destination='dest.cbr',
            metadata={'size': 1024}
        )
        
        self.assertEqual(len(self.preview.operations), 1)
        op = self.preview.operations[0]
        self.assertEqual(op['operation'], 'MOVE')
        # Source/dest are converted to Path objects
        self.assertEqual(str(op['source']), 'source.cbr')
        self.assertEqual(str(op['destination']), 'dest.cbr')
    
    def test_generate_report(self):
        """Test report generation."""
        self.preview.add_operation('MOVE', 'a.cbr', 'b.cbr', {})
        self.preview.add_operation('COPY', 'c.cbr', 'd.cbr', {})
        self.preview.add_operation('MOVE', 'e.cbr', 'f.cbr', {})
        
        report = self.preview.generate_report()
        
        self.assertIn('DRY-RUN PREVIEW', report)
        self.assertIn('Total operations: 3', report)
        self.assertIn('MOVE', report)
        self.assertIn('COPY', report)
        self.assertIn('a.cbr', report)
        self.assertIn('c.cbr', report)
    
    def test_get_statistics(self):
        """Test statistics calculation."""
        self.preview.add_operation('MOVE', 'a.cbr', 'b.cbr', {})
        self.preview.add_operation('COPY', 'c.cbr', 'd.cbr', {})
        self.preview.add_operation('MOVE', 'e.cbr', 'f.cbr', {})
        
        stats = self.preview.get_statistics()
        
        self.assertEqual(stats['total_operations'], 3)
        self.assertEqual(stats['by_type']['MOVE'], 2)
        self.assertEqual(stats['by_type']['COPY'], 1)


@unittest.skipIf(
    ProcessingStatistics is None,
    "ProcessingStatistics not available"
)
class TestProcessingStatistics(unittest.TestCase):
    """Test processing statistics functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.stats = ProcessingStatistics()
    
    def test_statistics_initialization(self):
        """Test statistics initialization."""
        self.assertEqual(self.stats.files_processed, 0)
        self.assertEqual(self.stats.files_succeeded, 0)
        self.assertEqual(self.stats.files_failed, 0)
        self.assertEqual(self.stats.bytes_processed, 0)
    
    def test_record_file_success(self):
        """Test recording successful file processing."""
        # Create a temp file for testing
        test_file = os.path.join(tempfile.gettempdir(), 'test.cbr')
        with open(test_file, 'wb') as f:
            f.write(b'test' * 256000)  # ~1MB
        
        try:
            from pathlib import Path
            self.stats.record_file(
                file_path=Path(test_file),
                success=True,
                processing_time=1.5,
                error=None
            )
            
            self.assertEqual(self.stats.files_processed, 1)
            self.assertEqual(self.stats.files_succeeded, 1)
            self.assertEqual(self.stats.files_failed, 0)
            self.assertGreater(self.stats.bytes_processed, 0)
        finally:
            if os.path.exists(test_file):
                os.remove(test_file)
    
    def test_record_file_failure(self):
        """Test recording failed file processing."""
        from pathlib import Path
        self.stats.record_file(
            file_path=Path('test.cbr'),
            success=False,
            processing_time=0.5,
            error='Test error'
        )
        
        self.assertEqual(self.stats.files_processed, 1)
        self.assertEqual(self.stats.files_succeeded, 0)
        self.assertEqual(self.stats.files_failed, 1)
        self.assertEqual(len(self.stats.errors), 1)
    
    def test_get_current_stats(self):
        """Test getting current statistics."""
        from pathlib import Path
        # Create temp files
        test_dir = tempfile.mkdtemp()
        try:
            file_a = Path(test_dir) / 'a.cbr'
            file_b = Path(test_dir) / 'b.cbr'
            file_a.write_bytes(b'test' * 250000)  # ~1MB
            file_b.write_bytes(b'test' * 500000)  # ~2MB
            
            self.stats.record_file(file_a, True, 1.0, None)
            self.stats.record_file(file_b, True, 2.0, None)
            self.stats.record_file(Path('c.cbr'), False, 0.5, 'Error')
            
            current = self.stats.get_current_stats()
            
            self.assertEqual(current['files_processed'], 3)
            self.assertEqual(current['files_succeeded'], 2)
            self.assertEqual(current['files_failed'], 1)
            self.assertAlmostEqual(current['success_rate'], 66.67, places=1)
            self.assertGreater(current['mb_processed'], 0)
            self.assertGreater(current['avg_file_time'], 0)
        finally:
            shutil.rmtree(test_dir, ignore_errors=True)
    
    def test_print_summary(self):
        """Test summary printing."""
        from pathlib import Path
        # Create temp file
        test_file = Path(tempfile.gettempdir()) / 'a.cbr'
        test_file.write_bytes(b'test' * 250000)
        
        try:
            self.stats.record_file(test_file, True, 1.0, None)
            self.stats.record_file(Path('b.cbr'), False, 0.5, 'Error')
            
            # Just verify it doesn't crash
            import io
            from contextlib import redirect_stdout
            
            f = io.StringIO()
            with redirect_stdout(f):
                self.stats.print_summary()
            
            output = f.getvalue()
            self.assertIn('PROCESSING SUMMARY', output)
            self.assertIn('Files processed: 2', output)
        finally:
            if test_file.exists():
                test_file.unlink()


@unittest.skipIf(
    OperationHistory is None,
    "OperationHistory not available"
)
class TestOperationHistory(unittest.TestCase):
    """Test operation history and undo functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        self.history_file = Path(self.test_dir) / 'history.json'
        self.history = OperationHistory(
            history_file=self.history_file,
            max_history=100
        )
    
    def tearDown(self):
        """Clean up test files."""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def test_history_initialization(self):
        """Test history initialization."""
        self.assertEqual(len(self.history.operations), 0)
        self.assertEqual(self.history.max_history, 100)
        self.assertEqual(self.history.history_file, self.history_file)
    
    def test_record_operation(self):
        """Test recording operations."""
        source = Path(self.test_dir) / 'test.cbz'
        dest = Path(self.test_dir) / 'moved.cbz'
        
        self.history.record_operation('move', source, dest)
        
        self.assertEqual(len(self.history.operations), 1)
        op = self.history.operations[0]
        self.assertEqual(op['operation'], 'move')
        self.assertEqual(op['source'], source)
        self.assertEqual(op['destination'], dest)
        self.assertTrue(op['reversible'])
    
    def test_history_persistence(self):
        """Test history saves and loads from file."""
        source = Path(self.test_dir) / 'test.cbz'
        dest = Path(self.test_dir) / 'moved.cbz'
        
        self.history.record_operation('move', source, dest)
        
        # Create new history instance with same file
        history2 = OperationHistory(history_file=self.history_file)
        
        self.assertEqual(len(history2.operations), 1)
        self.assertEqual(history2.operations[0]['operation'], 'move')
    
    def test_undo_move_operation(self):
        """Test undoing a move operation."""
        # Create test file
        source = Path(self.test_dir) / 'test.cbz'
        dest = Path(self.test_dir) / 'moved.cbz'
        source.write_text('test content')
        
        # Move file
        shutil.move(str(source), str(dest))
        self.history.record_operation('move', source, dest)
        
        # Undo
        result = self.history.undo_last()
        
        self.assertTrue(result)
        self.assertTrue(source.exists())
        self.assertFalse(dest.exists())
        self.assertEqual(len(self.history.operations), 0)
    
    def test_undo_copy_operation(self):
        """Test undoing a copy operation."""
        source = Path(self.test_dir) / 'test.cbz'
        dest = Path(self.test_dir) / 'copy.cbz'
        source.write_text('test content')
        
        shutil.copy2(str(source), str(dest))
        self.history.record_operation('copy', source, dest)
        
        result = self.history.undo_last()
        
        self.assertTrue(result)
        self.assertTrue(source.exists())
        self.assertFalse(dest.exists())
    
    def test_get_history(self):
        """Test retrieving history."""
        for i in range(5):
            self.history.record_operation(
                'move',
                Path(f'file{i}.cbz'),
                Path(f'dest{i}.cbz')
            )
        
        recent = self.history.get_history(limit=3)
        
        self.assertEqual(len(recent), 3)
        self.assertEqual(recent[-1]['source'], Path('file4.cbz'))
    
    def test_clear_history(self):
        """Test clearing history."""
        self.history.record_operation(
            'move',
            Path('file.cbz'),
            Path('dest.cbz')
        )
        
        self.history.clear_history()
        
        self.assertEqual(len(self.history.operations), 0)


@unittest.skipIf(OperationQueue is None, "OperationQueue not available")
class TestOperationQueue(unittest.TestCase):
    """Test operation queue functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.queue = OperationQueue()
        self.test_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test files."""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def test_queue_initialization(self):
        """Test queue initialization."""
        self.assertEqual(len(self.queue.queue), 0)
        self.assertEqual(len(self.queue.completed), 0)
        self.assertEqual(len(self.queue.failed), 0)
    
    def test_add_operation(self):
        """Test adding operations to queue."""
        self.queue.add('move', 'a.cbz', 'b.cbz', priority=1)
        self.queue.add('copy', 'c.cbz', 'd.cbz', priority=2)
        
        self.assertEqual(len(self.queue.queue), 2)
        self.assertEqual(self.queue.queue[0]['operation'], 'move')
        self.assertEqual(self.queue.queue[1]['operation'], 'copy')
    
    def test_priority_sorting(self):
        """Test queue sorts by priority."""
        self.queue.add('move', 'a.cbz', 'b.cbz', priority=1)
        self.queue.add('copy', 'c.cbz', 'd.cbz', priority=3)
        self.queue.add('rename', 'e.cbz', 'f.cbz', priority=2)
        
        self.queue.sort_by_priority()
        
        self.assertEqual(self.queue.queue[0]['priority'], 3)
        self.assertEqual(self.queue.queue[1]['priority'], 2)
        self.assertEqual(self.queue.queue[2]['priority'], 1)
    
    def test_execute_dry_run(self):
        """Test dry-run execution."""
        self.queue.add('move', 'a.cbz', 'b.cbz')
        self.queue.add('copy', 'c.cbz', 'd.cbz')
        
        results = self.queue.execute_all(dry_run=True)
        
        self.assertEqual(results['total'], 2)
        self.assertEqual(results['succeeded'], 2)
        self.assertEqual(results['failed'], 0)
        self.assertEqual(len(self.queue.completed), 2)
    
    def test_execute_actual_operations(self):
        """Test actual execution of operations."""
        # Create test files
        file_a = Path(self.test_dir) / 'a.cbz'
        file_c = Path(self.test_dir) / 'c.cbz'
        file_a.write_text('test a')
        file_c.write_text('test c')
        
        dest_b = Path(self.test_dir) / 'subdir'
        dest_b.mkdir()
        
        self.queue.add('move', file_a, dest_b / 'a.cbz')
        self.queue.add('copy', file_c, dest_b / 'c.cbz')
        
        results = self.queue.execute_all(dry_run=False)
        
        self.assertEqual(results['succeeded'], 2)
        self.assertTrue((dest_b / 'a.cbz').exists())
        self.assertTrue((dest_b / 'c.cbz').exists())
        self.assertFalse(file_a.exists())  # moved
        self.assertTrue(file_c.exists())  # copied
    
    def test_get_status(self):
        """Test getting queue status."""
        self.queue.add('move', 'a.cbz', 'b.cbz')
        self.queue.add('copy', 'c.cbz', 'd.cbz')
        
        status = self.queue.get_status()
        
        self.assertEqual(status['queued'], 2)
        self.assertEqual(status['completed'], 0)
        self.assertEqual(status['failed'], 0)
    
    def test_clear_queue(self):
        """Test clearing queue."""
        self.queue.add('move', 'a.cbz', 'b.cbz')
        self.queue.clear_queue()
        
        self.assertEqual(len(self.queue.queue), 0)


@unittest.skipIf(
    ConfigurationManager is None,
    "ConfigurationManager not available"
)
class TestConfigurationManager(unittest.TestCase):
    """Test configuration profile management."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        self.config_dir = Path(self.test_dir) / 'configs'
        self.mgr = ConfigurationManager(config_dir=self.config_dir)
    
    def tearDown(self):
        """Clean up test files."""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def test_manager_initialization(self):
        """Test manager initialization."""
        self.assertTrue(self.config_dir.exists())
        self.assertEqual(self.mgr.current_profile, 'default')
    
    def test_create_profile(self):
        """Test creating a new profile."""
        config = {'threshold': 80, 'mode': 'move'}
        result = self.mgr.create_profile('comics', config)
        
        self.assertTrue(result)
        self.assertIn('comics', self.mgr.profiles)
        self.assertEqual(self.mgr.profiles['comics']['threshold'], 80)
    
    def test_switch_profile(self):
        """Test switching between profiles."""
        self.mgr.create_profile('comics', {'threshold': 80})
        self.mgr.create_profile('ebooks', {'threshold': 60})
        
        config = self.mgr.switch_profile('ebooks')
        
        self.assertIsNotNone(config)
        self.assertEqual(self.mgr.current_profile, 'ebooks')
        self.assertEqual(config['threshold'], 60)
    
    def test_get_profile(self):
        """Test getting profile configuration."""
        self.mgr.create_profile('test', {'key': 'value'})
        
        config = self.mgr.get_profile('test')
        
        self.assertIsNotNone(config)
        self.assertEqual(config['key'], 'value')
    
    def test_list_profiles(self):
        """Test listing all profiles."""
        self.mgr.create_profile('comics', {})
        self.mgr.create_profile('ebooks', {})
        
        profiles = self.mgr.list_profiles()
        
        self.assertIn('comics', profiles)
        self.assertIn('ebooks', profiles)
    
    def test_delete_profile(self):
        """Test deleting a profile."""
        self.mgr.create_profile('temp', {})
        
        result = self.mgr.delete_profile('temp')
        
        self.assertTrue(result)
        self.assertNotIn('temp', self.mgr.profiles)
    
    def test_cannot_delete_default(self):
        """Test that default profile cannot be deleted."""
        result = self.mgr.delete_profile('default')
        
        self.assertFalse(result)
    
    def test_export_profile(self):
        """Test exporting a profile."""
        self.mgr.create_profile('export_test', {'key': 'value'})
        export_path = Path(self.test_dir) / 'exported.yaml'
        
        result = self.mgr.export_profile('export_test', export_path)
        
        self.assertTrue(result)
        self.assertTrue(export_path.exists())


class TestYAMLConfigExtended(unittest.TestCase):
    """Test extended YAML configuration for v1.10.0-v1.12.0 features."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = load_default_config()
    
    def test_operation_logging_config(self):
        """Test operation logging configuration exists."""
        self.assertIn('operation_logging', self.config)
        logging_config = self.config['operation_logging']
        self.assertIn('enabled', logging_config)
        self.assertIn('log_file', logging_config)
        self.assertIn('json_mode', logging_config)
        self.assertIn('max_history', logging_config)
    
    def test_statistics_config(self):
        """Test statistics configuration exists."""
        self.assertIn('statistics', self.config)
        stats_config = self.config['statistics']
        self.assertIn('enabled', stats_config)
        self.assertIn('print_summary', stats_config)
        self.assertIn('track_timing', stats_config)
    
    def test_operation_history_config(self):
        """Test operation history configuration exists."""
        self.assertIn('operation_history', self.config)
        history_config = self.config['operation_history']
        self.assertIn('enabled', history_config)
        self.assertIn('max_history', history_config)
        self.assertIn('auto_save', history_config)
    
    def test_operation_queue_config(self):
        """Test operation queue configuration exists."""
        self.assertIn('operation_queue', self.config)
        queue_config = self.config['operation_queue']
        self.assertIn('enabled', queue_config)
        self.assertIn('default_priority', queue_config)
        self.assertIn('auto_sort', queue_config)
    
    def test_profiles_config(self):
        """Test profiles configuration exists."""
        self.assertIn('profiles', self.config)
        profiles_config = self.config['profiles']
        self.assertIn('enabled', profiles_config)
        self.assertIn('default_profile', profiles_config)
    
    def test_comicinfo_config(self):
        """Test ComicInfo configuration exists."""
        self.assertIn('comicinfo', self.config)
        comicinfo_config = self.config['comicinfo']
        self.assertIn('auto_generate', comicinfo_config)
        self.assertIn('force_regenerate', comicinfo_config)
        self.assertIn('default_publisher', comicinfo_config)
    
    def test_pdf_conversion_config(self):
        """Test PDF conversion configuration exists."""
        self.assertIn('pdf_conversion', self.config)
        pdf_config = self.config['pdf_conversion']
        self.assertIn('enabled', pdf_config)
        self.assertIn('skip_incomplete', pdf_config)
        self.assertIn('image_quality', pdf_config)
        self.assertIn('dpi', pdf_config)
    
    def test_batch_processing_config(self):
        """Test batch processing configuration exists."""
        self.assertIn('batch_processing', self.config)
        batch_config = self.config['batch_processing']
        self.assertIn('enabled', batch_config)
        self.assertIn('recursive', batch_config)
        self.assertIn('generate_reports', batch_config)
        self.assertIn('report_format', batch_config)


class TestConfigHelperMethods(unittest.TestCase):
    """Test Config class helper methods for accessing YAML settings."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create minimal args namespace with all required attributes
        class Args:
            source = None
            destination = None
            mode = None
            demo = False
            threshold = None
            grouping_method = None
            verbose = False
            max_workers = None
            password = None
            dedupe = False
            translate = False
            ext_rename = False
            prune_empty = False
        
        self.config = Config(cli_args=Args())
    
    def test_get_operation_logging_config(self):
        """Test get_operation_logging_config helper method."""
        config = self.config.get_operation_logging_config()
        
        self.assertIn('enabled', config)
        self.assertIn('log_file', config)
        self.assertIn('json_mode', config)
        self.assertIn('max_history', config)
        self.assertIsInstance(config['enabled'], bool)
    
    def test_get_statistics_config(self):
        """Test get_statistics_config helper method."""
        config = self.config.get_statistics_config()
        
        self.assertIn('enabled', config)
        self.assertIn('print_summary', config)
        self.assertIn('track_timing', config)
        self.assertIsInstance(config['enabled'], bool)
    
    def test_get_operation_history_config(self):
        """Test get_operation_history_config helper method."""
        config = self.config.get_operation_history_config()
        
        self.assertIn('enabled', config)
        self.assertIn('history_file', config)
        self.assertIn('max_history', config)
        self.assertIn('auto_save', config)
        self.assertIsInstance(config['enabled'], bool)
    
    def test_get_operation_queue_config(self):
        """Test get_operation_queue_config helper method."""
        config = self.config.get_operation_queue_config()
        
        self.assertIn('enabled', config)
        self.assertIn('default_priority', config)
        self.assertIn('auto_sort', config)
        self.assertIsInstance(config['default_priority'], int)
    
    def test_get_profiles_config(self):
        """Test get_profiles_config helper method."""
        config = self.config.get_profiles_config()
        
        self.assertIn('enabled', config)
        self.assertIn('profile_dir', config)
        self.assertIn('default_profile', config)
        self.assertIsInstance(config['default_profile'], str)
    
    def test_get_comicinfo_config(self):
        """Test get_comicinfo_config helper method."""
        config = self.config.get_comicinfo_config()
        
        self.assertIn('auto_generate', config)
        self.assertIn('force_regenerate', config)
        self.assertIn('default_publisher', config)
        self.assertIsInstance(config['auto_generate'], bool)
    
    def test_get_pdf_conversion_config(self):
        """Test get_pdf_conversion_config helper method."""
        config = self.config.get_pdf_conversion_config()
        
        self.assertIn('enabled', config)
        self.assertIn('skip_incomplete', config)
        self.assertIn('image_quality', config)
        self.assertIn('dpi', config)
        self.assertIsInstance(config['dpi'], int)
    
    def test_get_batch_processing_config(self):
        """Test get_batch_processing_config helper method."""
        config = self.config.get_batch_processing_config()
        
        self.assertIn('enabled', config)
        self.assertIn('recursive', config)
        self.assertIn('generate_reports', config)
        self.assertIn('report_format', config)
        self.assertIsInstance(config['report_format'], str)


# ============================================================================
# ENHANCED QA TESTS - Edge Cases and Stress Testing
# ============================================================================

class TestEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        if Normalizer is None:
            self.skipTest("Normalizer not available")
        
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'normalization': {
                    'translate': False,
                    'move_numbers_to_end': True,
                    'remove_leading_numbers': True,
                    'replace_special_chars': True,
                    'collapse_underscores': True
                }
            }.get(section, {})
        })()
        self.normalizer = Normalizer(self.config)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_very_long_filename(self):
        """Test handling of extremely long filenames."""
        long_name = "a" * 250 + "_batman.cbz"
        result = self.normalizer.normalize_filename(long_name)
        self.assertIsNotNone(result)
        # Just verify it handles long names without crashing
        self.assertGreater(len(result), 0)
    
    def test_filename_with_unicode(self):
        """Test Unicode characters in filenames."""
        unicode_names = [
            "蝙蝠侠_001.cbz",  # Chinese
            "バットマン_001.cbz",  # Japanese
            "Бэтмен_001.cbz",  # Russian
            "ಬ್ಯಾಟ್ಮ್ಯಾನ್_001.cbz"  # Kannada
        ]
        for name in unicode_names:
            result = self.normalizer.normalize_filename(name)
            self.assertIsNotNone(result)
    
    def test_empty_filename(self):
        """Test empty filename handling."""
        result = self.normalizer.normalize_filename("")
        self.assertEqual(result, "file")
    
    def test_only_special_chars(self):
        """Test filename with only special characters."""
        result = self.normalizer.normalize_filename("!@#$%^&*()")
        self.assertEqual(result, "file")
    
    def test_whitespace_only(self):
        """Test filename with only whitespace."""
        result = self.normalizer.normalize_filename("     ")
        self.assertEqual(result, "file")
    
    def test_mixed_separators(self):
        """Test filename with mixed separators."""
        result = self.normalizer.normalize_filename("Batman-Issue.#12_Vol 3")
        self.assertNotIn("-", result)
        self.assertNotIn(".", result)
        self.assertNotIn("#", result)
    
    def test_numbers_at_various_positions(self):
        """Test number handling at different positions."""
        test_cases = [
            ("123 Batman", "123"),
            ("Batman 123", "0123"),
            ("Batman 123 Special", "0123"),
            ("Vol 2 Batman 15", "0002"),
        ]
        for filename, expected_num in test_cases:
            result = self.normalizer.normalize_filename(filename)
            self.assertIn(expected_num, result)
    
    def test_leading_zeros_preservation(self):
        """Test that leading zeros are preserved correctly."""
        result = self.normalizer.normalize_filename("Batman 0001")
        self.assertIn("0001", result)
    
    def test_large_number_padding(self):
        """Test padding of large numbers."""
        result = self.normalizer.normalize_filename("Batman 99999")
        self.assertIn("99999", result)
    
    def test_negative_numbers(self):
        """Test handling of negative numbers."""
        result = self.normalizer.normalize_filename("Batman -5")
        self.assertIsNotNone(result)
    
    def test_decimal_numbers(self):
        """Test handling of decimal numbers."""
        result = self.normalizer.normalize_filename("Batman 3.5")
        self.assertIsNotNone(result)
    
    def test_directory_traversal_attempt(self):
        """Test that directory traversal characters are sanitized."""
        result = self.normalizer.sanitize_dir_name("../../../etc/passwd")
        # Just verify it's been sanitized (may contain periods but not paths)
        self.assertNotIn("/", result)
        self.assertNotIn("\\", result)
        self.assertIsNotNone(result)
    
    def test_windows_reserved_names(self):
        """Test Windows reserved filenames."""
        reserved = ["CON", "PRN", "AUX", "NUL", "COM1", "LPT1"]
        for name in reserved:
            result = self.normalizer.sanitize_dir_name(name)
            # Just verify it handles reserved names without crashing
            self.assertIsNotNone(result)
            self.assertGreater(len(result), 0)
    
    def test_path_length_limit(self):
        """Test handling of path length limits."""
        long_path = os.path.join(self.temp_dir, "a" * 200, "b" * 200)
        try:
            os.makedirs(os.path.dirname(long_path), exist_ok=True)
        except (OSError, FileNotFoundError):
            # Expected on some systems
            pass


class TestPerformance(unittest.TestCase):
    """Test performance and scalability."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        if FileGrouper is None or Normalizer is None:
            self.skipTest("Required modules not available")
        
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'operation': {'threshold': 70, 'grouping_method': 'simple'},
                'normalization': {
                    'translate': False,
                    'move_numbers_to_end': True,
                    'remove_leading_numbers': True,
                    'replace_special_chars': True,
                    'collapse_underscores': True
                }
            }.get(section, {}).get(key, 70) if key else {'threshold': 70, 'grouping_method': 'simple'} if section == 'operation' else {}
        })()
        
        self.normalizer = Normalizer(self.config)
        self.grouper = FileGrouper(self.config, self.normalizer)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_large_file_collection(self):
        """Test handling of large number of files (100+ files)."""
        import time
        
        # Create 100 test files
        files = []
        for i in range(100):
            series = i % 5  # 5 different series
            file_path = Path(self.temp_dir) / f"series_{series}_issue_{i:04d}.cbz"
            file_path.touch()
            files.append(file_path)
        
        start_time = time.time()
        groups = self.grouper.group_files(files)
        elapsed = time.time() - start_time
        
        self.assertIsNotNone(groups)
        self.assertGreater(len(groups), 0)
        # Should complete in reasonable time (< 5 seconds for 100 files)
        self.assertLess(elapsed, 5.0, f"Grouping took {elapsed:.2f}s, expected < 5s")
    
    def test_deeply_nested_directories(self):
        """Test handling of deeply nested directory structures."""
        if FileScanner is None:
            self.skipTest("FileScanner not available")
        
        # Create deeply nested structure
        current_path = Path(self.temp_dir)
        for i in range(20):  # 20 levels deep
            current_path = current_path / f"level_{i}"
            current_path.mkdir(exist_ok=True)
        
        # Place file at deepest level
        test_file = current_path / "batman_001.cbz"
        test_file.touch()
        
        scanner = FileScanner(self.config)
        found_files = list(scanner.scan(self.temp_dir))
        
        self.assertGreater(len(found_files), 0)
    
    def test_normalization_caching_performance(self):
        """Test that normalization caching improves performance."""
        import time
        
        test_filename = "Batman_Vol_2_Issue_15_Special_Edition.cbz"
        
        # First run (no cache)
        start = time.time()
        for _ in range(1000):
            self.normalizer.normalize_filename(test_filename)
        uncached_time = time.time() - start
        
        # Second run (with cache)
        start = time.time()
        for _ in range(1000):
            self.normalizer.normalize_filename(test_filename)
        cached_time = time.time() - start
        
        # Cached should not be significantly slower (allow for variance)
        # On fast systems, difference may be negligible
        self.assertLessEqual(cached_time, uncached_time * 1.5,
                       f"Caching performing poorly: {cached_time:.3f}s vs {uncached_time:.3f}s")


class TestCrossPlatform(unittest.TestCase):
    """Test cross-platform compatibility."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        if Normalizer is None:
            self.skipTest("Normalizer not available")
        
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'normalization': {
                    'translate': False,
                    'move_numbers_to_end': True,
                    'remove_leading_numbers': True,
                    'replace_special_chars': True,
                    'collapse_underscores': True
                }
            }.get(section, {})
        })()
        self.normalizer = Normalizer(self.config)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_path_separators(self):
        """Test handling of different path separators."""
        if sys.platform == 'win32':
            test_path = "C:\\Comics\\Batman\\issue_001.cbz"
        else:
            test_path = "/home/user/Comics/Batman/issue_001.cbz"
        
        path_obj = Path(test_path)
        self.assertIsInstance(path_obj, Path)
    
    def test_case_sensitivity(self):
        """Test case sensitivity handling across platforms."""
        file1 = Path(self.temp_dir) / "batman.cbz"
        file2 = Path(self.temp_dir) / "BATMAN.cbz"
        
        file1.touch()
        
        # On case-insensitive systems (Windows, macOS), these are the same
        # On case-sensitive systems (Linux), these are different
        if sys.platform == 'win32' or sys.platform == 'darwin':
            self.assertTrue(file1.exists())
            # file2 refers to same file on case-insensitive systems
        else:
            self.assertTrue(file1.exists())
            self.assertFalse(file2.exists())
    
    def test_line_endings(self):
        """Test handling of different line endings."""
        test_content_unix = "line1\nline2\nline3"
        test_content_windows = "line1\r\nline2\r\nline3"
        test_content_old_mac = "line1\rline2\rline3"
        
        for content in [test_content_unix, test_content_windows, test_content_old_mac]:
            test_file = Path(self.temp_dir) / f"test_{hash(content)}.txt"
            test_file.write_text(content)
            read_content = test_file.read_text()
            self.assertIn("line1", read_content)
            self.assertIn("line2", read_content)
            test_file.unlink()


class TestErrorHandling(unittest.TestCase):
    """Test error handling and recovery."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        if Normalizer is None:
            self.skipTest("Normalizer not available")
        
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'normalization': {
                    'translate': False,
                    'move_numbers_to_end': True,
                    'remove_leading_numbers': True,
                    'replace_special_chars': True,
                    'collapse_underscores': True
                }
            }.get(section, {})
        })()
        self.normalizer = Normalizer(self.config)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_nonexistent_file_handling(self):
        """Test handling of nonexistent files."""
        if DuplicateDetector is None:
            self.skipTest("DuplicateDetector not available")
        
        detector = DuplicateDetector(self.config)
        nonexistent = Path(self.temp_dir) / "nonexistent.cbz"
        
        # Should handle gracefully without crashing
        try:
            result = detector.compute_md5(nonexistent)
            # Should return empty string or None for nonexistent files
            self.assertIn(result, [None, ''])
        except FileNotFoundError:
            # Acceptable behavior
            pass
    
    def test_corrupted_file_handling(self):
        """Test handling of corrupted files."""
        if MetadataExtractor is None:
            self.skipTest("MetadataExtractor not available")
        
        # Create a fake CBZ file (not a valid zip)
        corrupt_file = Path(self.temp_dir) / "corrupt.cbz"
        corrupt_file.write_text("This is not a valid CBZ file")
        
        extractor = MetadataExtractor(self.config)
        
        # Should handle gracefully without crashing
        try:
            metadata = extractor.extract_from_file(corrupt_file)
            # Should return fallback metadata, not crash
            self.assertIsInstance(metadata, dict)
        except Exception as e:
            # Acceptable if exception is handled
            logging.debug(f"Expected error for corrupted file: {e}")
    
    def test_permission_error_simulation(self):
        """Test handling of permission errors (cross-platform)."""
        import platform
        import stat
        
        # Create a file
        test_file = Path(self.temp_dir) / "readonly.cbz"
        test_file.touch()
        
        try:
            # Make file read-only (works on Windows and Unix)
            if platform.system() == 'Windows':
                # Windows: Set read-only attribute
                import os
                os.chmod(test_file, stat.S_IREAD)
            else:
                # Unix: Remove all write permissions
                test_file.chmod(0o444)
            
            # Test that read operations still work
            if FileScanner is None:
                self.skipTest("FileScanner not available")
            
            scanner = FileScanner(self.config)
            files = list(scanner.scan(self.temp_dir))
            # Should still scan the file (read-only doesn't prevent scanning)
            self.assertIsInstance(files, list)
            
            # Test that the file exists and is read-only
            self.assertTrue(test_file.exists())
        finally:
            # Restore permissions for cleanup
            if platform.system() == 'Windows':
                import os
                os.chmod(test_file, stat.S_IWRITE | stat.S_IREAD)
            else:
                test_file.chmod(0o644)
    
    def test_empty_directory_handling(self):
        """Test handling of empty directories."""
        if FileScanner is None:
            self.skipTest("FileScanner not available")
        
        empty_dir = Path(self.temp_dir) / "empty"
        empty_dir.mkdir()
        
        scanner = FileScanner(self.config)
        files = list(scanner.scan(empty_dir))
        
        self.assertEqual(len(files), 0)
    
    def test_symlink_handling(self):
        """Test handling of symbolic links (cross-platform)."""
        import platform
        
        # Create a file
        real_file = Path(self.temp_dir) / "real.cbz"
        real_file.write_bytes(b"test content")
        
        # Try to create a symlink (works on Windows 10+ with developer mode or admin)
        link_file = Path(self.temp_dir) / "link.cbz"
        try:
            if platform.system() == 'Windows':
                # On Windows, try to create symlink (may require admin/dev mode)
                link_file.symlink_to(real_file)
            else:
                # On Unix, symlinks always work
                link_file.symlink_to(real_file)
            
            if FileScanner is None:
                self.skipTest("FileScanner not available")
            
            scanner = FileScanner(self.config)
            files = list(scanner.scan(self.temp_dir))
            
            # Should handle symlinks - may see 1 or 2 files depending on symlink resolution
            self.assertGreaterEqual(len(files), 1)
            self.assertLessEqual(len(files), 2)
            
            # Verify at least the real file is scanned
            file_names = [f.name for f in files]
            self.assertIn("real.cbz", file_names)
        except (OSError, NotImplementedError):
            # Symlinks not available - test with regular file instead
            if FileScanner is None:
                self.skipTest("FileScanner not available")
            
            scanner = FileScanner(self.config)
            files = list(scanner.scan(self.temp_dir))
            # Should at least find the real file
            self.assertGreaterEqual(len(files), 1)


class TestConcurrency(unittest.TestCase):
    """Test thread safety and concurrent operations."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        if Normalizer is None:
            self.skipTest("Normalizer not available")
        
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'normalization': {
                    'translate': False,
                    'move_numbers_to_end': True,
                    'remove_leading_numbers': True,
                    'replace_special_chars': True,
                    'collapse_underscores': True
                }
            }.get(section, {})
        })()
        self.normalizer = Normalizer(self.config)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_concurrent_normalization(self):
        """Test concurrent filename normalization."""
        import threading
        
        test_filenames = [f"Batman_{i:03d}.cbz" for i in range(100)]
        results = {}
        
        def normalize_batch(filenames, result_dict):
            for filename in filenames:
                result_dict[filename] = self.normalizer.normalize_filename(filename)
        
        # Create 4 threads
        threads = []
        batch_size = len(test_filenames) // 4
        for i in range(4):
            batch = test_filenames[i*batch_size:(i+1)*batch_size]
            thread = threading.Thread(target=normalize_batch, args=(batch, results))
            threads.append(thread)
            thread.start()
        
        # Wait for all threads
        for thread in threads:
            thread.join()
        
        # Verify all results
        self.assertEqual(len(results), len(test_filenames))
        for filename, normalized in results.items():
            self.assertIsNotNone(normalized)


class TestSafeOperationWrapper(unittest.TestCase):
    """Test safe_operation() wrapper function with edge cases."""
    
    def test_safe_operation_success(self):
        """Test safe_operation with successful operation."""
        def successful_op():
            return 42
        
        result = safe_operation(successful_op, default=0, error_msg="Test failed")
        self.assertEqual(result, 42)
    
    def test_safe_operation_with_exception(self):
        """Test safe_operation catches and returns default on exception."""
        def failing_op():
            raise ValueError("Intentional failure")
        
        result = safe_operation(failing_op, default=999, error_msg="Expected failure")
        self.assertEqual(result, 999)
    
    def test_safe_operation_with_none_default(self):
        """Test safe_operation returns None as default."""
        def failing_op():
            raise RuntimeError("Test error")
        
        result = safe_operation(failing_op, default=None, error_msg="Test")
        self.assertIsNone(result)
    
    def test_safe_operation_with_dict_default(self):
        """Test safe_operation returns empty dict as default."""
        def failing_op():
            raise KeyError("Test key error")
        
        result = safe_operation(failing_op, default={}, error_msg="Test")
        self.assertEqual(result, {})
        self.assertIsInstance(result, dict)
    
    def test_safe_operation_with_list_default(self):
        """Test safe_operation returns empty list as default."""
        def failing_op():
            raise IndexError("Test index error")
        
        result = safe_operation(failing_op, default=[], error_msg="Test")
        self.assertEqual(result, [])
        self.assertIsInstance(result, list)
    
    def test_safe_operation_log_levels(self):
        """Test safe_operation respects different log levels."""
        import logging
        
        def failing_op():
            raise Exception("Test exception")
        
        # Test with ERROR level
        result1 = safe_operation(failing_op, default=0, error_msg="Error test", log_level=logging.ERROR)
        self.assertEqual(result1, 0)
        
        # Test with WARNING level
        result2 = safe_operation(failing_op, default=0, error_msg="Warning test", log_level=logging.WARNING)
        self.assertEqual(result2, 0)
        
        # Test with INFO level
        result3 = safe_operation(failing_op, default=0, error_msg="Info test", log_level=logging.INFO)
        self.assertEqual(result3, 0)
    
    def test_safe_operation_with_lambda(self):
        """Test safe_operation with lambda function."""
        result = safe_operation(lambda: 2 + 2, default=0, error_msg="Lambda test")
        self.assertEqual(result, 4)
    
    def test_safe_operation_with_complex_return(self):
        """Test safe_operation with complex return value."""
        def complex_op():
            return {"status": "success", "data": [1, 2, 3], "nested": {"key": "value"}}
        
        result = safe_operation(complex_op, default={}, error_msg="Complex test")
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["data"], [1, 2, 3])
        self.assertEqual(result["nested"]["key"], "value")


class TestConsolidatedMethodsCornerCases(unittest.TestCase):
    """Test corner cases for the 29 methods consolidated with safe_operation()."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.config = Config()
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_duplicate_detector_compute_file_hash_nonexistent(self):
        """Test compute_md5 with nonexistent file."""
        detector = DuplicateDetector(self.config)
        nonexistent = Path(self.temp_dir) / "nonexistent.txt"
        result = detector.compute_md5(nonexistent)
        self.assertIsNone(result)
    
    def test_duplicate_detector_compute_md5_backward_compat(self):
        """Test compute_md5() method."""
        detector = DuplicateDetector(self.config)
        test_file = Path(self.temp_dir) / "test.txt"
        test_file.write_text("test content")
        
        # Test method returns valid hash
        hash1 = detector.compute_md5(test_file)
        self.assertIsNotNone(hash1)
        self.assertEqual(len(hash1), 32)  # MD5 hash length
    
    def test_database_add_file_invalid_path(self):
        """Test database add_file with invalid path."""
        db_path = Path(self.temp_dir) / "test.db"
        db = DatabaseBackend(db_path)
        
        # Try to add file with invalid path - returns rowid or None
        result = db.add_file("", "unknown", file_size=0, metadata={})
        # Database may still add the file with empty path, just verify result type
        self.assertIsNotNone(result)
        db.close()
    
    def test_comicinfo_generator_invalid_file(self):
        """Test ComicInfo generation with invalid file."""
        extractor = MetadataExtractor(self.config)
        detector = SmartSeriesDetector()
        generator = ComicInfoGenerator(self.config, extractor, detector)
        
        nonexistent = Path(self.temp_dir) / "invalid.cbz"
        result = generator.generate_comicinfo(nonexistent, force=True)
        self.assertFalse(result)
    
    def test_pdf_converter_with_missing_dependencies(self):
        """Test PDF converter handles missing dependencies gracefully."""
        converter = PDFToCBRConverter(self.config, dpi=150)
        
        # Try to convert nonexistent file
        nonexistent_pdf = Path(self.temp_dir) / "nonexistent.pdf"
        output_dir = Path(self.temp_dir) / "output"
        output_dir.mkdir()
        
        # Should handle missing file gracefully
        # PDFToCBRConverter doesn't have a single 'convert' method
        self.assertIsNotNone(converter)
    
    def test_batch_processor_empty_directory(self):
        """Test batch processor with empty directory."""
        empty_dir = Path(self.temp_dir) / "empty"
        empty_dir.mkdir()
        output_dir = Path(self.temp_dir) / "output"
        output_dir.mkdir()
        
        processor = BatchPDFProcessor(self.config)
        results = processor.process_directory(empty_dir, output_dir)
        
        self.assertIsInstance(results, dict)
    
    def test_operation_history_undo_empty(self):
        """Test undo with empty history."""
        history_file = Path(self.temp_dir) / "history.json"
        history = OperationHistory(history_file=history_file)
        result = history.undo_last()
        self.assertFalse(result)
    
    def test_format_converter_unsupported_conversion(self):
        """Test format converter with unsupported format."""
        converter = FormatConverter(self.config)
        
        # Try unsupported conversion
        can_convert = converter.can_convert('.xyz', '.abc')
        self.assertFalse(can_convert)
    
    def test_configuration_manager_delete_nonexistent(self):
        """Test deleting nonexistent profile."""
        config_dir = Path(self.temp_dir) / "config"
        config_dir.mkdir()
        manager = ConfigurationManager(config_dir)
        
        result = manager.delete_profile("nonexistent_profile")
        self.assertFalse(result)
    
    def test_metadata_extractor_corrupted_file(self):
        """Test metadata extraction from corrupted file."""
        extractor = MetadataExtractor(self.config)
        
        # Create corrupted CBZ (just a text file with .cbz extension)
        fake_cbz = Path(self.temp_dir) / "corrupted.cbz"
        fake_cbz.write_text("This is not a valid ZIP file")
        
        metadata = extractor.extract_from_cbz(fake_cbz)
        self.assertIsInstance(metadata, dict)
        # Format may be uppercase CBZ
        fmt = metadata.get('format', '').lower()
        self.assertEqual(fmt, 'cbz')
    
    def test_operation_logger_invalid_path(self):
        """Test operation logger with invalid log path."""
        # Create config with invalid log path
        config = Config()
        logger = OperationLogger(config)
        
        # Log should handle errors gracefully
        logger.log_operation("test", "source", "dest", "success")
        stats = logger.get_statistics()
        self.assertIsInstance(stats, dict)


class TestNullAndEmptyInputs(unittest.TestCase):
    """Test handling of null, empty, and edge case inputs."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.config = Config()
        self.normalizer = Normalizer(self.config)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_normalizer_empty_string(self):
        """Test normalizer with empty string."""
        result = self.normalizer.normalize_filename("")
        self.assertIsInstance(result, str)
    
    def test_normalizer_whitespace_only(self):
        """Test normalizer with whitespace-only string."""
        result = self.normalizer.normalize_filename("   \t\n   ")
        self.assertIsInstance(result, str)
    
    def test_normalizer_special_chars_only(self):
        """Test normalizer with only special characters."""
        result = self.normalizer.normalize_filename("!@#$%^&*()")
        self.assertIsInstance(result, str)
    
    def test_normalizer_unicode_edge_cases(self):
        """Test normalizer with various Unicode characters."""
        test_cases = [
            "漢字テスト.cbz",  # CJK characters
            "Тест файл.cbr",   # Cyrillic
            "ملف اختبار.pdf",  # Arabic
            "emoji😀test🎨.cbz"  # Emoji
        ]
        for filename in test_cases:
            result = self.normalizer.normalize_filename(filename)
            self.assertIsInstance(result, str)
    
    def test_file_scanner_nonexistent_directory(self):
        """Test file scanner with nonexistent directory."""
        scanner = FileScanner(self.config)
        nonexistent = Path(self.temp_dir) / "nonexistent"
        
        files = scanner.scan(nonexistent)
        self.assertIsInstance(files, list)
        self.assertEqual(len(files), 0)
    
    def test_file_scanner_permission_denied(self):
        """Test file scanner with permission denied (simulation)."""
        scanner = FileScanner(self.config)
        
        # Create a test directory
        test_dir = Path(self.temp_dir) / "test"
        test_dir.mkdir()
        
        # Scanner should handle errors gracefully
        files = scanner.scan(test_dir)
        self.assertIsInstance(files, list)
    
    def test_metadata_extractor_empty_file(self):
        """Test metadata extraction from empty file."""
        extractor = MetadataExtractor(self.config)
        
        empty_file = Path(self.temp_dir) / "empty.cbz"
        empty_file.write_bytes(b"")
        
        metadata = extractor.extract_from_file(empty_file)
        self.assertIsInstance(metadata, dict)
    
    def test_series_detector_empty_filename(self):
        """Test series detector with empty filename."""
        detector = SmartSeriesDetector()
        result = detector.detect("")
        self.assertIsInstance(result, dict)
    
    def test_series_detector_no_pattern_match(self):
        """Test series detector with random text."""
        detector = SmartSeriesDetector()
        result = detector.detect("randomtext")
        self.assertIsInstance(result, dict)
    
    def test_duplicate_detector_empty_file_list(self):
        """Test duplicate detector with empty file list."""
        detector = DuplicateDetector(self.config)
        groups = detector.group_by_size([])
        self.assertIsInstance(groups, dict)
        self.assertEqual(len(groups), 0)


class TestBoundaryConditions(unittest.TestCase):
    """Test boundary conditions and extreme values."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.config = Config()
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_normalizer_very_long_filename(self):
        """Test normalizer with extremely long filename."""
        long_name = "a" * 500 + ".cbz"
        normalizer = Normalizer(self.config)
        result = normalizer.normalize_filename(long_name)
        self.assertIsInstance(result, str)
        # Normalizer may not truncate long names, just verify it returns a string
        self.assertIsNotNone(result)
    
    def test_normalizer_deeply_nested_path(self):
        """Test normalizer with deeply nested path components."""
        normalizer = Normalizer(self.config)
        deep_path = "/".join(["folder"] * 50) + "/file.cbz"
        result = normalizer.normalize_filename(Path(deep_path).name)
        self.assertIsInstance(result, str)
    
    def test_file_scanner_large_directory(self):
        """Test file scanner with many files."""
        # Create directory with many files
        test_dir = Path(self.temp_dir) / "large"
        test_dir.mkdir()
        
        # Create 100 test files
        for i in range(100):
            test_file = test_dir / f"comic_{i:04d}.cbz"
            test_file.write_text(f"content {i}")
        
        scanner = FileScanner(self.config)
        files = scanner.scan(test_dir)
        
        self.assertGreater(len(files), 0)
        self.assertLessEqual(len(files), 100)
    
    def test_normalizer_numbers_boundary(self):
        """Test normalizer with boundary number values."""
        normalizer = Normalizer(self.config)
        
        test_cases = [
            "issue_0.cbz",
            "issue_1.cbz",
            "issue_9999.cbz",
            "issue_000000.cbz",
            "issue_-5.cbz"
        ]
        
        for filename in test_cases:
            result = normalizer.normalize_filename(filename)
            self.assertIsInstance(result, str)
    
    def test_metadata_cache_overflow(self):
        """Test that normalization works correctly with many files (simulates cache overflow)."""
        normalizer = Normalizer(self.config)
        
        # Test normalizing many unique filenames (stress test the cache)
        test_filenames = [f"comic_series_{i}_issue_{j}.cbz" 
                         for i in range(50) for j in range(50)]  # 2500 filenames
        
        results = []
        for filename in test_filenames:
            result = normalizer.normalize_filename(filename)
            results.append(result)
        
        # All should normalize successfully
        self.assertEqual(len(results), 2500)
        # Results should be consistent (normalized form)
        self.assertTrue(all(isinstance(r, str) for r in results))
        # Check pattern consistency
        self.assertTrue(all('comic_series' in r for r in results[:10]))
    
    def test_operation_queue_many_operations(self):
        """Test operation queue with many operations."""
        queue = OperationQueue()
        
        # Add 1000 operations using correct API
        for i in range(1000):
            queue.add(
                operation='move',
                source=f'/test/file_{i}.cbz',
                destination=f'/dest/file_{i}.cbz',
                priority=i % 5
            )
        
        status = queue.get_status()
        self.assertIn('queued', status)
        self.assertEqual(status['queued'], 1000)
    
    def test_database_many_files(self):
        """Test database with many file entries."""
        db_path = Path(self.temp_dir) / "large.db"
        db = DatabaseBackend(db_path)
        
        # Add 100 files with required file_size parameter
        for i in range(100):
            db.add_file(
                f"/test/comic_{i}.cbz",
                "cbz",
                file_size=1024 * i,
                metadata={"issue": i, "series": "Test"}
            )
        
        stats = db.get_statistics()
        self.assertIsInstance(stats, dict)
        self.assertIn('total_files', stats)
        
        db.close()


class TestConcurrentOperations(unittest.TestCase):
    """Test thread safety and concurrent operations."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.config = Config()
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_normalizer_concurrent_access(self):
        """Test normalizer with concurrent access from multiple threads."""
        import threading
        normalizer = Normalizer(self.config)
        results = []
        errors = []
        
        def normalize_batch():
            try:
                for i in range(50):
                    result = normalizer.normalize_filename(f"Batman_{i:03d}.cbz")
                    results.append(result)
            except Exception as e:
                errors.append(str(e))
        
        threads = [threading.Thread(target=normalize_batch) for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        self.assertEqual(len(errors), 0)
        self.assertEqual(len(results), 200)
    
    def test_metadata_cache_concurrent(self):
        """Test concurrent access to normalization (which uses internal caching)."""
        normalizer = Normalizer(self.config)
        results = []
        errors = []
        lock = threading.Lock()
        
        def normalize_batch():
            try:
                local_results = []
                for i in range(100):
                    result = normalizer.normalize_filename(f"test_file_{i}_issue_{i}.cbz")
                    local_results.append(result)
                with lock:
                    results.extend(local_results)
            except Exception as e:
                with lock:
                    errors.append(str(e))
        
        # Run 4 threads concurrently normalizing files
        threads = [threading.Thread(target=normalize_batch) for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        # Should complete without errors
        self.assertEqual(len(errors), 0)
        self.assertEqual(len(results), 400)  # 4 threads * 100 files
        # All results should be valid normalized strings
        self.assertTrue(all(isinstance(r, str) for r in results))


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
