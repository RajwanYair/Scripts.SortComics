#!/bin/bash
# Build script for Docker images

set -e

echo "Building Comic Book Sorter Docker Images..."

# Build backend
echo "Building backend..."
docker build -t comic-sorter-backend:latest ./backend
echo "✓ Backend image built"

# Build frontend
echo "Building frontend..."
docker build -t comic-sorter-frontend:latest ./frontend
echo "✓ Frontend image built"

echo ""
echo "Images built successfully!"
echo ""
echo "To start services:"
echo "  docker-compose up -d"
echo ""
echo "To view logs:"
echo "  docker-compose logs -f"
