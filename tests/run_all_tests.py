#!/usr/bin/env python3
"""
Run All Tests - Comic Book Sorter Test Suite
=============================================

Runs both test_comic_sorter.py (189 tests) and test_additional.py (22 tests)
for complete coverage validation.

Usage:
    python run_all_tests.py
    python run_all_tests.py -v  # verbose mode

Total Tests: 211 (189 core + 22 additional)
"""

import sys
import unittest
import time
from pathlib import Path

# Add parent directory to path
parent_dir = str(Path(__file__).parent.parent)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

def run_all_tests(verbose=False):
    """Run complete test suite."""
    
    print("=" * 70)
    print("Comic Book Sorter - Complete Test Suite")
    print("=" * 70)
    print()
    
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Load main test suite (189 tests)
    print("Loading test_comic_sorter.py...")
    try:
        from tests import test_comic_sorter
        main_tests = loader.loadTestsFromModule(test_comic_sorter)
        suite.addTests(main_tests)
        print(f"  ✓ Loaded {main_tests.countTestCases()} tests")
    except Exception as e:
        print(f"  ✗ Failed to load: {e}")
        return False
    
    # Load additional tests (22 tests)
    print("Loading test_additional.py...")
    try:
        from tests import test_additional
        additional_tests = loader.loadTestsFromModule(test_additional)
        suite.addTests(additional_tests)
        print(f"  ✓ Loaded {additional_tests.countTestCases()} tests")
    except Exception as e:
        print(f"  ✗ Failed to load: {e}")
        return False
    
    print()
    print(f"Total tests to run: {suite.countTestCases()}")
    print("=" * 70)
    print()
    
    # Run tests
    start_time = time.time()
    runner = unittest.TextTestRunner(verbosity=2 if verbose else 1)
    result = runner.run(suite)
    elapsed = time.time() - start_time
    
    # Print summary
    print()
    print("=" * 70)
    print("Test Summary")
    print("=" * 70)
    print(f"Total tests run:    {result.testsRun}")
    print(f"Successes:          {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures:           {len(result.failures)}")
    print(f"Errors:             {len(result.errors)}")
    print(f"Skipped:            {len(result.skipped)}")
    print(f"Execution time:     {elapsed:.2f}s")
    print("=" * 70)
    
    if result.wasSuccessful():
        print("✓ ALL TESTS PASSED")
        print()
        print("Test Coverage:")
        print("  • Core functionality:        189 tests")
        print("  • Utility functions:          10 tests")
        print("  • PathComponents:              4 tests")
        print("  • Config advanced:             6 tests")
        print("  • Edge cases:                  2 tests")
        print("  • TOTAL:                     211 tests")
    else:
        print("✗ SOME TESTS FAILED")
        if result.failures:
            print(f"\nFailures ({len(result.failures)}):")
            for test, traceback in result.failures[:5]:  # Show first 5
                print(f"  • {test}")
        if result.errors:
            print(f"\nErrors ({len(result.errors)}):")
            for test, traceback in result.errors[:5]:  # Show first 5
                print(f"  • {test}")
    
    print("=" * 70)
    print()
    
    return result.wasSuccessful()


if __name__ == '__main__':
    verbose = '-v' in sys.argv or '--verbose' in sys.argv
    success = run_all_tests(verbose=verbose)
    sys.exit(0 if success else 1)
