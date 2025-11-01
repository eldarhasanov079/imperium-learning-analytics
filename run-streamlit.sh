#!/usr/bin/env bash
set -e

cd "$(dirname "$0")/streamlit" || exit 1

# Check if virtual environment exists, create if not
if [ ! -d ".venv" ]; then
    echo "⚠️  Virtual environment not found. Creating one..."
    python3 -m venv .venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
source .venv/bin/activate

# Install dependencies if needed
if [ ! -f ".venv/bin/streamlit" ]; then
    echo "📦 Installing Streamlit dependencies..."
    pip install -q --upgrade pip
    pip install -q -r requirements.txt
fi

# Run Streamlit
echo "🚀 Starting Streamlit on http://localhost:8501"
streamlit run app.py --server.port 8501 --server.headless true
