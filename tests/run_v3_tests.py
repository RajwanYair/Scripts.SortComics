"""
Run all v3.0.0 unit tests.
"""

import sys
import subprocess
from pathlib import Path


def main():
    """Run pytest with coverage."""
    project_root = Path(__file__).parent.parent
    tests_dir = project_root / "tests"
    
    # Test files for v3.0.0 features
    test_files = [
        "test_covers.py",
        "test_duplicates.py",
        "test_series_detection.py",
    ]
    
    print("=" * 70)
    print("Comic Book Sorter v3.0.0 - Unit Test Suite")
    print("=" * 70)
    print()
    
    # Check if pytest is installed
    try:
        import pytest
        print(f"✓ pytest {pytest.__version__} found")
    except ImportError:
        print("✗ pytest not installed")
        print("\nInstall with: pip install pytest pytest-asyncio pytest-cov")
        return 1
    
    # Check optional dependencies
    print("\nChecking optional dependencies:")
    
    try:
        import imagehash
        print("✓ imagehash found (duplicate detection enabled)")
    except ImportError:
        print("✗ imagehash not found (duplicate detection tests will be skipped)")
    
    try:
        from sentence_transformers import SentenceTransformer
        print("✓ sentence-transformers found (ML series detection enabled)")
    except ImportError:
        print("✗ sentence-transformers not found (ML tests will be skipped)")
    
    try:
        from sklearn.cluster import AgglomerativeClustering
        print("✓ scikit-learn found (clustering enabled)")
    except ImportError:
        print("✗ scikit-learn not found (clustering tests will be skipped)")
    
    print("\n" + "=" * 70)
    print("Running tests...")
    print("=" * 70)
    print()
    
    # Run pytest
    pytest_args = [
        "-v",  # Verbose
        "--tb=short",  # Short traceback
        "-ra",  # Show summary of all test outcomes
        str(tests_dir / "conftest.py"),  # Fixtures
    ]
    
    # Add test files
    for test_file in test_files:
        test_path = tests_dir / test_file
        if test_path.exists():
            pytest_args.append(str(test_path))
        else:
            print(f"Warning: {test_file} not found")
    
    # Run with coverage if available
    try:
        import pytest_cov
        pytest_args.extend([
            "--cov=comic_sorter.extractors.covers",
            "--cov=comic_sorter.operations.duplicates",
            "--cov=comic_sorter.operations.series_detection",
            "--cov-report=term-missing",
            "--cov-report=html:htmlcov",
        ])
        print("Coverage reporting enabled\n")
    except ImportError:
        pass
    
    # Run tests
    result = pytest.main(pytest_args)
    
    print("\n" + "=" * 70)
    if result == 0:
        print("✅ All tests passed!")
    else:
        print("❌ Some tests failed")
    print("=" * 70)
    
    return result


if __name__ == "__main__":
    sys.exit(main())
