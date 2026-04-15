# Comic Sorter Backend API

FastAPI backend for Comic Book Sorter web interface.

## Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Configuration management
│   ├── models.py            # Pydantic models
│   ├── dependencies.py      # Shared dependencies
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── endpoints/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── files.py       # File operations
│   │   │   │   ├── operations.py  # Organize, convert
│   │   │   │   ├── config.py      # Configuration
│   │   │   │   ├── history.py     # Undo/history
│   │   │   │   └── status.py      # Health, status
│   │   │   └── router.py
│   │   └── router.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── sorter.py        # Comic sorter integration
│   │   ├── tasks.py         # Background tasks
│   │   └── websocket.py     # Real-time updates
│   │
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py
│       └── test_api.py
│
├── requirements.txt
├── .env.example
└── README.md
```

## Installation

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Configuration

Copy `.env.example` to `.env` and configure:

```env
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Comic Sorter
SORTER_CONFIG_PATH=../comic_sorter_config.yaml
SORTER_TEMP_DIR=./temp
```

## Running

### Development
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Production
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Endpoints

### Health & Status
- `GET /api/v1/health` - Health check
- `GET /api/v1/status` - System status

### File Operations
- `POST /api/v1/files/upload` - Upload files
- `GET /api/v1/files/scan` - Scan directory
- `GET /api/v1/files/{file_id}` - Get file info

### Operations
- `POST /api/v1/operations/organize` - Organize files
- `POST /api/v1/operations/convert` - Convert formats
- `GET /api/v1/operations/{operation_id}` - Get operation status
- `DELETE /api/v1/operations/{operation_id}` - Cancel operation

### Configuration
- `GET /api/v1/config` - Get current config
- `PUT /api/v1/config` - Update config
- `GET /api/v1/config/profiles` - List profiles
- `POST /api/v1/config/profiles` - Create profile

### History & Undo
- `GET /api/v1/history` - Get operation history
- `POST /api/v1/history/{operation_id}/undo` - Undo operation

### WebSocket
- `WS /ws/operations` - Real-time operation updates

## Testing

```bash
pytest app/tests/ -v
```

## Development Status

**Version**: 2.1.0-alpha  
**Status**: In Development  
**Target Release**: Q1 2026
