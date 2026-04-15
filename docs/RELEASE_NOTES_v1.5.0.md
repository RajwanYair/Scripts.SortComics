# Release Notes - v1.5.0

**Release Date**: November 25, 2025

## Overview

Version 1.5.0 introduces intelligent number handling for better comic book organization. The new feature automatically extracts numbers from filenames, moves them to the end, and pads them to 4 digits for consistent sorting.

## New Features

### 1. Automatic Number Reordering

**The Problem**: Comic book filenames often have inconsistent number formatting:

- `Batman 5.cbz` vs `Batman 15.cbz` (sorts incorrectly: 15 before 5)
- `Spider-Man Vol 2 #15.cbr` (hard to group and sort)
- Mixed number positions make organization difficult

**The Solution**: Automatically extract, reorder, and pad numbers:

- `Batman 5.cbz` → `batman_0005.cbz`
- `Batman 15.cbz` → `batman_0015.cbz`
- `Spider-Man Vol 2 #15.cbr` → `spider_man_vol_0002_0015.cbr`
- `Wolverine Origins 1 Variant 1.cbz` → `wolverine_origins_variant_0001_0001.cbz`

**Benefits**:

- Consistent alphabetical sorting
- Better grouping of series
- Cleaner directory organization
- Professional-looking filenames

### 2. Configuration Options

**YAML Configuration**:

```yaml
normalization:
  move_numbers_to_end: true  # Enable number reordering (default)
```

**CLI Arguments**:

```bash
# Enable number reordering (default)
comic_sorter --move-numbers-to-end --source ./comics --destination ./organized

# Disable number reordering
comic_sorter --no-move-numbers --source ./comics --destination ./organized
```

### 3. Smart Number Extraction

The algorithm intelligently handles:

- **Multiple numbers**: `"Vol 2 #15"` → `0002_0015`
- **Numbers in words**: `"Chapter2Part3"` → `chapter_part_0002_0003`
- **Mixed positions**: Numbers anywhere in filename moved to end
- **Preservation**: Non-numeric text preserved in order
- **4-digit padding**: All numbers padded with leading zeros

## Examples

### Before and After

| Original Filename | After Normalization |
|-------------------|---------------------|
| `Batman 1.cbz` | `batman_0001.cbz` |
| `Batman 5.cbz` | `batman_0005.cbz` |
| `Batman 15.cbz` | `batman_0015.cbz` |
| `Batman 100.cbz` | `batman_0100.cbz` |
| `Spider-Man Vol 2 #15.cbr` | `spider_man_vol_0002_0015.cbr` |
| `X-Men 1963 #1.cb7` | `x_men_0001_1963.cb7` |
| `Wolverine Origins 1 Variant 1.cbz` | `wolverine_origins_variant_0001_0001.cbz` |
| `Detective Comics 27 (1939).cbr` | `detective_comics_0027_1939.cbr` |

### Directory Structure Example

**Before**:

```
comics/
├── Batman 1.cbz
├── Batman 15.cbz
├── Batman 5.cbz
├── Spider-Man Vol 2 #1.cbr
├── Spider-Man Vol 2 #10.cbr
└── Spider-Man Vol 2 #2.cbr
```

**After** (organized and renamed):

```
organized/
├── batman/
│   ├── batman_0001.cbz
│   ├── batman_0005.cbz
│   └── batman_0015.cbz
└── spider_man_vol/
    ├── spider_man_vol_0002_0001.cbr
    ├── spider_man_vol_0002_0002.cbr
    └── spider_man_vol_0002_0010.cbr
```

## Technical Details

### Algorithm

1. **Parse**: Split filename by underscores and special characters
2. **Extract**: Identify all numeric segments
3. **Separate**: Keep text parts in order, collect numbers
4. **Reorder**: Append all numbers at the end
5. **Pad**: Format each number as 4-digit zero-padded string
6. **Reconstruct**: Join text + numbers with underscores

### Performance

- Minimal overhead (regex-based extraction)
- Operates during existing normalization phase
- No additional file I/O required
- Compatible with normalization caching

### Compatibility

- Works with all supported file formats
- Compatible with translation feature
- Works alongside other normalization options
- Enabled by default (can be disabled)

## Migration Guide

### For End Users

**No action required!** The feature is enabled by default.

If you prefer the old behavior (keep numbers in place):

```bash
comic_sorter --no-move-numbers --source ./comics --destination ./organized
```

Or edit `comic_sorter_config.yaml`:

```yaml
normalization:
  move_numbers_to_end: false
```

### For Developers

**Code Changes**:

- Added `_move_numbers_to_end()` method to `Normalizer` class
- Modified `normalize_filename()` to call number reordering before other normalizations
- Added `move_numbers_to_end` config option to YAML
- Added CLI arguments: `--move-numbers-to-end` and `--no-move-numbers`
- Updated parser defaults to read from YAML configuration

**Testing**:

Test the feature with various inputs:

```python
# Example test cases
assert normalize("batman_5") == "batman_0005"
assert normalize("spider_man_vol_2_15") == "spider_man_vol_0002_0015"
assert normalize("wolverine_1_variant_1") == "wolverine_variant_0001_0001"
```

## Upgrade Instructions

1. **Download** the new version:
   - `comic_sorter.py` (v1.5.0)
   - `comic_sorter_config.yaml` (updated)

2. **Backup** your existing configuration (optional):
   ```bash
   copy comic_sorter_config.yaml comic_sorter_config.yaml.backup
   ```

3. **Test** with demo mode first:
   ```bash
   comic_sorter --demo --source ./test_comics --destination ./test_organized
   ```

4. **Run** for real:
   ```bash
   comic_sorter --source ./comics --destination ./organized
   ```

## Known Issues

None at this time.

## Configuration Reference

### Full YAML Example

```yaml
normalization:
  # Enable translation of non-English text to English
  translate: false
  
  # Move numbers to end and pad to 4 digits (v1.5.0)
  move_numbers_to_end: true
  
  # Remove leading numbers (alternative to move_numbers_to_end)
  remove_leading_numbers: true
  
  # Replace special characters with underscores
  replace_special_chars: true
  
  # Collapse multiple underscores into one
  collapse_underscores: true
```

### CLI Override Examples

```bash
# Enable number reordering explicitly
comic_sorter --move-numbers-to-end --source ./comics --destination ./organized

# Disable number reordering
comic_sorter --no-move-numbers --source ./comics --destination ./organized

# Combine with other options
comic_sorter --move-numbers-to-end --dedupe --verbose --source ./comics --destination ./organized
```

## What's Next?

Future enhancements may include:

- Custom number padding width (e.g., 2, 3, or 5 digits)
- Roman numeral detection and conversion
- Series/volume detection from metadata
- Custom number extraction patterns
- Number range detection (e.g., "Issues 1-10")

## Credits

Thanks to all users who requested better number handling and sorting improvements!

## Feedback

Have suggestions or found issues? Please report them through our issue tracker or documentation feedback.

---

**Version**: 1.5.0  
**Release Date**: November 25, 2025  
**Python**: 3.6+  
**Platforms**: Windows, Linux, macOS
