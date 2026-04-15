# CI/CD Configuration for Comic Book Sorter

This directory contains GitHub Actions workflows for automated testing and deployment.

## Workflows

### 🧪 tests.yml - Main Test Pipeline

**Triggers:**
- Push to `main`, `master`, or `develop` branches
- Pull requests to these branches
- Manual dispatch

**Jobs:**
1. **test** - Multi-platform testing
   - OS: Ubuntu, Windows, macOS
   - Python: 3.7, 3.8, 3.9, 3.10, 3.11, 3.12
   - Runs all test suites (unit, performance, mocked, integration)
   - Generates coverage reports (Ubuntu only)
   - Uploads to Codecov

2. **lint** - Code quality checks
   - Runs flake8 linter
   - Checks for syntax errors
   - Enforces code style

3. **status-check** - Overall status
   - Aggregates test + lint results
   - Required for PR merges

### 📦 release.yml - Release Automation

**Triggers:**
- Git tags matching `v*.*.*` (e.g., v1.7.0)
- Manual dispatch

**Jobs:**
- Runs full test suite
- Creates release archive (.zip)
- Publishes GitHub Release with artifacts
- Attaches release notes automatically

### 📅 weekly.yml - Scheduled Testing

**Triggers:**
- Every Monday at 9 AM UTC
- Manual dispatch

**Jobs:**
- Comprehensive testing on all platforms/versions
- Coverage enforcement (minimum 30%)
- Auto-creates issues if tests fail

## Usage

### Running Locally

```bash
# Install act for local GitHub Actions testing
# https://github.com/nektos/act

# Run tests workflow
act -j test

# Run lint workflow
act -j lint

# List all workflows
act -l
```

### Status Badges

Add to README.md:

```markdown
![Tests](https://github.com/YOUR_USERNAME/YOUR_REPO/workflows/Tests/badge.svg)
![Coverage](https://codecov.io/gh/YOUR_USERNAME/YOUR_REPO/branch/main/graph/badge.svg)
```

### Codecov Setup

1. Sign up at https://codecov.io
2. Link your GitHub repository
3. Copy the upload token (optional for public repos)
4. Add to GitHub Secrets as `CODECOV_TOKEN` (optional)

### Creating a Release

```bash
# Tag a new version
git tag v1.7.0
git push origin v1.7.0

# GitHub Actions will automatically:
# - Run all tests
# - Create release archive
# - Publish GitHub Release
```

## Configuration

### Matrix Strategy

Test matrix is optimized to balance coverage and CI minutes:

- **Full matrix (Ubuntu)**: All Python versions (3.7-3.12)
- **Reduced matrix (Win/Mac)**: Python 3.9, 3.10, 3.11, 3.12

### Caching

- `pip` cache enabled via `actions/setup-python@v5`
- Speeds up dependency installation
- Reduces network usage

### Artifact Retention

- Coverage reports: 30 days
- Release archives: Indefinite

## Troubleshooting

### Tests failing on specific Python version?

Check the workflow run details at:
`https://github.com/YOUR_USERNAME/YOUR_REPO/actions`

### Coverage upload failing?

1. Ensure Codecov token is set (for private repos)
2. Check `.coverage` file is generated
3. Verify `codecov/codecov-action@v4` is latest version

### Release not creating?

1. Verify tag format: `v*.*.*` (must start with 'v')
2. Check RELEASE_NOTES file exists: `RELEASE_NOTES_v1.7.0.md`
3. Ensure `GITHUB_TOKEN` has write permissions

## Best Practices

✅ **Always run tests locally before pushing**
```bash
python coverage_check.py
```

✅ **Keep workflows fast**
- Use caching
- Fail-fast strategy for obvious errors
- Parallel job execution

✅ **Monitor CI minutes usage**
- GitHub Free: 2,000 minutes/month
- Optimize matrix to stay within limits

✅ **Update workflows as needed**
- Add new test files to run commands
- Adjust Python version matrix as versions EOL
- Keep actions up to date (@v4, @v5, etc.)

---

**Created:** Sprint v1.7.0 - Task 5  
**Status:** Active  
**Last Updated:** 2025-01-26
