#!/usr/bin/env bash
# Setup script for StudyCoach - installs all dependencies
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "🚀 StudyCoach Setup"
echo "==================="
echo ""

# Check prerequisites
# command -v python3 >/dev/null 2>&1 || { echo "❌ Python 3 is required but not installed. Aborting." >&2; exit 1; }
command -v npm >/dev/null 2>&1 || { echo "❌ npm is required but not installed. Aborting." >&2; exit 1; }

# --- 1. Backend Setup ---
echo "📦 Setting up backend..."
cd "$SCRIPT_DIR/backend"

if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    echo "   ✅ Created virtual environment"
fi

source .venv/bin/activate
pip install -q --upgrade pip wheel
pip install -q -e .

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
    npm install --silent
    echo "   ✅ Installed dependencies"
else
    echo "   ✅ Dependencies already installed"
fi

cd "$SCRIPT_DIR"

# --- 3. Streamlit Setup ---
echo "📦 Setting up Streamlit..."
cd "$SCRIPT_DIR/streamlit"

if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    echo "   ✅ Created virtual environment"
fi

source .venv/bin/activate
pip install -q --upgrade pip
pip install -q -r requirements.txt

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
echo "  ./run-frontend.sh     # Frontend only"
echo "  ./run-streamlit.sh    # Streamlit only"
echo ""
echo "Happy hacking! 🚀"
