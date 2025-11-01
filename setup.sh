#!/usr/bin/env bash
# Setup script for StudyCoach - installs all dependencies
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "🚀 StudyCoach Setup"
echo "==================="
echo ""

# Find Python command (python3 or python)
PYTHON_CMD=""
if command -v python3 >/dev/null 2>&1; then
    PYTHON_CMD="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON_CMD="python"
else
    echo "❌ Python not found. Please install Python."
    exit 1
fi

# --- 1. Backend Setup ---
echo "📦 Setting up backend..."
cd "$SCRIPT_DIR/backend"

if [ ! -d ".venv" ]; then
    echo "   Creating virtual environment..."
    "$PYTHON_CMD" -m venv .venv || {
        echo "   ⚠️  venv module not available, trying virtualenv..."
        if command -v virtualenv >/dev/null 2>&1; then
            virtualenv .venv
        else
            echo "   ❌ Could not create virtual environment. Please install venv or virtualenv."
            exit 1
        fi
    }
    echo "   ✅ Created virtual environment"
fi

# Activate venv (works on Unix-like systems)
if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
elif [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
else
    echo "   ⚠️  Virtual environment activation script not found, continuing..."
fi

echo "   Installing backend dependencies..."
pip install -q --upgrade pip wheel || pip install -q --upgrade pip || true
pip install -q -e . || {
    echo "   ⚠️  Installation had issues. Trying with --no-cache-dir..."
    pip install -q --no-cache-dir -e . || {
        echo "   ⚠️  Some dependencies may have failed. Continuing anyway..."
    }
}

if [ ! -f ".env" ] && [ -f ".env.example" ]; then
    cp .env.example .env
    echo "   ✅ Created .env file from .env.example"
fi

echo "   ✅ Backend ready"
cd "$SCRIPT_DIR"

# --- 2. Frontend Setup ---
echo "📦 Setting up frontend..."
cd "$SCRIPT_DIR/frontend"

if [ ! -d "node_modules" ]; then
    echo "   Installing frontend dependencies..."
    npm install --silent || npm install || {
        echo "   ⚠️  npm install had issues, but continuing..."
    }
    echo "   ✅ Installed dependencies"
else
    echo "   ✅ Dependencies already installed"
fi

cd "$SCRIPT_DIR"

# --- 3. Streamlit Setup ---
echo "📦 Setting up Streamlit..."
cd "$SCRIPT_DIR/streamlit"

if [ ! -d ".venv" ]; then
    echo "   Creating virtual environment..."
    "$PYTHON_CMD" -m venv .venv || {
        echo "   ⚠️  venv module not available, trying virtualenv..."
        if command -v virtualenv >/dev/null 2>&1; then
            virtualenv .venv
        else
            echo "   ❌ Could not create virtual environment."
            exit 1
        fi
    }
    echo "   ✅ Created virtual environment"
fi

# Activate venv
if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
elif [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
else
    echo "   ⚠️  Virtual environment activation script not found, continuing..."
fi

echo "   Installing Streamlit dependencies..."
pip install -q --upgrade pip || true
pip install -q -r requirements.txt || {
    echo "   ⚠️  Installation had issues. Trying with --no-cache-dir..."
    pip install -q --no-cache-dir -r requirements.txt || {
        echo "   ⚠️  Some dependencies may have failed. Continuing anyway..."
    }
}

echo "   ✅ Streamlit ready"
cd "$SCRIPT_DIR"

echo ""
echo "🎉 Setup complete!"
echo ""
echo "To run the application:"
echo "  ./run.sh              # Run all services (recommended)"
echo ""
echo "Or run individually:"
echo "  ./run-backend.sh      # Backend only"
echo "  ./run-frontend.sh    # Frontend only"
echo "  ./run-streamlit.sh   # Streamlit only"
echo ""
echo "Happy hacking! 🚀"
