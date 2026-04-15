#!/bin/bash
# Run all tests - backend and frontend

set -e

echo "=========================================="
echo "Running Backend Tests (pytest)"
echo "=========================================="
cd backend
python -m pytest tests/ -v --tb=short --cov=. --cov-report=term-missing
echo ""
echo "✓ Backend tests passed"
echo ""

echo "=========================================="
echo "Running Frontend Tests (vitest)"
echo "=========================================="
cd ../frontend
npm test
echo ""
echo "✓ Frontend tests passed"
echo ""

echo "=========================================="
echo "All Tests Passed! ✓"
echo "=========================================="
