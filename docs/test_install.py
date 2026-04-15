#!/usr/bin/env python3
"""
Comic Book Sorter - Installation Test
======================================

Run this script to verify that the comic sorter is properly installed
and all dependencies are available.
"""

import sys
import importlib

def test_import(module_name, package_name=None, required=True):
    """Test if a module can be imported."""
    display_name = package_name or module_name
    try:
        importlib.import_module(module_name)
        print(f"✓ {display_name:20} - Available")
        return True
    except ImportError:
        if required:
            print(f"✗ {display_name:20} - MISSING (required)")
        else:
            print(f"○ {display_name:20} - Not installed (optional)")
        return False

def test_external_tool(command, tool_name):
    """Test if an external tool is available."""
    import subprocess
    try:
        subprocess.run([command, '--version'], 
                      stdout=subprocess.DEVNULL, 
                      stderr=subprocess.DEVNULL, 
                      timeout=5)
        print(f"✓ {tool_name:20} - Available")
        return True
    except:
        print(f"○ {tool_name:20} - Not found (optional)")
        return False

def main():
    """Run installation tests."""
    print("=" * 60)
    print("Comic Book Sorter - Installation Test")
    print("=" * 60)
    print()
    
    print("Python Version:")
    print(f"  {sys.version}")
    print()
    
    print("Required Dependencies:")
    print("-" * 60)
    all_required = True
    all_required &= test_import('yaml', 'PyYAML', required=True)
    print()
    
    print("Optional Python Packages:")
    print("-" * 60)
    test_import('rapidfuzz', required=False)
    test_import('googletrans', required=False)
    test_import('slugify', 'python-slugify', required=False)
    test_import('msoffcrypto', 'msoffcrypto-tool', required=False)
    print()
    
    print("Optional External Tools:")
    print("-" * 60)
    test_external_tool('qpdf', 'qpdf')
    test_external_tool('7z', '7-Zip')
    test_external_tool('exiftool', 'ExifTool')
    test_external_tool('soffice', 'LibreOffice')
    print()
    
    print("=" * 60)
    if all_required:
        print("✓ All required dependencies are installed!")
        print("  You can now run: python comic_sorter.py --help")
    else:
        print("✗ Missing required dependencies!")
        print("  Install with: pip install -r requirements.txt")
    print("=" * 60)

if __name__ == '__main__':
    main()
