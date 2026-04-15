#!/usr/bin/env python3
"""
Test script to demonstrate number handling in filenames and directories.
Shows before/after behavior of moving numbers to end.
"""

import sys
from pathlib import Path
from comic_sorter import Config, Normalizer

def test_number_handling():
    """Test the number handling in filenames and directory names."""
    
    # Load config
    config_path = Path(__file__).parent / 'comic_sorter_config.yaml'
    config = Config(str(config_path))
    
    # Create normalizer
    normalizer = Normalizer(config)
    
    print("=" * 80)
    print("Number Handling Test - Filenames and Directories")
    print("=" * 80)
    print()
    
    # Test filenames
    test_filenames = [
        "5 Batman",
        "10 Spider-Man",
        "001 Wolverine Origins",
        "25 X-Men Days of Future Past",
        "Batman 5",
        "Spider-Man Vol 2 #15",
        "100 Avengers Annual",
        "2024 Marvel Knights",
        "05_Detective_Comics",
    ]
    
    print("FILENAME NORMALIZATION:")
    print("-" * 80)
    for filename in test_filenames:
        normalized = normalizer.normalize_filename(filename)
        print(f"  {filename:40s} → {normalized}")
    
    print()
    print("DIRECTORY NAME SANITIZATION:")
    print("-" * 80)
    
    # Test directory names
    test_dirnames = [
        "5_batman",
        "10_spider_man",
        "001_wolverine_origins",
        "25_x_men_days_of_future_past",
        "batman_0005",
        "spider_man_vol_0002_0015",
        "100_avengers_annual",
        "2024_marvel_knights",
        "05_detective_comics",
        "123",  # Pure numeric
        "456_abc",  # Number prefix
        "abc_789",  # Number suffix (should stay)
    ]
    
    for dirname in test_dirnames:
        sanitized = normalizer.sanitize_dir_name(dirname)
        print(f"  {dirname:40s} → {sanitized}")
    
    print()
    print("=" * 80)
    print("KEY BEHAVIORS:")
    print("=" * 80)
    print("✓ Numbers at the start of filenames → moved to end and padded to 4 digits")
    print("✓ Numbers at the start of directories → moved to end and padded")
    print("✓ Pure numeric directories → prefixed with 'Series_'")
    print("✓ Numbers already at the end → left in place")
    print("✓ Multiple numbers → all moved to end in order")
    print()

if __name__ == '__main__':
    test_number_handling()
