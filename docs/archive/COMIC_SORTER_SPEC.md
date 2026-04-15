# Comic Book Sorter - Specification Document

**Version**: 1.5.0  
**Last Updated**: November 25, 2025  
**Status**: Production Ready

## Project Overview

A cross-platform (Windows/Unix) Python utility for organizing collections of comic books, ebooks, and document files by automatically grouping similar files and moving them into organized directory structures.

### Key Features

- **Zero Setup**: Auto-installs missing dependencies on first run
- **Smart Grouping**: Three algorithms (Simple, Union-Find, Word-Based)
- **High Performance**: Multi-core processing with GPU detection
- **Cross-Platform**: Windows, Linux, macOS support
- **Flexible Configuration**: YAML config with complete CLI override
- **Executable Launchers**: Run without "python" prefix (Windows .bat/.cmd)
- **Dynamic Help**: Shows actual YAML defaults in --help output
- **Number Normalization**: Automatically moves numbers to end with 4-digit padding

---

## Supported File Types

### Comic Book Formats

- `.cbz` - Comic Book Archive (ZIP)
- `.cbr` - Comic Book Archive (RAR)
- `.cb7` - Comic Book Archive (7-Zip)
- `.cbt` - Comic Book Archive (TAR)
- `.cba` - Comic Book Archive (ACE)

### Ebook Formats

- `.epub` - EPUB ebook format
- `.mobi` - Mobipocket ebook
- `.azw` - Amazon Kindle format
- `.kfx` - Kindle Format 10
- `.fb2` - FictionBook 2.0
- `.lit` - Microsoft Literature
- `.ibooks` - Apple iBooks
- `.txt` - Plain text files

### Document Formats

- `.pdf` - Adobe PDF
- `.docx`, `.doc` - Microsoft Word
- `.xlsx`, `.xls` - Microsoft Excel
- `.pptx`, `.ppt` - Microsoft PowerPoint
- `.odt`, `.ods`, `.odp` - OpenDocument formats
- `.rtf` - Rich Text Format

### Google Office Formats

- `.gdoc` - Google Docs
- `.gsheet` - Google Sheets
- `.gslides` - Google Slides

### Archive Formats

- `.zip` - ZIP archive
- `.rar` - RAR archive
- `.7z` - 7-Zip archive

---

## Core Functionality

### 2.1 File Discovery

- **Recursive Scanning**: Walk through source directory and all subdirectories
- **Extension Filtering**: Only process files matching supported extensions
- **Path Collection**: Build complete file inventory with absolute paths

### 2.2 Normalization Features

#### Filename Normalization

1. **Translation**: Optional translation of non-English text to English (disabled by default)
2. **Number Reordering** (NEW in v1.5.0): Extract numbers from anywhere in filename, move to end, pad to 4 digits
   - Example: `"Batman 5.cbz"` → `"batman_0005.cbz"`
   - Example: `"Spider-Man Vol 2 #15.cbr"` → `"spider_man_vol_0002_0015.cbr"`
   - Example: `"Wolverine Origins 1 Variant 1.cbz"` → `"wolverine_origins_variant_0001_0001.cbz"`
   - Controlled by `move_numbers_to_end` config option (enabled by default)
3. **Leading Number Removal**: Strip leading digits from filenames (alternative to number reordering)
4. **Special Character Handling**: Replace special chars (`~`, `-`, spaces) with underscores
5. **Underscore Collapse**: Replace multiple consecutive underscores with single underscore
6. **Trim**: Remove leading/trailing underscores
7. **Slugify Support**: Use python-slugify if available for better normalization

#### Directory Name Sanitization

- Remove invalid filesystem characters: `\ / : * ? " < > |`
- Default to "Unsorted" or "Ungrouped" if name becomes empty
- Ensure names are valid on both Windows and Unix

### 2.3 Grouping Methods

#### Simple Similarity Method

- Compares all file pairs and joins groups if similarity exceeds threshold
- More sophisticated than simple grouping
- **Pros**: Better group detection
- **Cons**: O(n²) complexity

#### Union-Find Method

- Implements union-find (disjoint set) algorithm
- Compares all file pairs and joins groups if similarity exceeds threshold
- More sophisticated than simple grouping
- **Pros**: Better group detection, efficient merging
- **Cons**: O(n²) complexity for comparisons

#### Word-Based Method (Recommended)
#### Word-Based Method (Recommended)

- Normalizes filenames to extract meaningful words
- Groups files by common word intersection
- Uses bucketing by first token to reduce comparisons
- Removes unwanted prefixes: `"arhp_club_"`, `"chapter_"`
- Removes unwanted postfixes: `"_epub"`, `"_pdf"`, `"_cbr"`, `"_cbz"`
- **Pros**: Most accurate, semantic understanding
- **Cons**: More complex

---

## Operation Modes

### 3.1 Move Mode (Default)

- Physically move files from source to destination
- Create target directories as needed
- Preserve file integrity
- Attempt to remove password protection from files
- Support for PDFs (via qpdf)
- Support for Office files (via msoffcrypto-tool)
- Support for archives (via 7z)
- Create `_decrypted` versions of files
- Requires user to provide password via `--password` flag

### 3.2 Demo/Dry-Run Mode

- Simulate all operations without making file system changes
- Print what would happen
- Can be combined with any other mode: `--demo --mode move`
- Essential for testing before actual execution

---

## Advanced Features

### 4.1 Executable Launchers (v1.4.0)

**Windows Batch Files**:

- `comic_sorter.bat` - Batch file launcher
- `comic_sorter.cmd` - CMD file launcher
- Run without typing "python" prefix: `comic_sorter --help`
- Automatically finds and executes comic_sorter.py

**Linux/macOS**:

- Use shebang: `#!/usr/bin/env python3`
- Make executable: `chmod +x comic_sorter.py`
- Run directly: `./comic_sorter.py --help`

### 4.2 Dynamic Help Text (v1.4.0)

- `--help` displays actual default values from YAML configuration
- Shows which YAML file is being used
- No more guessing or checking documentation
- Example: `"Similarity threshold 0-100 (default: 85)"` where 85 comes from YAML

### 4.3 YAML-Driven Configuration (v1.4.0)

- Single source of truth: `comic_sorter_config.yaml`
- All default values loaded at runtime
- No hardcoded defaults in Python code
- `load_default_config()` function reads YAML at startup
- Complete CLI override capability (30+ arguments)

### 4.4 Parallel Processing

- **ProcessPoolExecutor**: Used on CPU-only systems for heavy computation
- **ThreadPoolExecutor**: Used when GPU detected (better for I/O-bound tasks)
- **Configurable Workers**: `--max-workers` option to control parallelism
- **Auto-Detection**: Automatically selects optimal executor based on system

### 4.5 GPU Detection

- **NVIDIA**: Detect via `nvidia-smi -L`
- **AMD**: Detect via `rocm-smi` or `lspci`
- **Intel**: Detect via `wmic` (Windows) or `lspci` (Unix)
- **Performance Benefits**: Print information about RapidFuzz speedup when GPU detected
- **Executor Selection**: Influence choice of ThreadPool vs ProcessPool

### 4.6 Metadata Extraction

- **ExifTool Integration**: Extract metadata from files
- **Extension Renaming**: Use metadata to correct file extensions (`--ext-rename`)
- **Group Naming**: Use metadata (e.g., "Title" field) for intelligent group names
- **Logging**: Track extension changes in dedicated log file

### 4.7 Singleton Group Handling

- **Skip Single-File Groups**: Don't create directories for lone files
- **Logging**: Record skipped singletons in `single_file_groups.log`
- **Configurable**: Option to process or skip singletons

### 4.8 Empty Directory Cleanup

- **Post-Processing**: After moving files, scan source for empty directories
- **Optional**: `--prune-empty` flag to enable
- **Recursive**: Remove nested empty directories bottom-up

### 4.9 Performance Caching (v1.1.0)

- **Normalization Cache**: Cache normalized filename transformations (30-50% speedup)
- **MD5 Cache**: Avoid recomputing file hashes
- **Configurable**: `--cache-normalizations` / `--no-cache` flags

### 4.10 Progress Tracking (v1.1.0)

- **Progress Bars**: Real-time progress using tqdm library
- **Statistics**: Track processed files, groups, time elapsed
- **Configurable**: `--no-progress` to disable

### 4.11 Checkpoint/Resume Support (v1.1.0)

- **Save Progress**: Checkpoint system for interrupted operations
- **Resume**: Continue from last checkpoint
- **Configurable**: `--use-checkpoints` flag

### 4.12 Duplicate Detection (v1.1.0)

- **MD5-Based**: Compute MD5 hash for duplicate detection
- **Size Filtering**: Only compare files with matching sizes
- **Logging**: Record duplicates in `duplicates.log`
- **Configurable**: `--dedupe` flag

### 4.13 Auto-Install Dependencies (v1.2.0)

- **Zero Setup**: Automatically installs missing pip packages
- **Packages**: pyyaml, tqdm, rapidfuzz, python-slugify, googletrans
- **First Run**: User prompted to allow installation
- **pip Integration**: Uses subprocess to call pip install
- **Recursive**: Remove nested empty directories bottom-up

---

## Configuration Options

### 5.1 Required Arguments

- `--source <path>` / `-s`: Source directory containing files to organize
- `--destination <path>` / `-d`: Destination directory for organized files

### 5.2 Operation Mode Options

- `--mode {move,copy,rename,decrypt,convert}` / `-m`: Operation mode (default: move)
- `--demo`: Enable dry-run mode (no actual changes)
- `--threshold <0-100>` / `-t`: Similarity threshold for grouping (default: 85)
- `--grouping-method {simple,union_find,word_based}` / `-g`: Algorithm (default: word_based)

### 5.3 File Processing Options

- `--min-size <bytes>`: Minimum file size to process (default: 0)
- `--dedupe`: Enable duplicate detection
- `--ext-rename`: Enable metadata-based extension renaming

### 5.4 Normalization Options

- `--translate`: Enable translation of non-English text (default: off)
- `--no-translate`: Disable translation
- `--move-numbers-to-end`: Move numbers to end and pad to 4 digits (v1.5.0, default: on)
- `--no-move-numbers`: Keep numbers in original position
- `--no-remove-leading-numbers`: Don't remove leading numbers
- `--no-replace-special-chars`: Don't replace special characters
- `--no-collapse-underscores`: Don't collapse multiple underscores

### 5.5 Performance Options

- `--max-workers <N>`: Number of parallel workers (default: auto)
- `--executor-type {auto,process,thread}`: Executor type (default: auto)
- `--cache-normalizations`: Enable normalization caching (default: on)
- `--no-cache`: Disable normalization caching
- `--no-progress`: Disable progress bars
- `--use-checkpoints`: Enable checkpoint/resume support

### 5.6 Advanced Options

- `--config <file>` / `-c`: YAML configuration file
- `--password <string>`: Password for decryption operations
- `--prune-empty`: Remove empty directories after processing
- `--no-prune-empty`: Keep empty directories
- `--include-singletons`: Include single-file groups
- `--verbose` / `-v`: Enable detailed logging
- `--version`: Show version and exit

### 5.7 YAML Configuration File

All options can be configured in `comic_sorter_config.yaml`:

```yaml
operation:
  mode: move
  demo: false
  threshold: 85
  grouping_method: word_based

normalization:
  translate: false
  move_numbers_to_end: true
  remove_leading_numbers: true
  replace_special_chars: true
  collapse_underscores: true

performance:
  max_workers: 0  # auto
  executor_type: auto
  cache_normalizations: true
  batch_size: 100

advanced:
  min_file_size: 0
  prune_empty_dirs: true
  skip_singletons: true
  use_checkpoints: false
  show_progress: true
```

**Note**: CLI arguments always override YAML configuration settings.

## Logging System

### 6.1 Log Files (stored in destination directory)

- **run.log**: Main execution log with all operations
- **single_file_groups.log**: Track skipped singleton groups
- **ext_rename.log**: Track extension changes from metadata
- **duplicates.log**: Track detected duplicate files

### 6.2 Log Rotation

- Existing logs are renamed with numeric suffixes: `.1`, `.2`, `.3`, etc.
- Most recent log always uses base name without suffix
- Prevents log file bloat
- Preserves history for troubleshooting

### 6.3 Progress Updates

- Print minimal progress during execution: "Processed group X/Y"
- Keep user informed without cluttering output
- Display summary at end: groups processed, files moved, time elapsed

---

## External Dependencies

### 7.1 Required (Python Standard Library)

- `os`, `sys`, `shutil`, `argparse`, `re`, `hashlib`, `subprocess`, `pathlib`, `platform`
- `concurrent.futures` (ProcessPoolExecutor, ThreadPoolExecutor)

### 7.2 Optional Python Packages

- **rapidfuzz**: Fast fuzzy string matching (much faster than difflib)
  - Install: `pip install rapidfuzz`
  - Fallback: Uses difflib if not available
- **googletrans==4.0.0-rc1**: Translate non-English text
  - Install: `pip install googletrans==4.0.0-rc1`
  - Fallback: Skip translation if not available
- **python-slugify**: Better filename normalization
  - Install: `pip install python-slugify`
  - Fallback: Custom normalization routine

### 7.3 Optional External Tools

- **qpdf**: Remove passwords from PDF files
- **msoffcrypto-tool**: Decrypt Office documents
  - Install: `pip install msoffcrypto-tool`
- **7z / p7zip**: Handle archives and some comic formats
- **ExifTool**: Extract metadata from files
- **MediaInfo**: Additional metadata extraction
- **FFmpeg**: Multimedia metadata extraction
- **LibreOffice**: Convert office documents to PDF (requires `soffice` command)

---

## Error Handling & Safety

### 8.1 Validation

- Check that source directory exists before starting
- Verify source and destination are not nested (prevent circular operations)
- Validate file extensions are in supported list
- Ensure adequate permissions for file operations

### 8.2 Collision Handling

- Generate unique filenames if target already exists
- Append numeric suffix: `filename_1.ext`, `filename_2.ext`, etc.
- Preserve file integrity during moves/copies

### 8.3 Graceful Degradation

- Continue processing if individual file operations fail
- Log errors without stopping entire batch
- Provide summary of successes and failures

---

## Performance Optimizations

### 9.1 Algorithmic

- **Bucketing**: Group files by first token before fuzzy comparison (reduces O(n²) to O(n*k))
- **Early Termination**: Stop comparing once threshold not met
- **Union-Find**: Efficient grouping algorithm with path compression
- **Size-Based Deduplication**: Only compute MD5 for files with matching sizes

### 9.2 Parallel Processing

- Multi-threaded/multi-process execution
- Parallel MD5 computation for large file sets
- Parallel metadata extraction
- Optimal executor selection based on workload type

### 9.3 Caching

- Cache MD5 hashes to avoid recomputation
- Store computed similarity scores
- Reuse normalized filename transformations

---

## Use Cases

### 10.1 Primary Use Case: Comic Book Organization

- Source: Messy directory with hundreds of CBZ/CBR files
- Process: Group by series name, normalize filenames
- Result: Organized folders named by comic series

### 10.2 Ebook Library Management

- Source: Mixed EPUB/MOBI/PDF files from various sources
- Process: Group by title, detect duplicates
- Result: Clean library with deduplicated, organized ebooks

### 10.3 Document Archive Cleanup

- Source: Old document archives with inconsistent naming
- Process: Normalize names, group by project/topic, convert to PDF
- Result: Standardized document archive

### 10.4 Password-Protected File Recovery

- Source: Collection of encrypted PDFs/documents
- Process: Batch decrypt with known password
- Result: Accessible, unprotected copies for archival

---

## Version History

### v1.5.0 (November 25, 2025) - Current

**New Features**:

- Number reordering: Extract numbers from filenames, move to end, pad to 4 digits
- `--move-numbers-to-end` / `--no-move-numbers` CLI options
- `move_numbers_to_end` YAML configuration option (enabled by default)
- Enhanced normalization for better comic book organization

**Examples**:

- `Batman 5.cbz` → `batman_0005.cbz`
- `Spider-Man Vol 2 #15.cbr` → `spider_man_vol_0002_0015.cbr`
- `Wolverine Origins 1 Variant 1` → `wolverine_origins_variant_0001_0001`

### v1.4.0 (November 2025)

**New Features**:

- Windows executable launchers (.bat and .cmd files)
- Dynamic help text showing actual YAML defaults
- Single source of truth for configuration (YAML only)
- `load_default_config()` function
- Removed hardcoded DEFAULT_CONFIG dictionary

**Improvements**:

- Run without "python" prefix on Windows: `comic_sorter --help`
- Help text always accurate and current
- Easier configuration maintenance

### v1.3.0 (2024)

**New Features**:

- Complete CLI override for all YAML options (30+ arguments)
- Translation control (--translate / --no-translate)
- Normalization control flags
- Performance options (executor type, caching)
- Production-ready project structure

**Improvements**:

- Moved main files to root directory
- Documentation in docs/ folder
- Legacy scripts in archive/ folder
- Translation disabled by default

### v1.2.0 (2024)

**New Features**:

- Auto-install missing dependencies
- Zero-setup user experience
- pip integration for package installation

**Packages Auto-Installed**:

- pyyaml, tqdm, rapidfuzz, python-slugify, googletrans

### v1.1.0 (2024)

**New Features**:

- Progress bars (tqdm)
- Normalization result caching (30-50% speedup)
- Statistics tracking
- Checkpoint/resume support
- Batch processing
- GPU detection and executor selection
- MD5 duplicate detection
- Enhanced logging

### v1.0.0 (2024)

**Initial Release**:

- Single Python script consolidating 15+ legacy scripts
- YAML configuration support
- Three grouping algorithms
- Five operation modes
- Filename normalization
- Translation support
- Cross-platform compatibility
- Parallel processing
- Demo/dry-run mode

**Consolidated from**:

- 10 main script versions (SortComicBooks.py through SortComicBooks_10.py)
- 7 subset versions
- 6 "NewMethod" versions
- Multiple Windows batch/CMD files

---

---

## Design Decisions (Resolved)

### 1. Primary Grouping Method ✅

**Decision**: Word-based algorithm (default)

- Most accurate, semantic understanding
- Configurable via `--grouping-method` flag
- Options: simple, union_find, word_based

### 2. Dependency Strategy ✅

**Decision**: Truly optional with auto-install

- Script works without optional dependencies
- Auto-installs missing packages on first run
- Graceful fallback to standard library

### 3. Default Threshold ✅

**Decision**: 85% similarity threshold

- Tested and optimized for comic books
- Configurable via `--threshold` flag
- Range: 0-100

### 4. Google Office Support ✅

**Decision**: Stub support (recognize extensions only)

- Full implementation requires Google Drive API
- Current: File extension recognition
- Future: Potential full integration

### 5. Metadata Usage ✅

**Decision**: Extension correction and optional group naming

- `--ext-rename` flag for extension correction
- Metadata extraction via ExifTool
- Logged in ext_rename.log

### 6. Configuration File ✅

**Decision**: YAML configuration with CLI override

- `comic_sorter_config.yaml` as single source of truth
- All 30+ options configurable via CLI
- CLI arguments override YAML settings
- Dynamic help shows YAML defaults

### 7. Archive Handling ✅

**Decision**: Treat as single file

- Do not extract and process internal files
- Process archive as atomic unit
- Supported formats: .zip, .rar, .7z

### 8. User Interface ✅

**Decision**: CLI-first with executable launchers

- Primary: Command-line interface
- Windows: Batch file launchers (.bat/.cmd)
- Linux/macOS: Shebang executable
- Future: Potential GUI or web interface

### 9. Number Normalization ✅ (v1.5.0)

**Decision**: Move numbers to end with 4-digit padding

- Enabled by default
- Configurable via `--move-numbers-to-end` / `--no-move-numbers`
- Improves sorting and organization
- Example: `Batman 5` → `batman_0005`

---

## Future Enhancements (Potential)

---

## Future Enhancements (Potential)

### User Interface

- GUI option (tkinter or Qt)
- Web-based interface
- Mobile app integration

### Integration

- Full Google Drive API support for Google Office files
- Cloud storage integration (Dropbox, OneDrive)
- Database backend for metadata storage
- Comic metadata databases (ComicVine, Grand Comics Database)

### Features

- Extract and process files inside comic archives
- Image analysis for duplicate detection (perceptual hashing)
- OCR for text extraction from comic pages
- Series detection and automatic numbering
- Cover image extraction and thumbnails
- EPUB/MOBI metadata editing

### Distribution

- Package manager distribution (pip, chocolatey, brew)
- System-wide installation
- Docker container
- Standalone executable (PyInstaller)

### Performance

- Distributed processing across multiple machines
- GPU acceleration for fuzzy matching
- Incremental processing (only new files)
- Database caching for large collections

---

## Testing Strategy

### Unit Tests

- File discovery with various directory structures
- Normalization edge cases (Unicode, special chars, empty strings, numbers)
- Grouping algorithms with known inputs
- Duplicate detection accuracy
- Filename collision handling
- Number extraction and padding logic (v1.5.0)

### Integration Tests

- End-to-end file organization scenarios
- Different operation modes (move, copy, rename, decrypt, convert)
- Demo mode vs actual execution
- Parallel processing correctness
- YAML configuration loading and CLI override
- Executable launcher functionality (v1.4.0)

### Performance Tests

- Large file sets (1000+ files)
- Grouping algorithm performance comparison
- MD5 computation parallelization speedup
- RapidFuzz vs difflib benchmarks
- Normalization caching effectiveness
- Number reordering performance (v1.5.0)

---

## Implementation Notes

### Cross-Platform Compatibility

- Use pathlib.Path for all file operations
- Handle both forward and backward slashes
- Test on Windows, Linux, macOS
- Python 3.6+ support

### Error Handling

- Clear error messages for missing dependencies
- Graceful degradation when optional tools unavailable
- Continue processing on individual file failures
- Comprehensive logging

### Code Quality

- Type hints for better IDE support
- Docstrings for all functions and classes
- PEP 8 compliance (mostly - some line length exceptions)
- Modular design with clear separation of concerns

### Documentation

- README.md with quick start guide
- QUICK_REFERENCE.md for common commands
- Comprehensive specification (this document)
- Release notes for each version
- CHANGELOG.md with detailed version history
- In-code examples and usage patterns

### Security

- Validate file paths to prevent directory traversal
- Sanitize filenames before file operations
- Safe handling of passwords (not logged)
- Verify file integrity during operations

---

## Project Structure

```
comic_sorter/
├── comic_sorter.py              # Main script (v1.5.0)
├── comic_sorter.bat             # Windows batch launcher
├── comic_sorter.cmd             # Windows CMD launcher
├── comic_sorter_config.yaml     # Configuration file (single source of truth)
├── requirements.txt             # Python dependencies
├── README.md                    # Quick start documentation
├── CHANGELOG.md                 # Version history
├── QUICK_START.md               # Getting started guide
├── PRODUCTION_COMPLETE.md       # Production readiness checklist
│
├── docs/                        # Documentation directory
│   ├── COMIC_SORTER_SPEC.md     # This file - comprehensive specification
│   ├── QUICK_REFERENCE.md       # Quick command reference
│   ├── FEATURES.md              # Feature list
│   ├── CLI_REFERENCE.md         # CLI argument reference
│   ├── CONFIGURATION.md         # YAML configuration guide
│   ├── RELEASE_NOTES_v1.4.0.md  # v1.4.0 release notes
│   ├── V1.4.0_COMPLETION_SUMMARY.md  # v1.4.0 dev summary
│   └── ... (additional documentation)
│
└── archive/                     # Legacy scripts (30 files)
    ├── SortComicBooks.py through SortComicBooks_10.py
    ├── SortComicBooks_subset.py through SortComicBooks_subset_7.py
    ├── SortComicBooks.NewMethod.py through SortComicBooks.NewMethod_5.py
    └── ... (batch files and text configs)
```

---

## Summary

Comic Book Sorter v1.5.0 is a mature, production-ready utility for organizing large collections of comic books, ebooks, and documents. It combines powerful features like intelligent grouping algorithms, parallel processing, and automatic number normalization with ease of use through auto-installation, YAML configuration, and executable launchers.

**Key Strengths**:

- Zero setup required (auto-install dependencies)
- Cross-platform (Windows, Linux, macOS)
- Flexible configuration (YAML + CLI override)
- High performance (multi-core, GPU detection, caching)
- User-friendly (executable launchers, dynamic help, progress bars)
- Production-ready (comprehensive logging, error handling, testing)

**Best For**:

- Comic book collectors with large, disorganized collections
- Ebook library management and deduplication
- Document archive organization and standardization
- Batch file processing with intelligent grouping

**Latest Enhancement (v1.5.0)**:

- Automatic number extraction and reordering
- 4-digit zero-padding for better sorting
- Example: "Batman 5" → "batman_0005"
- Configurable via `--move-numbers-to-end` flag
