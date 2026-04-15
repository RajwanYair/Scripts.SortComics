# Comic Book Sorter - GitHub Copilot Instructions

## Project Overview

**Comic Book Sorter v2.0.0** - Production-ready Python CLI tool for organizing comic books, ebooks, and documents using smart grouping algorithms, format conversion, and metadata management.

- **Main Script**: `comic_sorter.py` (4,444 lines, single-file implementation)
- **Tests**: `test_comic_sorter.py` (119 tests, 100% passing)
- **Config**: `comic_sorter_config.yaml` (70+ YAML options)
- **Python**: 3.6+ (tested on 3.8-3.14)
- **Platforms**: Windows, Linux, macOS, WSL

## Architecture

### Single-File Design Pattern
The entire application lives in `comic_sorter.py` as a deliberate architectural choice:
- **Reason**: Easy deployment - customers get one file that auto-installs dependencies
- **Structure**: Classes organized by feature domain (Config, FileScanner, MetadataExtractor, etc.)
- **Auto-Install**: `auto_install_package()` function (lines 37-113) uses 3-strategy fallback for pip installation

### Key Components (in comic_sorter.py)

```python
# Core classes (read these first to understand architecture):
- Config (lines ~115-520): YAML config with 8 helper methods (get_operation_logging_config, etc.)
- FileScanner (lines ~600-800): Multi-threaded file scanning with progress bars
- Normalizer (lines ~900-1100): 7-step filename normalization pipeline
- FileGrouper (lines ~1400-1700): 3 grouping algorithms (simple/union_find/word_based)
- MetadataExtractor (lines ~1800-2000): CBZ/PDF/EPUB metadata extraction
- DatabaseBackend (lines ~2100-2300): SQLite for file tracking
- OperationLogger (lines ~2400-2600): JSON/text logging system
- OperationHistory (lines ~2700-2900): Undo/rollback with persistence
- OperationQueue (lines ~3000-3200): Priority-based batch operations
- ConfigurationManager (lines ~3300-3500): Profile management
```

### Configuration System
All features configurable via `comic_sorter_config.yaml`:
- 8 main sections: operation_logging, statistics, operation_history, operation_queue, profiles, comicinfo, pdf_conversion, batch_processing
- CLI args override YAML values
- Use helper methods: `config.get_pdf_conversion_config()` returns dict, never access `config.config['pdf_conversion']` directly
- Default values in code match YAML (keep in sync when changing)

## Development Workflow

### Running Tests
```bash
# Run all 119 tests (must pass before any PR)
python test_comic_sorter.py

# Run specific test class
python test_comic_sorter.py TestConfigHelperMethods

# Test on WSL from Windows
wsl python3 test_comic_sorter.py
```

### Testing Philosophy
- **No mocks**: Tests use real temp files/dirs (created in setUp, cleaned in tearDown)
- **Integration-focused**: Tests exercise full workflows, not individual functions
- **Cross-platform**: Tests must pass on Windows, Linux, WSL
- **Pattern**: Each feature has 4-8 tests covering happy path, edge cases, errors
- **Example**: `TestPDFToCBRConverter` has 7 tests including gap detection, incomplete series, empty lists

### Adding New Features
1. **Update config**: Add YAML section with defaults in `comic_sorter_config.yaml`
2. **Add helper method**: Create `get_<feature>_config()` in Config class (lines ~450-520)
3. **Implement feature**: New class or extend existing (keep single-file design)
4. **Write tests**: 4-8 tests in `test_comic_sorter.py` (follow existing patterns)
5. **Update docs**: Add to README.md "What's New" section and CHANGELOG.md
6. **Run full suite**: All 119 tests must pass

### Coding Conventions
- **Type hints**: Use for all function signatures (`def func(path: Path) -> Dict[str, Any]:`)
- **Docstrings**: Google-style with Args/Returns/Example
- **Error handling**: Log warnings, return sensible defaults (don't crash on bad input)
- **Progress bars**: Use `tqdm` for any operation > 1 second
- **Logging**: Use `logging.error()`, `logging.warning()`, `logging.info()` (not print except for user output)
- **Path handling**: Always use `pathlib.Path`, never string concatenation
- **Cross-platform**: Use `Path.home()`, avoid hardcoded `/` or `\`, test on Windows + Linux

### File Organization Pattern
```python
# Standard class structure used throughout:
class FeatureName:
    """One-line description."""
    
    def __init__(self, config: 'Config'):
        """Initialize with config dependency injection."""
        self.config = config
        self.feature_config = config.get_feature_config()  # Use helper method
    
    def public_method(self, param: Type) -> ReturnType:
        """Public API method with full docstring."""
        return self._private_method(param)
    
    def _private_method(self, param: Type) -> ReturnType:
        """Private helper with brief docstring."""
        # Implementation
```

## Current Sprint Priorities (December 2025)

### ✅ Completed: v2.0.0 Production Release
- All 119 tests passing
- 70+ YAML config options
- Cross-platform validated
- Production deployment ready

### Next Sprint: v2.1.0 - Web Interface (Q1 2026)
**Priority**: High  
**Status**: Planned, not started  
**Goal**: Add web-based management interface

Key tasks (from ROADMAP.md):
1. Flask/FastAPI backend with REST API
2. React/Vue frontend with responsive design
3. WebSocket real-time monitoring
4. Visual YAML editor
5. Cloud storage integration (Google Drive, Dropbox)
6. Remote job queue system

**Implementation approach** (when starting):
- Create new `backend/` and `frontend/` directories (break single-file pattern for web)
- Backend imports comic_sorter.py classes as library
- Keep CLI tool unchanged for backward compatibility
- Add Docker containerization
- Target: +2,000 lines, +30 tests

### Future: v2.2.0 - AI/ML Features (Q2 2026)
**Priority**: Medium  
**Focus**: AI-powered series detection, cover recognition, duplicate detection using perceptual hashing

### Future: v3.0.0 - Architecture Overhaul (Q3 2026)
**Priority**: Future consideration  
**Focus**: Plugin system, GraphQL API, microservices, multi-user support

## Critical Paths

### Auto-Install System (lines 37-113)
**Why it exists**: Customers need zero-setup installation  
**How it works**: 3-strategy fallback when importing fails
```python
# Strategy 1: Standard pip install
# Strategy 2: pip install --user (for system-managed Python)
# Strategy 3: pip install --user --break-system-packages (for Debian/Ubuntu)
```
**When to modify**: Adding new dependencies (update requirements.txt + auto_install_package call)

### Configuration Loading (lines 115-180)
**Critical**: Config must load before any other class instantiation  
**Pattern**: `Config` is singleton-like, passed to all classes via dependency injection  
**Fallback**: If YAML missing/invalid, uses hardcoded defaults from DEFAULT_CONFIG dict

### Filename Normalization (lines 900-1100)
**Why it's complex**: Users have wildly inconsistent naming  
**Pipeline**: 7 steps (remove prefixes → special chars → collapse underscores → move numbers → pad → sanitize)  
**Cached**: Results cached in dict (lines ~1050-1080) for 30-50% performance boost  
**Don't modify**: Changing this breaks existing user workflows

## Common Pitfalls

1. **Don't break single-file design** (except for web interface in v2.1.0)
2. **Always use Config helper methods** (`get_*_config()`) not direct dict access
3. **Test on both Windows and WSL** before committing (paths behave differently)
4. **Never use print()** except for user-facing output (use logging instead)
5. **Update YAML defaults** when changing code defaults (keep in sync)
6. **Run all 119 tests** before any PR (no partial test runs)
7. **Preserve backward compatibility** (v2.0.0 is production stable, customers deployed it)

## Documentation Structure

- **Root**: `README.md` only (main entry point)
- **docs/**: All version histories, release notes, guides (40+ files)
- **.github/**: Development docs (ROADMAP.md, ENHANCEMENT_PLAN.md, PROJECT_INFO.md)
- **Rule**: One MD in root, everything else in docs/ or .github/

## Questions for Humans

When implementing new features, ask about:
1. **Should this be configurable?** (default: yes, add to YAML)
2. **Cross-platform concerns?** (test on Windows + Linux)
3. **Breaking changes?** (avoid at all costs in v2.x)
4. **Performance impact?** (profile with >1000 files if uncertain)
5. **Undo support needed?** (for any destructive operation)

---

**Last Updated**: December 15, 2025  
**Version**: v2.0.0 (Production Stable)
