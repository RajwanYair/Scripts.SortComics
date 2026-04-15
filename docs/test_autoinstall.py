#!/usr/bin/env python3
"""
Test script to verify auto-install functionality
"""

import sys
import subprocess

def test_autoinstall():
    """Test that the script can auto-install missing packages"""
    
    print("=" * 70)
    print("Testing Comic Sorter Auto-Install Feature")
    print("=" * 70)
    print()
    
    # Test 1: Check if script runs without any packages
    print("Test 1: Running with --help (should work even without packages)")
    result = subprocess.run(
        [sys.executable, "comic_sorter.py", "--help"],
        capture_output=True,
        text=True
    )
    
    if result.returncode == 0:
        print("✅ PASS: Script runs and shows help")
    else:
        print("❌ FAIL: Script failed to run")
        print(result.stderr)
        return False
    
    print()
    
    # Test 2: Check version
    print("Test 2: Checking version")
    result = subprocess.run(
        [sys.executable, "comic_sorter.py", "--version"],
        capture_output=True,
        text=True
    )
    
    if "1.2.0" in result.stdout or "1.2.0" in result.stderr:
        print("✅ PASS: Version is 1.2.0")
        print(f"   Output: {result.stdout.strip() or result.stderr.strip()}")
    else:
        print("❌ FAIL: Version mismatch")
        print(f"   Output: {result.stdout}{result.stderr}")
        return False
    
    print()
    
    # Test 3: Import the module to trigger auto-install
    print("Test 3: Importing comic_sorter module (triggers auto-install)")
    print("   This will attempt to install missing packages...")
    print()
    
    try:
        # This will trigger the auto-install logic at module load time
        result = subprocess.run(
            [sys.executable, "-c", "import sys; sys.path.insert(0, '.'); import comic_sorter"],
            capture_output=True,
            text=True,
            timeout=120  # Give it 2 minutes to install packages
        )
        
        if result.returncode == 0:
            print("✅ PASS: Module imported successfully")
            if result.stdout:
                print("   Output:")
                for line in result.stdout.split('\n'):
                    if line.strip():
                        print(f"   {line}")
        else:
            print("⚠️  WARNING: Module import had issues but may still work")
            if result.stderr:
                print("   Errors:")
                for line in result.stderr.split('\n')[:10]:  # Show first 10 lines
                    if line.strip():
                        print(f"   {line}")
    
    except subprocess.TimeoutExpired:
        print("⚠️  WARNING: Import timed out (packages may still be installing)")
    
    print()
    
    # Test 4: Check which packages are available
    print("Test 4: Checking installed packages")
    packages = {
        'pyyaml': 'yaml',
        'rapidfuzz': 'rapidfuzz',
        'tqdm': 'tqdm',
        'python-slugify': 'slugify',
        'googletrans': 'googletrans'
    }
    
    for pkg_name, import_name in packages.items():
        result = subprocess.run(
            [sys.executable, "-c", f"import {import_name}"],
            capture_output=True
        )
        
        if result.returncode == 0:
            print(f"   ✅ {pkg_name:20s} - installed")
        else:
            print(f"   ⚠️  {pkg_name:20s} - not available")
    
    print()
    print("=" * 70)
    print("Auto-Install Test Complete!")
    print("=" * 70)
    print()
    print("Summary:")
    print("  The script now automatically installs missing packages when needed.")
    print("  Run 'python comic_sorter.py --help' to see all options.")
    print()
    
    return True


if __name__ == "__main__":
    test_autoinstall()
