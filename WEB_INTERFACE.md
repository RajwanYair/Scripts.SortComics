# Comic Book Sorter v2.1.0 - Web Interface

Production-ready web interface for organizing, converting, and managing comic book files with a modern React frontend and FastAPI backend.

## Project Status

**Version**: v2.1.0-alpha  
**Status**: 🚧 In Development (Sprint: Q1 2026)

### Progress

- ✅ FastAPI Backend with REST API
- ✅ React + TypeScript Frontend
- ✅ Operation Tracking System  
- ✅ File Scanner Interface
- ✅ Operations Dashboard
- ✅ WebSocket Real-Time Updates
- ✅ Visual YAML Configuration Editor
- ✅ Docker Containerization
- 🚧 Integration Tests (In Progress)
- 📋 Cloud Storage Integration (Planned)

## Architecture

### Backend (FastAPI)

Location: `backend/`

- **Framework**: FastAPI with async support
- **Services**: Wraps `comic_sorter.py` classes
- **API**: RESTful endpoints for all operations
- **Tracking**: Operation status and progress monitoring
- **Port**: 8000 (default)

Key files:
- `main.py` - FastAPI application entry point
- `api/routes.py` - API route handlers
- `services/comic_sorter_service.py` - Service layer
- `models/schemas.py` - Pydantic data models

### Frontend (React)

Location: `frontend/`

- **Framework**: React 18 + TypeScript
- **Build Tool**: Vite
- **Styling**: TailwindCSS
- **State**: React Query + Zustand
- **Routing**: React Router v6
- **Icons**: Lucide React
- **Port**: 3000 (dev), proxies to backend

Key features:
- Dashboard with system status
- File scanner with recursive options
- Operations history with live updates
- Responsive sidebar navigation
- Type-safe API client

## Installation

### Prerequisites

- Python 3.8+ (backend)
- Node.js 18+ (frontend)
- npm or yarn

### Backend Setup

```bash
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Start the server
python main.py

# Or with uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment config
cp .env.example .env

# Start development server
npm run dev
```

Frontend will be available at: http://localhost:3000

## Usage

### Starting Both Services

**Option 1: Manual (Development)**

```bash
# Terminal 1: Backend
cd backend && python main.py

# Terminal 2: Frontend  
cd frontend && npm run dev
```

**Option 2: Docker (Coming Soon)**

```bash
docker-compose up
```

### API Endpoints

#### Operations
- `POST /api/v1/scan` - Scan directory for files
- `POST /api/v1/group` - Group files by series
- `POST /api/v1/convert` - Convert file formats

#### Configuration
- `GET /api/v1/config` - Get configuration
- `POST /api/v1/config` - Update configuration

#### Status
- `GET /api/v1/status` - List all operations
- `GET /api/v1/status/{id}` - Get specific operation

#### Health
- `GET /health` - Health check

### Frontend Pages

- `/` - Dashboard with statistics
- `/scan` - Scan directories for comic files
- `/group` - Group files by series
- `/convert` - Convert between formats
- `/config` - Edit YAML configuration
- `/operations` - View operation history

## Development

### Running Tests

**Backend Tests**
```bash
cd backend
python test_api.py
```

**Frontend Tests** (Coming Soon)
```bash
cd frontend
npm test
```

### Code Structure

```
.
├── backend/                 # FastAPI backend
│   ├── api/                # API routes
│   │   ├── routes.py
│   │   └── uploads.py
│   ├── services/           # Business logic
│   │   ├── comic_sorter_service.py
│   │   └── operation_tracker.py
│   ├── models/             # Pydantic schemas
│   │   └── schemas.py
│   ├── config.py           # Settings
│   └── main.py             # Entry point
│
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/    # Reusable components
│   │   │   └── Layout.tsx
│   │   ├── pages/         # Route pages
│   │   │   ├── Dashboard.tsx
│   │   │   ├── Scanner.tsx
│   │   │   ├── Operations.tsx
│   │   │   └── ...
│   │   ├── services/      # API & WebSocket
│   │   │   ├── api.ts
│   │   │   └── websocket.ts
│   │   ├── App.tsx        # Main app
│   │   └── main.tsx       # Entry point
│   └── package.json
│
└── comic_sorter.py         # Core library (v2.0.0)
```

## Features

### Implemented ✅

1. **File Scanner**
   - Recursive directory scanning
   - Multiple file type support (.cbz, .cbr, .pdf, .epub)
   - Real-time progress updates

2. **Operations Dashboard**
   - View all operations
   - Filter by status
   - Live progress tracking

3. **System Monitoring**
   - Health check endpoint
   - System status display
   - Operation statistics

### In Development 🚧

4. **WebSocket Updates**
   - Real-time operation progress
   - Live notifications
   - Connection management

5. **Configuration Editor**
   - Visual YAML editor
   - Form validation
   - Live preview
   - Profile management

6. **File Grouping**
   - Three grouping algorithms
   - Preview before applying
   - Undo support

7. **Format Conversion**
   - CBZ/CBR/PDF/EPUB conversion
   - Batch processing
   - Metadata preservation

### Planned 📋

8. **Cloud Storage**
   - Google Drive integration
   - Dropbox support
   - OneDrive support
   - Multi-cloud sync

9. **Docker Deployment**
   - Dockerfile for backend
   - Dockerfile for frontend
   - docker-compose.yml
   - Production optimization

10. **Integration Tests**
    - API endpoint tests
    - WebSocket tests
    - Frontend component tests
    - E2E tests

## Configuration

### Backend (.env)

Create `backend/.env`:

```env
API_TITLE=Comic Book Sorter API
API_VERSION=2.1.0
DEBUG=true
UPLOAD_DIR=./uploads
TEMP_DIR=./temp
ALLOW_ORIGINS=http://localhost:3000
```

### Frontend (.env)

Create `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_WS_URL=localhost:8000/ws
```

## Technology Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Uvicorn** - ASGI server
- **Pydantic** - Data validation
- **Python 3.8+** - Core language

### Frontend
- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool & dev server
- **TailwindCSS** - Utility-first CSS
- **React Router** - Client-side routing
- **React Query** - Server state management
- **Axios** - HTTP client
- **Lucide React** - Icons

## Deployment

### Development
```bash
# Backend
cd backend && python main.py

# Frontend
cd frontend && npm run dev
```

### Production (Coming Soon)

```bash
# Build frontend
cd frontend && npm run build

# Serve with Docker
docker-compose up -d
```

## Contributing

This project follows the development workflow described in `.github/copilot-instructions.md`.

### Key Guidelines

1. Keep single-file design for `comic_sorter.py` (core library)
2. Backend and frontend break this pattern intentionally
3. All tests must pass before PR
4. Cross-platform compatibility required
5. No breaking changes to v2.0.0 API

## Roadmap

See `.github/ROADMAP.md` for detailed feature roadmap.

### v2.1.0 Milestones

- [x] Backend API Foundation
- [x] Frontend React Application
- [ ] WebSocket Real-Time Updates
- [ ] Visual YAML Editor
- [ ] Cloud Storage Integration
- [ ] Docker Containerization
- [ ] Integration Tests

**Target Release**: Q1 2026

## Documentation

- **API Docs**: http://localhost:8000/docs (when backend running)
- **Main Project**: `README.md` (root)
- **Backend**: `backend/README.md`
- **Frontend**: `frontend/README.md`
- **Roadmap**: `.github/ROADMAP.md`

## License

Same as main Comic Book Sorter project.

## Support

For issues and questions:
1. Check existing documentation
2. Review API documentation at /docs
3. Check ROADMAP.md for feature status
4. Open an issue on GitHub

---

**Last Updated**: December 30, 2025  
**Sprint**: v2.1.0 Web Interface (In Progress)
