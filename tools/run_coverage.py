#!/usr/bin/env python3
"""
Test Coverage Runner
====================

Run all tests with coverage reporting.
Usage: python run_coverage.py
"""

import sys
import os
import subprocess
from pathlib import Path

def check_coverage_installed():
    """Check if coverage.py is installed."""
    try:
        import coverage
        return True
    except ImportError:
        return False

def install_coverage():
    """Install coverage.py if not present."""
    print("Installing coverage.py...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'coverage'],
                      check=True, capture_output=True)
        print("[OK] coverage.py installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Failed to install coverage.py: {e}")
        return False

def run_tests_with_coverage():
    """Run all tests with coverage measurement."""
    
    # Ensure coverage is installed
    if not check_coverage_installed():
        print("coverage.py not found. Installing...")
        if not install_coverage():
            print("ERROR: Could not install coverage.py")
            return False
    
    print("\n" + "="*60)
    print("RUNNING TESTS WITH COVERAGE")
    print("="*60 + "\n")
    
    # Run coverage
    commands = [
        # Erase previous coverage data
        [sys.executable, '-m', 'coverage', 'erase'],
        
        # Run unit tests
        [sys.executable, '-m', 'coverage', 'run', '--source=comic_sorter',
         '--omit=test_*.py,*/__pycache__/*', '-m', 'unittest', 'test_comic_sorter'],
        
        # Run performance tests (append)
        [sys.executable, '-m', 'coverage', 'run', '-a', '--source=comic_sorter',
         '--omit=test_*.py,*/__pycache__/*', 'test_performance.py'],
        
        # Run integration tests (append)
        [sys.executable, '-m', 'coverage', 'run', '-a', '--source=comic_sorter',
         '--omit=test_*.py,*/__pycache__/*', 'test_integration.py'],
        
        # Run mocked tests (append)
        [sys.executable, '-m', 'coverage', 'run', '-a', '--source=comic_sorter',
         '--omit=test_*.py,*/__pycache__/*', 'test_mocked.py'],
    ]
    
    for cmd in commands:
        print(f"\nRunning: {' '.join(cmd[3:])}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0 and 'erase' not in ' '.join(cmd):
            print(f"Warning: {cmd[-1]} had issues (continuing...)")
    
    print("\n" + "="*60)
    print("COVERAGE REPORT")
    print("="*60 + "\n")
    
    # Generate terminal report
    subprocess.run([sys.executable, '-m', 'coverage', 'report'])
    
    print("\n" + "="*60)
    print("GENERATING HTML REPORT")
    print("="*60 + "\n")
    
    # Generate HTML report
    result = subprocess.run([sys.executable, '-m', 'coverage', 'html'],
                          capture_output=True, text=True)
    
    if result.returncode == 0:
        html_dir = Path('htmlcov')
        if html_dir.exists():
            index_file = html_dir / 'index.html'
            print(f"[OK] HTML coverage report generated: {index_file}")
            print(f"     Open in browser: file://{index_file.absolute()}")
    else:
        print("[ERROR] Failed to generate HTML report")
    
    print("\n" + "="*60)
    print("COVERAGE SUMMARY")
    print("="*60)
    
    # Get coverage percentage
    result = subprocess.run([sys.executable, '-m', 'coverage', 'report', '--format=total'],
                          capture_output=True, text=True)
    
    if result.returncode == 0:
        try:
            coverage_pct = float(result.stdout.strip())
            print(f"\n[COVERAGE] Total: {coverage_pct:.1f}%")
            
            if coverage_pct >= 80:
                print("[STATUS] Excellent coverage! (>= 80%)")
            elif coverage_pct >= 60:
                print("[STATUS] Good coverage (60-80%)")
            elif coverage_pct >= 40:
                print("[STATUS] Fair coverage (40-60%)")
            else:
                print("[STATUS] Low coverage (< 40%) - consider more tests")
        except ValueError:
            print("[INFO] Coverage report generated")
    
    print("\n" + "="*60)
    print("MISSING COVERAGE REPORT")
    print("="*60 + "\n")
    
    # Show what's not covered
    subprocess.run([sys.executable, '-m', 'coverage', 'report', '--show-missing'])
    
    return True

def main():
    """Main entry point."""
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    success = run_tests_with_coverage()
    
    if success:
        print("\n" + "="*60)
        print("[DONE] Coverage analysis complete!")
        print("="*60 + "\n")
        return 0
    else:
        print("\n[ERROR] Coverage analysis failed")
        return 1

if __name__ == '__main__':
    sys.exit(main())
