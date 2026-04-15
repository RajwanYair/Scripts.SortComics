# Quick Command Reference

This file contains the most commonly used commands for quick copy-paste access.

## Installation Commands

### Install All Dependencies (Windows)
```cmd
"C:\Users\ryair\AppData\Local\Python\bin\python3.exe" -m pip install -r requirements.txt --break-system-packages
```

### Install All Dependencies (WSL/Linux)
```bash
pip3 install -r requirements.txt --break-system-packages
```

### Install Individual Packages
```bash
# Core dependencies
pip install pyyaml --break-system-packages
pip install rapidfuzz --break-system-packages
pip install python-slugify --break-system-packages
pip install tqdm --break-system-packages
pip install img2pdf --break-system-packages
pip install Pillow --break-system-packages
pip install googletrans==4.0.0rc1 --break-system-packages

# Development dependencies
pip install pytest pytest-cov coverage hypothesis --break-system-packages
```

## Testing Commands

### Run Main Test Suite (Windows)
```cmd
"C:\Users\ryair\AppData\Local\Python\bin\python3.exe" test_comic_sorter.py
```

### Run Main Test Suite (Linux/WSL)
```bash
python3 test_comic_sorter.py
```

### Run with Summary Only (Windows)
```cmd
"C:\Users\ryair\AppData\Local\Python\bin\python3.exe" test_comic_sorter.py 2>&1 | findstr /C:"Ran " /C:"OK" /C:"FAILED" /C:"Tests run" /C:"Successes"
```

### Run with Summary Only (Linux/WSL)
```bash
python3 test_comic_sorter.py 2>&1 | grep -E "Ran |OK|FAILED|Tests run|Successes"
```

### Run Archived Tests
```bash
# Original tests
python tests/test_comic_sorter_original.py

# Extended tests
python tests/test_comic_sorter_extended.py

# Performance tests
python tests/test_performance.py
```

## Project Navigation

### Navigate to Project (Windows CMD)
```cmd
cd "c:\Users\ryair\OneDrive - Intel Corporation\Documents\MyScripts\Scripts.SortComics"
```

### Navigate to Project (WSL/Linux)
```bash
cd '/mnt/c/Users/ryair/OneDrive - Intel Corporation/Documents/MyScripts/Scripts.SortComics'
```

## Using Comic Sorter

### Show Help
```bash
python comic_sorter.py --help
```

### Basic Usage
```bash
python comic_sorter.py -s /source/path -d /destination/path
```

### Common Options
```bash
# Move files (default is copy)
python comic_sorter.py -s /source -d /dest --mode move

# With verbose output
python comic_sorter.py -s /source -d /dest -v

# Demo mode (no changes)
python comic_sorter.py -s /source -d /dest --demo

# Convert formats
python comic_sorter.py -s /source -d /dest --convert-format pdf

# Deduplicate by size
python comic_sorter.py -s /source -d /dest --resolve-format-dupes
```

## File Organization

### View Root Directory
```cmd
# Windows
dir /b | findstr /V ".pytest .mypy .github .hypothesis htmlcov archive __pycache__"

# Linux
ls -1 | grep -v ".pytest\|.mypy\|.github\|.hypothesis\|htmlcov\|archive\|__pycache__"
```

### Count Files in Subdirectories
```cmd
# Windows
echo Tests: && dir /b tests\ 2>nul | find /c ".py"
echo Docs: && dir /b docs\ 2>nul | find /c ".md"
echo Scripts: && dir /b scripts\ 2>nul | find /c "."

# Linux
echo "Tests: $(ls -1 tests/*.py 2>/dev/null | wc -l)"
echo "Docs: $(ls -1 docs/*.md 2>/dev/null | wc -l)"
echo "Scripts: $(ls -1 scripts/* 2>/dev/null | wc -l)"
```

## Coverage Commands

### Run with Coverage
```bash
python -m coverage run test_comic_sorter.py
python -m coverage report
python -m coverage html
```

### Quick Coverage Check
```bash
python scripts/coverage_check.py
```

### Full Coverage Run
```bash
python scripts/run_coverage.py
```

## Git Commands

### Check Status
```bash
git status
git log --oneline -5
```

### Commit Changes
```bash
git add .
git commit -m "Description of changes"
git push origin main
```

### Create Branch
```bash
git checkout -b feature/new-feature
git push -u origin feature/new-feature
```

## Python Version Check

### Windows
```cmd
"C:\Users\ryair\AppData\Local\Python\bin\python3.exe" --version
where python3.exe
```

### Linux/WSL
```bash
python3 --version
which python3
```

## Troubleshooting

### Reinstall Dependencies
```bash
pip install -r requirements.txt --force-reinstall --break-system-packages
```

### Clear Python Cache
```cmd
# Windows
del /s /q __pycache__
del /s /q *.pyc

# Linux
find . -type d -name __pycache__ -exec rm -rf {} +
find . -type f -name "*.pyc" -delete
```

### Check Installed Packages
```bash
pip list | grep -E "yaml|rapidfuzz|slugify|tqdm|img2pdf|Pillow"
```

## Project Structure Commands

### Create Backup
```bash
# Full project backup
tar -czf comic_sorter_backup_$(date +%Y%m%d).tar.gz --exclude='.git' --exclude='__pycache__' --exclude='.pytest_cache' .
```

### Clean Build Artifacts
```bash
# Remove all build/test artifacts
rm -rf htmlcov/ .coverage .pytest_cache/ __pycache__/ .hypothesis/
```

---

**Quick Access:** Save this file for easy command reference during development.
