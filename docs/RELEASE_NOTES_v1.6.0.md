# Comic Book Sorter v1.6.0 - Release Notes

**Release Date:** November 25, 2025  
**Release Name:** Format Conversion & Optimization Release

---

## 🎯 What's New

### 1. Format Conversion 🔄

Convert between comic book and ebook formats seamlessly:

- **CBR → PDF**: Extracts images from RAR archives and creates PDF
- **CBZ → PDF**: Extracts images from ZIP archives and creates PDF  
- **EPUB → PDF**: Uses Calibre's ebook-convert tool
- **MOBI → PDF**: Planned support via Calibre

**Usage:**
```bash
# Convert all CBR files to PDF
comic_sorter -s ./comics -d ./organized -F .pdf

# Convert specific formats only
comic_sorter -s ./ebooks -d ./library -F .pdf
```

**Requirements:**
- `img2pdf` (auto-installed)
- `unrar` for CBR files (manual install)
- `calibre` for EPUB/MOBI (manual install)

---

### 2. Size-Based Duplicate Resolution 📦

Automatically keep the smallest file when multiple formats exist:

- Detects files with same name but different extensions
- Compares file sizes and keeps the smallest
- Archives larger files to `_format_archives` subdirectory
- Helps reduce storage usage

**Usage:**
```bash
# Keep smallest format, archive duplicates
comic_sorter -s ./comics -d ./organized -R

# Custom archive directory
comic_sorter -s ./comics -d ./organized -R --format-archive-dir ./old_formats
```

**Example:**
```
Before: batman_issue_1.cbr (50MB), batman_issue_1.pdf (20MB)
After:  batman_issue_1.pdf (20MB) kept
        _format_archives/batman_issue_1.cbr (50MB) archived
```

---

### 3. Short CLI Options ⌨️

All arguments now have short options for faster typing:

| Short | Long | Description |
|-------|------|-------------|
| `-s` | `--source` | Source directory |
| `-d` | `--destination` | Destination directory |
| `-v` | `--verbose` | Verbose output |
| `-V` | `--version` | Show version |
| `-F` | `--convert-format` | Convert to format |
| `-R` | `--resolve-format-dupes` | Resolve duplicates |
| `-D` | `--dedupe` | Enable deduplication |
| `-M` | `--min-size` | Minimum file size |
| `-P` | `--no-progress` | Disable progress bars |
| `-C` | `--use-checkpoints` | Enable checkpoints |

**Before v1.6.0:**
```bash
comic_sorter --source ./comics --destination ./organized --verbose --dedupe
```

**After v1.6.0:**
```bash
comic_sorter -s ./comics -d ./organized -v -D
```

---

### 4. Comprehensive Unit Tests 🧪

Full test suite with 12 tests covering all major functionality:

- **TestNormalizer**: Filename normalization and sanitization
- **TestFormatConverter**: Format detection and conversion
- **TestDuplicateDetector**: MD5 computation and grouping
- **TestFileScanner**: File discovery
- **TestConfig**: Configuration loading
- **TestIntegration**: End-to-end workflows

**Run tests:**
```bash
python test_comic_sorter.py -v
```

---

### 5. Consolidated Documentation 📚

All documentation consolidated into single `DOCUMENTATION.md` file:

- Quick Start Guide
- Complete Feature List
- Installation Instructions
- Usage Examples
- Configuration Reference
- CLI Reference
- Version History
- Technical Specifications
- Troubleshooting Guide

**Previous:** 18+ scattered markdown files in `docs/`  
**Now:** Single `DOCUMENTATION.md` file

---

## 📊 Technical Details

### New Classes
- `FormatConverter`: Handles format conversion and duplicate resolution

### New Methods
- `can_convert(source_ext, target_ext)`: Check conversion support
- `convert_cbr_to_pdf(source, target)`: CBR → PDF conversion
- `convert_cbz_to_pdf(source, target)`: CBZ → PDF conversion
- `convert_epub_to_pdf(source, target)`: EPUB → PDF conversion
- `resolve_format_duplicates(files, dest_dir)`: Size-based duplicate resolution

### Dependencies Added
- `img2pdf`: Python package for image-to-PDF conversion (auto-installed)

### External Tools (Optional)
- `unrar`: For CBR extraction (Windows: chocolatey, Linux: apt-get)
- `calibre`: For EPUB/MOBI conversion (https://calibre-ebook.com)

---

## 🔧 Upgrade Guide

### From v1.5.0 to v1.6.0

1. **No Breaking Changes** - All v1.5.0 features still work
2. **New Dependencies** - `img2pdf` auto-installed on first use
3. **New Options** - Short options available but long options still work
4. **Documentation** - See `DOCUMENTATION.md` instead of `docs/` folder

### Installation

```bash
# No special installation needed - just run
python comic_sorter.py --version

# Should show: v1.6.0 - Format Conversion & Optimization Release
```

---

## 📝 Examples

### Convert All Comics to PDF

```bash
comic_sorter -s ./comic_collection -d ./organized_pdf -F .pdf -v
```

### Optimize Storage by Keeping Smallest Format

```bash
comic_sorter -s ./mixed_formats -d ./optimized -R -v
```

### Full Workflow: Group, Convert, Optimize

```bash
comic_sorter -s ./comics -d ./library -g word_based -F .pdf -R -D -v
```

### Preview Changes (Dry Run)

```bash
comic_sorter -s ./comics -d ./library -F .pdf -R --demo
```

---

## 🐛 Known Issues

None reported at release.

---

## 🚀 Future Enhancements

- GUI interface for easier usage
- Database backend for tracking processed files
- Cloud storage integration (OneDrive, Google Drive)
- Batch conversion with progress tracking
- Custom conversion profiles
- Metadata preservation during conversion

---

## 📄 Full Changelog

See [CHANGELOG.md](CHANGELOG.md) for complete version history.

---

## 💬 Feedback

For issues, suggestions, or contributions, please contact the development team.

**Version:** 1.6.0  
**Build Date:** November 25, 2025  
**Status:** Production Release
