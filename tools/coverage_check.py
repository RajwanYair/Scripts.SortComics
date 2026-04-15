#!/usr/bin/env python3
"""
Quick Coverage Check
====================

Quickly run tests and show coverage summary.
Usage: python coverage_check.py
"""

import sys
import subprocess
from pathlib import Path

def main():
    """Run tests with coverage and show summary."""
    
    print("Installing coverage.py if needed...")
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'coverage'],
                  capture_output=True)
    
    print("\nRunning all tests with coverage...\n")
    
    # Run coverage
    subprocess.run([
        sys.executable, '-m', 'coverage', 'erase'
    ], capture_output=True)
    
    # Run all tests
    test_files = ['test_comic_sorter.py', 'test_performance.py', 
                  'test_integration.py', 'test_mocked.py']
    
    for test_file in test_files:
        if Path(test_file).exists():
            print(f"  Running {test_file}...")
            subprocess.run([
                sys.executable, '-m', 'coverage', 'run', '-a',
                '--source=comic_sorter', test_file
            ], capture_output=True)
    
    print("\n" + "="*60)
    print("COVERAGE REPORT")
    print("="*60 + "\n")
    
    # Show report
    result = subprocess.run([
        sys.executable, '-m', 'coverage', 'report'
    ])
    
    # Generate HTML
    subprocess.run([
        sys.executable, '-m', 'coverage', 'html'
    ], capture_output=True)
    
    html_file = Path('htmlcov/index.html')
    if html_file.exists():
        print(f"\n[INFO] HTML report: {html_file.absolute()}")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
