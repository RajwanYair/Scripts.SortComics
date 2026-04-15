# Docker Deployment Guide

Quick guide to deploy Comic Book Sorter with Docker.

## Prerequisites

- Docker 20.10+
- Docker Compose 2.0+

## Quick Start

### 1. Build and Start

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Check status
docker-compose ps
```

### 2. Access Application

- **Frontend**: http://localhost
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### 3. Stop Services

```bash
# Stop services
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

## Configuration

### Backend Environment

Edit `backend/.env.docker` or set in `docker-compose.yml`:

```env
API_TITLE=Comic Book Sorter API
API_VERSION=2.1.0
DEBUG=false
UPLOAD_DIR=/app/uploads
TEMP_DIR=/app/temp
```

### Frontend Environment

Frontend uses relative paths in production:
- API: `/api/v1`
- WebSocket: `/ws`

## Development Mode

Run with hot reload:

```bash
# Backend
cd backend
docker build -t comic-sorter-backend:dev .
docker run -p 8000:8000 -v $(pwd):/app comic-sorter-backend:dev

# Frontend
cd frontend
npm run dev
```

## Production Deployment

### Build Images

```bash
# Build backend
docker build -t comic-sorter-backend:latest ./backend

# Build frontend
docker build -t comic-sorter-frontend:latest ./frontend
```

### Run with Docker Compose

```bash
docker-compose up -d
```

### Custom Port Mapping

Edit `docker-compose.yml`:

```yaml
services:
  frontend:
    ports:
      - "8080:80"  # Change 8080 to your desired port
```

## Volumes

Persistent data stored in Docker volumes:

- `backend-uploads` - Uploaded files
- `backend-temp` - Temporary files

### Backup Volumes

```bash
# Backup uploads
docker run --rm -v comic-sorter_backend-uploads:/data -v $(pwd):/backup alpine tar czf /backup/uploads-backup.tar.gz /data

# Restore uploads
docker run --rm -v comic-sorter_backend-uploads:/data -v $(pwd):/backup alpine tar xzf /backup/uploads-backup.tar.gz -C /
```

## Health Checks

Services include health checks:

```bash
# Check backend health
curl http://localhost:8000/health

# Check frontend health
curl http://localhost/health
```

## Logs

```bash
# All services
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f frontend

# Last 100 lines
docker-compose logs --tail=100
```

## Troubleshooting

### Backend Not Starting

```bash
# Check logs
docker-compose logs backend

# Rebuild
docker-compose build --no-cache backend
docker-compose up -d backend
```

### Frontend Not Connecting to Backend

1. Check network: `docker network inspect comic-sorter_comic-sorter-network`
2. Verify nginx config: `docker exec comic-sorter-frontend cat /etc/nginx/conf.d/default.conf`
3. Test API directly: `curl http://localhost:8000/health`

### Permission Issues

```bash
# Fix upload directory permissions
docker exec -it comic-sorter-backend chown -R 1000:1000 /app/uploads
```

## Security

### Production Checklist

- [ ] Change default ports
- [ ] Enable HTTPS (use reverse proxy)
- [ ] Set strong secrets
- [ ] Disable DEBUG mode
- [ ] Configure firewall
- [ ] Use Docker secrets for sensitive data

### HTTPS with Traefik

Add to `docker-compose.yml`:

```yaml
services:
  traefik:
    image: traefik:v2.10
    command:
      - "--providers.docker=true"
      - "--entrypoints.web.address=:80"
      - "--entrypoints.websecure.address=:443"
      - "--certificatesresolvers.myresolver.acme.httpchallenge=true"
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - ./letsencrypt:/letsencrypt

  frontend:
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.frontend.rule=Host(`your-domain.com`)"
      - "traefik.http.routers.frontend.tls.certresolver=myresolver"
```

## Performance

### Optimize Build

```bash
# Use BuildKit for faster builds
DOCKER_BUILDKIT=1 docker-compose build
```

### Resource Limits

Add to `docker-compose.yml`:

```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '0.5'
          memory: 512M
```

## Updates

### Update Images

```bash
# Pull latest code
git pull

# Rebuild and restart
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Rolling Update

```bash
# Update backend without downtime
docker-compose build backend
docker-compose up -d --no-deps backend

# Update frontend
docker-compose build frontend
docker-compose up -d --no-deps frontend
```

---

**Last Updated**: December 30, 2025  
**Docker Version**: 20.10+  
**Compose Version**: 2.0+
