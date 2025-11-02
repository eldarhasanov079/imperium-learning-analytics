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

# Determine pip and streamlit commands based on venv
if [ -d ".venv" ]; then
    if [ -f ".venv/bin/python" ]; then
        # Unix venv
        PIP_CMD=".venv/bin/python -m pip"
        STREAMLIT_CMD=".venv/bin/streamlit"
        PYTHON_VENV=".venv/bin/python"
    elif [ -f ".venv/Scripts/python.exe" ]; then
        # Windows venv
        PIP_CMD=".venv/Scripts/python.exe -m pip"
        STREAMLIT_CMD=".venv/Scripts/streamlit.exe"
        PYTHON_VENV=".venv/Scripts/python.exe"
    else
        echo "⚠️  Virtual environment exists but Python not found. Recreating..."
        rm -rf .venv
        "$PYTHON_CMD" -m venv .venv
        if [ -f ".venv/bin/python" ]; then
            PIP_CMD=".venv/bin/python -m pip"
            STREAMLIT_CMD=".venv/bin/streamlit"
            PYTHON_VENV=".venv/bin/python"
        else
            PIP_CMD="$PYTHON_CMD -m pip"
            STREAMLIT_CMD="$PYTHON_CMD -m streamlit"
        fi
    fi
else
    echo "⚠️  Virtual environment not found. Using system Python..."
    PIP_CMD="$PYTHON_CMD -m pip"
    STREAMLIT_CMD="$PYTHON_CMD -m streamlit"
fi

# Verify pip is available
if ! $PIP_CMD --version >/dev/null 2>&1; then
    echo "❌ pip is not available. Please install pip."
    exit 1
fi

# Install dependencies if needed
if [ ! -f ".venv/bin/streamlit" ] && [ ! -f ".venv/Scripts/streamlit.exe" ]; then
    echo "📦 Installing Streamlit dependencies..."
    $PIP_CMD install -q --upgrade pip || true
    $PIP_CMD install -q -r requirements.txt || {
        echo "⚠️  Installation had issues, trying without cache..."
        $PIP_CMD install --no-cache-dir -r requirements.txt || {
            echo "❌ Failed to install dependencies"
            exit 1
        }
    }
    # Re-determine streamlit command after installation
    if [ -f ".venv/bin/streamlit" ]; then
        STREAMLIT_CMD=".venv/bin/streamlit"
    elif [ -f ".venv/Scripts/streamlit.exe" ]; then
        STREAMLIT_CMD=".venv/Scripts/streamlit.exe"
    fi
fi

# Run Streamlit
echo "🚀 Starting Streamlit on http://localhost:8501"
echo "📊 Dashboard will be available at http://localhost:8501"
echo "🔗 Access it directly or via the Imperium frontend at http://localhost:5173"
echo ""
exec $STREAMLIT_CMD run app.py \
  --server.port 8501 \
  --server.headless true \
  --server.address 0.0.0.0 \
  --server.enableCORS true \
  --server.enableXsrfProtection false \
  --browser.gatherUsageStats false
