#!/bin/bash
# Setup script for Breast Cancer Analyzer development environment
set -e

echo "=== Breast Cancer Analyzer Setup ==="

# Python virtual environment
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

# Backend dependencies
echo "Installing backend dependencies..."
pip install -r backend/requirements.txt

# Create directories
mkdir -p data/uploads data/datasets models/weights

# Copy environment file
if [ ! -f "backend/.env" ]; then
    cp backend/.env.example backend/.env
    echo "Created backend/.env from template — edit with your configuration"
fi

# Frontend dependencies
if command -v npm &> /dev/null; then
    echo "Installing frontend dependencies..."
    cd frontend && npm install && cd ..
    echo "Installing admin dependencies..."
    cd admin && npm install && cd ..
else
    echo "npm not found — skip frontend dependency install"
fi

# Initialize database
echo "Initializing database..."
PYTHONPATH=. python -c "
import asyncio
from backend.app.db.database import init_db
asyncio.run(init_db())
print('Database initialized')
"

echo ""
echo "=== Setup Complete ==="
echo ""
echo "To start development:"
echo "  Backend:  source venv/bin/activate && uvicorn backend.app.main:app --reload"
echo "  Frontend: cd frontend && npm run dev"
echo "  Admin:    cd admin && npm run dev"
echo ""
echo "Or use Docker: docker compose up --build"
