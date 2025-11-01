#!/usr/bin/env bash
set -e

cd "$(dirname "$0")/streamlit" || exit 1

# Find Python command (python3 or python)
PYTHON_CMD=""
if command -v python3 >/dev/null 2>&1; then
    PYTHON_CMD="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON_CMD="python"
    # Verify it's Python 3
    if ! python -c "import sys; exit(0 if sys.version_info[0] >= 3 else 1)" 2>/dev/null; then
        echo "❌ Python 3 is required (found Python 2)"
        exit 1
    fi
else
    echo "❌ Python not found. Please install Python 3."
    exit 1
fi

# Check if virtual environment exists, create if not
if [ ! -d ".venv" ]; then
    echo "⚠️  Virtual environment not found. Creating one..."
    "$PYTHON_CMD" -m venv .venv || {
        if command -v virtualenv >/dev/null 2>&1; then
            virtualenv .venv
        else
            echo "❌ Could not create virtual environment"
            exit 1
        fi
    }
    echo "✅ Virtual environment created"
fi

# Activate virtual environment (support both Unix and Windows)
if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
elif [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
else
    echo "⚠️  Could not activate virtual environment, continuing anyway..."
fi

# Install dependencies if needed
if [ ! -f ".venv/bin/streamlit" ] && [ ! -f ".venv/Scripts/streamlit.exe" ]; then
    echo "📦 Installing Streamlit dependencies..."
    pip install -q --upgrade pip || true
    pip install -q -r requirements.txt || {
        echo "⚠️  Installation had issues, trying without cache..."
        pip install --no-cache-dir -r requirements.txt || {
            echo "❌ Failed to install dependencies"
            exit 1
        }
    }
fi

# Run Streamlit
echo "🚀 Starting Streamlit on http://localhost:8501"
streamlit run app.py --server.port 8501 --server.headless true
