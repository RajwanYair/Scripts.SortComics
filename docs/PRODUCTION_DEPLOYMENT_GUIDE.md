# Production Deployment Guide
**Comic Book Sorter v2.0.0**  
**Last Updated**: December 23, 2025

---

## 🚀 Quick Deployment (30 seconds)

### For End Users

1. **Download 2 files**:
   - `comic_sorter.py` (main script)
   - `comic_sorter_config.yaml` (configuration)

2. **Run**:
   ```bash
   python comic_sorter.py --source /your/comics --destination /organized
   ```

3. **Done!** Dependencies auto-install on first run.

---

## 📋 Pre-Deployment Checklist

### System Requirements
- ✅ **Python**: 3.6+ (recommended: 3.8+)
- ✅ **RAM**: 1GB minimum, 4GB recommended
- ✅ **Storage**: Depends on collection size
- ✅ **OS**: Windows, Linux, macOS, WSL

### Verification Steps

```bash
# 1. Check Python version
python --version
# Expected: Python 3.6.0 or higher

# 2. Test installation (dry run)
python comic_sorter.py --source /test --destination /test --demo
# Expected: No errors, shows what would be done

# 3. Run full test suite (optional but recommended)
python tests/test_comic_sorter.py
# Expected: 145 tests, 145 passing, 0 failures

# 4. Verify configuration
python comic_sorter.py --help
# Expected: Shows all command-line options
```

---

## 🏗️ Deployment Scenarios

### Scenario 1: Single User Desktop

**Best for**: Personal comic book collection organization

**Setup**:
1. Create working directory:
   ```bash
   mkdir ~/comic-sorter
   cd ~/comic-sorter
   ```

2. Place files:
   ```
   comic-sorter/
   ├── comic_sorter.py
   └── comic_sorter_config.yaml
   ```

3. Run:
   ```bash
   python comic_sorter.py -s ~/Comics -d ~/Comics-Organized
   ```

**Configuration**:
- Edit `comic_sorter_config.yaml` for preferences
- Set `operation.mode` to `copy` to keep originals
- Enable `operation.prune_empty_dirs` to cleanup

---

### Scenario 2: Network Server

**Best for**: Shared comic library organization

**Setup**:
1. Create service directory:
   ```bash
   sudo mkdir -p /opt/comic-sorter
   cd /opt/comic-sorter
   ```

2. Install files:
   ```bash
   sudo cp comic_sorter.py /opt/comic-sorter/
   sudo cp comic_sorter_config.yaml /opt/comic-sorter/
   sudo chmod +x comic_sorter.py
   ```

3. Create wrapper script (`/opt/comic-sorter/organize.sh`):
   ```bash
   #!/bin/bash
   python3 /opt/comic-sorter/comic_sorter.py \
       --source /mnt/comics/incoming \
       --destination /mnt/comics/library \
       --mode move \
       --prune-empty \
       --verbose
   ```

4. Schedule with cron:
   ```bash
   # Run daily at 2 AM
   0 2 * * * /opt/comic-sorter/organize.sh >> /var/log/comic-sorter.log 2>&1
   ```

**Security**:
- Set appropriate file permissions
- Consider running as dedicated user
- Monitor logs regularly

---

### Scenario 3: Docker Container

**Best for**: Containerized deployments

**Dockerfile**:
```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Copy application files
COPY comic_sorter.py .
COPY comic_sorter_config.yaml .
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Create working directories
RUN mkdir -p /source /destination

# Run as non-root user
RUN useradd -m comicsorter
USER comicsorter

ENTRYPOINT ["python", "comic_sorter.py"]
CMD ["--source", "/source", "--destination", "/destination"]
```

**Build & Run**:
```bash
# Build image
docker build -t comic-sorter:2.0.0 .

# Run container
docker run -v /host/comics:/source \
           -v /host/organized:/destination \
           comic-sorter:2.0.0
```

---

### Scenario 4: Enterprise Batch Processing

**Best for**: Large-scale automated processing

**Setup** (Windows):
```powershell
# 1. Create scheduled task
$action = New-ScheduledTaskAction -Execute "python" `
    -Argument "C:\ComicSorter\comic_sorter.py -s E:\Comics -d E:\Organized"
$trigger = New-ScheduledTaskTrigger -Daily -At 3am
Register-ScheduledTask -Action $action -Trigger $trigger -TaskName "ComicSorter"
```

**Setup** (Linux):
```bash
# 1. Create systemd service (/etc/systemd/system/comic-sorter.service)
[Unit]
Description=Comic Book Sorter
After=network.target

[Service]
Type=oneshot
User=comicsorter
ExecStart=/usr/bin/python3 /opt/comic-sorter/comic_sorter.py \
    --source /mnt/storage/comics \
    --destination /mnt/storage/organized \
    --mode move \
    --verbose

[Install]
WantedBy=multi-user.target

# 2. Enable and start
sudo systemctl enable comic-sorter.timer
sudo systemctl start comic-sorter.timer
```

**Monitoring**:
- Enable operation logging in config
- Set up log rotation
- Monitor disk space
- Alert on errors

---

## ⚙️ Production Configuration

### Recommended Settings

**For safety** (`comic_sorter_config.yaml`):
```yaml
operation:
  mode: copy              # Keep originals
  threshold: 85           # Higher accuracy
  grouping_method: word_based  # Best results

normalization:
  move_numbers_to_end: true
  remove_leading_numbers: true
  replace_special_chars: true

advanced:
  prune_empty_dirs: true
  skip_singletons: false
```

**For performance**:
```yaml
advanced:
  max_workers: 8          # Adjust for your CPU
  use_checkpoints: true
  cache_normalizations: true

scanner:
  recursive: true
```

**For logging**:
```yaml
operation_logging:
  enabled: true
  log_format: json
  log_dir: ./logs
  log_level: INFO

statistics:
  enabled: true
  report_format: json
```

---

## 🔍 Testing Before Production

### Test Workflow

1. **Small Test Set** (10-20 files):
   ```bash
   python comic_sorter.py \
       --source ./test_data \
       --destination ./test_output \
       --demo \
       --verbose
   ```
   **Expected**: Shows planned operations, no actual changes

2. **Copy Mode Test**:
   ```bash
   python comic_sorter.py \
       --source ./test_data \
       --destination ./test_output \
       --mode copy \
       --verbose
   ```
   **Expected**: Files copied, originals untouched

3. **Full Test Suite**:
   ```bash
   python tests/test_comic_sorter.py
   ```
   **Expected**: 145/145 tests passing

4. **Production Subset** (100-500 files):
   ```bash
   python comic_sorter.py \
       --source ./sample_comics \
       --destination ./organized_test \
       --mode move \
       --verbose
   ```
   **Expected**: Files organized correctly

---

## 📊 Monitoring Production

### Health Checks

**Check 1: Log Files**
```bash
# Review logs for errors
tail -f logs/operations_YYYYMMDD.log
grep "ERROR" logs/*.log
```

**Check 2: Disk Space**
```bash
# Monitor disk usage
df -h /destination
du -sh /destination/*
```

**Check 3: Statistics**
```bash
# Review processing stats
cat logs/statistics_YYYYMMDD.json | jq .
```

### Key Metrics to Monitor

- **Success Rate**: > 95% files processed successfully
- **Processing Time**: < 10 seconds per file average
- **Memory Usage**: < 500 MB for collections < 10,000 files
- **Error Rate**: < 5% errors (mostly from corrupted files)

---

## 🐛 Troubleshooting Production Issues

### Issue 1: High Memory Usage

**Symptoms**: Python process using > 1GB RAM

**Solutions**:
1. Reduce `max_workers` in config
2. Process in smaller batches
3. Disable `cache_normalizations` if needed

### Issue 2: Slow Performance

**Symptoms**: > 20 seconds per file

**Solutions**:
1. Enable caching in config
2. Increase `max_workers`
3. Use faster storage (SSD)
4. Switch to `simple` grouping method

### Issue 3: Files Not Found

**Symptoms**: Scanner finds 0 files

**Solutions**:
1. Check file permissions
2. Verify path separators (`/` vs `\`)
3. Enable `--verbose` to see scanning details
4. Check `extensions` list in config

### Issue 4: Name Collisions

**Symptoms**: Files renamed with _1, _2, etc.

**Solutions**:
1. This is normal behavior (not an error)
2. Review collision logs
3. Adjust `threshold` for better grouping
4. Use `word_based` grouping method

---

## 🔒 Security Considerations

### File Permissions

**Windows**:
```powershell
# Set script permissions (read-only)
icacls comic_sorter.py /grant Users:R

# Set config permissions (read-write for admin)
icacls comic_sorter_config.yaml /grant Administrators:F
```

**Linux/macOS**:
```bash
# Set script permissions
chmod 755 comic_sorter.py

# Set config permissions
chmod 644 comic_sorter_config.yaml
```

### Network Security

- Use VPN for remote file access
- Encrypt sensitive data in transit
- Implement access controls
- Regular security audits

### Data Protection

- **Backup before production**: Always backup originals
- **Test with copies**: Never test on production data
- **Use copy mode initially**: Verify results before move mode
- **Enable operation history**: For undo capability

---

## 📈 Scaling Production

### Performance Optimization

**For collections < 1,000 files**:
- Default settings work well
- Single-threaded OK

**For collections 1,000-10,000 files**:
- Increase `max_workers` to 4-8
- Enable caching
- Use SSD storage

**For collections > 10,000 files**:
- Batch processing (process 5,000 at a time)
- Dedicated server recommended
- Monitor memory usage
- Consider splitting by publisher/series

---

## 📝 Maintenance Tasks

### Weekly Tasks
- [ ] Review error logs
- [ ] Check disk space
- [ ] Verify backup integrity

### Monthly Tasks
- [ ] Update to latest version
- [ ] Review and optimize config
- [ ] Clean up old logs
- [ ] Performance analysis

### Quarterly Tasks
- [ ] Run full test suite
- [ ] Security audit
- [ ] Documentation update
- [ ] Disaster recovery test

---

## 🆘 Support & Resources

### Getting Help

1. **Check logs**: Most issues visible in logs
2. **Enable verbose mode**: `--verbose` for detailed output
3. **Run demo mode**: `--demo` to preview changes
4. **Test suite**: Verify installation with tests

### Documentation

- **[README.md](../README.md)** - Quick start guide
- **[COMPLETE_DOCUMENTATION.md](COMPLETE_DOCUMENTATION.md)** - Full user guide
- **[CHANGELOG.md](CHANGELOG.md)** - Version history
- **[.github/copilot-instructions.md](../.github/copilot-instructions.md)** - Development guide

### Emergency Recovery

If something goes wrong:

1. **Stop processing immediately**
2. **Review operation history**: Check `operation_history.json`
3. **Undo if needed**: Use `--undo` feature (if enabled)
4. **Restore from backup**: Always have backups!

---

## ✅ Production Deployment Checklist

### Pre-Deployment
- [ ] Python 3.6+ installed and verified
- [ ] Required disk space available
- [ ] Backup of source files created
- [ ] Test suite passing (145/145)
- [ ] Configuration reviewed and optimized
- [ ] Dry run completed successfully

### Deployment
- [ ] Files copied to production location
- [ ] Permissions set correctly
- [ ] Configuration deployed
- [ ] Test with small subset
- [ ] Monitor first run closely

### Post-Deployment
- [ ] Verify results match expectations
- [ ] Check logs for errors
- [ ] Monitor system resources
- [ ] Document any issues
- [ ] Update runbooks if needed

---

## 🎓 Best Practices

1. **Always Test First**: Never run on production without testing
2. **Use Copy Mode Initially**: Verify results before moving files
3. **Enable Logging**: Essential for troubleshooting
4. **Monitor Resources**: CPU, RAM, disk space
5. **Keep Backups**: Multiple copies of important collections
6. **Update Regularly**: Stay on latest stable version
7. **Document Changes**: Track configuration modifications
8. **Review Logs**: Regular log analysis prevents issues

---

## 📞 Contact & Support

- **Documentation**: See docs/ directory
- **Issues**: Check troubleshooting section first
- **Tests**: Run test suite to verify installation
- **Version**: v2.0.0 (Production Stable)

---

**Successfully deployed?** ✅  
**All tests passing?** ✅  
**Ready for production!** 🚀

---

*Last validated: December 23, 2025*  
*Version: 2.0.0*  
*Status: Production Ready*
