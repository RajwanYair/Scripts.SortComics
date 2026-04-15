# Comic Book Sorter v1.4.0 - Quick Reference

## 🚀 One-Line Usage

### Windows (NEW in v1.4.0!)
```cmd
comic_sorter --source ./comics --destination ./organized
```

### Linux/macOS
```bash
chmod +x comic_sorter.py  # First time only
./comic_sorter.py --source ./comics --destination ./organized
```

**That's it!** Packages install automatically on first run.

---

## What's New in v1.4.0

### ✨ Executable Launchers

**Windows**: Run without typing "python"  
```cmd
comic_sorter --help  # No "python" needed!
```

### ✨ Dynamic Help Text

**Help shows actual YAML defaults**
```cmd
comic_sorter --help
# Shows: "Similarity threshold 0-100 (default: 85)"
# Value comes from comic_sorter_config.yaml
```

### ✨ Single Source of Truth

**All defaults now in YAML**  
- Edit `comic_sorter_config.yaml` to change defaults
- No more hardcoded values in Python code
- Help text always matches YAML settings

---

## Installation

### Zero Setup (Recommended) ⭐

```bash
# Download comic_sorter.py
# Run it - done!
python comic_sorter.py --version
```

### Manual (Optional)

```bash
pip install pyyaml tqdm rapidfuzz python-slugify
```

---

## Common Commands

### Basic Sorting

```bash
# Move files into organized folders
python comic_sorter.py --source ./comics --destination ./organized
```

### Preview Mode

```bash
# See what would happen (no changes)
python comic_sorter.py --source ./comics --dest ./out --demo
```

### Copy Instead of Move

```bash
# Keep originals, create copies
python comic_sorter.py --source ./comics --dest ./out --mode copy
```

### Find Duplicates

```bash
# Detect and handle duplicates
python comic_sorter.py --source ./comics --dest ./out --dedupe
```

### Custom Threshold

```bash
# Adjust similarity (70-95 recommended)
python comic_sorter.py --source ./comics --dest ./out --threshold 80
```

### With Config File

```bash
# Use YAML configuration
python comic_sorter.py --config my_config.yaml
```

---

## Quick Troubleshooting

| Issue | Solution |
|-------|----------|
| No files found | Check file extensions match supported types |
| Permission denied | Run with appropriate permissions or use venv |
| Package install fails | Check internet, or install manually |
| Files not grouping | Lower threshold (--threshold 75) |

---

## Files in This Package

| File | Purpose |
|------|---------|
| `comic_sorter.py` | Main script ⭐ |
| `comic_sorter_config.yaml` | Configuration template |
| `README.md` | Full documentation |
| `QUICKSTART.md` | Getting started guide |
| `AUTOINSTALL_FEATURE.md` | Auto-install details |
| `test_autoinstall.py` | Test auto-install |
| `examples.cmd` | Windows examples |

---

## Key Features

✅ Auto-install dependencies  
✅ Progress bars  
✅ Duplicate detection  
✅ Multiple grouping algorithms  
✅ Dry-run mode  
✅ YAML configuration  
✅ Cross-platform (Windows/Linux/Mac)  
✅ Parallel processing  
✅ GPU detection  
✅ Performance caching  

---

## Supported File Types

**Comics**: CBZ, CBR, CB7, CBT, CBA  
**Ebooks**: EPUB, MOBI, AZW, PDF  
**Documents**: DOCX, XLSX, PPTX, ODT  
**Archives**: ZIP, RAR, 7Z  

---

## Version History

- **v1.0.0**: Initial release
- **v1.1.0**: Progress bars, caching, statistics
- **v1.2.0**: Auto-install feature ⭐

---

## Links

- [Full Documentation](README.md)
- [Auto-Install Guide](AUTOINSTALL_FEATURE.md)
- [Release Notes](v1.2.0_RELEASE_NOTES.md)
- [Complete Summary](v1.2.0_COMPLETE.md)

---

**Version**: 1.2.0  
**Status**: Production Ready  
**Platform**: Windows, Linux, macOS  
**Python**: 3.6+  

**🎉 Just download and run - zero setup required! 🎉**
