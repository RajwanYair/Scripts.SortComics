# Comic Book Sorter - Complete Documentation
**Version**: 1.6.0  
**Last Updated**: November 25, 2025  
**Status**: Production Ready with Format Conversion

---

## Table of Contents
1. [Quick Start](#quick-start)
2. [Features](#features)
3. [Installation](#installation)
4. [Usage Examples](#usage-examples)
5. [Configuration](#configuration)
6. [CLI Reference](#cli-reference)
7. [Version History](#version-history)
8. [Technical Specification](#technical-specification)
9. [Troubleshooting](#troubleshooting)

---

## Quick Start

### Windows
```cmd
# Run without "python" prefix
comic_sorter -s ./comics -d ./organized

# Or use full command
python comic_sorter.py --source ./comics --destination ./organized
```

### Linux/macOS
```bash
# Make executable (first time only)
chmod +x comic_sorter.py

# Run
./comic_sorter.py -s ./comics -d ./organized
```

**That's it!** Dependencies install automatically on first run.

---

## Features

### Core Capabilities
- **Zero Setup**: Auto-installs all dependencies
- **Smart Grouping**: Three algorithms (Simple, Union-Find, Word-Based)
- **Format Conversion**: Convert CBR→PDF, EPUB→PDF, and more (v1.6.0)
- **Size Optimization**: Keep smallest file when multiple formats exist (v1.6.0)
- **High Performance**: Multi-core processing with GPU detection
- **Progress Tracking**: Real-time progress bars and statistics
- **Duplicate Detection**: MD5-based with size filtering
- **Cross-Platform**: Windows, Linux, macOS

### Advanced Features
- **Executable Launchers**: Run without "python" prefix (Windows .bat/.cmd)
- **Dynamic Help**: Shows actual YAML defaults
- **Number Normalization**: Auto-reorder numbers with 4-digit padding
- **Performance Caching**: 30-50% faster with normalization cache
- **Checkpoint Support**: Resume interrupted operations
- **Flexible Operations**: Move, copy, rename, decrypt, convert
- **Custom Normalization**: Remove prefixes, postfixes, special chars

---

## Installation

### Zero Setup (Recommended)
```bash
# Just download and run - packages install automatically!
comic_sorter --version
```

### Manual Installation (Optional)
```bash
pip install pyyaml tqdm rapidfuzz python-slugify img2pdf
```

### External Tools (Optional for advanced features)
- **unrar**: For CBR extraction (format conversion)
- **Calibre**: For EPUB to PDF conversion (`ebook-convert` command)
- **ExifTool**: For metadata extraction
- **qpdf**: For PDF decryption

---

## Usage Examples

### Basic Organization
```bash
# Organize comics into groups
comic_sorter -s ./comics -d ./organized

# With short options
comic_sorter -s C:\Comics -d D:\Organized -v
```

### Format Conversion
```bash
# Convert all CBR files to PDF
comic_sorter -s ./comics -d ./organized -F .pdf

# Keep smallest file when multiple formats exist
comic_sorter -s ./comics -d ./organized -R
```

### Preview Changes
```bash
# Demo mode (no actual changes)
comic_sorter -s ./comics -d ./organized --demo
```

### Advanced Options
```bash
# Copy with duplicate detection and verbose output
comic_sorter -s ./comics -d ./organized -m copy -D -v

# Custom threshold and grouping method
comic_sorter -s ./comics -d ./organized -t 90 -g word_based

# Enable checkpoints for large operations
comic_sorter -s ./comics -d ./organized -C
```

---

## Configuration

### YAML Configuration File
**File**: `comic_sorter_config.yaml`

```yaml
# Operation Settings
operation:
  mode: move
  demo: false
  threshold: 85
  grouping_method: word_based

# File Settings
files:
  comic_extensions:
    - .cbz
    - .cbr
    - .cb7
    - .cbt
    - .cba
  ebook_extensions:
    - .epub
    - .mobi
    - .azw
    - .kfx

# Normalization Settings
normalization:
  translate: false
  move_numbers_to_end: true
  remove_leading_numbers: true
  replace_special_chars: true
  collapse_underscores: true
  
  unwanted_prefixes:
  
  unwanted_postfixes:
    - _epub
    - _pdf

# Performance Settings
performance:
  max_workers: 0  # auto-detect
  executor_type: auto
  cache_normalizations: true
  batch_size: 100

# Advanced Settings
advanced:
  min_file_size: 0
  prune_empty_dirs: true
  skip_singletons: true
  use_checkpoints: false
  show_progress: true
```

**Note**: All CLI arguments override YAML settings.

---

## CLI Reference

### Required Arguments
| Short | Long | Description |
|-------|------|-------------|
| `-s` | `--source DIR` | Source directory containing files |
| `-d` | `--destination DIR` | Destination for organized files |

### Operation Mode Options
| Short | Long | Description | Default |
|-------|------|-------------|---------|
| `-c` | `--config FILE` | YAML configuration file | None |
| `-m` | `--mode MODE` | Operation: move/copy/rename/decrypt/convert | move |
| | `--demo` | Dry-run mode (no changes) | off |
| `-t` | `--threshold N` | Similarity threshold (0-100) | 85 |
| `-g` | `--grouping-method` | Algorithm: simple/union_find/word_based | word_based |
| `-v` | `--verbose` | Verbose output | off |

### File Processing Options
| Short | Long | Description | Default |
|-------|------|-------------|---------|
| `-M` | `--min-size BYTES` | Minimum file size to process | 0 |
| `-D` | `--dedupe` | Enable duplicate detection | off |
| `-P` | `--no-progress` | Disable progress bars | off |
| `-C` | `--use-checkpoints` | Enable checkpoint/resume support | off |

### Format Conversion (v1.6.0)
| Short | Long | Description | Default |
|-------|------|-------------|---------|
| `-F` | `--convert-format EXT` | Convert files to target format | None |
| `-R` | `--resolve-format-dupes` | Keep smallest file when multiple formats exist | off |
| | `--format-archive-dir DIR` | Subdir for archived duplicate formats | _format_archives |

### Performance Options
| Short | Long | Description | Default |
|-------|------|-------------|---------|
| | `--max-workers N` | Number of parallel workers | auto |
| | `--executor-type TYPE` | Executor: auto/process/thread | auto |
| | `--cache-normalizations` | Enable normalization caching | on |
| | `--no-cache` | Disable normalization caching | off |

### Version
| Short | Long | Description |
|-------|------|-------------|
| `-V` | `--version` | Show version and exit |

---

## Version History

### v1.6.0 (November 25, 2025) - Current
**New Features**:
- Format conversion: CBR→PDF, CBZ→PDF, EPUB→PDF
- Size-based duplicate resolution: keep smallest file
- Format archive directory for replaced duplicates
- All CLI arguments now have short options (e.g., `-v`, `-s`, `-d`)
- Unit test suite (`test_comic_sorter.py`)
- Consolidated documentation

**Format Conversion Examples**:
- `batman.cbr` + `batman.pdf` (50MB) → Keep `batman.pdf` (20MB), archive `batman.cbr`
- `comic.cbz` → Convert to `comic.pdf`

### v1.5.0 (November 25, 2025)
**New Features**:
- Number reordering: Extract numbers, move to end, pad to 4 digits
- Examples: `Batman 5` → `batman_0005`, `Vol 2 #15` → `vol_0002_0015`

### v1.4.0 (November 2025)
**New Features**:
- Windows executable launchers (.bat/.cmd)
- Dynamic help text showing YAML defaults
- Single source of truth for configuration

### v1.3.0 (2024)
**New Features**:
- Complete CLI override (30+ arguments)
- Production-ready project structure
- Translation control

### v1.2.0 (2024)
**New Features**:
- Auto-install missing dependencies
- Zero-setup user experience

### v1.1.0 (2024)
**New Features**:
- Progress bars, caching, statistics
- Checkpoint/resume support
- GPU detection and executor selection
- MD5 duplicate detection

### v1.0.0 (2024)
**Initial Release**:
- Consolidated 30+ legacy scripts
- Three grouping algorithms
- YAML configuration
- Cross-platform support

---

## Technical Specification

### Supported File Formats (33 total)

**Comic Books (5)**:
- .cbz, .cbr, .cb7, .cbt, .cba

**Ebooks (8)**:
- .epub, .mobi, .azw, .kfx, .fb2, .lit, .ibooks, .txt

**Documents (11)**:
- .pdf, .docx, .doc, .xlsx, .xls, .pptx, .ppt, .odt, .ods, .odp, .rtf

**Google Office (3)**:
- .gdoc, .gsheet, .gslides

**Archives (3)**:
- .zip, .rar, .7z

### Grouping Algorithms

**1. Simple Similarity**
- Direct pairwise comparison
- O(n²) complexity
- Fastest, less accurate

**2. Union-Find**
- Disjoint set algorithm
- O(n²) comparisons with efficient merging
- Balanced performance

**3. Word-Based (Recommended)**
- Semantic word extraction
- Bucketing by first token
- Most accurate, O(n*k) complexity

### Normalization Pipeline

1. **Translation** (optional): Non-English text → English
2. **Number Reordering**: Extract numbers, move to end, pad to 4 digits
3. **Slugification**: Convert to URL-friendly format
4. **Character Replacement**: Special chars → underscores
5. **Underscore Collapse**: Multiple underscores → single
6. **Affix Removal**: Remove unwanted prefixes/postfixes
7. **Trim**: Remove leading/trailing underscores

### Format Conversion Support

| Source | Target | Method |
|--------|--------|--------|
| .cbr | .pdf | Extract images → img2pdf |
| .cbz | .pdf | Extract images → img2pdf |
| .epub | .pdf | Calibre ebook-convert |
| .mobi | .pdf | Calibre ebook-convert |

### Dependencies

**Required (Auto-installed)**:
- pyyaml, tqdm, rapidfuzz, python-slugify

**Optional (Auto-installed when needed)**:
- googletrans (translation)
- img2pdf (comic conversion)

**External Tools (Optional)**:
- unrar (CBR extraction)
- ebook-convert (Calibre, EPUB conversion)
- ExifTool (metadata extraction)

---

## Troubleshooting

### Common Issues

**1. "python is not recognized"**
```bash
# Install Python 3.6+ and add to PATH, or use full path:
C:\Python39\python.exe comic_sorter.py --help
```

**2. Help shows wrong defaults**
```bash
# Check comic_sorter_config.yaml - help always shows YAML values
```

**3. Missing dependencies**
```bash
# Script auto-installs packages. If it fails, manually run:
pip install pyyaml tqdm rapidfuzz python-slugify img2pdf
```

**4. Format conversion fails**
```bash
# Install external tools:
# Windows: choco install unrar calibre
# Linux: sudo apt install unrar calibre
# macOS: brew install unrar calibre
```

**5. Out of memory**
```bash
# Reduce parallel workers:
comic_sorter -s ./comics -d ./organized --max-workers 2
```

### Performance Tips

1. **Enable caching**: `--cache-normalizations` (default: on)
2. **Use word-based grouping**: `-g word_based` (default)
3. **Disable progress bars** for large sets: `-P`
4. **Use checkpoints** for huge collections: `-C`
5. **Adjust threshold** if too many/few groups: `-t 90` or `-t 75`

### Testing

```bash
# Run unit tests
python test_comic_sorter.py

# Test with demo mode first
comic_sorter -s ./test_comics -d ./test_output --demo -v
```

---

## Project Structure

```
comic_sorter/
├── comic_sorter.py              # Main script (1500+ lines)
├── comic_sorter.bat             # Windows batch launcher
├── comic_sorter.cmd             # Windows CMD launcher
├── comic_sorter_config.yaml     # Configuration file
├── test_comic_sorter.py         # Unit tests (NEW in v1.6.0)
├── README.md                    # Quick start guide
├── DOCUMENTATION.md             # This file (consolidated docs)
├── CHANGELOG.md                 # Version history
├── requirements.txt             # Python dependencies
│
├── docs/                        # Legacy documentation (archived)
│   └── ... (historical files)
│
└── archive/                     # Legacy scripts (30 files)
    └── ... (old versions)
```

---

## Summary

Comic Book Sorter v1.6.0 is a mature, feature-rich utility for organizing large collections with intelligent grouping, format conversion, and optimization.

**Key Strengths**:
- Single Python file (easy to distribute)
- Zero setup (auto-install dependencies)
- Cross-platform (Windows, Linux, macOS)
- Format conversion (CBR→PDF, etc.)
- Size optimization (keep smallest files)
- High performance (multi-core, GPU detection)
- Comprehensive testing (unit test suite)

**Best For**:
- Comic book collectors
- Ebook library management
- Document archive organization
- Batch file processing

**Latest Enhancements (v1.6.0)**:
- Format conversion between comic/ebook formats
- Automatic size-based duplicate resolution
- Short options for all CLI arguments
- Unit test suite for quality assurance
- Consolidated documentation

---

**Support**: See troubleshooting section or run with `--demo -v` for detailed output  
**License**: MIT  
**Python**: 3.6+  
**Platforms**: Windows, Linux, macOS
