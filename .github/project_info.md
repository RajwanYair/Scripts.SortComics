# Comic Book Sorter - Project Information

**Version:** v1.12.0  
**Status:** ✅ Production Ready  
**Last Updated:** December 7, 2025  
**Test Coverage:** 119/119 (100%)  

This file contains all essential project configuration and command references for quick access during development and testing.

## Current Project Status

- **Lines of Code:** 4,417
- **Features:** 35+ (all configurable)
- **Config Options:** 70+ YAML settings
- **Supported Formats:** 20+
- **Platforms:** Windows, WSL, Linux
- **Quality:** Enterprise-grade, production-ready

## Python Environment

### Verified Python Versions
- **Windows**: Python 3.14 (primary), Python 3.13.7
- **WSL/Linux**: Python 3.13.7, Python 3.12, 3.11, 3.10
- **Minimum Required**: Python 3.6+

### Python Executable Paths

#### Windows
```cmd
# Primary Python executable
C:\Users\ryair\AppData\Local\Python\bin\python3.exe

# Alternative locations
C:\Users\ryair\AppData\Local\Microsoft\WindowsApps\python3.exe

# Find Python
where python3.exe
where python.exe
```

#### Linux/WSL
```bash
# Standard paths
/usr/bin/python3
python3

# Find Python
which python3
python3 --version
```

## Package Installation

### Automatic Installation (Recommended)
The script automatically installs missing packages using multiple strategies:
1. Standard pip install
2. User-space install (--user)
3. Break system packages (--break-system-packages) for system-managed Python

Just run the script - it handles dependencies automatically!

### Manual Installation
```bash
# Windows
pip install -r requirements.txt --user

# Linux/WSL
pip3 install -r requirements.txt --user
```

### System-Wide Installation (Break System Packages)
```bash
# When system-managed Python requires override
pip install -r requirements.txt --break-system-packages

# WSL/Linux
pip3 install -r requirements.txt --break-system-packages

# Windows (full path)
"C:\Users\ryair\AppData\Local\Python\bin\python3.exe" -m pip install -r requirements.txt --break-system-packages
```

### Individual Package Installation
```bash
# Install specific package
pip install pyyaml --break-system-packages
pip install rapidfuzz --break-system-packages
pip install tqdm --break-system-packages
```

## Required Dependencies

### Core Dependencies (Always Required)
```
pyyaml>=6.0                    # YAML configuration support
```

### Performance Dependencies (Recommended)
```
rapidfuzz>=3.0.0               # Fast fuzzy string matching
python-slugify>=8.0.0          # Filename normalization
tqdm>=4.65.0                   # Progress bars
```

### Format Conversion Dependencies
```
img2pdf>=0.4.4                 # Image to PDF conversion
Pillow>=10.0.0                 # Image processing
```

### Translation Dependencies (Optional)
```
googletrans==4.0.0rc1          # Translation support
```

### Optional Dependencies (Advanced)
```
rarfile>=4.0                   # .cbr file support (requires unrar)
ebooklib>=0.18                 # EPUB metadata extraction
PyPDF2>=3.0.0                  # PDF metadata extraction
msoffcrypto-tool>=5.0.0        # Office file decryption
```

### Development Dependencies (Testing)
```
pytest>=7.4.0                  # Test framework
pytest-cov>=4.1.0              # Coverage plugin
coverage>=7.2.0                # Coverage measurement
hypothesis>=6.82.0             # Property-based testing
```

## Testing Commands

### Run All Tests
```bash
# Windows
python test_comic_sorter.py

# Linux/WSL
python3 test_comic_sorter.py

# With full path (Windows)
"C:\Users\ryair\AppData\Local\Python\bin\python3.exe" test_comic_sorter.py
```

### Run Tests with Filtering
```bash
# Show only summary
python test_comic_sorter.py 2>&1 | findstr /C:"Ran " /C:"OK" /C:"FAILED"

# WSL filtering
python3 test_comic_sorter.py 2>&1 | grep -E "Ran |OK|FAILED"
```

### Run Specific Test Suites
```bash
# Unit tests only
python test_comic_sorter.py

# Performance tests
python tests/test_performance.py

# Integration tests
python tests/test_integration.py

# All archived tests
python tests/test_comic_sorter_original.py
python tests/test_comic_sorter_extended.py
```

### Run with Coverage
```bash
# Generate coverage report
python -m coverage run test_comic_sorter.py
python -m coverage report
python -m coverage html

# Quick coverage check
python scripts/coverage_check.py

# Full coverage run
python scripts/run_coverage.py
```

## Project Structure

### Root Files (Essential)
```
comic_sorter.py              # Main script (2074 lines)
test_comic_sorter.py         # Consolidated tests (50 tests)
README.md                    # Primary documentation
requirements.txt             # Python dependencies
comic_sorter_config.yaml     # Configuration file
```

### Subdirectories
```
tests/                       # Archived test files (6 files)
docs/                        # Documentation (40+ files)
scripts/                     # Helper scripts (13 files)
.github/                     # CI/CD and project info
```

## Quick Commands Reference

### Windows CMD
```cmd
# Navigate to project
cd "c:\Users\ryair\OneDrive - Intel Corporation\Documents\MyScripts\Scripts.SortComics"

# Install dependencies
python -m pip install -r requirements.txt --break-system-packages

# Run tests
python test_comic_sorter.py

# Check structure
dir /b

# Run main script
python comic_sorter.py --help
```

### WSL/Linux Bash
```bash
# Navigate to project
cd '/mnt/c/Users/ryair/OneDrive - Intel Corporation/Documents/MyScripts/Scripts.SortComics'

# Install dependencies
pip3 install -r requirements.txt --break-system-packages

# Run tests
python3 test_comic_sorter.py

# Check structure
ls -la

# Run main script
python3 comic_sorter.py --help
```

## Git Commands

### Repository Status
```bash
git status
git log --oneline -10
git branch -a
```

### Commit and Push
```bash
git add .
git commit -m "Description of changes"
git push origin main
```

## CI/CD Information

### GitHub Actions Workflows
- `.github/workflows/tests.yml` - Main test pipeline
- `.github/workflows/release.yml` - Release automation
- `.github/workflows/weekly.yml` - Scheduled tests

### Platforms Tested
- Ubuntu (latest, 20.04)
- Windows (latest, 2022, 2019)
- macOS (latest, 11, 12)

### Python Versions Tested
- 3.7, 3.8, 3.9, 3.10, 3.11, 3.12

## Version Information

### Current Version: 1.6.0 (Production)
- Format conversion support
- Size-based deduplication
- Short CLI options
- Unit test suite
- Consolidated documentation

### Development Version: 1.7.0 (Testing Focus)
- Comprehensive test infrastructure (84 tests)
- Performance benchmarks
- Integration tests
- Property-based testing
- CI/CD automation
- Code coverage tracking (35.9% baseline)

### Planned Version: 1.8.0 (Feature Enhancements)
- Enhanced metadata extraction
- Cover extraction improvements
- Database backend optimization
- Smart series detection enhancements
- GUI interface (planned)

## Troubleshooting

### Python Not Found
```bash
# Windows - Find Python
where python3.exe
where python.exe

# Linux - Find Python
which python3
python3 --version
```

### Permission Errors
```bash
# Use --user flag
pip install package --user

# Or break system packages
pip install package --break-system-packages
```

### Import Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall --break-system-packages
```

### Test Failures
```bash
# Run with verbose output
python test_comic_sorter.py -v

# Check specific test
python -m unittest test_comic_sorter.TestClassName.test_method_name
```

## Contact and Support

### Documentation
- Main: `README.md`
- Detailed: `docs/DOCUMENTATION.md`
- Quick Start: `docs/QUICK_START.md`
- Changelog: `docs/CHANGELOG.md`

### Issues and Bugs
Report via GitHub Issues or check `docs/` for troubleshooting guides.

---

**Last Updated:** December 2024  
**Maintainer:** Comic Sorting Project  
**License:** MIT
