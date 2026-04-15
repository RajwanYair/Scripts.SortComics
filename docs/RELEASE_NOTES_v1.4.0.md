# Release Notes - v1.4.0

**Release Date**: 2024

## Overview

Version 1.4.0 focuses on improving the user experience by making the script more executable-friendly and ensuring all default values are managed through YAML configuration.

## New Features

### 1. Executable Launchers (Windows)
- **`comic_sorter.bat`** - Batch file launcher for Windows
- **`comic_sorter.cmd`** - CMD file launcher for Windows
- Run the script without typing "python" prefix: `comic_sorter --help`
- Automatically finds and executes comic_sorter.py with Python

### 2. Dynamic Help Text
- `--help` now displays actual default values from `comic_sorter_config.yaml`
- No more guessing what the defaults are
- Help text shows which YAML file is being used for defaults
- Examples updated to use executable launcher syntax

### 3. YAML-Driven Configuration
- **All default values** now sourced from YAML configuration file
- Removed hardcoded `DEFAULT_CONFIG` dictionary from Python code
- Added `load_default_config()` function to read YAML at startup
- Ensures consistency between documentation and actual behavior

## Improvements

### Configuration Management
- Single source of truth: `comic_sorter_config.yaml`
- Python code no longer contains duplicate default values
- CLI argument defaults dynamically loaded from YAML
- Easier to maintain and update defaults

### User Experience
- **Windows**: Simply run `comic_sorter` instead of `python comic_sorter.py`
- **Linux/macOS**: Use `./comic_sorter.py` after `chmod +x comic_sorter.py`
- Help text shows actual configured defaults, not hardcoded values
- Examples in help text reflect executable usage

## Technical Details

### Code Changes
- **Load Defaults Function**: `load_default_config()` reads YAML and returns config dict
- **Main Function Update**: Loads defaults at startup and uses them in argparse help text
- **Version Bump**: Updated from 1.3.0 to 1.4.0
- **Parser Defaults**: `parser.set_defaults()` now uses YAML values

### File Structure
```
comic_sorter.py         # Main script (v1.4.0)
comic_sorter.bat        # Windows batch launcher (NEW)
comic_sorter.cmd        # Windows CMD launcher (NEW)
comic_sorter_config.yaml # Single source of truth for defaults
README.md               # Updated for v1.4.0
docs/                   # Documentation files
archive/                # Legacy scripts
```

## Migration Guide

### For End Users
No changes required! The script works exactly as before, but now:
1. You can run `comic_sorter` instead of `python comic_sorter.py` (Windows)
2. Help text shows your actual YAML defaults
3. All defaults come from the YAML file

### For Developers
If you've been modifying defaults:
- **Old Way**: Edit `DEFAULT_CONFIG` dictionary in comic_sorter.py
- **New Way**: Edit `comic_sorter_config.yaml` file
- The Python code now reads from YAML automatically

## Compatibility

- **Python**: 3.6+ (unchanged)
- **Operating Systems**: Windows, Linux, macOS (unchanged)
- **YAML File**: Required (must be in same directory as script)
- **Backward Compatible**: All CLI arguments work exactly the same

## What's Next?

Future enhancements may include:
- PowerShell launcher for Windows
- Shell script launcher for Linux/macOS
- System-wide installation option
- Package manager distribution (pip, chocolatey, brew)

## Upgrade Instructions

1. Download the new files:
   - `comic_sorter.py` (v1.4.0)
   - `comic_sorter.bat` (new)
   - `comic_sorter.cmd` (new)

2. Ensure your `comic_sorter_config.yaml` has all required options
   - The script will warn if any are missing

3. On Windows, you can now run:
   ```cmd
   comic_sorter --source ./comics --destination ./organized
   ```

4. On Linux/macOS, make executable:
   ```bash
   chmod +x comic_sorter.py
   ./comic_sorter.py --source ./comics --destination ./organized
   ```

## Known Issues

None at this time.

## Credits

Thanks to all users who requested easier execution and better help text!
