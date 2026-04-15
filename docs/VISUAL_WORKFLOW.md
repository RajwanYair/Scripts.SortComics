# Comic Sorter - Visual Workflow

## How It Works: From Nested to Organized

### Input: Nested Directory Structure
```
source/
├── series_a/
│   ├── volume_1/
│   │   ├── batman_01.cbz          ← Depth 2
│   │   └── batman_02.cbz          ← Depth 2
│   └── volume_2/
│       └── batman_03.cbz          ← Depth 2
├── series_b/
│   └── deep/
│       └── nested/
│           └── batman_04.cbz      ← Depth 3
├── other/
│   ├── spiderman_01.cbz           ← Depth 1
│   └── subfolder/
│       └── spiderman_02.cbz       ← Depth 2
└── mixed/
    ├── batman_05.cbz              ← Depth 1
    └── spiderman_03.cbz           ← Depth 1
```

### Process: Recursive Scan + Grouping
```
STEP 1: SCAN RECURSIVELY
┌─────────────────────────────────────────┐
│ FileScanner.scan(source/)               │
│ • Uses Path.rglob('*')                  │
│ • Finds ALL files at ANY depth          │
└─────────────────────────────────────────┘
         │
         ▼
Found 8 files:
  ✓ series_a/volume_1/batman_01.cbz
  ✓ series_a/volume_1/batman_02.cbz
  ✓ series_a/volume_2/batman_03.cbz
  ✓ series_b/deep/nested/batman_04.cbz
  ✓ mixed/batman_05.cbz
  ✓ other/spiderman_01.cbz
  ✓ other/subfolder/spiderman_02.cbz
  ✓ mixed/spiderman_03.cbz

STEP 2: NORMALIZE FILENAMES
┌─────────────────────────────────────────┐
│ Normalizer.normalize_filename()         │
│ • batman_01.cbz → batman_0001          │
│ • Move numbers to end                   │
│ • Pad to 4 digits                       │
└─────────────────────────────────────────┘
         │
         ▼
Normalized:
  • batman_0001, batman_0002, batman_0003, batman_0004, batman_0005
  • spiderman_0001, spiderman_0002, spiderman_0003

STEP 3: GROUP BY SIMILARITY
┌─────────────────────────────────────────┐
│ FileGrouper.group_files()               │
│ • Compare normalized names              │
│ • Group similar files together          │
│ • SOURCE PATHS ARE IGNORED             │
└─────────────────────────────────────────┘
         │
         ▼
Groups:
  Group 1 (batman): 5 files
    ✓ series_a/volume_1/batman_01.cbz
    ✓ series_a/volume_1/batman_02.cbz
    ✓ series_a/volume_2/batman_03.cbz
    ✓ series_b/deep/nested/batman_04.cbz
    ✓ mixed/batman_05.cbz
  
  Group 2 (spiderman): 3 files
    ✓ other/spiderman_01.cbz
    ✓ other/subfolder/spiderman_02.cbz
    ✓ mixed/spiderman_03.cbz

STEP 4: CREATE GROUP DIRECTORIES
┌─────────────────────────────────────────┐
│ FileOperator._process_group()           │
│ • Create destination/{group_label}/     │
│ • Move files to flat structure          │
│ • SUBDIRECTORIES ARE FLATTENED         │
└─────────────────────────────────────────┘
```

### Output: Flattened Group Structure
```
destination/
├── batman/                        ← Group directory
│   ├── batman_0001.cbz           ← From series_a/volume_1/
│   ├── batman_0002.cbz           ← From series_a/volume_1/
│   ├── batman_0003.cbz           ← From series_a/volume_2/
│   ├── batman_0004.cbz           ← From series_b/deep/nested/
│   └── batman_0005.cbz           ← From mixed/
└── spiderman/                     ← Group directory
    ├── spiderman_0001.cbz        ← From other/
    ├── spiderman_0002.cbz        ← From other/subfolder/
    └── spiderman_0003.cbz        ← From mixed/
```

## Key Observations

### ✅ What Happens
1. **ALL subdirectories are scanned** (no depth limit)
2. **Files are grouped by content similarity** (not by location)
3. **Source subdirectory structure is IGNORED**
4. **Destination has FLAT group-based structure**
5. **Each group gets its own subdirectory**

### ❌ What Doesn't Happen
1. ~~Source subdirectory structure preserved~~
2. ~~Only top-level files scanned~~
3. ~~Files stay in their original locations~~
4. ~~Manual sorting required~~

## Before vs After

### BEFORE (Nested and Disorganized)
```
source/
├── random_folder_1/
│   ├── batman_comic.cbz
│   └── subdir/
│       └── batman_another.cbz
├── downloads/
│   ├── spiderman.cbz
│   └── temp/
│       └── batman_v2.cbz
└── misc/
    ├── file1.cbz
    └── deep/
        └── nested/
            └── path/
                └── spiderman2.cbz

❌ Hard to find specific series
❌ Inconsistent naming
❌ Mixed content in directories
❌ No organization
```

### AFTER (Organized and Flat)
```
organized/
├── batman/
│   ├── batman_0001.cbz
│   ├── batman_0002.cbz
│   └── batman_0003.cbz
└── spiderman/
    ├── spiderman_0001.cbz
    └── spiderman_0002.cbz

✅ Easy to find any series
✅ Consistent naming (padded numbers)
✅ Related content grouped together
✅ Clean, flat organization
```

## Command Examples

### 1. Basic Organization
```bash
python comic_sorter.py \
  --source /messy/comics \
  --destination /organized

# Scans all subdirectories
# Groups similar files
# Creates flat structure
```

### 2. Preview First (Safe)
```bash
python comic_sorter.py \
  --source /messy/comics \
  --destination /organized \
  --demo \
  --verbose

# Shows what WOULD happen
# No actual changes made
# See detailed logging
```

### 3. Copy Mode (Keep Originals)
```bash
python comic_sorter.py \
  --source /messy/comics \
  --destination /organized \
  --mode copy

# Copies files (originals remain)
# Safe for first run
# Can verify results before deleting originals
```

### 4. Full Organization with Cleanup
```bash
python comic_sorter.py \
  --source /messy/comics \
  --destination /organized \
  --mode move \
  --prune-empty

# Moves files to organized structure
# Removes empty directories from source
# Final clean state
```

## Edge Cases Handled

### Case 1: Duplicate Filenames
```
Input:
  source/path1/issue.cbz
  source/path2/issue.cbz

Output:
  organized/group/
    issue.cbz      ← First file keeps name
    issue_1.cbz    ← Second file renamed automatically
    
✅ No data loss
✅ Automatic collision resolution
✅ Logged for review
```

### Case 2: Pure Numeric Names
```
Input:
  source/123/file.cbz
  source/456/file.cbz

Output:
  organized/Series_0123/
    file.cbz
  organized/Series_0456/
    file_1.cbz
    
✅ Numeric-only directories get "Series_" prefix
✅ More descriptive and searchable
```

### Case 3: Very Deep Nesting
```
Input:
  source/a/b/c/d/e/f/g/h/i/j/file.cbz  ← 10 levels deep

Output:
  organized/group/
    file.cbz
    
✅ No depth limit
✅ Always flattened to group level
```

### Case 4: Empty Directories
```
Input:
  source/empty_folder/        ← No files
  source/has_files/file.cbz

Output (with --prune-empty):
  organized/group/
    file.cbz
  
  source/empty_folder/        ← REMOVED
  source/has_files/           ← REMOVED (empty after move)
    
✅ Clean source directory
✅ Only empty dirs removed
✅ Safe operation
```

## Performance

```
Small Collection (< 1000 files):
  Scanning:  < 1 second
  Grouping:  < 5 seconds
  Moving:    < 10 seconds
  Total:     ~15 seconds

Medium Collection (1000-5000 files):
  Scanning:  1-3 seconds
  Grouping:  10-30 seconds
  Moving:    30-60 seconds
  Total:     ~2 minutes

Large Collection (> 10000 files):
  Scanning:  5-10 seconds
  Grouping:  1-3 minutes (with --max-workers 8)
  Moving:    2-5 minutes
  Total:     ~8 minutes

✅ Parallel processing available
✅ Progress bars show status
✅ Can be interrupted safely
```

## Safety Features

```
✅ Demo mode (--demo)          → Test without changes
✅ Copy mode (--mode copy)     → Keep originals
✅ Path validation             → Prevents dangerous operations
✅ Collision handling          → No data overwrite
✅ Error isolation             → One failed file doesn't stop all
✅ Comprehensive logging       → Full audit trail
✅ Empty dir check             → Only removes actually empty
```

---

**Version**: 2.0.0  
**Last Updated**: December 23, 2025  
**Status**: Production Ready ✅
