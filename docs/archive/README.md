# Comic Book Sorter

A cross-platform Python utility for organizing collections of comic books, ebooks, and documents by automatically grouping similar files.

## ✨ What's New in v1.2.0

**🎉 Auto-Install Feature**: The script now automatically installs missing Python packages! Just download and run - no manual setup required.

```bash
# Just run it - dependencies install automatically
python comic_sorter.py --source ./comics --destination ./organized
```

See [AUTOINSTALL_FEATURE.md](AUTOINSTALL_FEATURE.md) for details.

## Features

- **🎯 Zero Setup Required**: Auto-installs missing packages (NEW in v1.2.0)
- **Multiple Grouping Algorithms**: Simple similarity, Union-Find, and Word-based grouping
- **Flexible Operations**: Move, copy, or rename files
- **Intelligent Normalization**: Clean filenames, remove unwanted prefixes/postfixes
- **Duplicate Detection**: Find duplicate files using MD5 hashing
- **Parallel Processing**: Multi-core support with automatic GPU detection
- **Progress Bars**: Visual feedback during operations (NEW in v1.1.0)
- **Performance Caching**: 30-50% faster with normalization caching (NEW in v1.1.0)
- **Cross-Platform**: Works on Windows, Linux, and macOS
- **Dry-Run Mode**: Preview changes before executing
- **YAML Configuration**: Store settings in a config file

## Supported File Types

- **Comics**: CBZ, CBR, CB7, CBT, CBA
- **Ebooks**: EPUB, MOBI, AZW, KFX, FB2, LIT, iBooks, TXT
- **Documents**: PDF, DOCX, DOC, XLSX, XLS, PPTX, PPT, ODT, ODS, ODP, RTF
- **Archives**: ZIP, RAR, 7Z
- **Google Office**: GDOC, GSHEET, GSLIDES (stub support)

## Installation

### Quick Start (Recommended)

**v1.2.0 and later**: Just download and run! The script automatically installs missing packages.

```bash
# Download the script
# Run it - packages install automatically
python comic_sorter.py --help
```

### Manual Installation (Optional)

If you prefer to install dependencies manually:

```bash
# Required
pip install pyyaml

# Recommended (for best performance)
pip install tqdm rapidfuzz python-slugify
```

### Optional Dependencies

For better performance and features:

```bash
# Fast fuzzy matching (highly recommended)
pip install rapidfuzz

# Translation support
pip install googletrans==4.0.0-rc1

# Better filename normalization
pip install python-slugify
```

### External Tools (Optional)

For advanced features like decryption and conversion:

- **qpdf**: PDF decryption
- **msoffcrypto-tool**: Office file decryption (`pip install msoffcrypto-tool`)
- **7z/p7zip**: Archive handling
- **ExifTool**: Metadata extraction
- **LibreOffice**: Document conversion (requires `soffice` command)

## Quick Start

### Basic Usage

```bash
# Organize comics from source to destination
python comic_sorter.py --source ./my_comics --destination ./organized

# Preview changes without modifying files (demo mode)
python comic_sorter.py --source ./my_comics --destination ./organized --demo

# Copy files instead of moving them
python comic_sorter.py --source ./my_comics --destination ./organized --mode copy
```

### Using Configuration File

1. Edit `comic_sorter_config.yaml` with your preferences
2. Run with config file:

```bash
python comic_sorter.py --source ./my_comics --destination ./organized --config comic_sorter_config.yaml
```

## Configuration

### Command Line Options

```
Required:
  --source, -s DIR          Source directory containing files
  --destination, -d DIR     Destination directory for organized files

Optional:
  --config, -c FILE         YAML configuration file
  --mode, -m MODE          Operation mode: move, copy, rename, decrypt, convert
  --demo                   Demo/dry-run mode (no changes)
  --threshold, -t N        Similarity threshold 0-100 (default: 85)
  --grouping-method, -g    Grouping algorithm: simple, union_find, word_based
  --verbose, -v            Verbose output
  --max-workers N          Maximum parallel workers (default: auto)
  --dedupe                 Enable duplicate detection
  --translate              Enable translation of non-English text
  --ext-rename             Enable metadata-based extension renaming
  --password PASS          Password for decryption operations
  --prune-empty            Remove empty directories after processing
  --version                Show version
```

### YAML Configuration

All settings can be configured in `comic_sorter_config.yaml`:

```yaml
operation:
  mode: move                    # move, copy, rename, decrypt, convert
  demo: false                   # true for dry-run
  threshold: 85                 # Similarity threshold (0-100)
  grouping_method: word_based   # simple, union_find, word_based

normalization:
  translate: false              # Translate non-English text
  remove_leading_numbers: true
  replace_special_chars: true
  collapse_underscores: true
  
  # Unwanted prefixes/postfixes to remove
  unwanted_prefixes:
    - chapter_
  unwanted_postfixes:
    - _epub
    - _pdf

duplicates:
  enabled: false                # Enable duplicate detection
  action: report                # report or move
  duplicates_dir: _duplicates

advanced:
  skip_singletons: true         # Skip groups with only one file
  prune_empty_dirs: true        # Remove empty directories
  extract_metadata: false       # Use ExifTool for metadata
  ext_rename: false             # Rename extensions based on metadata
  password: ""                  # For decryption operations

performance:
  max_workers: 0                # 0 = auto-detect
  executor_type: auto           # auto, process, thread
```

## Usage Examples

### Example 1: Basic Comic Organization

Organize a messy comic collection:

```bash
python comic_sorter.py \
  --source ~/Downloads/Comics \
  --destination ~/Comics/Organized \
  --demo
```

Review the output, then run without `--demo` to execute.

### Example 2: Copy with High Threshold

Copy files (keeping originals) with strict matching:

```bash
python comic_sorter.py \
  --source ~/Comics/Unsorted \
  --destination ~/Comics/Sorted \
  --mode copy \
  --threshold 90
```

### Example 3: Word-Based Grouping with Verbose Output

Use the advanced word-based algorithm with detailed logging:

```bash
python comic_sorter.py \
  --source ~/Ebooks \
  --destination ~/Ebooks/Organized \
  --grouping-method word_based \
  --verbose
```

### Example 4: Detect and Report Duplicates

Find duplicate files before organizing:

```bash
python comic_sorter.py \
  --source ~/Comics \
  --destination ~/Comics/Organized \
  --dedupe
```

Check `duplicates.log` in the destination directory.

### Example 5: Using Configuration File

Create `my_config.yaml`:

```yaml
operation:
  mode: move
  threshold: 85
  grouping_method: word_based

normalization:
  translate: false
  unwanted_prefixes:
    - chapter_
    - issue_

advanced:
  skip_singletons: true
  prune_empty_dirs: true
```

Run:

```bash
python comic_sorter.py \
  --source ~/Comics \
  --destination ~/Comics/Organized \
  --config my_config.yaml
```

## Grouping Methods

### Simple
- Basic similarity comparison using common prefix
- Fast but less accurate
- Good for well-structured collections

### Union-Find
- Sophisticated algorithm that pairs similar files
- Balanced speed and accuracy
- Good for medium collections

### Word-Based (Recommended)
- Most accurate semantic understanding
- Extracts and compares meaningful words
- Uses bucketing to optimize performance
- Best for large, messy collections
- Removes common unwanted prefixes like "chapter_"

## How It Works

1. **Scan**: Recursively find all matching files in source directory
2. **Normalize**: Clean filenames (remove special chars, translate if enabled)
3. **Deduplicate** (optional): Find duplicate files using MD5 hashing
4. **Group**: Use selected algorithm to group similar files
5. **Label**: Generate group names from common words
6. **Execute**: Move/copy/rename files according to mode
7. **Cleanup**: Remove empty directories (if enabled)

## Output

### Log Files

Created in the destination directory:

- `run.log`: Main execution log
- `single_file_groups.log`: Skipped singleton groups
- `ext_rename.log`: Extension changes from metadata
- `duplicates.log`: Detected duplicate files

### Directory Structure

Example output:

```
organized/
├── batman_dark_knight/
│   ├── batman_dark_knight_01.cbz
│   ├── batman_dark_knight_02.cbz
│   └── batman_dark_knight_03.cbz
├── spider_man_amazing/
│   ├── spider_man_amazing_100.cbr
│   └── spider_man_amazing_101.cbr
└── watchmen/
    └── watchmen_complete.pdf
```

## Performance

- **Parallel Processing**: Automatically uses all CPU cores
- **GPU Detection**: Optimizes executor selection based on hardware
- **Bucketing**: Reduces O(n²) comparisons for word-based grouping
- **Size-First Deduplication**: Only computes MD5 for files with matching sizes

### Benchmarks

On a typical system with 1000 comic files:

- **Simple**: ~5 seconds
- **Union-Find**: ~10 seconds
- **Word-Based**: ~15 seconds (with RapidFuzz)
- **Word-Based**: ~45 seconds (with difflib)

*Install RapidFuzz for 3x faster processing!*

## Troubleshooting

### No files found
- Check that file extensions match supported types
- Verify source directory path is correct
- Use `--verbose` for detailed scanning info

### Files not grouping as expected
- Try adjusting `--threshold` (lower = more permissive)
- Switch to `word_based` grouping method
- Use `--demo` to preview grouping without changes

### Import errors
- Install required dependencies: `pip install pyyaml`
- For better performance: `pip install rapidfuzz`

### Permission errors
- Ensure write permissions in destination directory
- Check that source files are not locked by other programs

## Best Practices

1. **Always test with --demo first**: Preview changes before executing
2. **Start with copy mode**: Keep originals until you're satisfied
3. **Use configuration files**: Store settings for repeated operations
4. **Enable verbose mode**: Get detailed information during processing
5. **Backup your files**: Always maintain backups before bulk operations

## Contributing

This is a single-file implementation for easy distribution and modification. Feel free to customize for your needs!

## License

MIT License - Feel free to modify and distribute

## Version History

- **1.0.0** (2024): Initial release
  - Three grouping algorithms
  - Multiple operation modes
  - YAML configuration support
  - Parallel processing
  - GPU detection
  - Duplicate detection
