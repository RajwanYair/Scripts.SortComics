#!/usr/bin/env python3
"""
Demo script to show recursive scanning and directory flattening behavior.
Creates a nested test structure, processes it, and shows the results.
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

def create_test_structure(base_dir):
    """Create a nested directory structure with test files."""
    test_files = [
        "series_a/volume1/batman_01.cbz",
        "series_a/volume1/batman_02.cbz",
        "series_a/volume2/batman_03.cbz",
        "series_b/deep/nested/path/batman_04.cbz",
        "root_file.cbz",
        "other/spiderman_01.cbz",
        "other/subfolder/spiderman_02.cbz",
        "mixed/batman_05.cbz",
        "mixed/spiderman_03.cbz",
    ]
    
    print(f"Creating test structure in: {base_dir}")
    print()
    
    for file_path in test_files:
        full_path = base_dir / file_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(f"Test content for {file_path}")
        print(f"  Created: {file_path}")
    
    return len(test_files)

def show_directory_tree(base_dir, prefix="", max_depth=10):
    """Display directory tree structure."""
    if max_depth <= 0:
        return
    
    base_path = Path(base_dir)
    if not base_path.exists():
        print(f"  (empty or removed)")
        return
    
    try:
        items = sorted(base_path.iterdir())
    except PermissionError:
        print(f"{prefix}  (permission denied)")
        return
    
    if not items:
        print(f"{prefix}  (empty)")
        return
    
    for i, item in enumerate(items):
        is_last = i == len(items) - 1
        connector = "└─" if is_last else "├─"
        print(f"{prefix}{connector} {item.name}")
        
        if item.is_dir():
            extension = "  " if is_last else "│ "
            show_directory_tree(item, prefix + extension, max_depth - 1)

def main():
    """Run the demonstration."""
    print("=" * 80)
    print("Comic Sorter - Recursive Scanning & Flattening Demo")
    print("=" * 80)
    print()
    
    # Create temporary directories
    temp_base = Path(tempfile.mkdtemp(prefix="comic_sorter_demo_"))
    source_dir = temp_base / "source"
    dest_dir = temp_base / "destination"
    
    source_dir.mkdir()
    dest_dir.mkdir()
    
    try:
        # Create test structure
        print("STEP 1: Creating nested test structure")
        print("-" * 80)
        num_files = create_test_structure(source_dir)
        print()
        
        print("SOURCE DIRECTORY STRUCTURE (NESTED):")
        print("-" * 80)
        show_directory_tree(source_dir)
        print()
        
        # Run the comic sorter
        print("STEP 2: Running comic sorter (DEMO MODE)")
        print("-" * 80)
        print("Command: comic_sorter.py --source {source_dir} --destination {dest_dir} --demo")
        print()
        
        # Import and run
        sys.path.insert(0, str(Path(__file__).parent))
        from comic_sorter import ComicSorter, Config
        
        # Create config for demo run
        class DemoConfig:
            def __init__(self):
                self.source = source_dir
                self.destination = dest_dir
                self.config = {
                    'operation': {'mode': 'move', 'demo': True, 'threshold': 85, 'grouping_method': 'word_based'},
                    'files': {
                        'comic_extensions': ['.cbz', '.cbr'],
                        'ebook_extensions': [],
                        'document_extensions': [],
                        'archive_extensions': [],
                        'google_office_extensions': []
                    },
                    'normalization': {
                        'translate': False,
                        'remove_leading_numbers': True,
                        'move_numbers_to_end': True,
                        'replace_special_chars': True,
                        'collapse_underscores': True,
                        'unwanted_prefixes': [],
                        'unwanted_postfixes': []
                    },
                    'advanced': {
                        'prune_empty_dirs': True,
                        'skip_singletons': False,
                        'min_file_size': 0
                    },
                    'performance': {
                        'max_workers': 4,
                        'executor_type': 'thread',
                        'use_progress': False
                    },
                    'scanner': {
                        'extensions': ['.cbz', '.cbr']
                    }
                }
            
            def get(self, section, key):
                return self.config.get(section, {}).get(key)
            
            def get_all_extensions(self):
                return {'.cbz', '.cbr'}
        
        config = DemoConfig()
        sorter = ComicSorter(config)
        
        print("Scanning source directory recursively...")
        files = sorter.scanner.scan(source_dir)
        print(f"Found {len(files)} files in total")
        
        print()
        print("Files found (from various subdirectory depths):")
        for file_path in sorted(files):
            rel_path = file_path.relative_to(source_dir)
            depth = len(rel_path.parents) - 1
            print(f"  Depth {depth}: {rel_path}")
        
        print()
        print("EXPECTED RESULT (after actual run):")
        print("-" * 80)
        print("destination/")
        print("  ├─ batman/              ← All Batman files grouped together")
        print("  │  ├─ batman_0001.cbz   ← From series_a/volume1/")
        print("  │  ├─ batman_0002.cbz   ← From series_a/volume1/")
        print("  │  ├─ batman_0003.cbz   ← From series_a/volume2/")
        print("  │  ├─ batman_0004.cbz   ← From series_b/deep/nested/path/")
        print("  │  └─ batman_0005.cbz   ← From mixed/")
        print("  └─ spiderman/           ← All Spider-Man files grouped")
        print("     ├─ spiderman_0001.cbz ← From other/")
        print("     ├─ spiderman_0002.cbz ← From other/subfolder/")
        print("     └─ spiderman_0003.cbz ← From mixed/")
        print()
        print("KEY OBSERVATIONS:")
        print("  ✓ Source subdirectory structure is IGNORED")
        print("  ✓ Files are GROUPED by content similarity (batman, spiderman)")
        print("  ✓ All subdirectories are FLATTENED into group directories")
        print("  ✓ Numbers are moved to end and padded (batman_01 → batman_0001)")
        print()
        
        # Show actual demo output
        print("DEMO MODE OUTPUT:")
        print("-" * 80)
        sorter.grouper = sorter.grouper.__class__(config, sorter.normalizer)
        groups = sorter.grouper.group_files(files)
        
        from comic_sorter import FileOperator, LoggerSetup
        log_setup = LoggerSetup(config, dest_dir)
        operator = FileOperator(config, sorter.normalizer, log_setup)
        
        for group in groups:
            normalized_names = [sorter.normalizer.normalize_filename(f.stem) for f in group]
            group_label = sorter.grouper.get_group_label(group, normalized_names)
            print(f"\nGroup: {group_label}")
            for file_path in sorted(group):
                rel_path = file_path.relative_to(source_dir)
                normalized = sorter.normalizer.normalize_filename(file_path.stem) + file_path.suffix
                print(f"  {rel_path} → {group_label}/{normalized}")
        
        print()
        print("=" * 80)
        print("DEMONSTRATION COMPLETE")
        print("=" * 80)
        print()
        print("To run this for real (with actual file operations):")
        print(f"  python comic_sorter.py --source {source_dir} --destination {dest_dir}")
        print()
        print("To see verbose output:")
        print(f"  python comic_sorter.py --source {source_dir} --destination {dest_dir} --verbose")
        print()
        
    finally:
        # Cleanup
        print(f"Cleaning up temporary directory: {temp_base}")
        shutil.rmtree(temp_base, ignore_errors=True)
        print("Done!")

if __name__ == '__main__':
    main()
