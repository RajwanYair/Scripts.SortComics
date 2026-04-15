# Comic Book Sorter Backend

Web API backend for Comic Book Sorter v2.1.0.

## Features

- **RESTful API** - FastAPI-based REST API
- **Async Operations** - Non-blocking file operations
- **Configuration Management** - YAML config via API
- **Cross-Platform** - Works on Windows, Linux, macOS

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Copy environment config
cp .env.example .env

# Edit .env with your settings
```

## Running the Server

```bash
# Development mode (auto-reload)
python main.py

# Or with uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Operations
- `POST /api/v1/scan` - Scan directory for comic files
- `POST /api/v1/group` - Group files by series
- `POST /api/v1/convert` - Convert files to target format

### Configuration
- `GET /api/v1/config` - Get current configuration
- `POST /api/v1/config` - Update configuration

### Status
- `GET /api/v1/status` - Get all operation statuses
- `GET /api/v1/status/{operation_id}` - Get specific operation status

### Health
- `GET /health` - Health check endpoint

## Example Usage

```python
import requests

# Scan a directory
response = requests.post('http://localhost:8000/api/v1/scan', json={
    'path': '/path/to/comics',
    'recursive': True
})
files = response.json()

# Group files
response = requests.post('http://localhost:8000/api/v1/group', json={
    'files': ['/path/to/file1.cbz', '/path/to/file2.cbz'],
    'algorithm': 'simple',
    'threshold': 0.7
})
groups = response.json()

# Convert files
response = requests.post('http://localhost:8000/api/v1/convert', json={
    'files': ['/path/to/file.pdf'],
    'target_format': 'cbz',
    'preview': False
})
result = response.json()
```

## Architecture

The backend wraps `comic_sorter.py` classes and exposes them via REST API:

```
backend/
├── main.py              # FastAPI application
├── config.py            # Settings and configuration
├── api/
│   └── routes.py        # API route handlers
├── services/
│   └── comic_sorter_service.py  # Wrapper around comic_sorter.py
└── models/
    └── schemas.py       # Pydantic models for request/response
```

## Configuration

Edit `.env` file:

```env
# Server
HOST=0.0.0.0
PORT=8000
DEBUG=true

# Comic Sorter Config
COMIC_SORTER_CONFIG_PATH=../comic_sorter_config.yaml

# Security
SECRET_KEY=your-secret-key-change-in-production
```

## Development

```bash
# Install dev dependencies
pip install -r requirements.txt

# Run tests (coming in Phase 8)
pytest

# Format code
black .
isort .
```

## Next Steps

Phase 2: Implement WebSocket support for real-time updates
Phase 3: Add frontend React application
Phase 4: Docker containerization

## Documentation

See `/docs/` for complete documentation and API reference.
