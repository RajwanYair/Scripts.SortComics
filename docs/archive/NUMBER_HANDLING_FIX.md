# Number Handling Fix - December 23, 2025

## Issue Description

The comic sorter was creating files and directories that started with numbers, which violated the desired naming convention. Additionally, empty directories were sometimes being created unnecessarily.

## Changes Made

### 1. Enhanced `sanitize_dir_name()` Method

**Location**: `comic_sorter.py`, lines ~907-936

**Changes**:
- Now moves leading numbers to the end of directory names (not just filenames)
- Applies 4-digit padding to moved numbers
- Handles pure numeric directory names by prefixing with `Series_`
- Ensures directory names start with alphabetic characters

**Before**:
```python
def sanitize_dir_name(self, name):
    """Sanitize a string for use as directory name."""
    name = name.strip().replace(' ', '_')
    name = re.sub(r'[\\/:*?"<>|]', '', name)
    return name or 'Unsorted'
```

**After**:
```python
def sanitize_dir_name(self, name):
    """Sanitize a string for use as directory name.
    
    Moves leading numbers to the end, removes invalid characters,
    and ensures the directory name starts with alphabetic characters.
    """
    name = name.strip().replace(' ', '_')
    name = re.sub(r'[\\/:*?"<>|]', '', name)
    
    # Move numbers to end if configured
    if self.config.get('normalization', 'move_numbers_to_end'):
        name = self._move_numbers_to_end(name)
    
    # Ensure the name doesn't start with numbers
    match = re.match(r'^(\d+)_(.*)', name)
    if match:
        numbers, rest = match.groups()
        if rest:
            name = f"{rest}_{numbers.zfill(4)}"
        else:
            name = f"Series_{numbers.zfill(4)}"
    elif name.isdigit():
        name = f"Series_{name.zfill(4)}"
    
    return name or 'Unsorted'
```

### 2. Improved `get_group_label()` Method

**Location**: `comic_sorter.py`, lines ~3976-4000

**Changes**:
- Filters out pure numeric words from common words
- Constructs labels with non-numeric words first, then numeric words at the end
- Handles all-numeric labels by prefixing with `Series_`
- Ensures generated directory names follow naming conventions

**Key Logic**:
```python
# Filter out pure numeric words
non_numeric_words = [w for w in common_words if not w.isdigit()]
numeric_words = [w for w in common_words if w.isdigit()]

# Construct label: non-numeric words first, then numeric words
if non_numeric_words:
    label_parts = sorted(non_numeric_words)
    if numeric_words:
        label_parts.extend([n.zfill(4) for n in sorted(numeric_words, key=int)])
    label = '_'.join(label_parts)
else:
    # All words were numeric - use 'Series_' prefix
    if numeric_words:
        label = 'Series_' + '_'.join([n.zfill(4) for n in sorted(numeric_words, key=int)])
```

### 3. Empty Directory Cleanup

**Location**: `comic_sorter.py`, lines ~4115-4120

**Changes**:
- Added automatic cleanup of empty directories after failed file processing
- Removes directories that were created but ended up with no files

**Added Code**:
```python
if files_processed > 0:
    logging.info(f"Group '{group_label}': {files_processed} files processed")
else:
    # Clean up empty directory if created
    if target_dir.exists():
        try:
            if not any(target_dir.iterdir()):
                target_dir.rmdir()
                logging.debug(f"Removed empty directory: {target_dir}")
        except Exception as e:
            logging.debug(f"Could not remove empty directory {target_dir}: {e}")
```

## Test Results

All 119 existing tests continue to pass:

```
Ran 119 tests in 3.127s

OK

Test Summary
======================================================================
Tests run: 119
Successes: 119
Failures: 0
```

## Examples

### Filename Normalization

| Input | Output |
|-------|--------|
| `5 Batman` | `batman_0005` |
| `10 Spider-Man` | `spider_man_0010` |
| `001 Wolverine Origins` | `wolverine_origins_0001` |
| `Batman 5` | `batman_0005` |
| `Spider-Man Vol 2 #15` | `spider_man_vol_0002_0015` |
| `2024 Marvel Knights` | `marvel_knights_2024` |

### Directory Name Sanitization

| Input | Output |
|-------|--------|
| `5_batman` | `batman_0005` |
| `10_spider_man` | `spider_man_0010` |
| `123` (pure numeric) | `Series_0123` |
| `456_abc` | `abc_0456` |
| `abc_789` | `abc_0789` (already at end) |
| `batman_0005` | `batman_0005` (no change) |

## Configuration

The behavior is controlled by the `move_numbers_to_end` setting in `comic_sorter_config.yaml`:

```yaml
normalization:
  # Move numbers in filename to end and pad to 4 digits
  move_numbers_to_end: true  # Default: true
```

## Benefits

1. **Consistent Naming**: All files and directories now follow alphabetic-first naming
2. **Better Sorting**: Files sort alphabetically by series name, not by issue number
3. **No Empty Directories**: Failed operations don't leave empty directories behind
4. **Pure Numeric Handling**: Directories like `123` become `Series_0123` (more descriptive)
5. **Backward Compatible**: Existing functionality preserved, all tests pass

## Files Modified

- `comic_sorter.py` (3 methods updated):
  - `Normalizer.sanitize_dir_name()` (lines ~907-936)
  - `FileGrouper.get_group_label()` (lines ~3976-4000)
  - `FileOperator._process_group()` (lines ~4115-4120)

## Testing

A new test script `test_number_handling.py` demonstrates the behavior:

```bash
python test_number_handling.py
```

This shows examples of both filename and directory normalization.

---

**Version**: 2.0.0  
**Date**: December 23, 2025  
**Status**: ✅ Implemented and Tested
