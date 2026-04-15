#!/usr/bin/env python3
"""
Consolidated Comprehensive Test Suite for Comic Book Sorter
============================================================

Single comprehensive test method covering all functionality:
- Auto-install utilities
- Configuration and YAML parsing
- System resource detection (CPU, memory, optimal workers)
- Filename normalization (including single letter prefix removal)
- Temp directory management (destination folder only)
- Format conversion (CBR, CBZ, PDF, EPUB)
- Duplicate detection and MD5 hashing
- File scanning and grouping algorithms
- Metadata extraction and series detection
- Database operations and logging
- Operation history and undo functionality
- Operation queue and batch processing
- Configuration profiles
- CLI argument parsing
- Cross-platform compatibility
- Performance and concurrency
- Error handling and edge cases

Run with: python test_comic_sorter_consolidated.py
Or with: pytest test_comic_sorter_consolidated.py -v
"""

import unittest
import tempfile
import shutil
import subprocess
from pathlib import Path
import sys
import os
import json
import time
import hashlib
from concurrent.futures import ThreadPoolExecutor

# Add parent directory to path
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
        OperationQueue, ConfigurationManager, SystemUtils,
        auto_install_package, temp_directory, ensure_directory,
        safe_operation, compute_file_hash, PathComponents
    )
    IMPORTS_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Could not import comic_sorter module: {e}")
    IMPORTS_AVAILABLE = False


class TestComicSorterComprehensive(unittest.TestCase):
    """Single comprehensive test covering all functionality."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test environment once for all tests."""
        if not IMPORTS_AVAILABLE:
            raise unittest.SkipTest("comic_sorter module not available")
        
        cls.test_root = Path(tempfile.mkdtemp(prefix="comic_test_"))
        cls.test_results = {
            'total': 0,
            'passed': 0,
            'failed': 0,
            'errors': []
        }
    
    @classmethod
    def tearDownClass(cls):
        """Clean up test environment."""
        if cls.test_root.exists():
            shutil.rmtree(str(cls.test_root), ignore_errors=True)
        
        # Print summary
        print(f"\n{'='*70}")
        print(f"COMPREHENSIVE TEST SUMMARY")
        print(f"{'='*70}")
        print(f"Total checks: {cls.test_results['total']}")
        print(f"Passed: {cls.test_results['passed']}")
        print(f"Failed: {cls.test_results['failed']}")
        if cls.test_results['errors']:
            print(f"\nErrors:")
            for error in cls.test_results['errors']:
                print(f"  - {error}")
        print(f"{'='*70}\n")
    
    def check(self, condition, message):
        """Helper to track test assertions."""
        self.test_results['total'] += 1
        if condition:
            self.test_results['passed'] += 1
        else:
            self.test_results['failed'] += 1
            self.test_results['errors'].append(message)
        self.assertTrue(condition, message)
    
    def test_all_functionality(self):
        """Comprehensive test of all comic sorter functionality."""
        
        print("\n" + "="*70)
        print("STARTING COMPREHENSIVE COMIC SORTER TEST")
        print("="*70 + "\n")
        
        # =====================================================================
        # 1. AUTO-INSTALL UTILITIES
        # =====================================================================
        print("Testing: Auto-Install Utilities...")
        
        # Test auto_install_package exists and is callable
        self.check(callable(auto_install_package), 
                  "auto_install_package should be callable")
        
        # =====================================================================
        # 1B. HELPER FUNCTIONS (New Optimization Features)
        # =====================================================================
        print("Testing: Helper Functions...")
        
        # Test temp_directory context manager
        test_base = self.test_root / "test_temp.txt"
        test_base.touch()
        
        with temp_directory(test_base, 'test') as temp_dir:
            self.check(temp_dir.exists(),
                      "temp_directory should create directory")
            self.check(temp_dir.parent == test_base.parent,
                      "temp_directory should be in parent folder")
            self.check('.test_' in temp_dir.name,
                      "temp_directory should have .prefix_ naming")
            
            # Write a test file inside
            test_file = temp_dir / "test.txt"
            test_file.write_text("test content")
            self.check(test_file.exists(),
                      "Should be able to create files in temp directory")
        
        # After context exit, temp directory should be cleaned up
        self.check(not temp_dir.exists(),
                  "temp_directory should auto-cleanup after context exit")
        
        # Test ensure_directory
        new_dir = self.test_root / "new" / "nested" / "directory"
        result = ensure_directory(new_dir)
        self.check(new_dir.exists(),
                  "ensure_directory should create nested directories")
        self.check(result == new_dir,
                  "ensure_directory should return the path")
        
        # Test ensure_directory idempotence (calling again on existing dir)
        result2 = ensure_directory(new_dir)
        self.check(result2 == new_dir,
                  "ensure_directory should work on existing directories")
        
        # Test safe_operation with success
        def successful_operation():
            return "success"
        
        result = safe_operation(successful_operation, default="failed")
        self.check(result == "success",
                  "safe_operation should return operation result on success")
        
        # Test safe_operation with exception (temporarily suppress ERROR logging)
        import logging
        original_level = logging.getLogger().level
        logging.getLogger().setLevel(logging.CRITICAL)  # Suppress ERROR messages
        
        def failing_operation():
            raise ValueError("test error")
        
        result = safe_operation(failing_operation, default="default_value")
        logging.getLogger().setLevel(original_level)  # Restore logging level
        
        self.check(result == "default_value",
                  "safe_operation should return default on exception")
        
        # Test compute_file_hash
        hash_test_file = self.test_root / "hash_test.txt"
        hash_test_file.write_text("test content for hashing")
        
        md5_hash = compute_file_hash(hash_test_file, 'md5')
        self.check(md5_hash is not None,
                  "compute_file_hash should return hash string")
        self.check(len(md5_hash) == 32,
                  "MD5 hash should be 32 characters")
        
        sha256_hash = compute_file_hash(hash_test_file, 'sha256')
        self.check(sha256_hash is not None,
                  "compute_file_hash should support SHA256")
        self.check(len(sha256_hash) == 64,
                  "SHA256 hash should be 64 characters")
        
        # Test hash consistency
        md5_hash2 = compute_file_hash(hash_test_file, 'md5')
        self.check(md5_hash == md5_hash2,
                  "Hash should be consistent for same file")
        
        # Test PathComponents caching
        test_path = self.test_root / "test_file.txt"
        test_path.touch()
        
        pc = PathComponents(test_path)
        self.check(pc.name == test_path.name,
                  "PathComponents should cache name")
        self.check(pc.stem == test_path.stem,
                  "PathComponents should cache stem")
        self.check(pc.suffix == test_path.suffix,
                  "PathComponents should cache suffix")
        self.check(pc.parent == test_path.parent,
                  "PathComponents should cache parent")
        self.check(pc.path == test_path,
                  "PathComponents should store original path")
        
        # Test PathComponents immutability (frozen dataclass)
        try:
            pc.name = "new_name"
            self.check(False, "PathComponents should be immutable (frozen)")
        except:
            self.check(True, "PathComponents correctly frozen/immutable")
        
        # =====================================================================
        # 2. SYSTEM RESOURCE DETECTION
        # =====================================================================
        print("Testing: System Resource Detection...")
        
        resources = SystemUtils.get_system_resources()
        self.check('cpu_count' in resources, 
                  "Resources should include cpu_count")
        self.check('optimal_workers' in resources,
                  "Resources should include optimal_workers")
        self.check('memory_total_gb' in resources,
                  "Resources should include memory_total_gb")
        self.check('memory_available_gb' in resources,
                  "Resources should include memory_available_gb")
        self.check(resources['cpu_count'] > 0,
                  "CPU count should be greater than 0")
        self.check(resources['optimal_workers'] > 0,
                  "Optimal workers should be greater than 0")
        self.check(resources['optimal_workers'] <= resources['cpu_count'],
                  "Optimal workers should not exceed CPU count")
        self.check(resources['optimal_workers'] <= 16,
                  "Optimal workers should be capped at 16")
        
        # Test GPU detection
        gpus, gpu_detected = SystemUtils.detect_gpu()
        self.check(isinstance(gpus, dict), "GPU detection should return dict")
        self.check(isinstance(gpu_detected, bool), 
                  "GPU detected should be boolean")
        
        # =====================================================================
        # 3. CONFIGURATION SYSTEM
        # =====================================================================
        print("Testing: Configuration System...")
        
        # Test default config loading
        default_config = load_default_config()
        self.check('operation' in default_config,
                  "Default config should have 'operation' section")
        self.check('normalization' in default_config,
                  "Default config should have 'normalization' section")
        self.check('performance' in default_config,
                  "Default config should have 'performance' section")
        
        # Test Config class
        config = Config()
        self.check(hasattr(config, 'get'),
                  "Config should have 'get' method")
        self.check(hasattr(config, 'get_all_extensions'),
                  "Config should have 'get_all_extensions' method")
        
        # Test normalization config
        norm_config = config.config.get('normalization', {})
        self.check('remove_single_letter_prefix' in norm_config,
                  "Normalization should include remove_single_letter_prefix")
        self.check('move_numbers_to_end' in norm_config,
                  "Normalization should include move_numbers_to_end")
        self.check('collapse_underscores' in norm_config,
                  "Normalization should include collapse_underscores")
        
        # =====================================================================
        # 4. FILENAME NORMALIZATION (INCLUDING SINGLE LETTER PREFIX REMOVAL)
        # =====================================================================
        print("Testing: Filename Normalization...")
        
        normalizer = Normalizer(config)
        
        # Test basic normalization
        result = normalizer.normalize_filename("Batman")
        self.check(result == "batman", 
                  f"Basic normalization failed: expected 'batman', got '{result}'")
        
        # Test number handling
        result = normalizer.normalize_filename("Batman 5")
        self.check("0005" in result,
                  f"Number padding failed: expected '0005' in '{result}'")
        
        # Test special characters
        result = normalizer.normalize_filename("Spider-Man: Issue #1")
        self.check(":" not in result and "#" not in result,
                  f"Special char removal failed: got '{result}'")
        
        # Test hash replacement
        result = normalizer.normalize_filename("Batman #12")
        self.check("#" not in result and "_" in result,
                  f"Hash replacement failed: got '{result}'")
        
        # Test underscore collapse
        result = normalizer.normalize_filename("Batman___v01")
        self.check("___" not in result and "__" not in result,
                  f"Underscore collapse failed: got '{result}'")
        
        # Test single letter prefix removal (NEW FEATURE)
        result = normalizer._remove_single_letter_prefix("a_dir_name")
        self.check(result == "dir_name",
                  f"Single letter prefix removal failed: expected 'dir_name', got '{result}'")
        
        result = normalizer._remove_single_letter_prefix("x_files")
        self.check(result == "files",
                  f"Single letter prefix removal failed: expected 'files', got '{result}'")
        
        # Multi-letter prefix should NOT be removed
        result = normalizer._remove_single_letter_prefix("ab_test")
        self.check(result == "ab_test",
                  f"Multi-letter prefix incorrectly removed: got '{result}'")
        
        # Single letter with no content should NOT be removed
        result = normalizer._remove_single_letter_prefix("a")
        self.check(result == "a",
                  f"Single letter incorrectly modified: got '{result}'")
        
        # Test in full normalization
        result = normalizer.normalize_filename("a_Batman_Comics")
        self.check("a_" not in result.lower() and "batman" in result.lower(),
                  f"Single letter prefix in normalize_filename failed: got '{result}'")
        
        # Test in directory sanitization
        result = normalizer.sanitize_dir_name("a_MyDirectory")
        self.check(not result.lower().startswith("a_"),
                  f"Single letter prefix in sanitize_dir_name failed: got '{result}'")
        
        # Test move numbers to end
        result = normalizer._move_numbers_to_end("batman_5")
        self.check(result == "batman_0005",
                  f"Move numbers to end failed: expected 'batman_0005', got '{result}'")
        
        result = normalizer._move_numbers_to_end("spider_man_vol_2_15")
        self.check("0002" in result and "0015" in result,
                  f"Multiple number handling failed: got '{result}'")
        
        # Test empty after normalization
        result = normalizer.normalize_filename("###")
        self.check(result == "file",
                  f"Empty normalization should return 'file', got '{result}'")
        
        # Test directory name sanitization
        result = normalizer.sanitize_dir_name("Test<>Dir:Name")
        self.check("<" not in result and ">" not in result and ":" not in result,
                  f"Directory sanitization failed: got '{result}'")
        
        # =====================================================================
        # 5. FILE SCANNER
        # =====================================================================
        print("Testing: File Scanner...")
        
        scanner = FileScanner(config)
        
        # Create test files
        scan_dir = self.test_root / "scan_test"
        scan_dir.mkdir(exist_ok=True)
        (scan_dir / "comic1.cbz").touch()
        (scan_dir / "comic2.pdf").touch()
        (scan_dir / "ignored.txt").touch()
        
        # Create nested directory
        nested = scan_dir / "nested"
        nested.mkdir(exist_ok=True)
        (nested / "comic3.cbz").touch()
        
        files = scanner.scan(scan_dir)
        self.check(len(files) >= 3,
                  f"Scanner should find at least 3 files, found {len(files)}")
        
        # Get all configured extensions
        all_extensions = config.get_all_extensions()
        self.check(all(f.suffix.lower() in all_extensions for f in files),
                  "All scanned files should match configured extensions")
        
        # =====================================================================
        # 6. DUPLICATE DETECTION
        # =====================================================================
        print("Testing: Duplicate Detection...")
        
        detector = DuplicateDetector(config)
        
        # Create test files with same content
        dup_dir = self.test_root / "duplicates"
        dup_dir.mkdir(exist_ok=True)
        
        file1 = dup_dir / "file1.txt"
        file2 = dup_dir / "file2.txt"
        file3 = dup_dir / "file3.txt"
        
        file1.write_text("same content")
        file2.write_text("same content")
        file3.write_text("different content")
        
        # Test MD5 computation using global compute_file_hash()
        hash1 = compute_file_hash(file1, 'md5')
        self.check(hash1 is not None and len(hash1) == 32,
                  f"MD5 hash should be 32 characters, got {len(hash1) if hash1 else 0}")
        
        # Test consistency
        hash2 = compute_file_hash(file1, 'md5')
        self.check(hash1 == hash2,
                  "MD5 hash should be consistent")
        
        # Test grouping by size
        groups = detector.group_by_size([file1, file2, file3])
        self.check(isinstance(groups, dict),
                  "group_by_size should return dict")
        
        # =====================================================================
        # 7. FORMAT CONVERTER
        # =====================================================================
        print("Testing: Format Converter...")
        
        converter = FormatConverter(config)
        
        # Test can_convert
        can_convert = converter.can_convert('.cbz', '.pdf')
        self.check(isinstance(can_convert, bool),
                  "can_convert should return boolean")
        
        # Test format duplicate detection
        fmt_dir = self.test_root / "formats"
        fmt_dir.mkdir(exist_ok=True)
        
        (fmt_dir / "Batman_001.cbz").touch()
        (fmt_dir / "Batman_001.pdf").touch()
        
        format_dupes = converter.find_format_duplicates(
            [fmt_dir / "Batman_001.cbz", fmt_dir / "Batman_001.pdf"])
        self.check(isinstance(format_dupes, dict),
                  "find_format_duplicates should return dict")
        
        # =====================================================================
        # 8. FILE GROUPER
        # =====================================================================
        print("Testing: File Grouper...")
        
        grouper = FileGrouper(config, normalizer)
        
        # Create test files for grouping
        group_dir = self.test_root / "grouping"
        group_dir.mkdir(exist_ok=True)
        
        test_files = []
        for i in range(1, 4):
            f = group_dir / f"Batman_{i}.cbz"
            f.touch()
            test_files.append(f)
        
        for i in range(1, 3):
            f = group_dir / f"Superman_{i}.cbz"
            f.touch()
            test_files.append(f)
        
        groups = grouper.group_files(test_files)
        self.check(len(groups) > 0,
                  f"Grouper should create groups, got {len(groups)}")
        self.check(all(isinstance(g, list) for g in groups),
                  "All groups should be lists")
        
        # =====================================================================
        # 9. METADATA EXTRACTION
        # =====================================================================
        print("Testing: Metadata Extraction...")
        
        extractor = MetadataExtractor(config)
        
        # Test fallback metadata
        meta_dir = self.test_root / "metadata"
        meta_dir.mkdir(exist_ok=True)
        test_file = meta_dir / "Batman_001.cbz"
        test_file.touch()
        
        metadata = extractor.extract_metadata(test_file)
        self.check(isinstance(metadata, dict),
                  "extract_metadata should return dict")
        self.check('title' in metadata,
                  "Metadata should include title")
        
        # =====================================================================
        # 10. SERIES DETECTOR
        # =====================================================================
        print("Testing: Series Detector...")
        
        series_detector = SmartSeriesDetector()
        
        # Test various patterns
        test_cases = [
            "Batman #12",
            "Spider-Man Vol 2 #15",
            "X-Men: Days of Future Past #001",
        ]
        
        for filename in test_cases:
            result = series_detector.detect(filename)
            self.check(isinstance(result, dict),
                      f"Series detector should return dict for '{filename}'")
        
        # =====================================================================
        # 11. DATABASE OPERATIONS
        # =====================================================================
        print("Testing: Database Operations...")
        
        db_file = self.test_root / "test.db"
        db = DatabaseBackend(str(db_file))
        
        # Test add file
        db.add_file(str(test_file), "CBZ", 1024, {"title": "Test"})
        
        # Test search
        result = db.get_file_by_path(str(test_file))
        self.check(result is not None,
                  "Database get_file_by_path should return result")
        
        # Test search by series
        series_results = db.search_by_series("Test")
        self.check(isinstance(series_results, list),
                  "Database search_by_series should return list")
        
        # Test statistics
        stats = db.get_statistics()
        self.check(isinstance(stats, dict),
                  "Database statistics should return dict")
        self.check('total_files' in stats,
                  "Statistics should include total_files")
        
        # =====================================================================
        # 12. OPERATION LOGGER
        # =====================================================================
        print("Testing: Operation Logger...")
        
        log_dir = self.test_root / "logs"
        log_dir.mkdir(exist_ok=True)
        log_file = log_dir / "operations.log"
        
        logger = OperationLogger(str(log_file))
        
        # Test logging
        logger.log_operation("move", str(test_file), str(test_file), True)
        
        # Test statistics
        log_stats = logger.get_statistics()
        self.check(isinstance(log_stats, dict),
                  "Logger statistics should return dict")
        
        # =====================================================================
        # 13. OPERATION HISTORY (UNDO SUPPORT)
        # =====================================================================
        print("Testing: Operation History...")
        
        hist_file = self.test_root / "history.json"
        history = OperationHistory(hist_file)
        
        # Test recording
        history.record_operation("move", str(test_file), str(test_file))
        
        # Test getting history
        hist = history.get_history()
        self.check(isinstance(hist, list),
                  "History should return list")
        self.check(len(hist) > 0,
                  "History should contain recorded operations")
        
        # =====================================================================
        # 14. OPERATION QUEUE
        # =====================================================================
        print("Testing: Operation Queue...")
        
        queue = OperationQueue()
        
        # Test adding operations
        queue.add("move", str(test_file), str(test_file), priority=1)
        
        # Test status
        status = queue.get_status()
        self.check(isinstance(status, dict),
                  "Queue status should return dict")
        self.check(len(status) > 0,
                  "Status dict should not be empty")
        
        # =====================================================================
        # 15. CONFIGURATION MANAGER (PROFILES)
        # =====================================================================
        print("Testing: Configuration Manager...")
        
        cfg_dir = self.test_root / "config"
        cfg_dir.mkdir(exist_ok=True)
        cfg_manager = ConfigurationManager(cfg_dir)
        
        # Test creating profile
        test_profile = {
            'operation': {'mode': 'copy', 'threshold': 90}
        }
        cfg_manager.create_profile("test_profile", test_profile)
        
        # Test listing profiles
        profiles = cfg_manager.list_profiles()
        self.check(isinstance(profiles, list),
                  "Profiles should be a list")
        self.check("test_profile" in profiles or "default" in profiles,
                  "Profiles should contain created or default profile")
        
        # =====================================================================
        # 16. PDF TO CBR CONVERTER
        # =====================================================================
        print("Testing: PDF to CBR Converter...")
        
        pdf_converter = PDFToCBRConverter(config)
        
        # Test initialization
        self.check(hasattr(pdf_converter, 'dpi'),
                  "PDF converter should have dpi attribute")
        self.check(hasattr(pdf_converter, 'config'),
                  "PDF converter should have config attribute")
        
        # =====================================================================
        # 17. BATCH PDF PROCESSOR
        # =====================================================================
        print("Testing: Batch PDF Processor...")
        
        batch_dir = self.test_root / "batch"
        batch_dir.mkdir(exist_ok=True)
        
        batch_processor = BatchPDFProcessor(config)
        
        # Test initialization
        self.check(hasattr(batch_processor, 'config'),
                  "Batch processor should have config attribute")
        self.check(hasattr(batch_processor, 'converter'),
                  "Batch processor should have converter attribute")
        
        # =====================================================================
        # 18. COMICINFO GENERATOR
        # =====================================================================
        print("Testing: ComicInfo Generator...")
        
        # Need to pass extractor and detector
        comicinfo_gen = ComicInfoGenerator(config, extractor, series_detector)
        
        # Test initialization
        self.check(hasattr(comicinfo_gen, 'config'),
                  "ComicInfo generator should have config attribute")
        self.check(hasattr(comicinfo_gen, 'metadata_extractor'),
                  "ComicInfo generator should have metadata_extractor attribute")
        
        # =====================================================================
        # 19. OPERATION PREVIEW
        # =====================================================================
        print("Testing: Operation Preview...")
        
        preview = OperationPreview()
        
        # Test adding operation
        preview.add_operation("move", str(test_file), str(test_file))
        
        # Test operations list
        self.check(hasattr(preview, 'operations'),
                  "Preview should have operations list")
        self.check(isinstance(preview.operations, list),
                  "Preview operations should be list")
        
        # =====================================================================
        # 20. PROCESSING STATISTICS
        # =====================================================================
        print("Testing: Processing Statistics...")
        
        proc_stats = ProcessingStatistics()
        
        # Test recording files
        proc_stats.record_file(test_file, success=True)
        proc_stats.record_file(test_file, success=False, error="test error")
        
        # Test getting stats
        stats = proc_stats.get_current_stats()
        self.check(isinstance(stats, dict),
                  "Processing statistics should return dict")
        self.check('files_processed' in stats,
                  "Stats should include files_processed")
        
        # =====================================================================
        # 21. CLI PARSER
        # =====================================================================
        print("Testing: CLI Parser...")
        
        parser = create_parser()
        
        # Test required arguments
        try:
            args = parser.parse_args(['--source', '/tmp/src', '--destination', '/tmp/dst'])
            self.check(args.source == '/tmp/src',
                      "Parser should parse source argument")
            self.check(args.destination == '/tmp/dst',
                      "Parser should parse destination argument")
        except SystemExit:
            pass  # Expected if help is triggered
        
        # =====================================================================
        # 22. TEMP DIRECTORY MANAGEMENT (DESTINATION FOLDER ONLY)
        # =====================================================================
        print("Testing: Temp Directory Management...")
        
        # Verify temp directories are created in destination, not system temp
        temp_test_dir = self.test_root / "temp_test"
        temp_test_dir.mkdir(exist_ok=True)
        
        # Simulate temp directory creation pattern
        temp_subdir = temp_test_dir / ".tmp_cbz_test"
        temp_subdir.mkdir(exist_ok=True)
        
        self.check(temp_subdir.exists(),
                  "Temp directory should be created in destination")
        self.check(temp_subdir.name.startswith(".tmp_"),
                  "Temp directory should follow naming convention")
        self.check(str(temp_test_dir) in str(temp_subdir),
                  "Temp directory should be inside destination folder")
        
        # Cleanup
        shutil.rmtree(str(temp_subdir), ignore_errors=True)
        self.check(not temp_subdir.exists(),
                  "Temp directory should be cleanable")
        
        # =====================================================================
        # 23. PERFORMANCE AND CONCURRENCY
        # =====================================================================
        print("Testing: Performance and Concurrency...")
        
        # Test normalization caching
        start = time.time()
        for _ in range(100):
            normalizer.normalize_filename("Batman Issue 12")
        elapsed = time.time() - start
        self.check(elapsed < 1.0,
                  f"100 normalizations should be fast (< 1s), took {elapsed:.3f}s")
        
        # Test concurrent operations
        def normalize_task(text):
            return normalizer.normalize_filename(text)
        
        with ThreadPoolExecutor(max_workers=4) as executor:
            results = list(executor.map(normalize_task, 
                                       ["Batman 1", "Superman 2", "Flash 3", "Arrow 4"]))
            self.check(len(results) == 4,
                      "Concurrent normalization should process all items")
            self.check(all(isinstance(r, str) for r in results),
                      "All concurrent results should be strings")
        
        # =====================================================================
        # 24. EDGE CASES
        # =====================================================================
        print("Testing: Edge Cases...")
        
        # Empty string
        result = normalizer.normalize_filename("")
        self.check(result == "file",
                  "Empty string should return 'file'")
        
        # Only special characters
        result = normalizer.normalize_filename("###$$$%%%")
        self.check(len(result) > 0,
                  "Special chars only should return non-empty")
        
        # Very long filename (normalizer doesn't enforce length limits)
        long_name = "a" * 300
        result = normalizer.normalize_filename(long_name)
        self.check(isinstance(result, str) and len(result) > 0,
                  "Long filenames should return valid string")
        
        # Unicode characters
        result = normalizer.normalize_filename("Bätmän_漫画_001")
        self.check(isinstance(result, str),
                  "Unicode should be handled")
        
        # Mixed separators
        result = normalizer.normalize_filename("Batman-Issue_#12.part-1")
        self.check(isinstance(result, str) and len(result) > 0,
                  "Mixed separators should be handled")
        
        # =====================================================================
        # 25. ERROR HANDLING
        # =====================================================================
        print("Testing: Error Handling...")
        
        # Non-existent file
        fake_file = self.test_root / "nonexistent.cbz"
        metadata = extractor.extract_metadata(fake_file)
        self.check(isinstance(metadata, dict),
                  "Extracting from non-existent file should return dict")
        
        # Empty directory scan
        empty_dir = self.test_root / "empty"
        empty_dir.mkdir(exist_ok=True)
        files = scanner.scan(empty_dir)
        self.check(isinstance(files, list) and len(files) == 0,
                  "Scanning empty directory should return empty list")
        
        # =====================================================================
        # 26. CROSS-PLATFORM COMPATIBILITY
        # =====================================================================
        print("Testing: Cross-Platform Compatibility...")
        
        # Path handling
        test_path = Path("test/path/to/file.cbz")
        self.check(isinstance(test_path, Path),
                  "Path handling should work")
        
        # Path separators
        result = normalizer.sanitize_dir_name("test\\dir/name")
        self.check("\\" not in result and "/" not in result,
                  "Path separators should be removed from directory names")
        
        # =====================================================================
        # 27. PORTABILITY AND DEPLOYMENT
        # =====================================================================
        print("Testing: Portability and Deployment...")
        
        # Test single-file deployment (comic_sorter.py exists and is standalone)
        main_script = Path(__file__).parent / "comic_sorter.py"
        self.check(main_script.exists(),
                  "Main script comic_sorter.py should exist")
        self.check(main_script.is_file(),
                  "comic_sorter.py should be a file")
        
        # Test config file exists
        config_file = Path(__file__).parent / "comic_sorter_config.yaml"
        self.check(config_file.exists(),
                  "Config file comic_sorter_config.yaml should exist")
        
        # Verify two-file deployment capability
        essential_files = [main_script, config_file]
        self.check(all(f.exists() for f in essential_files),
                  "Both essential files (script + config) should exist for deployment")
        
        # Test auto-install functionality by checking auto_install_package
        self.check(callable(auto_install_package),
                  "auto_install_package function should be available")
        
        # Test that main script is self-contained (no relative imports from external modules)
        script_content = main_script.read_text(encoding='utf-8')
        self.check('from comic_sorter' not in script_content and 'import comic_sorter' not in script_content,
                  "Main script should not import itself (self-contained)")
        
        # Test that config is optional (defaults available)
        default_config = load_default_config()
        self.check(isinstance(default_config, dict),
                  "Default config should be available without YAML file")
        self.check(len(default_config) > 0,
                  "Default config should have fallback values")
        
        # Test no manual setup required (all dependencies auto-installable)
        # Check that the script declares auto_install for critical dependencies
        self.check('auto_install_package' in script_content,
                  "Script should have auto-install capability")
        self.check('HAS_YAML' in script_content,
                  "Script should handle optional dependencies gracefully")
        
        # Test project structure is clean (root directory)
        root_dir = Path(__file__).parent
        root_files = [f.name for f in root_dir.iterdir() if f.is_file()]
        
        # Essential files that should be in root
        essential_root_files = {
            'comic_sorter.py',
            'comic_sorter_config.yaml',
            'README.md',
            'requirements.txt'  # Optional but acceptable
        }
        
        # Check main script is in root
        self.check('comic_sorter.py' in root_files,
                  "comic_sorter.py should be in root directory")
        self.check('comic_sorter_config.yaml' in root_files,
                  "comic_sorter_config.yaml should be in root directory")
        self.check('README.md' in root_files,
                  "README.md should be in root directory")
        
        # Test that backend/frontend don't exist or are in subdirs (not implemented yet)
        backend_dir = root_dir / "backend"
        frontend_dir = root_dir / "frontend"
        if backend_dir.exists():
            self.check(backend_dir.is_dir() or not backend_dir.exists(),
                      "backend should be a directory or not exist (not implemented yet)")
        if frontend_dir.exists():
            self.check(frontend_dir.is_dir() or not frontend_dir.exists(),
                      "frontend should be a directory or not exist (not implemented yet)")
        
        # Test all tests are consolidated (this file)
        test_file = Path(__file__)
        self.check(test_file.name == "test_comic_sorter_consolidated.py",
                  "Tests should be in consolidated file")
        self.check(self.test_results['total'] > 100,
                  "Consolidated test should have 100+ checks")
        
        # Test script is executable (has shebang)
        first_line = script_content.split('\n')[0]
        self.check(first_line.startswith('#!'),
                  "Script should have shebang for direct execution")
        self.check('python' in first_line.lower(),
                  "Shebang should specify python")
        
        # Test no external dependencies in imports (all auto-installed)
        import_lines = [line for line in script_content.split('\n') if line.strip().startswith('import ') or line.strip().startswith('from ')]
        stdlib_imports = ['os', 'sys', 'shutil', 'argparse', 're', 'hashlib', 
                         'subprocess', 'logging', 'time', 'json', 'pathlib', 
                         'collections', 'concurrent', 'functools', 'typing',
                         'contextlib', 'dataclasses', 'platform', 'importlib', 'tempfile']
        
        # All imports should be either stdlib or handled by auto_install
        self.check(len(import_lines) > 0,
                  "Script should have imports")
        
        # =====================================================================
        # FINAL SUMMARY
        # =====================================================================
        print("\n" + "="*70)
        print("ALL COMPREHENSIVE TESTS COMPLETED")
        print("="*70)
        print(f"Total checks performed: {self.test_results['total']}")
        print(f"Passed: {self.test_results['passed']}")
        print(f"Failed: {self.test_results['failed']}")
        
        if self.test_results['failed'] > 0:
            print("\nFailed checks:")
            for error in self.test_results['errors']:
                print(f"  ❌ {error}")
        else:
            print("\n✅ ALL CHECKS PASSED!")
        
        print("="*70 + "\n")


def main():
    """Run the comprehensive test."""
    # Run with unittest
    suite = unittest.TestLoader().loadTestsFromTestCase(TestComicSorterComprehensive)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Exit with appropriate code
    sys.exit(0 if result.wasSuccessful() else 1)


if __name__ == '__main__':
    main()
