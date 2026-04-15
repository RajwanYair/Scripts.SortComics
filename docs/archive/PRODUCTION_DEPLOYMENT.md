# Production Deployment Checklist - v2.0.0

**Document Version:** 1.0  
**Release:** v2.0.0  
**Date:** December 7, 2025  
**Status:** Production Ready ✅

---

## 📋 Pre-Deployment Checklist

### System Requirements

#### Minimum Requirements
- [ ] **Python Version:** 3.6 or higher installed
- [ ] **Operating System:** Windows 10+, Linux (any dist), macOS 10.12+, or WSL
- [ ] **RAM:** 2GB available memory
- [ ] **Disk Space:** 100MB free space (plus space for comic files)
- [ ] **Permissions:** Read/write access to source and destination directories

#### Recommended Requirements
- [ ] **Python Version:** 3.8 or higher
- [ ] **CPU:** Quad-core processor or better
- [ ] **RAM:** 4GB+ available memory
- [ ] **Disk Space:** 1GB+ free space
- [ ] **SSD Storage:** Recommended for better performance

#### Check Python Installation
```bash
# Verify Python version (should be 3.6+)
python --version
# OR
python3 --version

# Verify pip is installed
python -m pip --version
```

**Expected Output:**
```
Python 3.8.0 (or higher)
pip 21.0+ from ...
```

---

## 📦 Installation Steps

### Step 1: Download Files

- [ ] Download `comic_sorter.py` (main script, 4,444 lines)
- [ ] Download `test_comic_sorter.py` (optional, for validation)
- [ ] Download `comic_sorter_config.yaml` (configuration template)
- [ ] Download `requirements.txt` (optional, for manual install)

### Step 2: Verify File Integrity

```bash
# Check file sizes (approximate)
# comic_sorter.py should be ~150-200 KB
# test_comic_sorter.py should be ~60-80 KB
# comic_sorter_config.yaml should be ~15-20 KB

# On Windows
dir comic_sorter.py

# On Linux/macOS
ls -lh comic_sorter.py
```

### Step 3: Test Installation

```bash
# Run help to verify script loads
python comic_sorter.py --help

# This should:
# 1. Auto-install dependencies (if needed)
# 2. Display help text
# 3. Show YAML default values
```

**Expected Behavior:**
- Dependencies auto-install on first run
- Help text displays without errors
- Default values shown in option descriptions

### Step 4: Run Test Suite (Optional but Recommended)

```bash
# Run all 119 tests
python test_comic_sorter.py

# Expected output:
# Ran 119 tests in 0.5-1.5s
# OK
```

**Pass Criteria:**
- All 119 tests passing (119/119)
- No errors or failures
- Execution time under 2 seconds

---

## ⚙️ Configuration Setup

### Step 1: Copy Configuration Template

```bash
# The script will use defaults if no config exists
# To customize, copy the template:

# Windows
copy comic_sorter_config.yaml my_config.yaml

# Linux/macOS
cp comic_sorter_config.yaml my_config.yaml
```

### Step 2: Customize Settings (Optional)

Edit `my_config.yaml` to adjust:

#### Critical Settings to Review:
- [ ] **Source/Destination Paths:** Set default directories
- [ ] **Threshold:** Similarity threshold (default: 50)
- [ ] **Grouping Method:** simple/union_find/word_based (default: simple)
- [ ] **Mode:** move/copy/rename (default: move)

#### Performance Settings:
- [ ] **max_workers:** Number of CPU cores to use (default: 4)
- [ ] **use_checkpoints:** Enable resume capability (default: true)
- [ ] **cache_normalizations:** Speed boost (default: true)

#### Feature Toggles:
- [ ] **deduplication:** Enable duplicate detection (default: true)
- [ ] **pdf_conversion:** Enable PDF to CBZ conversion (default: false)
- [ ] **operation_logging:** Enable operation logs (default: true)

### Step 3: Validate Configuration

```bash
# Test with demo mode to validate config
python comic_sorter.py --config my_config.yaml --demo -s ./test -d ./output

# This should:
# 1. Load your config file
# 2. Run in dry-run mode
# 3. Show what would happen
```

---

## 🧪 Pre-Production Testing

### Test 1: Dry-Run Mode

```bash
# Test with sample data WITHOUT making changes
python comic_sorter.py --demo \
  -s /path/to/sample/comics \
  -d /path/to/test/output

# Verify:
# - No actual files moved/copied
# - Preview shows expected groupings
# - No errors displayed
```

**Checklist:**
- [ ] Dry-run completes without errors
- [ ] Preview output looks correct
- [ ] No actual files modified
- [ ] Progress bars display properly

### Test 2: Small Sample Run

```bash
# Test with 10-20 files
python comic_sorter.py \
  -s /path/to/sample/comics \
  -d /path/to/test/output \
  --mode copy

# Use 'copy' mode to preserve originals
```

**Checklist:**
- [ ] Files organized correctly
- [ ] Grouping logic works as expected
- [ ] Directory structure created properly
- [ ] Original files intact (copy mode)

### Test 3: Undo System Test

```bash
# Make changes, then undo
python comic_sorter.py -s ./test -d ./output --mode move

# Then undo
python comic_sorter.py --undo-last

# Verify:
# - Files restored to original locations
# - No data loss
```

**Checklist:**
- [ ] Undo restores files correctly
- [ ] History tracking works
- [ ] No orphaned files

---

## 🚀 Production Deployment

### Step 1: Backup Existing Data

```bash
# CRITICAL: Always backup before processing production data!

# Windows
robocopy /mir "C:\Comics" "C:\Comics_Backup"

# Linux/macOS
rsync -av /path/to/comics /path/to/backup/comics
```

**Backup Checklist:**
- [ ] Full backup of source directory completed
- [ ] Backup verified (spot-check files)
- [ ] Backup location has sufficient space
- [ ] Backup is on separate drive/location

### Step 2: Create Processing Plan

Document your processing strategy:

```yaml
Processing Plan:
  Source: /path/to/production/comics
  Destination: /path/to/organized/comics
  Mode: move  # or copy for safety
  Config: production_config.yaml
  Estimated Files: ~5,000
  Estimated Time: ~15-30 minutes
  Backup Location: /backup/comics_20251207
```

### Step 3: Execute Production Run

```bash
# Use your production configuration
python comic_sorter.py \
  --config production_config.yaml \
  -s /production/comics \
  -d /production/organized \
  --verbose

# Monitor:
# - Progress bars
# - Any error messages
# - Disk space usage
```

**During Execution:**
- [ ] Monitor progress
- [ ] Check for errors in console
- [ ] Verify disk space not filling up
- [ ] Note any warnings

### Step 4: Post-Execution Validation

```bash
# 1. Check operation logs
cat operation_log.json

# 2. Review statistics
# (automatically displayed at end)

# 3. Spot-check organized files
ls -la /production/organized

# 4. Verify file counts
find /production/comics -type f | wc -l
find /production/organized -type f | wc -l
```

**Validation Checklist:**
- [ ] All files accounted for (counts match)
- [ ] No duplicate files in output
- [ ] Directory structure logical
- [ ] File permissions preserved
- [ ] No corrupted files (spot-check)

---

## 📊 Monitoring & Maintenance

### Operation Logging

Logs are saved to `operations/` directory by default:

```
operations/
├── operation_log.json       # JSON format log
├── operation_log.txt        # Human-readable log
├── operation_summary.json   # Summary statistics
└── operation_history.json   # Undo history
```

**Review Logs:**
```bash
# View operation log
cat operations/operation_log.txt

# Check statistics
cat operations/operation_summary.json
```

### Performance Monitoring

Monitor during production runs:

#### Resource Usage:
```bash
# Linux/macOS - monitor during run
htop

# Windows - Task Manager
# CPU: Should use 50-100% (multi-core)
# RAM: 500MB - 2GB typical
# Disk: High I/O during processing
```

#### Expected Performance:
- **Small Collection** (100-500 files): 1-5 minutes
- **Medium Collection** (1,000-5,000 files): 5-30 minutes
- **Large Collection** (10,000+ files): 30-120 minutes

**Performance varies based on:**
- File sizes
- Number of duplicates
- Disk speed (SSD vs HDD)
- CPU cores available

### Troubleshooting Common Issues

#### Issue 1: Slow Performance
```yaml
Problem: Processing takes too long
Solutions:
  - Increase max_workers in config
  - Enable cache_normalizations
  - Use SSD instead of HDD
  - Reduce threshold for faster matching
```

#### Issue 2: Out of Memory
```yaml
Problem: System runs out of RAM
Solutions:
  - Reduce max_workers
  - Process in smaller batches
  - Close other applications
  - Increase system RAM
```

#### Issue 3: Permission Errors
```yaml
Problem: Cannot read/write files
Solutions:
  - Check file permissions
  - Run with appropriate user
  - Verify directory access
  - Check disk space
```

#### Issue 4: Dependency Installation Fails
```yaml
Problem: Auto-install fails
Solutions:
  - Update pip: python -m pip install --upgrade pip
  - Manual install: pip install PyYAML tqdm Pillow
  - Use --user flag: pip install --user PyYAML tqdm Pillow
  - Check internet connection
```

---

## 🔒 Security Considerations

### File Permissions

- [ ] Verify script runs with appropriate user permissions
- [ ] Ensure destination has write access
- [ ] Check source has read access
- [ ] Validate no sensitive data in logs

### Data Safety

- [ ] Always backup before production run
- [ ] Use `--demo` mode first
- [ ] Test undo system works
- [ ] Keep backups for 30+ days
- [ ] Verify no data loss after operations

### Configuration Security

- [ ] Review config file for sensitive paths
- [ ] Don't commit configs with credentials to git
- [ ] Use relative paths when possible
- [ ] Restrict config file permissions (chmod 600)

---

## 📈 Success Metrics

After deployment, verify:

### Functional Success:
- [ ] All files processed without errors
- [ ] Files organized as expected
- [ ] No data loss or corruption
- [ ] Duplicate handling worked correctly
- [ ] Metadata preserved

### Performance Success:
- [ ] Processing time acceptable
- [ ] Resource usage reasonable
- [ ] No system slowdown
- [ ] Logs generated correctly

### Quality Success:
- [ ] Grouping accuracy high (spot-check 20+ groups)
- [ ] Directory structure clean
- [ ] File naming consistent
- [ ] No orphaned files

---

## 🆘 Rollback Procedure

If issues occur during production:

### Immediate Rollback (Using Undo):
```bash
# Undo last operation
python comic_sorter.py --undo-last

# Or undo specific operation
python comic_sorter.py --undo <operation-id>
```

### Full Rollback (Using Backup):
```bash
# Stop processing if running
Ctrl+C

# Restore from backup
# Windows
robocopy /mir "C:\Comics_Backup" "C:\Comics"

# Linux/macOS
rsync -av --delete /backup/comics/ /production/comics/
```

### Rollback Checklist:
- [ ] Stop any running processes
- [ ] Verify backup is complete
- [ ] Clear destination directory (if needed)
- [ ] Restore from backup
- [ ] Verify restoration (file counts)
- [ ] Document what went wrong
- [ ] Review logs before retry

---

## 📞 Support & Resources

### Documentation
- **Release Notes:** [RELEASE_v2.0.0.md](RELEASE_v2.0.0.md)
- **Complete Guide:** [README.md](../README.md)
- **Configuration Help:** See YAML comments
- **Troubleshooting:** [PROJECT_INFO.md](../.github/PROJECT_INFO.md)

### Getting Help
- **GitHub Issues:** Report bugs and feature requests
- **Discussions:** Ask questions
- **Email:** Contact maintainers for enterprise support

### Additional Resources
- **Test Suite:** `python test_comic_sorter.py --help`
- **Verbose Mode:** Use `--verbose` flag for detailed output
- **Demo Mode:** Always test with `--demo` first

---

## ✅ Final Deployment Sign-Off

### Pre-Flight Checklist:
- [ ] Python 3.6+ installed and verified
- [ ] Script downloaded and tested
- [ ] Configuration file reviewed
- [ ] Test suite passed (119/119)
- [ ] Sample data tested successfully
- [ ] Production data backed up
- [ ] Processing plan documented
- [ ] Rollback procedure ready
- [ ] Monitoring in place

### Deployment Approval:
- [ ] Technical lead approval
- [ ] Backup verification complete
- [ ] Risk assessment reviewed
- [ ] Rollback plan tested

### Post-Deployment:
- [ ] Monitor first 24 hours
- [ ] Review logs daily for week 1
- [ ] Collect user feedback
- [ ] Document any issues
- [ ] Plan for v2.1.0 enhancements

---

**Deployment Date:** _______________  
**Deployed By:** _______________  
**Sign-Off:** _______________  

---

**Version:** v2.0.0  
**Document Status:** Production Ready  
**Last Updated:** December 7, 2025
