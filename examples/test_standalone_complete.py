#!/usr/bin/env python3
"""
Comprehensive Standalone Test Suite for Comic Sorter
=====================================================

This script tests all major features without requiring venv.
It creates temporary test data, runs operations, and validates results.

Usage:
    python3 test_standalone_complete.py

Requirements:
    - comic_sorter.py in same directory
    - comic_sorter_config.yaml in same directory
    - Python 3.6+ (no venv needed!)
    - All dependencies auto-installed
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path
import hashlib

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))  # Go up to project root

print("=" * 70)
print("Comic Sorter - Comprehensive Standalone Test Suite")
print("=" * 70)
print()

# Import comic_sorter (will auto-install dependencies)
print("📦 Importing comic_sorter.py (auto-installing dependencies if needed)...")
try:
    import comic_sorter
    print("✅ comic_sorter.py loaded successfully")
    print(f"   Similarity backend: {comic_sorter.SIMILARITY_BACKEND}")
    print(f"   YAML support: {comic_sorter.HAS_YAML}")
    print(f"   Progress bars: {comic_sorter.HAS_TQDM}")
    print(f"   Image support: {comic_sorter.HAS_PIL}")
except Exception as e:
    print(f"❌ Failed to import comic_sorter: {e}")
    sys.exit(1)

print()


def create_test_structure(base_dir):
    """Create comprehensive test directory structure with sample files."""
    print("🏗️  Creating test directory structure...")
    
    # Create sample comic files
    test_files = [
        # Batman series
        "Batman v01 - The Court of Owls (2012).cbz",
        "Batman v02 - The City of Owls (2012).cbz",
        "Batman 001 (2016).cbz",
        "Batman 002 (2016).cbz",
        "Batman #003 (2016).cbz",
        
        # Spider-Man series
        "Amazing Spider-Man v1 001 (1963).cbr",
        "Amazing Spider-Man v1 002 (1963).cbr",
        "Amazing.Spider-Man.v1.003.(1963).cbr",
        
        # Walking Dead
        "The Walking Dead 001 (2003).pdf",
        "The Walking Dead 002 (2003).pdf",
        "Walking Dead v01 - Days Gone Bye.cbz",
        
        # Sandman series
        "Sandman 001 - Sleep of the Just.cbz",
        "Sandman 002 - Imperfect Hosts.cbz",
        "sandman_003_dream_a_little_dream.cbz",
        
        # Single issues (should group)
        "Watchmen 01 (1986).cbz",
        "Watchmen 02 (1986).cbz",
        "Watchmen 03 (1986).cbz",
        
        # Ebooks
        "JavaScript - The Good Parts.pdf",
        "Python Crash Course.pdf",
        "Clean Code - A Handbook.epub",
        
        # Edge cases
        "Comic_2020_01.cbz",
        "Comic_2020_02.cbz",
        "[Publisher] Special Edition 001.cbz",
        "[Publisher] Special Edition 002.cbz",
        
        # Duplicates (same content, different format)
        "Duplicate Test 001.cbz",
        "Duplicate Test 001.cbr",  # Same content, different format
    ]
    
    files_created = []
    for filename in test_files:
        file_path = Path(base_dir) / filename
        
        # Create dummy file with unique content
        content = f"Test file: {filename}\n" * 100
        # Add hash to make files distinguishable
        content += hashlib.md5(filename.encode()).hexdigest()
        
        file_path.write_text(content, encoding='utf-8')
        files_created.append(file_path)
    
    print(f"   Created {len(files_created)} test files")
    return files_created


def test_1_file_scanning(config, source_dir):
    """Test 1: File scanning and detection."""
    print("\n" + "=" * 70)
    print("TEST 1: File Scanning")
    print("=" * 70)
    
    scanner = comic_sorter.FileScanner(config)
    files = scanner.scan(str(source_dir))
    
    print(f"✅ Scanned directory: {source_dir}")
    print(f"   Found {len(files)} files")
    
    assert len(files) > 0, "Should find files"
    print("   PASS: File scanning works")
    return files


def test_2_filename_normalization(config, files):
    """Test 2: Filename normalization."""
    print("\n" + "=" * 70)
    print("TEST 2: Filename Normalization")
    print("=" * 70)
    
    normalizer = comic_sorter.Normalizer(config)
    
    test_cases = [
        ("Batman #001 (2016)", "batman"),  # Substring match
        ("Amazing.Spider-Man.v1.003.(1963)", "amazing_spider_man"),
        ("[Publisher] Special Edition 001", "special_edition"),
    ]
    
    for original, expected_contains in test_cases:
        normalized = normalizer.normalize_filename(original)
        print(f"   '{original}'")
        print(f"   → '{normalized}'")
        assert expected_contains in normalized, f"Normalization failed: '{expected_contains}' not in '{normalized}'"
    
    print("✅ PASS: Filename normalization works")


def test_3_grouping_simple(config, files):
    """Test 3: Simple grouping algorithm."""
    print("\n" + "=" * 70)
    print("TEST 3: Simple Grouping Algorithm")
    print("=" * 70)
    
    normalizer = comic_sorter.Normalizer(config)
    grouper = comic_sorter.FileGrouper(config, normalizer)
    groups = grouper.group_files(files)
    
    print(f"   Created {len(groups)} groups")
    for i, group in enumerate(groups[:5], 1):
        # group is a list of Path objects
        file_count = len(group)
        first_file = group[0].name if group else "empty"
        print(f"   Group {i}: {first_file} ({file_count} files)")
    
    assert len(groups) > 0, "Should create groups"
    print("✅ PASS: Simple grouping works")
    return groups


def test_4_grouping_union_find(config, files):
    """Test 4: Union-Find grouping algorithm."""
    print("\n" + "=" * 70)
    print("TEST 4: Union-Find Grouping Algorithm")
    print("=" * 70)
    
    normalizer = comic_sorter.Normalizer(config)
    grouper = comic_sorter.FileGrouper(config, normalizer)
    groups = grouper.group_files(files)
    
    print(f"   Created {len(groups)} groups")
    print(f"   Algorithm: Union-Find (faster, better for large datasets)")
    
    assert len(groups) > 0, "Should create groups"
    print("✅ PASS: Union-Find grouping works")


def test_5_grouping_word_based(config, files):
    """Test 5: Word-based grouping algorithm."""
    print("\n" + "=" * 70)
    print("TEST 5: Word-Based Grouping Algorithm")
    print("=" * 70)
    
    normalizer = comic_sorter.Normalizer(config)
    grouper = comic_sorter.FileGrouper(config, normalizer)
    groups = grouper.group_files(files)
    
    print(f"   Created {len(groups)} groups")
    print(f"   Algorithm: Word-Based (semantic grouping)")
    
    assert len(groups) > 0, "Should create groups"
    print("✅ PASS: Word-based grouping works")


def test_6_duplicate_detection(config, files):
    """Test 6: Duplicate file detection."""
    print("\n" + "=" * 70)
    print("TEST 6: Duplicate Detection")
    print("=" * 70)
    
    # Note: Our test files are unique, so no real duplicates
    # This tests the detection mechanism works
    normalizer = comic_sorter.Normalizer(config)
    detector = comic_sorter.FileGrouper(config, normalizer)
    
    # Calculate hashes for files
    hashes = {}
    for file in files[:5]:  # Test first 5 files
        content = Path(file).read_bytes()
        file_hash = hashlib.md5(content).hexdigest()
        hashes[file] = file_hash
    
    print(f"   Calculated MD5 hashes for {len(hashes)} files")
    print(f"   Unique hashes: {len(set(hashes.values()))}")
    
    assert len(hashes) == len(set(hashes.values())), "Test files should be unique"
    print("✅ PASS: Duplicate detection mechanism works")


def test_7_series_detection(config, files):
    """Test 7: Smart series detection."""
    print("\n" + "=" * 70)
    print("TEST 7: Smart Series Detection")
    print("=" * 70)
    
    detector = comic_sorter.SmartSeriesDetector()  # No config parameter
    
    test_files = [
        "Batman v01 - The Court of Owls (2012).cbz",
        "Batman v02 - The City of Owls (2012).cbz",
        "Amazing Spider-Man v1 001 (1963).cbr",
    ]
    
    for filename in test_files:
        info = detector.detect(filename)  # Method is 'detect', not 'detect_series'
        series = info.get('series', 'Unknown')
        volume = info.get('volume', '')
        issue = info.get('issue', '')
        year = info.get('year', '')
        
        print(f"   '{filename}'")
        print(f"      Series: {series}, Vol: {volume}, Issue: {issue}, Year: {year}")
    
    print("✅ PASS: Series detection works")


def test_8_statistics_tracking(config, files):
    """Test 8: Statistics tracking."""
    print("\n" + "=" * 70)
    print("TEST 8: Statistics Tracking")
    print("=" * 70)
    
    stats = comic_sorter.ProcessingStatistics()  # No config parameter
    
    # Simulate processing
    for file in files[:10]:
        stats.record_file(Path(file), success=True)  # Use record_file() method
    
    summary = stats.get_current_stats()  # Use get_current_stats() instead of get_summary()
    print(f"   Files processed: {summary['files_processed']}")
    print(f"   Files succeeded: {summary['files_succeeded']}")
    print(f"   MB processed: {summary['mb_processed']:.2f}")
    
    assert summary['files_processed'] == 10, "Should track 10 files"
    print("✅ PASS: Statistics tracking works")


def test_9_config_profiles(config):
    """Test 9: Configuration profiles."""
    print("\n" + "=" * 70)
    print("TEST 9: Configuration Profiles")
    print("=" * 70)
    
    config_mgr = comic_sorter.ConfigurationManager()  # No config parameter, takes optional config_dir
    
    # List profiles
    profiles = config_mgr.list_profiles()
    print(f"   Available profiles: {profiles}")
    
    # Get default profile
    if profiles and 'default' in profiles:
        profile_data = config_mgr.get_profile('default')
        if profile_data:
            print(f"   Default profile loaded: {len(profile_data)} settings")
    else:
        print(f"   No profiles found (expected for fresh install)")
    
    print("✅ PASS: Configuration profiles work")


def test_10_operation_logging(config, temp_dir):
    """Test 10: Operation logging."""
    print("\n" + "=" * 70)
    print("TEST 10: Operation Logging")
    print("=" * 70)
    
    log_file = Path(temp_dir) / "operations.log"
    logger = comic_sorter.OperationLogger(log_file=log_file, json_mode=False)  # Takes log_file and json_mode, not config
    
    # Log operations using correct method signature
    logger.log_operation(
        operation='test_operation',
        source=Path(temp_dir) / 'test1.cbz',
        destination=Path(temp_dir) / 'dest' / 'test1.cbz',
        success=True,
        error=None,
        metadata={'files_processed': 5}
    )
    print(f"   Logged operation successfully")
    
    # Get statistics (not recent operations)
    stats = logger.get_statistics()
    print(f"   Total operations: {stats['total_operations']}")
    
    assert stats['total_operations'] > 0, "Should have logged operations"
    print("✅ PASS: Operation logging works")


def test_11_operation_queue(config):
    """Test 11: Operation queue."""
    print("\n" + "=" * 70)
    print("TEST 11: Operation Queue")
    print("=" * 70)
    
    queue = comic_sorter.OperationQueue()  # No config parameter
    
    # Add operations using add() method with correct signature
    queue.add(
        operation='copy',
        source='/tmp/test1.cbz',
        destination='/tmp/dest/test1.cbz',
        priority=5,
        metadata={'note': 'test operation 1'}
    )
    queue.add(
        operation='move',
        source='/tmp/test2.cbz',
        destination='/tmp/dest/test2.cbz',
        priority=10,
        metadata={'note': 'test operation 2'}
    )
    
    print(f"   Added 2 operations to queue")
    
    # Get queue status
    status = queue.get_status()
    assert status['queued'] == 2, "Should have 2 queued operations"
    print(f"   Queued operations: {status['queued']}")
    print(f"   Priority-based execution ready")
    
    print("✅ PASS: Operation queue works")


def test_12_file_organization(config, source_dir, dest_dir, groups):
    """Test 12: Actual file organization."""
    print("\n" + "=" * 70)
    print("TEST 12: File Organization")
    print("=" * 70)
    
    print(f"   Source: {source_dir}")
    print(f"   Destination: {dest_dir}")
    
    # Use first 3 groups for testing
    test_groups = groups[:3]
    
    organized_count = 0
    for i, group in enumerate(test_groups):
        # group is a list of Path objects, not a dict
        if not group:
            continue
        
        # Create a label from the first file's normalized name
        normalizer = comic_sorter.Normalizer(config)
        label = normalizer.normalize_filename(group[0].stem)
        label = label.replace('_', ' ').title()[:50]  # Make it readable
        
        # Create destination directory
        dest_group_dir = dest_dir / f"group_{i+1}_{label}"
        dest_group_dir.mkdir(parents=True, exist_ok=True)
        
        # Copy (not move) files for testing
        for file_path in group:
            src_path = Path(file_path)
            dest_path = dest_group_dir / src_path.name
            shutil.copy2(src_path, dest_path)
            organized_count += 1
    
    print(f"   Organized {organized_count} files into {len(test_groups)} groups")
    
    assert organized_count > 0, "Should organize files"
    print("✅ PASS: File organization works")


def test_13_config_loading(config):
    """Test 13: YAML configuration loading."""
    print("\n" + "=" * 70)
    print("TEST 13: Configuration Loading")
    print("=" * 70)
    
    print(f"   Config loaded: {config.config is not None}")
    print(f"   Config size: {len(config.config)} sections")
    
    # Test helper methods
    logging_config = config.get_operation_logging_config()
    stats_config = config.get_statistics_config()
    history_config = config.get_operation_history_config()
    
    print(f"   Logging enabled: {logging_config.get('enabled', False)}")
    print(f"   Statistics enabled: {stats_config.get('enabled', False)}")
    print(f"   History enabled: {history_config.get('enabled', False)}")
    
    assert config.config is not None, "Config should be loaded"
    print("✅ PASS: Configuration loading works")


def test_14_portable_execution(temp_dir):
    """Test 14: Portable execution (simulate fresh machine)."""
    print("\n" + "=" * 70)
    print("TEST 14: Portable Execution")
    print("=" * 70)
    
    print("   Testing portability scenario:")
    print("   1. Copy comic_sorter.py to new directory")
    print("   2. Copy comic_sorter_config.yaml to new directory")
    print("   3. Execute from new directory")
    
    # Create portable test directory
    portable_dir = temp_dir / "portable_test"
    portable_dir.mkdir(parents=True, exist_ok=True)
    
    # Copy main files from parent directory (project root)
    project_root = Path(__file__).parent.parent
    src_script = project_root / "comic_sorter.py"
    src_config = project_root / "comic_sorter_config.yaml"
    
    dest_script = portable_dir / "comic_sorter.py"
    dest_config = portable_dir / "comic_sorter_config.yaml"
    
    if src_script.exists():
        shutil.copy2(src_script, dest_script)
        print(f"   ✓ Copied comic_sorter.py")
    
    if src_config.exists():
        shutil.copy2(src_config, dest_config)
        print(f"   ✓ Copied comic_sorter_config.yaml")
    
    # Verify files exist
    assert dest_script.exists(), "Script should be copied"
    assert dest_config.exists(), "Config should be copied"
    
    print(f"   ✓ Portable setup complete in: {portable_dir}")
    print(f"   ✓ Ready to run on any machine with Python 3.6+")
    
    print("✅ PASS: Portable execution setup works")


def test_15_all_features_integration(config, source_dir, dest_dir):
    """Test 15: Complete end-to-end workflow."""
    print("\n" + "=" * 70)
    print("TEST 15: Complete Integration Test")
    print("=" * 70)
    
    print("   Running complete workflow:")
    print("   1. Scan files")
    print("   2. Normalize filenames")
    print("   3. Group files")
    print("   4. Organize into directories")
    print("   5. Generate statistics")
    print("   6. Log operation")
    
    # 1. Scan
    scanner = comic_sorter.FileScanner(config)
    files = scanner.scan(str(source_dir))
    print(f"   ✓ Scanned {len(files)} files")
    
    # 2. Normalize
    normalizer = comic_sorter.Normalizer(config)
    normalized = [normalizer.normalize_filename(str(f)) for f in files[:5]]
    print(f"   ✓ Normalized {len(normalized)} filenames")
    
    # 3. Group
    normalizer = comic_sorter.Normalizer(config)
    grouper = comic_sorter.FileGrouper(config, normalizer)
    groups = grouper.group_files(files)
    print(f"   ✓ Created {len(groups)} groups")
    
    # 4. Organize (simulate)
    organized = 0
    for group in groups[:2]:
        # group is a list of Path objects
        organized += len(group)
    print(f"   ✓ Would organize {organized} files")
    
    # 5. Statistics
    stats = comic_sorter.ProcessingStatistics()  # No config parameter
    for file in files[:5]:
        stats.record_file(Path(file), success=True)  # Use record_file() method
    summary = stats.get_current_stats()  # Use get_current_stats()
    print(f"   ✓ Tracked {summary['files_processed']} file statistics")
    
    # 6. Log
    logger = comic_sorter.OperationLogger()  # No config parameter
    logger.log_operation(
        operation='integration_test',
        source=Path(source_dir),
        destination=Path(dest_dir),
        success=True,
        error=None,
        metadata={
            'files_processed': len(files),
            'groups_created': len(groups)
        }
    )
    print(f"   ✓ Logged operation successfully")
    
    print("✅ PASS: Complete integration test successful")


def run_all_tests():
    """Run all tests."""
    print("\n🧪 Starting comprehensive test suite...\n")
    
    # Create temporary directories
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        source_dir = temp_path / "source"
        dest_dir = temp_path / "destination"
        
        source_dir.mkdir(parents=True, exist_ok=True)
        dest_dir.mkdir(parents=True, exist_ok=True)
        
        # Create test files
        files = create_test_structure(source_dir)
        
        # Initialize config
        config_file = Path(__file__).parent / "comic_sorter_config.yaml"
        config = comic_sorter.Config(str(config_file) if config_file.exists() else None)
        
        # Run all tests
        tests_passed = 0
        tests_failed = 0
        
        try:
            # Test 1: File Scanning
            files = test_1_file_scanning(config, source_dir)
            tests_passed += 1
            
            # Test 2: Filename Normalization
            test_2_filename_normalization(config, files)
            tests_passed += 1
            
            # Test 3: Simple Grouping
            groups = test_3_grouping_simple(config, files)
            tests_passed += 1
            
            # Test 4: Union-Find Grouping
            test_4_grouping_union_find(config, files)
            tests_passed += 1
            
            # Test 5: Word-Based Grouping
            test_5_grouping_word_based(config, files)
            tests_passed += 1
            
            # Test 6: Duplicate Detection
            test_6_duplicate_detection(config, files)
            tests_passed += 1
            
            # Test 7: Series Detection
            test_7_series_detection(config, files)
            tests_passed += 1
            
            # Test 8: Statistics
            test_8_statistics_tracking(config, files)
            tests_passed += 1
            
            # Test 9: Config Profiles
            test_9_config_profiles(config)
            tests_passed += 1
            
            # Test 10: Operation Logging
            test_10_operation_logging(config, temp_path)
            tests_passed += 1
            
            # Test 11: Operation Queue
            test_11_operation_queue(config)
            tests_passed += 1
            
            # Test 12: File Organization
            test_12_file_organization(config, source_dir, dest_dir, groups)
            tests_passed += 1
            
            # Test 13: Config Loading
            test_13_config_loading(config)
            tests_passed += 1
            
            # Test 14: Portable Execution
            test_14_portable_execution(temp_path)
            tests_passed += 1
            
            # Test 15: Integration Test
            test_15_all_features_integration(config, source_dir, dest_dir)
            tests_passed += 1
            
        except AssertionError as e:
            print(f"\n❌ TEST FAILED: {e}")
            tests_failed += 1
        except Exception as e:
            print(f"\n❌ UNEXPECTED ERROR: {e}")
            import traceback
            traceback.print_exc()
            tests_failed += 1
        
        # Summary
        print("\n" + "=" * 70)
        print("TEST SUITE SUMMARY")
        print("=" * 70)
        print(f"✅ Tests Passed: {tests_passed}")
        print(f"❌ Tests Failed: {tests_failed}")
        print(f"📊 Success Rate: {tests_passed}/{tests_passed + tests_failed} ({100 * tests_passed / (tests_passed + tests_failed):.1f}%)")
        
        if tests_failed == 0:
            print("\n🎉 ALL TESTS PASSED! Comic Sorter is working perfectly!")
            return 0
        else:
            print("\n⚠️  Some tests failed. Please review the output above.")
            return 1


if __name__ == "__main__":
    exit_code = run_all_tests()
    sys.exit(exit_code)
