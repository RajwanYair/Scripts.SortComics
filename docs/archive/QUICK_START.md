# Comic Book Sorter v1.3.0 - Quick Reference Card

## 🚀 One-Liner

```bash
python comic_sorter.py --source ./comics --destination ./organized
```

---

## Essential Commands

| Task | Command |
|------|---------|
| **Basic sort** | `python comic_sorter.py -s ./comics -d ./out` |
| **Preview (dry-run)** | `python comic_sorter.py -s ./comics -d ./out --demo` |
| **Copy mode** | `python comic_sorter.py -s ./comics -d ./out --mode copy` |
| **Find duplicates** | `python comic_sorter.py -s ./comics -d ./out --dedupe` |
| **Use config** | `python comic_sorter.py -s ./comics -d ./out -c config.yaml` |
| **Verbose output** | `python comic_sorter.py -s ./comics -d ./out -v` |

---

## Common Options

```bash
-s, --source DIR           # Source directory (required)
-d, --destination DIR      # Destination directory (required)
-c, --config FILE          # YAML config file
-m, --mode MODE            # move, copy, rename, decrypt, convert
-t, --threshold N          # Similarity 0-100 (default: 85)
-g, --grouping-method M    # simple, union_find, word_based
-v, --verbose              # Verbose output
--demo                     # Dry-run mode
--dedupe                   # Enable duplicate detection
```

---

## Override Config

```bash
# Config says translate=true, disable via CLI
python comic_sorter.py -s ./comics -d ./out -c config.yaml --no-translate

# Config says threshold=85, override to 90
python comic_sorter.py -s ./comics -d ./out -c config.yaml --threshold 90

# Config says cache=true, disable
python comic_sorter.py -s ./comics -d ./out -c config.yaml --no-cache
```

**All YAML options can be overridden via CLI! ✅**

---

## Feature Control

### Translation (OFF by default)

```bash
--translate                # Enable translation
--no-translate             # Disable (default)
```

### Normalization

```bash
--no-remove-leading-numbers    # Keep "001_Book.cbz"
--no-replace-special-chars     # Keep special chars
--no-collapse-underscores      # Keep "Book___Title.cbz"
```

### Performance

```bash
--cache-normalizations     # Enable (default)
--no-cache                 # Disable
--max-workers 8            # Set worker count
--executor-type process    # process, thread, auto
```

### Advanced

```bash
--prune-empty              # Remove empty dirs (default)
--no-prune-empty           # Keep empty dirs
--include-singletons       # Include single-file groups
--use-checkpoints          # Enable resume capability
--min-size 1048576         # Skip files < 1MB
--no-progress              # Disable progress bars
```

---

## Examples

### Basic

```bash
# Organize with defaults
python comic_sorter.py -s ./comics -d ./organized
```

### Preview

```bash
# See what would happen
python comic_sorter.py -s ./comics -d ./organized --demo -v
```

### Copy Mode

```bash
# Keep originals
python comic_sorter.py -s ./comics -d ./organized --mode copy
```

### With Config

```bash
# Use config, override threshold
python comic_sorter.py -s ./comics -d ./out -c my_config.yaml -t 90
```

### Power User

```bash
# All features enabled
python comic_sorter.py \
  -s ./comics \
  -d ./organized \
  --dedupe \
  --use-checkpoints \
  --max-workers 8 \
  --cache-normalizations \
  -v
```

---

## Defaults

| Setting | Default | CLI to Change |
|---------|---------|---------------|
| Mode | move | `--mode copy` |
| Threshold | 85 | `--threshold 90` |
| Grouping | word_based | `--grouping-method simple` |
| Translation | **OFF** | `--translate` |
| Caching | ON | `--no-cache` |
| Progress bars | ON | `--no-progress` |
| Prune empty | ON | `--no-prune-empty` |

---

## File Types

**Comics:** .cbz .cbr .cb7 .cbt .cba  
**Ebooks:** .epub .mobi .azw .pdf .txt  
**Docs:** .docx .xlsx .pptx .odt  
**Archives:** .zip .rar .7z  

---

## Help

```bash
python comic_sorter.py --help       # Full help
python comic_sorter.py --version    # Show version (1.3.0)
```

---

## Project Structure

```
Scripts.SortComics/
├── comic_sorter.py              # Main script
├── comic_sorter_config.yaml     # Config template
├── requirements.txt             # Dependencies
├── README.md                    # Full docs
├── docs/                        # Documentation
└── archive/                     # Legacy scripts
```

---

## Installation

**No installation needed!** Dependencies auto-install.

```bash
# Just run it
python comic_sorter.py --help
```

**Manual install (optional):**
```bash
pip install pyyaml tqdm rapidfuzz python-slugify
```

---

## Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| No files found | Check file extensions with `-v` |
| Not grouping | Lower threshold: `-t 75` |
| Slow performance | Enable caching (default) |
| Translation overhead | Use `--no-translate` (default) |
| Package errors | Let auto-install work |

---

## Version

**v1.3.0** - Production Release  
**Python:** 3.6+  
**Platform:** Windows, Linux, macOS  

---

**Get Started:**

```bash
python comic_sorter.py --source ./your_comics --destination ./organized
```

**Done!** 🎉

---

*For full documentation, see README.md and docs/ directory*
