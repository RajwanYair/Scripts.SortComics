# Quick Start Guide - Web Interface Backend

**Comic Book Sorter v2.1.0 Web API**

## Prerequisites

- Python 3.8 or higher
- Comic Book Sorter v2.0.0+ installed
- Working `comic_sorter.py` in parent directory

## Installation (5 minutes)

### Windows

```cmd
cd backend

REM Install dependencies
C:\Users\ryair\AppData\Local\Python\bin\python.exe -m pip install -r requirements.txt

REM Create environment file
copy .env.example .env

REM Start server
start_server.cmd
```

### Linux/macOS

```bash
cd backend

# Install dependencies
pip3 install -r requirements.txt

# Create environment file
cp .env.example .env

# Start server
chmod +x start_server.sh
./start_server.sh
```

## Quick Test (2 minutes)

1. **Start the server** (see above)

2. **Open API docs** in your browser:
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

3. **Test health endpoint**:
   ```bash
   curl http://localhost:8000/health
   ```
   
   Expected response:
   ```json
   {
     "status": "healthy",
     "version": "2.1.0",
     "timestamp": "2025-12-30T10:00:00"
   }
   ```

4. **Test scan endpoint** (using Swagger UI or curl):
   ```bash
   curl -X POST http://localhost:8000/api/v1/scan \
     -H "Content-Type: application/json" \
     -d '{"path": "C:\\Comics", "recursive": true}'
   ```

## Configuration

Edit `.env` file for custom settings:

```env
# Server
HOST=0.0.0.0          # Listen on all interfaces
PORT=8000             # API port
DEBUG=true            # Enable debug mode

# Comic Sorter
COMIC_SORTER_CONFIG_PATH=../comic_sorter_config.yaml

# Security (CHANGE IN PRODUCTION!)
SECRET_KEY=change-this-to-random-string

# CORS (for frontend)
ALLOW_ORIGINS=["http://localhost:3000", "http://localhost:5173"]
```

## Common Operations

### Scan Directory

```python
import requests

response = requests.post('http://localhost:8000/api/v1/scan', json={
    'path': '/path/to/comics',
    'recursive': True,
    'file_types': ['.cbz', '.cbr', '.pdf']
})

files = response.json()
print(f"Found {files['total_files']} files")
```

### Group Files

```python
response = requests.post('http://localhost:8000/api/v1/group', json={
    'files': ['/path/file1.cbz', '/path/file2.cbz'],
    'algorithm': 'simple',
    'threshold': 0.7
})

groups = response.json()
print(f"Created {groups['total_groups']} groups")
```

### Convert Files

```python
response = requests.post('http://localhost:8000/api/v1/convert', json={
    'files': ['/path/file.pdf'],
    'target_format': 'cbz',
    'preview': False
})

result = response.json()
print(f"Converted {result['converted_files']} files")
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'backend'"

**Fix**: Make sure you're running from the backend directory:
```bash
cd backend
python main.py
```

### "ModuleNotFoundError: No module named 'fastapi'"

**Fix**: Install dependencies:
```bash
pip install -r requirements.txt
```

### "Could not import comic_sorter.py"

**Fix**: Ensure comic_sorter.py exists in parent directory:
```bash
ls ../comic_sorter.py  # Should exist
```

### Port 8000 already in use

**Fix**: Change port in .env:
```env
PORT=8001
```

## Development Mode

For auto-reload during development:

```bash
# Using uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# With debug logging
uvicorn main:app --reload --log-level debug
```

## API Documentation

Interactive API documentation available at:

- **Swagger UI**: http://localhost:8000/docs
  - Interactive testing interface
  - Try out endpoints directly
  - See request/response schemas

- **ReDoc**: http://localhost:8000/redoc
  - Clean, readable documentation
  - Better for browsing
  - Easier to read on mobile

## Next Steps

1. ✅ Backend running successfully
2. ⏳ Add WebSocket support (Phase 3)
3. ⏳ Build React frontend (Phase 4)
4. ⏳ Deploy with Docker (Phase 7)

See [docs/V2.1.0_PROGRESS.md](V2.1.0_PROGRESS.md) for full development roadmap.

## Support

- **Documentation**: See [backend/README.md](../backend/README.md)
- **Issues**: Report on GitHub
- **Progress**: Track in [docs/V2.1.0_PROGRESS.md](V2.1.0_PROGRESS.md)

---

**Version**: 2.1.0  
**Last Updated**: December 30, 2025
