#!/usr/bin/env bash
set -e

cd "$(dirname "$0")/backend" || exit 1

# Check if virtual environment exists, create if not
if [ ! -d ".venv" ]; then
    echo "⚠️  Virtual environment not found. Creating one..."
    python3 -m venv .venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
source .venv/bin/activate

# Install dependencies if needed
if [ ! -f ".venv/bin/uvicorn" ]; then
    echo "📦 Installing backend dependencies..."
    pip install -q --upgrade pip
    pip install -q -e .
fi

# Run the backend
echo "🚀 Starting backend server on http://localhost:8000"
echo "📚 API docs available at http://localhost:8000/docs"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
