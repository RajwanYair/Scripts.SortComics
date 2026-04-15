#!/bin/bash
# Start Comic Book Sorter Web API Backend
# v2.1.0

echo ""
echo "========================================================================"
echo " Comic Book Sorter Web API Backend"
echo " v2.1.0"
echo "========================================================================"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "WARNING: .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo ""
    echo "Please edit .env file with your settings before continuing."
    exit 1
fi

echo "Starting FastAPI server..."
echo ""
echo "API will be available at:"
echo "  - API: http://localhost:8000"
echo "  - Docs: http://localhost:8000/docs"
echo "  - ReDoc: http://localhost:8000/redoc"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the server
python3 main.py
