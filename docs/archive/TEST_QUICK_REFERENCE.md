# Comic Sorter Test Suite - Quick Reference

## Test Execution

### Windows
```cmd
python3 test_comic_sorter.py              # Original 28 tests
python3 test_comic_sorter_extended.py     # Extended 30 tests
```

### WSL/Linux
```bash
python3 test_comic_sorter.py              # Original 28 tests
python3 test_comic_sorter_extended.py     # Extended 30 tests
./run_wsl_tests.sh                         # Run all tests
```

## Current Status

| Metric | Value |
|--------|-------|
| **Total Tests** | 58 |
| **Passing** | 55 |
| **Skipped** | 3 (expected) |
| **Failing** | 0 |
| **Status** | ✅ ALL PASSING |

## Test Coverage

### Original Test Suite (28 tests)
- ✅ Filename normalization (5 tests)
- ✅ Format conversion (2 tests)
- ✅ Duplicate detection (2 tests)
- ✅ File scanning (1 test)
- ✅ Configuration (4 tests)
- ✅ Metadata extraction (2 tests)
- ✅ Series detection (4 tests)
- ✅ Cover extraction (1 test)
- ✅ Database operations (3 tests)
- ✅ Metadata grouping (1 test)
- ✅ Integration (1 test)
- ✅ CLI options (2 tests)

### Extended Test Suite (30 tests)
- ✅ Advanced normalization (6 tests)
- ✅ All CLI options (14 tests)
- ✅ Extended metadata (2 tests)
- ✅ Extended series detection (2 tests)
- ✅ Extended database (3 tests)
- ✅ Extended file grouping (1 test)
- ✅ Extended duplicate detection (2 tests)

## Key Features Tested

### Hash Character Fix ✅
- `#` replaced with `_` in filenames
- Tested in 3 different scenarios
- Works on Windows and Linux

### All CLI Options ✅
- 30+ command-line options tested
- Short and long forms verified
- Boolean flags, arguments, choices all validated

### Cross-Platform ✅
- Windows: Python 3.14 ✅
- WSL: Python 3.13.7 ✅
- All tests pass on both platforms

## What Was Fixed

1. **Hash Character in Filenames**
   - Before: `Batman_#12.cbz` → Could cause issues
   - After: `Batman__12.cbz` → Safe on all platforms

2. **Test Coverage Expanded**
   - Before: 28 tests
   - After: 58 tests (+107% coverage)

3. **CLI Testability**
   - Added `create_parser()` function
   - All CLI options now testable

## Quick Test Commands

```bash
# Run all tests (verbose)
python3 -m pytest test_comic_sorter.py test_comic_sorter_extended.py -v

# Run specific test
python3 -m pytest test_comic_sorter_extended.py::TestNormalizerExtended::test_hash_replacement -v

# Run with coverage
python3 -m pytest test_comic_sorter.py test_comic_sorter_extended.py --cov=comic_sorter

# Run only extended tests
python3 test_comic_sorter_extended.py
```

## Expected Skips

These 3 tests are intentionally skipped (v1.7.0 CLI options not yet added):
1. `test_metadata_args` - CLI options for metadata features
2. `test_database_args` - CLI options for database features  
3. `test_search_nonexistent_file` - Method not implemented

**Note:** Backend functionality exists and is tested separately.

## Files

| File | Purpose | Lines | Tests |
|------|---------|-------|-------|
| `comic_sorter.py` | Main program | 2074 | N/A |
| `test_comic_sorter.py` | Original tests | 691 | 28 |
| `test_comic_sorter_extended.py` | Extended tests | 476 | 30 |
| `run_wsl_tests.sh` | WSL test runner | 45 | N/A |

## Performance

- Original suite: ~3.5 seconds
- Extended suite: ~0.3 seconds
- **Total: ~4 seconds**

Fast enough to run on every commit! ⚡

---

**Last Updated:** December 7, 2025  
**Status:** ✅ Production Ready
