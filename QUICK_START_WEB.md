# Quick Start Guide - Web Interface

Get the Comic Book Sorter web interface running in 5 minutes.

## Prerequisites

Choose one of the following setups:

**Option A: Docker** (Recommended - Easiest)
- Docker 20.10+ installed
- Docker Compose 2.0+ installed

**Option B: Manual Setup**
- Python 3.8+ installed
- Node.js 18+ installed (download from nodejs.org)
- Git (to clone the repository)

## Quick Start with Docker (2 minutes)

If you have Docker installed, this is the fastest way:

```bash
# Navigate to project directory
cd Scripts.SortComics

# Build and start all services
docker-compose up -d

# View logs (optional)
docker-compose logs -f
```

**That's it!** Open http://localhost in your browser.

- Frontend: http://localhost
- Backend API: http://localhost:8000/docs

To stop: `docker-compose down`

See [DOCKER.md](DOCKER.md) for advanced Docker usage.

---

## Manual Setup (5 minutes)

If you prefer running without Docker:

## Step 1: Backend Setup (2 minutes)

```bash
# Navigate to backend directory
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Start the backend server
python main.py
```

You should see:
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Test it**: Open http://localhost:8000/docs in your browser

## Step 2: Frontend Setup (3 minutes)

**Open a NEW terminal window** (keep backend running)

```bash
# Navigate to frontend directory
cd frontend

# Install Node.js dependencies (first time only, takes ~2 min)
npm install

# Create environment file
copy .env.example .env    # Windows
# OR
cp .env.example .env      # Linux/Mac

# Start the frontend development server
npm run dev
```

You should see:
```
VITE v5.0.8  ready in 500 ms

➜  Local:   http://localhost:3000/
➜  press h to show help
```

## Step 3: Use the Application

Open http://localhost:3000 in your browser

You should see:
- Dashboard with system status
- Sidebar navigation
- Green "System Operational" indicator

### Try It Out

1. **Click "Scan Files"** in the sidebar
2. Enter a directory path with comic files:
   - Windows: `C:\Comics`
   - Linux/Mac: `/home/user/Comics`
3. Check "Scan subdirectories recursively"
4. Select file types (.cbz, .cbr, .pdf, .epub)
5. Click "Start Scan"
6. View results in the Operations page

## Troubleshooting

### Backend Issues

**Problem**: `Python was not found`
- **Solution**: Install Python from python.org and add to PATH

**Problem**: `Module not found: fastapi`
- **Solution**: Run `pip install -r requirements.txt` in backend/

**Problem**: `Port 8000 already in use`
- **Solution**: Kill existing process or change port in `backend/config.py`

### Frontend Issues

**Problem**: `npm: command not found`
- **Solution**: Install Node.js from nodejs.org

**Problem**: `Failed to fetch`
- **Solution**: Ensure backend is running on port 8000

**Problem**: `Port 3000 already in use`
- **Solution**: The terminal will prompt for alternative port (Y to accept)

## What's Next?

### Learn More
- View **API Documentation**: http://localhost:8000/docs
- Read **Full Documentation**: See `WEB_INTERFACE.md`
- Check **Roadmap**: See `.github/ROADMAP.md`

### Development Workflow

1. **Backend changes**: Edit files in `backend/`, server auto-reloads
2. **Frontend changes**: Edit files in `frontend/src/`, browser auto-refreshes
3. **Test changes**: Use browser DevTools (F12) to inspect

### Common Tasks

**Scan a directory**:
```bash
curl -X POST http://localhost:8000/api/v1/scan \
  -H "Content-Type: application/json" \
  -d '{"path": "C:\\Comics", "recursive": true}'
```

**Check system health**:
```bash
curl http://localhost:8000/health
```

**View all operations**:
```bash
curl http://localhost:8000/api/v1/status
```

## Production Deployment (Coming Soon)

For production use, you'll be able to use Docker:

```bash
docker-compose up -d
```

This feature is planned for v2.1.0 final release.

## Need Help?

1. Check console output for errors
2. Review API docs at http://localhost:8000/docs
3. Check `backend/README.md` and `frontend/README.md`
4. Look at `WEB_INTERFACE.md` for architecture details

---

**Estimated Setup Time**: 5 minutes  
**Status**: Development (v2.1.0-alpha)  
**Last Updated**: December 30, 2025
