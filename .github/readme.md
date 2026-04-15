# .github Directory - Project Information Hub

This directory contains essential project documentation and configuration for quick reference during development.

## 📁 Files in This Directory

### 1. PROJECT_INFO.md
**Complete project reference and configuration**
- Python environment details (paths, versions)
- Package installation commands (standard + --break-system-packages)
- Required and optional dependencies
- Testing commands (Windows + Linux/WSL)
- Project structure overview
- Quick command reference
- Git commands
- CI/CD information
- Troubleshooting guide

**Use When:**
- Setting up development environment
- Installing dependencies
- Finding Python executable paths
- Running tests on different platforms
- Need complete command reference

### 2. ROADMAP.md
**Version planning and feature roadmap**
- v1.8.0 planned features (metadata, series detection, covers, database)
- v1.7.1 immediate fixes (test failures, documentation)
- v2.0 major features (GUI, enterprise features, ML)
- Known issues to address
- Community feature requests
- Technical debt tracking
- Release timeline
- Contributing guidelines

**Use When:**
- Planning new features
- Checking what's coming next
- Understanding project direction
- Contributing to development
- Prioritizing work

### 3. QUICK_COMMANDS.md
**Copy-paste command reference**
- Installation commands (Windows + Linux)
- Testing commands (with filtering)
- Navigation commands
- Using comic_sorter
- File organization commands
- Coverage commands
- Git commands
- Python version checks
- Troubleshooting commands
- Project structure commands

**Use When:**
- Need quick command copy-paste
- Switching between platforms
- Running tests
- Installing packages
- Everyday development tasks

### 4. ENHANCEMENT_PLAN.md
**Detailed implementation plan for improvements**
- Phase 1: Fix existing test failures (MetadataExtractor, CoverExtractor)
- Phase 2: Code quality improvements (type hints, docstrings, error handling)
- Phase 3: Feature enhancements (metadata, covers, database)
- Phase 4: Performance optimizations (caching, parallelization)
- Phase 5: Testing enhancements (coverage, integration, property tests)
- Implementation priority and timeline
- Success criteria

**Use When:**
- Fixing failing tests
- Implementing new features
- Planning development sprints
- Understanding implementation details
- Code review reference

### 5. PROJECT_STATUS.md
**Current project status and metrics**
- Quick statistics
- Completion status (completed, in progress, planned)
- Test results and breakdown
- Known issues
- Project structure
- Dependencies status
- Feature implementation status
- Recent changes
- Next steps (immediate, short-term, medium-term, long-term)
- Resources and links
- Code quality metrics

**Use When:**
- Checking project health
- Understanding current state
- Finding what needs work
- Reviewing metrics
- Status reporting

### 6. README.md (This File)
**Guide to this directory**
- Overview of all files
- When to use each file
- Quick links
- Directory organization

---

## 🎯 Quick Links

### For New Developers
1. Start with **PROJECT_INFO.md** - Get environment set up
2. Read **ROADMAP.md** - Understand project direction
3. Check **PROJECT_STATUS.md** - See current state

### For Daily Development
1. **QUICK_COMMANDS.md** - Copy-paste commands
2. **ENHANCEMENT_PLAN.md** - Implementation details
3. **PROJECT_STATUS.md** - Track progress

### For Planning
1. **ROADMAP.md** - Feature planning
2. **ENHANCEMENT_PLAN.md** - Implementation strategy
3. **PROJECT_STATUS.md** - Current metrics

---

## 📊 Documentation Organization

### Root Level
```
.github/
├── README.md                 # This file - directory guide
├── PROJECT_INFO.md           # Complete project reference
├── PROJECT_STATUS.md         # Current status and metrics
├── ROADMAP.md                # Feature roadmap and planning
├── QUICK_COMMANDS.md         # Command reference
├── ENHANCEMENT_PLAN.md       # Implementation details
└── workflows/                # CI/CD workflows
    ├── tests.yml
    ├── release.yml
    └── weekly.yml
```

### Related Documentation
```
../README.md                  # Main project README
../requirements.txt           # Python dependencies
../docs/                      # Extended documentation
    ├── DOCUMENTATION.md      # Complete guide
    ├── CHANGELOG.md          # Version history
    ├── QUICK_START.md        # Getting started
    └── [40+ other files]     # Detailed docs
```

---

## 🔧 Common Tasks

### Install Dependencies
See: **PROJECT_INFO.md** → Package Installation
```bash
pip install -r requirements.txt --break-system-packages
```

### Run Tests
See: **QUICK_COMMANDS.md** → Testing Commands
```bash
python test_comic_sorter.py
```

### Fix Failing Tests
See: **ENHANCEMENT_PLAN.md** → Phase 1
- MetadataExtractor implementation
- CoverExtractor implementation

### Add New Feature
1. Check **ROADMAP.md** for planned features
2. Review **ENHANCEMENT_PLAN.md** for implementation
3. Update **PROJECT_STATUS.md** when complete

### Check Project Health
See: **PROJECT_STATUS.md** → Quick Stats & Test Results

---

## 📝 Maintenance

### When to Update These Files

**PROJECT_INFO.md**
- Python paths change
- New dependencies added
- Commands change
- Platform support changes

**ROADMAP.md**
- New version planned
- Feature priorities change
- Community requests
- Major decisions made

**QUICK_COMMANDS.md**
- New commands added
- Command syntax changes
- Common tasks change

**ENHANCEMENT_PLAN.md**
- Implementation details change
- New phases added
- Priorities shift

**PROJECT_STATUS.md**
- Tests change (pass/fail)
- Dependencies updated
- Features completed
- Metrics change

### Update Frequency
- **PROJECT_STATUS.md** - Weekly or after significant changes
- **ENHANCEMENT_PLAN.md** - When starting new work
- **PROJECT_INFO.md** - When environment changes
- **ROADMAP.md** - Monthly or when planning releases
- **QUICK_COMMANDS.md** - When commands change

---

## 🎓 Best Practices

### For Development
1. **Before starting work:** Check PROJECT_STATUS.md
2. **When implementing:** Follow ENHANCEMENT_PLAN.md
3. **For commands:** Use QUICK_COMMANDS.md
4. **After completion:** Update PROJECT_STATUS.md

### For Documentation
1. Keep all .github files updated
2. Use markdown formatting consistently
3. Include examples in commands
4. Update "Last Updated" dates

### For Collaboration
1. Share .github files with team
2. Use as reference in PRs
3. Update after major changes
4. Keep information current

---

## 🌟 Why This Organization?

### Benefits
- **Centralized Information** - All project info in one place
- **Quick Reference** - Easy to find what you need
- **Platform Agnostic** - Works on Windows, Linux, macOS
- **Copy-Paste Ready** - Commands ready to use
- **Progress Tracking** - Clear status visibility
- **Planning Aid** - Roadmap and implementation details

### Philosophy
- **Don't Repeat** - Single source of truth
- **Stay Current** - Regular updates
- **Be Practical** - Real-world commands
- **Think Future** - Planning included
- **Track Progress** - Status always visible

---

## 📞 Need Help?

### Quick Answers
1. **Installation?** → PROJECT_INFO.md
2. **Commands?** → QUICK_COMMANDS.md
3. **Status?** → PROJECT_STATUS.md
4. **Future plans?** → ROADMAP.md
5. **How to implement?** → ENHANCEMENT_PLAN.md

### More Information
- Main documentation: `../docs/DOCUMENTATION.md`
- Quick start: `../docs/QUICK_START.md`
- Changelog: `../docs/CHANGELOG.md`
- Main README: `../README.md`

---

**Last Updated:** December 7, 2024  
**Maintained By:** Comic Sorting Project  
**Purpose:** Centralized project information and development reference
