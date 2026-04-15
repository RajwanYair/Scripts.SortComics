# API Quick Reference - v2.1.0

**Comic Book Sorter Web API - Phase 2 Complete**

## Base URL

```
http://localhost:8000/api/v1
```

## New Features (Phase 2)

### Operation Tracking

All operations now return operation IDs for tracking:

```python
# Scan with tracking
response = requests.post(f'{API_URL}/scan', json={
    'path': '/comics',
    'recursive': True
})

# Get operation ID from response
operation_id = response.json()['message'].split(': ')[1]

# Check operation status
status = requests.get(f'{API_URL}/status/{operation_id}')
print(f"Progress: {status.json()['progress']}%")
print(f"State: {status.json()['status']}")
```

### File Upload

Upload files directly through the API:

```python
# Single file upload
with open('comic.cbz', 'rb') as f:
    response = requests.post(
        f'{API_URL}/upload',
        files={'file': f}
    )

# Multiple file upload
files = [
    ('files', open('comic1.cbz', 'rb')),
    ('files', open('comic2.pdf', 'rb'))
]
response = requests.post(f'{API_URL}/upload/multiple', files=files)

# List uploaded files
uploads = requests.get(f'{API_URL}/upload/list')
print(f"Uploaded: {uploads.json()['total_count']} files")

# Delete uploaded file
requests.delete(f'{API_URL}/upload/comic.cbz')
```

## Complete Endpoint List

### Health & Status

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/` | API information |
| GET | `/docs` | Swagger documentation |
| GET | `/redoc` | ReDoc documentation |

### Operations (All return operation IDs)

| Method | Endpoint | Description | Returns |
|--------|----------|-------------|---------|
| POST | `/api/v1/scan` | Scan directory | Files + operation ID |
| POST | `/api/v1/group` | Group files | Groups + operation ID |
| POST | `/api/v1/convert` | Convert formats | Results + operation ID |

### Operation Tracking

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/status` | All operations |
| GET | `/api/v1/status/{id}` | Specific operation |
| POST | `/api/v1/cancel/{id}` | Cancel operation |

### File Upload

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/upload` | Upload single file |
| POST | `/api/v1/upload/multiple` | Upload multiple files |
| GET | `/api/v1/upload/list` | List uploaded files |
| DELETE | `/api/v1/upload/{filename}` | Delete uploaded file |

### Configuration

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/config` | Get configuration |
| POST | `/api/v1/config` | Update configuration |

## Examples

### Complete Workflow

```python
import requests
import time

API = 'http://localhost:8000/api/v1'

# 1. Upload files
files = [
    ('files', open('comic1.cbz', 'rb')),
    ('files', open('comic2.cbz', 'rb'))
]
upload = requests.post(f'{API}/upload/multiple', files=files)
print(f"Uploaded {upload.json()['uploaded_count']} files")

# 2. List uploads to get paths
uploads = requests.get(f'{API}/upload/list').json()
file_paths = [f['path'] for f in uploads['files']]

# 3. Group files with tracking
group = requests.post(f'{API}/group', json={
    'files': file_paths,
    'algorithm': 'simple',
    'threshold': 0.7
})

# Extract operation ID
op_id = group.json()['message'].split(': ')[1]

# 4. Monitor progress
while True:
    status = requests.get(f'{API}/status/{op_id}').json()
    print(f"Progress: {status['progress']:.1f}% - {status['message']}")
    
    if status['status'] in ['completed', 'failed']:
        break
    
    time.sleep(1)

# 5. Get results
if status['status'] == 'completed':
    print(f"Groups: {status['result']}")
```

### Error Handling

```python
try:
    response = requests.post(f'{API}/scan', json={
        'path': '/nonexistent'
    }, timeout=30)
    
    if response.status_code == 200:
        data = response.json()
        print(f"Success: {data['message']}")
    else:
        error = response.json()
        print(f"Error: {error.get('detail', 'Unknown error')}")
        
except requests.exceptions.Timeout:
    print("Request timed out")
except requests.exceptions.ConnectionError:
    print("Could not connect to server")
```

### Cancel Long Operation

```python
# Start a long operation
response = requests.post(f'{API}/convert', json={
    'files': large_file_list,
    'target_format': 'cbz'
})

op_id = response.json()['message'].split(': ')[1]

# Wait a bit
time.sleep(5)

# Cancel it
cancel = requests.post(f'{API}/cancel/{op_id}')
print(cancel.json()['message'])
```

## Operation States

Operations progress through these states:

1. **pending** - Created, not started
2. **running** - Currently executing
3. **completed** - Finished successfully
4. **failed** - Error occurred
5. **cancelled** - Cancelled by user

## Progress Tracking

Progress is reported as percentage (0.0 to 100.0):

- **Scan**: 0% → 50% (starting) → 100%
- **Group**: 0% → 30% (analyzing) → 100%
- **Convert**: 0% → 20% (starting) → 100%

## Response Format

All endpoints return JSON with consistent structure:

```json
{
  "success": true,
  "message": "Operation ID: abc-123-def",
  "data": { /* operation-specific data */ }
}
```

Error responses:

```json
{
  "success": false,
  "error": "Error message",
  "detail": "Detailed error information"
}
```

## Rate Limiting

Currently no rate limiting. Will be added in production (Phase 8).

## Authentication

Currently no authentication. OAuth will be added in Phase 4.

## WebSocket (Coming in Phase 3)

Real-time updates via WebSocket will be available at:

```javascript
// Coming soon!
const socket = io('http://localhost:8000');

socket.on('operation_update', (data) => {
  console.log(`Progress: ${data.progress}%`);
});
```

## Testing

Use the included test script:

```bash
cd backend
python test_api.py
```

Or test manually:

```bash
# Health check
curl http://localhost:8000/health

# Scan directory
curl -X POST http://localhost:8000/api/v1/scan \
  -H "Content-Type: application/json" \
  -d '{"path": "C:\\Comics", "recursive": true}'

# Check status
curl http://localhost:8000/api/v1/status
```

## Troubleshooting

**"Operation not found"**
- Operation IDs expire after 1000 operations
- Check `/api/v1/status` for active operations

**Upload fails with 400**
- Check file extension is allowed (.cbz, .cbr, .pdf, .epub, .zip, .rar)
- Ensure file size is reasonable (no hard limit yet)

**Cannot connect**
- Ensure server is running: `python backend/main.py`
- Check firewall allows port 8000
- Try `http://localhost:8000/health`

## Next Phase

**Phase 3: WebSocket Real-Time Updates** (Coming Soon)
- Real-time progress streaming
- Live operation monitoring
- Push notifications

---

**Version**: 2.1.0 (Phase 2 Complete)  
**Last Updated**: December 30, 2025
