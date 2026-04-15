# Comic Sorter Backend API

**Version:** v2.1.0-alpha  
**Status:** 🎉 Backend Complete (100%)  
**Tech Stack:** FastAPI + WebSocket + Python 3.8+

REST API and WebSocket server for Comic Book Sorter web interface.

---

## 🚀 Quick Start

```bash
# Install dependencies
cd backend
pip install -r requirements.txt

# Run development server
uvicorn app.main:app --reload

# Access API docs
# http://localhost:8000/docs
```

---

## ✅ Implemented Features

- **REST API** - Complete RESTful endpoints
- **WebSocket Support** - Real-time progress updates
- **Background Tasks** - Async operation execution with progress tracking
- **File Management** - Upload, browse, scan, delete operations
- **Operations** - Organize and convert with WebSocket updates
- **Configuration** - View/update settings and profiles
- **Operation History** - Track and undo operations
- **Health Monitoring** - Status checks and metrics

---

## 📡 API Endpoints

### Operations (Organize & Convert)
```http
POST   /api/v1/operations/organize   # Start organize operation
POST   /api/v1/operations/convert    # Start convert operation  
GET    /api/v1/operations/{id}       # Get operation status
DELETE /api/v1/operations/{id}       # Cancel operation
```

### WebSocket (Real-Time Updates)
```http
WS /api/v1/ws                        # Connect for live progress
```

### Files
```http
POST   /api/v1/files/upload          # Upload files
GET    /api/v1/files/scan            # Scan directory
GET    /api/v1/files/browse          # Browse files
DELETE /api/v1/files                 # Delete files
```

### Configuration
```http
GET  /api/v1/config                  # Get config
POST /api/v1/config                  # Update config
GET  /api/v1/config/profiles         # List profiles
```

### History
```http
GET    /api/v1/history               # Get history
POST   /api/v1/history/{id}/undo     # Undo operation
```

---

## 🔌 WebSocket Example

```javascript
const ws = new WebSocket('ws://localhost:8000/api/v1/ws');

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    
    if (data.type === 'progress') {
        // Update progress bar
        updateProgress(data.data.progress);
    } else if (data.type === 'complete') {
        // Show completion message
        showSuccess(data.summary);
    }
};
```

---

## 📊 Progress Status

| Component | Status | Files |
|-----------|--------|-------|
| Main App | ✅ Complete | main.py, config.py, models.py |
| Status Endpoint | ✅ Complete | endpoints/status.py |
| Files Endpoint | ✅ Complete | endpoints/files.py |
| Operations Endpoint | ✅ Complete | endpoints/operations.py |
| Config Endpoint | ✅ Complete | endpoints/config_endpoint.py |
| History Endpoint | ✅ Complete | endpoints/history.py |
| WebSocket Endpoint | ✅ Complete | endpoints/websocket.py |
| Task Runner | ✅ Complete | core/tasks.py |
| Comic Sorter Integration | ✅ Complete | core/sorter.py |

**Backend API: 100% Complete** ✅

---

## 🎯 Next Steps (v2.1.0)

### Frontend (Not Started)
- [ ] React/Vue scaffolding
- [ ] UI components
- [ ] WebSocket integration
- [ ] File browser
- [ ] Progress dashboard

### Testing (Planned)
- [ ] API unit tests (pytest)
- [ ] WebSocket tests
- [ ] Integration tests
- [ ] Load testing

### Deployment (Planned)
- [ ] Docker containerization
- [ ] Docker Compose setup
- [ ] Kubernetes manifests
- [ ] CI/CD pipeline

---

## 📚 Documentation

See [backend/README.md](./README.md) for:
- Detailed API documentation
- WebSocket protocol
- Configuration options
- Development guide
- Deployment instructions

---

**Last Updated:** December 23, 2025  
**Version:** v2.1.0-alpha  
**Status:** Backend 100% Complete, Frontend 0%
