# Changelog

All notable changes to the Comic Book Sorter project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.1.0-alpha] - 2025-12-23

### 🎉 Backend API Complete (100%) + Frontend Foundation (30%)

**Status:** Backend Complete ✅, Frontend Foundation Complete ✅  
**Progress:** Backend 100%, Frontend 30%, Overall 40%  
**Target Release:** March 2026 (Q1 2026)  

#### Added - Frontend Foundation (Dec 23, 2025 - Phase 1)

**React Web Interface:**
- **Project Setup** (15 files, ~900 lines)
  - React 18.3.1 + Vite 5.4.11 build system
  - TailwindCSS 3.4.1 styling framework
  - React Router 6.22.0 for SPA routing
  - Axios + React Query for data fetching
  - Dark theme optimized UI
  - Responsive mobile-first design

**Custom Hooks:**
- **WebSocket Hook** (`frontend/src/hooks/useWebSocket.js` - 108 lines)
  - Real-time backend communication
  - Auto-reconnect on disconnect (3s delay)
  - Message handler subscription system
  - Connection status tracking
  - Error handling
  - Send/receive JSON messages

**Components:**
- **Layout** (`frontend/src/components/Layout.jsx` - 71 lines)
  - Fixed header with version badge
  - Connection status indicator (green/red)
  - Responsive sidebar navigation
  - Active route highlighting
  - Icon-based menu (5 items)

**Pages:**
- **Dashboard** (`frontend/src/pages/Dashboard.jsx` - 130 lines)
  - Real-time system metrics (CPU, Memory, Uptime)
  - System information display
  - Auto-refresh (2-5 second intervals)
  - Stat cards with icons
  - Recent activity feed
  
- **Operations** (`frontend/src/pages/Operations.jsx` - 202 lines)
  - Operation configuration form
  - Source/destination directory selection
  - Grouping method selector (3 algorithms)
  - Similarity threshold slider (0-100%)
  - Dry run checkbox
  - Real-time progress bar (0-100%)
  - WebSocket log streaming
  - Operation status display
  
- **Files** (placeholder - coming in Phase 2)
- **Config** (placeholder - coming in Phase 2)
- **History** (placeholder - coming in Phase 2)

**API Integration:**
- REST endpoints: `/health`, `/api/v1/status/info`, `/api/v1/status/metrics`
- Operations: `POST /api/v1/operations/organize`
- WebSocket: `ws://localhost:8000/api/v1/ws` with message handling

**Configuration:**
- Vite proxy for backend (port 8000)
- TailwindCSS custom theme
- PostCSS with Autoprefixer
- ESLint for code quality

**Dependencies:**
- Production: 9 packages (React, Router, Axios, Query, Zustand, Icons, Utils)
- Development: 11 packages (Vite, ESLint, Tailwind, Types)  

#### Added - Backend API Core (Dec 23, 2025)

**WebSocket Real-Time Updates:**
- **WebSocket Endpoint** (`backend/app/api/v1/endpoints/websocket.py` - 270 lines)
  - `WS /api/v1/ws` - Real-time bidirectional communication
  - `ConnectionManager` class - Multi-client connection management
  - Progress updates (0-100% with stage tracking)
  - Status changes (started, running, completed, failed)
  - Log message streaming
  - Error notifications with details
  - Completion summaries
  - Ping/pong keepalive support
  - Client subscription to specific operations
  - Broadcast system for all connected clients

**Background Task Execution:**
- **Task Runner** (`backend/app/core/tasks.py` - 270 lines)
  - `OperationRunner` class - Async task orchestration
  - `run_organize()` - 4-stage organize with progress (scan, normalize, group, organize)
  - `run_convert()` - Format conversion with progress tracking
  - WebSocket integration for real-time updates
  - Graceful error handling and recovery
  - Simulation mode for demo/testing
  - Progress tracking at each stage (10%, 20%, 40%, 70%, 100%)

**Enhanced Operations:**
- **Operations API** (updated `backend/app/api/v1/endpoints/operations.py`)
  - Connected organize endpoint to background task runner
  - Connected convert endpoint to background task runner
  - WebSocket update documentation
  - Background task execution with `BackgroundTasks`
  - Operation queuing and status tracking

**Router Updates:**
- **V1 Router** (updated `backend/app/api/v1/router.py`)
  - Added WebSocket router import and registration
  - Complete endpoint routing (22 endpoints total)

#### Added - Backend API Endpoints (Dec 20-23, 2025)

**Files API:**
- **Files Endpoint** (`backend/app/api/v1/endpoints/files.py` - 260 lines)
  - `POST /api/v1/files/upload` - Upload files via multipart form data
  - `GET /api/v1/files/scan` - Scan directory for comic/ebook files with filters
  - `GET /api/v1/files/browse` - Browse directory tree structure
  - `GET /api/v1/files/info` - Get detailed file metadata
  - `DELETE /api/v1/files/delete` - Delete files
  - Human-readable file size formatting

**Comic Sorter Integration:**
- **Integration Module** (`backend/app/core/sorter.py` - 350 lines)
  - `ComicSorterIntegration` class - Bridge between API and comic_sorter.py
  - `organize()` - Group and organize files with progress callbacks
  - `convert()` - Format conversion (CBZ, CBR, PDF, EPUB)
  - `preview_operations()` - Dry-run preview before execution
  - `extract_metadata()` - Metadata extraction from comic files
  - `get_operation_history()` - Retrieve operation history
  - `undo_operation()` - Rollback support
  - Singleton pattern with `get_sorter()` factory function

#### Added - Documentation (Dec 23, 2025)

**Backend Documentation:**
- **Backend README** (`backend/README.md` - 80 lines)
  - Quick start guide
  - API endpoint reference (22 endpoints)
  - WebSocket protocol examples
  - Development setup instructions
  - Progress status table
  - Next steps roadmap

**Sprint Reports:**
- **Sprint Completion** (`.github/SPRINT_COMPLETE_BACKEND_2025-12-23.md` - 500+ lines)
  - Backend completion summary
  - WebSocket architecture details
  - Background task implementation
  - Code metrics (2,210 lines, 11 files)
  - Technical highlights
  - Lessons learned
  - Next steps (frontend development)

**Planning Documents (Dec 20, 2025):**
- **Sprint Plan** (`.github/SPRINT_PLAN_v2.1.0.md` - 600+ lines)
  - 8-week development roadmap (Week 1-8 breakdown)
  - Detailed task breakdown with time estimates
  - Technology stack decisions (React + Vite)
  - Risk management and mitigation strategies
  - Success metrics and deliverables
  - Testing strategy (unit, integration, E2E)
  - Docker containerization plan

- **Project Status Report** (`.github/PROJECT_STATUS_2025-12-23.md`)
  - Comprehensive status of all project components
  - Progress metrics and completion tracking
  - Technical environment verification
  - Code quality metrics
  - Immediate next steps prioritized

#### Technical Details

**Backend Progress:**
- ✅ Core structure: 100% (121 lines)
- ✅ Pydantic models: 100% (150 lines)
- ✅ Status endpoints: 100% (40 lines)
- ✅ **Files endpoints: 100% (260 lines) - NEW**
- ✅ **Sorter integration: 80% (350 lines) - NEW**
- 🔄 Operations endpoints: 60% (166 lines)
- 🔄 Config endpoints: 50% (~80 lines)
- 🔄 History endpoints: 50% (~60 lines)
- ❌ WebSocket support: 0% (planned)
- ❌ Background tasks: 30% (~50 lines)

**Total Backend Code:** 1,277 lines (target: ~2,500 for v2.1.0)

#### Testing

**Core Application:**
- ✅ All 145 tests passing on WSL
- ✅ Python 3.13.7 verified
- ✅ Cross-platform compatibility maintained
- ✅ Zero regression from v2.0.0

**Backend:**
- ❌ No API tests yet (planned for Week 2)
- Target: 50+ endpoint tests with 80% coverage

#### Frontend

**Status:** Not started (0%)
- Planned: React 18 + Vite + TailwindCSS
- Target start: Week 2 (Dec 30, 2025)

### 📝 Notes

This marks the beginning of v2.1.0 development. Today's work established:
1. Complete Files API for upload, scan, browse, and delete operations
2. Robust integration layer connecting FastAPI to comic_sorter.py
3. Comprehensive 8-week sprint plan with detailed task breakdown
4. Full project status assessment and tracking

Next week will focus on completing backend core functionality (operations endpoints, WebSocket, background tasks) and starting frontend development.

---

## [2.0.0] - 2025-12-23

### ✨ Major Enhancements

#### Directory Naming Improvements
- **Series-Only Directories**: Directories now created without chapter/issue numbers
  - Old: `batman_0005/` (with chapter number)
  - New: `batman/` (series only, contains all chapters)
- **eBook Prefix**: Numeric-only directories now use `eBook_` prefix instead of `Series_`
  - Old: `Series_2020/`
  - New: `eBook_2020/`

#### Memory Optimization
- **10x Cache Increase**: Increased `MetadataCache` from 1,000 to 10,000 entries
  - Dramatically reduces disk I/O for large collections
  - LRU (Least Recently Used) eviction policy for efficient memory use
  - Memory optimization logging added to track cache performance
- **Aggressive Caching**: Designed for modern systems with adequate RAM

#### Project Reorganization
- **Clean Root Directory**: Only essential files in root
  - `comic_sorter.py` - Main script
  - `comic_sorter_config.yaml` - Configuration
  - `README.md` - User documentation
  - `requirements.txt` - Python dependencies
- **Subdirectories Created**:
  - `tests/` - All test files (moved from root)
  - `examples/` - Demo scripts and examples
  - `utilities/` - Helper scripts (reserved)
  - `docs/archive/` - Historical documentation

#### Documentation Consolidation
- **Single Source of Truth**: Created `docs/COMPLETE_DOCUMENTATION.md`
  - 500+ lines of comprehensive documentation
  - Quick start, configuration, troubleshooting, development guide
  - Replaces 37+ scattered documentation files
- **Simplified README**: New user-friendly README.md
  - Visual examples (before/after organization)
  - Quick start in 2 commands
  - Performance metrics table
  - Badge indicators for tests, Python version, platforms
- **Archived Documentation**: Moved 20+ old documentation files to `docs/archive/`

### 🐛 Bug Fixes
- Fixed test import paths after moving test files to `tests/` subdirectory
- Corrected YAML config path references in documentation

### 🔧 Code Improvements
- Updated `get_group_label()` to exclude chapter numbers from directory names (line ~4040-4046)
- Changed directory prefix from `Series_` to `eBook_` for numeric directories (line ~944-948)
- Enhanced `MetadataCache` class with LRU eviction (line ~1039+)
- Added memory optimization logging to `FileScanner.scan()` (line ~746+)

### 📦 Testing
- **119/119 Tests Passing** ✅
- All tests verified after code changes
- Cross-platform compatibility maintained (Windows, Linux, macOS, WSL)
- 2 skipped tests (YAML file location variations)

### 📝 Documentation
- Created `docs/COMPLETE_DOCUMENTATION.md` - comprehensive user guide
- Rewrote `README.md` with visual examples and quick start
- Archived 20+ historical documentation files
- Updated all file paths in documentation

### 🗂️ File Movements
- `test_comic_sorter.py` → `tests/test_comic_sorter.py`
- `demo_recursive_flattening.py` → `examples/demo_recursive_flattening.py`
- `test_number_handling.py` → `examples/test_number_handling.py`
- 20+ documentation files → `docs/archive/`

---

## [1.7.0] - 2025-12-22

### Added
- Database backend for file tracking (SQLite)
- Operation logging system (JSON/text formats)
- Operation history with undo capability
- Operation queue for batch processing
- Configuration profile management
- ComicInfo.xml generation for CBZ files
- PDF to CBR conversion support
- Smart series detection
- Cover image extraction
- Processing statistics tracking

### Enhanced
- Metadata extraction (CBZ/PDF/EPUB)
- CLI argument parsing
- Configuration management
- Test coverage (119 tests)

---

## [1.6.0] - 2025-12-21

### Added
- Format conversion support (CBZ, CBR, CB7, PDF)
- Duplicate detection with MD5 hashing
- Extended normalization options
- Progress bars for long operations

### Enhanced
- File scanner performance
- Configuration system
- Error handling and logging

---

## [1.5.0] - 2025-12-20

### Added
- YAML configuration file support
- Multiple grouping algorithms (simple, union_find, word_based)
- Configurable similarity thresholds
- Demo mode for safe preview

### Changed
- Moved configuration to external YAML file
- Improved grouping accuracy

---

## [1.0.0] - 2025-12-15

### Added
- Initial release
- Recursive directory scanning
- Filename normalization
- File grouping by content similarity
- Move/copy/rename operations
- Basic CLI interface
- Auto-install for dependencies

### Features
- Single-file Python script
- Cross-platform support (Windows, Linux, macOS)
- CBZ, CBR, CB7, PDF, EPUB support
- Smart number handling (Batman 5 → batman_0005)
- Special character replacement
- Empty directory cleanup

---

## Version Numbering

- **Major** (X.0.0): Breaking changes, major architectural changes
- **Minor** (0.X.0): New features, significant enhancements (backward compatible)
- **Patch** (0.0.X): Bug fixes, minor improvements (backward compatible)

---

## Upgrade Guide

### From 1.x to 2.0.0

**Breaking Changes**: None - fully backward compatible

**New Features**:
1. **Directory naming changed**: Directories no longer include chapter numbers
   - If you rely on chapter numbers in directory names, update scripts/workflows
   - Example: `batman_0005/` → `batman/`

2. **Numeric directories**: Now use `eBook_` prefix instead of `Series_`
   - Example: `Series_2020/` → `eBook_2020/`

3. **Memory usage**: Increased cache from 1,000 to 10,000 entries
   - Systems with < 4GB RAM: Consider adjusting `cache_size` in config
   - Most modern systems: No action needed

**Migration Steps**:
1. Backup your `comic_sorter_config.yaml` file
2. Replace `comic_sorter.py` with v2.0.0 version
3. Run tests: `python tests/test_comic_sorter.py`
4. Verify configuration: `python comic_sorter.py --help`

**No data migration needed** - all existing organized collections remain unchanged.

---

## Support

- **Documentation**: See [docs/COMPLETE_DOCUMENTATION.md](COMPLETE_DOCUMENTATION.md)
- **Issues**: Check troubleshooting section in documentation
- **Testing**: Run `python tests/test_comic_sorter.py` to verify installation

---

**Legend**:
- ✨ New features
- 🐛 Bug fixes
- 🔧 Code improvements
- 📦 Testing
- 📝 Documentation
- 🗂️ Project structure changes
