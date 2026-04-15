# Comic Book Sorter - Complete Documentation

## Table of Contents
1. [Overview](#overview)
2. [Quick Start](#quick-start)
3. [Installation](#installation)
4. [Usage Guide](#usage-guide)
5. [Features](#features)
6. [Configuration](#configuration)
7. [Production Deployment](#production-deployment)
8. [Troubleshooting](#troubleshooting)
9. [Development](#development)
10. [Version History](#version-history)

---

## Overview

**Comic Book Sorter v2.0.0** - A production-ready Python CLI tool for organizing comic books, ebooks, and documents using intelligent grouping algorithms, format conversion, and metadata management.

### Key Features

✅ **Recursive Directory Scanning** - Finds files in all subdirectories automatically  
✅ **Smart Grouping** - Groups files by content similarity, not directory structure  
✅ **Flattened Organization** - Creates clean group-based directory structure  
✅ **Number Handling** - Moves chapter/issue numbers to end of filenames  
✅ **Series Directories** - Directories named by series only (no chapter numbers)  
✅ **Memory Optimized** - Aggressive caching reduces disk I/O  
✅ **Format Conversion** - PDF to CBR conversion support  
✅ **Metadata Extraction** - Reads ComicInfo.xml, PDF metadata, EPUB data  
✅ **Duplicate Detection** - MD5-based duplicate file identification  
✅ **Cross-Platform** - Windows, Linux, macOS, WSL support  

### Architecture

- **Single-File Design**: One Python file (4,500+ lines) for easy deployment
- **Auto-Install**: Automatically installs missing dependencies
- **YAML Configuration**: External config file for all settings
- **100% Test Coverage**: 119 passing tests

---

## Quick Start

### Basic Usage

```bash
# 1. Preview what will happen (safe, no changes)
python comic_sorter.py --source /comics --destination /organized --demo

# 2. Copy files (keeps originals)
python comic_sorter.py --source /comics --destination /organized --mode copy

# 3. Move files (final organization)
python comic_sorter.py --source /comics --destination /organized --mode move --prune-empty
```

### Expected Result

**Before (Nested and Disorganized)**:
```
/comics/
  ├── series_a/volume1/batman_01.cbz
  ├── series_a/volume2/batman_02.cbz
  ├── downloads/spiderman_issue_1.cbz
  └── misc/deep/nested/batman_03.cbz
```

**After (Organized and Flat)**:
```
/organized/
  ├── batman/              ← Series directory (no chapter numbers)
  │   ├── batman_0001.cbz
  │   ├── batman_0002.cbz
  │   └── batman_0003.cbz
  └── spiderman/
      └── spiderman_issue_0001.cbz
```

---

## Installation

### Requirements
- Python 3.6+ (tested on 3.8-3.14)
- No manual dependency installation needed (auto-installs)

### Download
```bash
# Clone repository or download comic_sorter.py
git clone https://github.com/yourusername/comic-sorter.git
cd comic-sorter
```

### First Run
```bash
# The script auto-installs required packages
python comic_sorter.py --help

# If auto-install fails, manual install:
pip install --user pyyaml rapidfuzz googletrans==4.0.0rc1 python-slugify tqdm pillow
```

---

## Usage Guide

### Directory Behavior

#### Recursive Scanning
- Scans source directory and **ALL subdirectories**
- No depth limit - finds files at any nesting level
- Ignores source directory structure when organizing

#### Flattened Output
- Files grouped by **content similarity**, not location
- All files in a group go to `destination/{series_name}/`
- Example: Files from `source/a/b/c/` and `source/x/y/z/` can be in the same group

#### Series Directories
- Directory names contain **series name only**
- **No chapter or issue numbers** in directory names
- All chapters of a series go in the same directory
- Example: `batman/` contains all Batman issues

#### Numeric Directories
- Pure numeric directories get `eBook_` prefix
- Example: `123` becomes `eBook_0123/`

### Command Line Options

```bash
# Required
--source, -s PATH        Source directory (recursive scan)
--destination, -d PATH   Destination directory

# Operation Modes
--mode {move,copy,rename,decrypt,convert}
--demo                   Preview changes (no actual operations)

# Grouping
--threshold N            Similarity threshold 0-100 (default: 85)
--grouping-method {simple,union_find,word_based}

# Cleanup
--prune-empty           Remove empty directories after processing
--no-prune-empty        Keep empty directories

# Advanced
--verbose, -v           Show detailed logging
--max-workers N         Parallel processing threads (default: CPU count)
--dedupe                Enable duplicate detection
--no-progress           Disable progress bars
```

### Common Workflows

#### 1. First-Time Organization
```bash
# Step 1: Preview
python comic_sorter.py -s /comics -d /organized --demo --verbose

# Step 2: Copy first (keep originals)
python comic_sorter.py -s /comics -d /organized --mode copy

# Step 3: Verify results, then move
python comic_sorter.py -s /comics -d /organized --mode move --prune-empty
```

#### 2. Re-organize Existing Collection
```bash
# Use copy mode to avoid data loss
python comic_sorter.py -s /oldcomics -d /newcomics --mode copy --threshold 90
```

#### 3. Clean Up Downloads Folder
```bash
# Move and clean up
python comic_sorter.py -s ~/Downloads -d ~/Comics --mode move --prune-empty
```

---

## Features

### 1. Smart Grouping Algorithms

Three grouping methods available:

**Simple** (Fast, basic):
- Compares files pairwise
- Groups by common prefix
- O(n²) complexity

**Union-Find** (Balanced):
- Transitive grouping
- Better for medium collections
- O(n² log n) complexity

**Word-Based** (Recommended):
- Semantic understanding
- Best accuracy
- Optimized with bucketing
- O(n² / buckets) complexity

### 2. Filename Normalization

**Automatic transformations**:
- `5 Batman` → `batman_0005`
- `Spider-Man Vol 2 #15` → `spider_man_vol_0002_0015`
- `Batman #5` → `batman_0005`
- Numbers moved to end and padded to 4 digits

**Directory naming**:
- `5_batman_chapter_10` → `batman/` (series name only)
- `123` → `eBook_0123/`
- Chapter numbers removed from directory names

### 3. Memory Optimization

**Aggressive caching**:
- 10,000 entry LRU cache (increased from 1,000)
- Pre-loads file paths in memory
- Reduces repeated disk access
- Faster processing for large collections

**Cache types**:
- Normalized filename cache
- Metadata extraction cache
- File hash cache
- Access pattern optimization

### 4. Format Conversion

**PDF to CBR**:
```bash
python comic_sorter.py -s /pdfs -d /cbr --convert-format .cbr
```

**Format deduplication**:
```bash
# Keep smallest file when multiple formats exist
python comic_sorter.py -s /comics -d /organized --resolve-format-dupes
```

### 5. Metadata Support

**Formats supported**:
- CBZ (ComicInfo.xml)
- PDF (PDF metadata)
- EPUB (OPF metadata)
- Filename parsing (fallback)

**Metadata-based grouping**:
```yaml
# In comic_sorter_config.yaml
metadata:
  grouping_mode: metadata  # Use extracted metadata
  # OR
  grouping_mode: filename  # Use filename similarity
```

### 6. Duplicate Detection

```bash
# Find and report duplicates
python comic_sorter.py -s /comics -d /organized --dedupe
```

**Detection method**:
- MD5 hash comparison
- Size-based pre-filtering
- Parallel processing
- Detailed reporting

---

## Configuration

### Configuration File: `comic_sorter_config.yaml`

#### Operation Settings
```yaml
operation:
  mode: move                    # move, copy, rename
  demo: false                   # Dry-run mode
  threshold: 85                 # Similarity 0-100
  grouping_method: word_based   # simple, union_find, word_based
```

#### File Extensions
```yaml
files:
  comic_extensions:
    - .cbz
    - .cbr
    - .cb7
    - .cbt
  ebook_extensions:
    - .epub
    - .mobi
    - .pdf
```

#### Normalization
```yaml
normalization:
  move_numbers_to_end: true     # Move chapter numbers to end
  remove_leading_numbers: true  # Remove leading numbers
  replace_special_chars: true   # Replace #, -, etc.
  collapse_underscores: true    # Multiple _ to single _
```

#### Advanced Settings
```yaml
advanced:
  prune_empty_dirs: true        # Remove empty directories
  skip_singletons: false        # Include single-file groups
  min_file_size: 0              # Minimum file size in bytes

performance:
  max_workers: 4                # Parallel threads (0 = CPU count)
  executor_type: auto           # auto, thread, process
  use_progress: true            # Show progress bars
```

#### Memory Optimization
```yaml
# Increased cache sizes for better performance
metadata:
  cache_size: 10000            # Up from 1000 (10x more memory)
```

### CLI Override

CLI arguments override config file:
```bash
python comic_sorter.py \
  --source /comics \
  --destination /organized \
  --threshold 90 \              # Overrides config
  --no-prune-empty \            # Overrides config
  --max-workers 8               # Overrides config
```

---

## Production Deployment

### System Requirements

**Minimum**:
- 1 GB RAM
- 1 CPU core
- Python 3.6+

**Recommended**:
- 4 GB RAM (for large collections)
- 4+ CPU cores (parallel processing)
- SSD storage (faster I/O)
- Python 3.8+

### Deployment Checklist

- [ ] Backup source data
- [ ] Test with `--demo` mode first
- [ ] Start with `--mode copy` (keep originals)
- [ ] Review collision warnings in logs
- [ ] Verify destination structure
- [ ] Switch to `--mode move` after validation
- [ ] Enable `--prune-empty` for cleanup
- [ ] Monitor log files for errors

### Logging

**Log locations** (auto-created):
```
destination/
  └── .logs/
      ├── comic_sorter.log       # Main log
      ├── operations.json        # Operation history
      ├── singletons.txt         # Single-file groups
      └── errors.log             # Error details
```

**Verbose logging**:
```bash
python comic_sorter.py -s /comics -d /organized --verbose
```

### Performance Tuning

**Large collections (10,000+ files)**:
```bash
# Use max workers, disable progress bars
python comic_sorter.py \
  -s /comics \
  -d /organized \
  --max-workers 8 \
  --no-progress \
  --cache-normalizations
```

**Memory-constrained systems**:
```yaml
# Reduce cache sizes in config
metadata:
  cache_size: 1000              # Down from 10000
```

**GPU Systems**:
```yaml
performance:
  executor_type: thread         # Better for GPU systems
```

---

## Troubleshooting

### Common Issues

#### 1. "No files found"
```
Cause: File extensions not matching configuration
Fix: Check config file extensions or use --verbose
```

#### 2. Name collisions
```
Cause: Multiple files with same normalized name
Behavior: Automatically renamed (file.cbz, file_1.cbz, file_2.cbz)
Action: Review collision warnings in log
```

#### 3. Empty directories created
```
Cause: Files failed to process
Behavior: Auto-removed if empty
Fix: Check log for processing errors
```

#### 4. Permission errors
```
Cause: Insufficient file system permissions
Fix: Run with appropriate permissions or use --mode copy
```

#### 5. Memory errors
```
Cause: Very large collection, insufficient RAM
Fix: Reduce cache_size in config, process in batches
```

### Debug Mode

```bash
# Maximum logging detail
python comic_sorter.py \
  -s /comics \
  -d /organized \
  --verbose \
  --demo \
  2>&1 | tee debug.log
```

### Validation

```bash
# Verify destination structure
python comic_sorter.py -s /organized -d /temp --demo

# Count files before/after
find /comics -type f | wc -l
find /organized -type f | wc -l
```

---

## Development

### Project Structure
```
comic-sorter/
├── comic_sorter.py              # Main script (single file)
├── comic_sorter_config.yaml     # Configuration
├── README.md                    # This file
├── requirements.txt             # Optional dependencies
├── tests/
│   └── test_comic_sorter.py    # 119 tests
├── examples/
│   ├── demo_recursive_flattening.py
│   └── test_number_handling.py
└── docs/
    └── COMPLETE_DOCUMENTATION.md  # This consolidated doc
```

### Running Tests

```bash
# Run all 119 tests
python tests/test_comic_sorter.py

# Run specific test class
python tests/test_comic_sorter.py TestNormalizer

# On WSL
wsl python3 tests/test_comic_sorter.py
```

### Code Organization

The single-file design uses this structure:
```python
1. Auto-install utility (lines 37-113)
2. Dependencies (lines 119-175)
3. Configuration (lines 252-531)
4. Utilities (lines 534-810)
5. Normalizer (lines 777-963)
6. Metadata (lines 1039-1641)
7. Operations (lines 2905-3774)
8. Grouping (lines 3774-4100)
9. Main app (lines 4195-4296)
10. CLI (lines 4299-4548)
```

### Contributing

1. Maintain single-file design
2. Add tests for new features
3. Update YAML config defaults
4. Keep backward compatibility
5. Update documentation

---

## Version History

### v2.0.0 (December 23, 2025) - Production Release
✅ Production-ready stability
✅ Memory optimization (10x cache increase)
✅ Series directories (no chapter numbers)
✅ eBook_ prefix for numeric directories
✅ Enhanced logging and collision tracking
✅ 119/119 tests passing
✅ Cross-platform validated
✅ Documentation consolidated

### v1.12.0 - Feature Complete
- Configuration profiles
- Operation queue system
- Statistics tracking
- History with undo support

### v1.7.0 - Metadata & Conversion
- Metadata extraction (CBZ, PDF, EPUB)
- ComicInfo.xml generation
- PDF to CBR conversion
- Smart series detection

### v1.6.0 - Format Management
- Format conversion support
- Duplicate format resolution
- Format archiving

### v1.0.0 - Initial Release
- Basic file organization
- Similarity-based grouping
- Multiple grouping algorithms
- Cross-platform support

---

## Support

### Documentation
- **Quick Start**: See "Quick Start" section above
- **Usage Examples**: See "Usage Guide" section
- **Configuration**: See "Configuration" section
- **Troubleshooting**: See "Troubleshooting" section

### Testing
```bash
# Validate installation
python comic_sorter.py --version

# Test configuration
python comic_sorter.py --source /test --destination /test2 --demo
```

### Best Practices
1. Always backup before first run
2. Use --demo mode to preview
3. Start with --mode copy
4. Review logs after processing
5. Enable --verbose for troubleshooting

---

**Version**: 2.0.0  
**Status**: Production Ready ✅  
**License**: MIT  
**Platform**: Windows, Linux, macOS, WSL  
**Python**: 3.6+ (recommended 3.8+)
