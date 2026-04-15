# Comic Sorter - Production Usage Guide

## Overview

The Comic Sorter is a production-ready Python application that recursively scans directories, finds comic book files in any subdirectory, and organizes them into a flattened group-based structure.

## Key Features

### 1. Recursive Subdirectory Scanning ✅
- Scans source directory and ALL subdirectories automatically
- No depth limit - finds files at any nesting level
- Example:
  ```
  source/
    series_a/volume1/issue1.cbz      ← Found
    series_b/vol2/chapter3/pg1.cbr   ← Found
    nested/deep/path/comic.cbz       ← Found
  ```

### 2. Flattened Output Structure ✅
- **Source subdirectories are ignored** when organizing files
- Files are moved to group directories based on similarity, NOT source location
- Example:
  ```
  Input:
    source/folder_a/batman_1.cbz
    source/folder_b/batman_2.cbz
    source/other/batman_3.cbz
  
  Output:
    destination/batman/
      batman_0001.cbz  ← All grouped together
      batman_0002.cbz
      batman_0003.cbz
  ```

### 3. Smart Group-Based Organization ✅
- Files grouped by **content similarity**, not directory structure
- Creates subdirectories in destination per group name
- Groups are named using common words from filenames
- Example:
  ```
  destination/
    batman/           ← All Batman comics
    spider_man/       ← All Spider-Man comics  
    x_men/            ← All X-Men comics
    Series_0123/      ← Numeric-only names get "Series_" prefix
  ```

### 4. Automatic Conflict Resolution ✅
- Handles duplicate filenames automatically
- Appends `_1`, `_2`, etc. to conflicting files
- Logs collisions for review
- Example:
  ```
  Input:
    source/path1/issue.cbz
    source/path2/issue.cbz
  
  Output:
    destination/group_name/
      issue.cbz
      issue_1.cbz  ← Auto-renamed to avoid collision
  ```

### 5. Empty Directory Cleanup ✅
- Removes empty directories after processing (when enabled)
- Cleans both source and destination
- Example:
  ```
  Before:
    source/empty_folder/       ← No files here
    source/series/issue.cbz
  
  After processing (with --prune-empty):
    source/empty_folder/       ← Removed
    source/series/             ← Removed (empty after moving file)
  ```

## Production Usage Examples

### Basic Usage - Organize Comics

```bash
# Scan all subdirectories, organize by similarity
python comic_sorter.py --source /comics --destination /organized

# Result:
# /organized/
#   ├── batman/              ← Created based on group
#   │   ├── batman_0001.cbz
#   │   ├── batman_0002.cbz
#   │   └── batman_0003.cbz
#   ├── spider_man/
#   │   └── spider_man_vol_0001_0015.cbz
#   └── x_men/
#       ├── x_men_0010.cbz
#       └── x_men_0011.cbz
```

### Demo Mode - Preview Changes

```bash
# See what would happen WITHOUT making changes
python comic_sorter.py --source /comics --destination /organized --demo

# Output shows:
# [DEMO] Would create directory: /organized/batman
# [DEMO] Would move: subfolder/batman_1.cbz -> /organized/batman/batman_0001.cbz
```

### Copy Mode - Keep Originals

```bash
# Copy files instead of moving them
python comic_sorter.py --source /comics --destination /organized --mode copy
```

### Verbose Output - See Details

```bash
# Show all operations including subdirectory scanning
python comic_sorter.py --source /comics --destination /organized --verbose
```

### Clean Up Empty Directories

```bash
# Remove empty directories after moving files
python comic_sorter.py --source /comics --destination /organized --prune-empty
```

## How It Works

### Phase 1: Recursive Scanning
```
Input:  /comics/
        ├── series_a/
        │   ├── vol1/issue1.cbz    ← Depth 2
        │   └── vol2/issue2.cbz    ← Depth 2
        └── series_b/
            └── deep/
                └── nested/
                    └── issue3.cbz  ← Depth 4

Process: Scan ALL subdirectories recursively (no depth limit)

Result: Found 3 files from various subdirectory depths
```

### Phase 2: Grouping Analysis
```
Files found:
  - series_a/vol1/issue1.cbz    → Normalized: batman_0001
  - series_a/vol2/issue2.cbz    → Normalized: batman_0002  
  - series_b/deep/.../issue3.cbz → Normalized: batman_0003

Analysis: All files have "batman" in common

Group: "batman" (source paths ignored, grouped by content)
```

### Phase 3: Flattened Organization
```
Create: /organized/batman/

Move (source path ignored, flat structure):
  series_a/vol1/issue1.cbz    → batman/batman_0001.cbz
  series_a/vol2/issue2.cbz    → batman/batman_0002.cbz
  series_b/deep/.../issue3.cbz → batman/batman_0003.cbz

Result: All files in same group directory, subdirectories flattened
```

### Phase 4: Cleanup (if enabled)
```
Check source directories:
  series_a/vol1/  ← Empty after moving files → REMOVE
  series_a/vol2/  ← Empty after moving files → REMOVE
  series_a/       ← Empty after removing subdirs → REMOVE
  series_b/deep/nested/ ← Empty → REMOVE
  series_b/deep/  ← Empty → REMOVE
  series_b/       ← Empty → REMOVE

Result: Clean source directory with only remaining files
```

## Configuration Options

### Directory Behavior

```yaml
# comic_sorter_config.yaml

# Enable empty directory removal
advanced:
  prune_empty_dirs: true

# Number handling (affects directory names)
normalization:
  move_numbers_to_end: true  # "5_batman" → "batman_0005"
```

### Command Line Override

```bash
# Override config file settings
python comic_sorter.py \
  --source /comics \
  --destination /organized \
  --prune-empty \              # Enable cleanup
  --no-move-numbers \          # Disable number moving
  --mode copy                  # Copy instead of move
```

## Logging and Output

### Standard Output
```
================================================================================
Comic Book Sorter v2.0.0 - Production Release
================================================================================
Source: /comics
Destination: /organized
Mode: MOVE
Grouping: word_based
Recursive scan: ENABLED (all subdirectories will be scanned)
Output structure: FLATTENED (subdirs ignored, files grouped by similarity)
Scanning directory recursively: /comics
Looking for extensions: .cb7, .cba, .cbr, .cbt, .cbz
Found 150 matching files
  └─ 125 files found in subdirectories (will be flattened)
Processing 25 groups...
Group 'batman': 45 files processed (3 renamed to avoid collisions)
Group 'spider_man': 30 files processed
...
Processed 25 groups, moved 150 files
Cleaning up empty directories...
Removed 18 empty directories
```

### Verbose Mode (--verbose)
```
DEBUG: Created/verified directory: /organized/batman
DEBUG: Moved: batman_01.cbz -> /organized/batman/batman_0001.cbz
DEBUG: Name collision resolved: issue.cbz -> issue_1.cbz
DEBUG: Removed empty directory: /comics/old_folder
```

## File Naming

### Input Normalization
- Leading numbers moved to end: `5 Batman` → `batman_0005`
- Special characters replaced: `Batman #5` → `batman_0005`
- Volume/issue preserved: `Vol 2 #15` → `vol_0002_0015`
- Spaces become underscores: `Spider Man` → `spider_man`

### Collision Resolution
- First file: `batman.cbz`
- Second file with same name: `batman_1.cbz`
- Third file with same name: `batman_2.cbz`

## Error Handling

### Path Validation
```bash
# Prevents dangerous operations
Error: Source directory does not exist: /nonexistent
Error: Destination cannot be inside source
Error: Source cannot be inside destination
```

### Safe Operations
- All file operations wrapped in try-except
- Failed operations logged but don't stop processing
- Empty directories cleaned up if operations fail
- Demo mode available for testing

## Performance

### Parallel Processing
- Automatic CPU/GPU detection
- Multi-threaded or multi-process execution
- Configurable worker count

```bash
# Use 8 parallel workers
python comic_sorter.py --source /comics --destination /organized --max-workers 8
```

### Progress Tracking
- Real-time progress bars (tqdm)
- Periodic status updates
- File counts and statistics
- Can be disabled with `--no-progress`

## Best Practices

1. **Always use demo mode first**
   ```bash
   python comic_sorter.py --source /comics --destination /organized --demo
   ```

2. **Start with copy mode for safety**
   ```bash
   python comic_sorter.py --source /comics --destination /organized --mode copy
   ```

3. **Enable verbose logging for troubleshooting**
   ```bash
   python comic_sorter.py --source /comics --destination /organized --verbose
   ```

4. **Backup important data before using move mode**
   ```bash
   # Create backup first
   cp -r /comics /comics_backup
   # Then process
   python comic_sorter.py --source /comics --destination /organized --mode move
   ```

5. **Review collision warnings**
   - Check log files for renamed files
   - Verify no important files were auto-renamed

## Troubleshooting

### "No files found"
- Check file extensions match configuration
- Verify subdirectories are readable
- Use `--verbose` to see scanning details

### "Name collisions"
- Review log for collision warnings
- Files are automatically renamed (safe)
- Consider more specific grouping threshold

### "Empty groups created"
- Check grouping method and threshold
- Adjust `--threshold` value (0-100)
- Review group labels in logs

### "Permission errors"
- Verify read access to source
- Verify write access to destination
- Check file ownership and permissions

---

**Version**: 2.0.0  
**Status**: ✅ Production Ready  
**Last Updated**: December 23, 2025
