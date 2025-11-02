#!/usr/bin/env bash
# Unified script to run all services
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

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

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}🚀 Starting StudyCoach Application${NC}"
echo "================================"
echo ""

# Function to cleanup background processes on exit
cleanup() {
    echo ""
    echo -e "${YELLOW}⚠️  Shutting down services...${NC}"
    jobs -p | xargs -r kill 2>/dev/null || true
    exit
}

trap cleanup SIGINT SIGTERM EXIT

# Start backend
echo -e "${GREEN}📦 Starting Backend...${NC}"
cd "$SCRIPT_DIR/backend"
if [ ! -d ".venv" ]; then
    "$PYTHON_CMD" -m venv .venv || {
        if command -v virtualenv >/dev/null 2>&1; then
            virtualenv .venv
        else
            echo "❌ Could not create virtual environment"
            exit 1
        fi
    }
fi

# Activate venv (support both Unix and Windows paths)
if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
elif [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
fi

if [ ! -f ".venv/bin/uvicorn" ] && [ ! -f ".venv/Scripts/uvicorn.exe" ]; then
    pip install -q --upgrade pip || true
    pip install -q -e . || {
        pip install --no-cache-dir -e . || {
            echo "❌ Failed to install backend dependencies"
            exit 1
        }
    }
fi

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 > /tmp/backend.log 2>&1 &
BACKEND_PID=$!
echo "   Backend running (PID: $BACKEND_PID) → http://localhost:8000"

# Wait a bit for backend to start
sleep 2

# Start frontend
echo -e "${GREEN}🎨 Starting Frontend...${NC}"
cd "$SCRIPT_DIR/frontend"
if [ ! -d "node_modules" ]; then
    npm install --silent || npm install
fi
npm run dev > /tmp/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "   Frontend running (PID: $FRONTEND_PID) → http://localhost:5173"

# Wait a bit for frontend to start
sleep 2

# Start Streamlit
echo -e "${GREEN}📊 Starting Streamlit...${NC}"
cd "$SCRIPT_DIR/streamlit"
if [ ! -d ".venv" ]; then
    "$PYTHON_CMD" -m venv .venv || {
        if command -v virtualenv >/dev/null 2>&1; then
            virtualenv .venv
        else
            echo "❌ Could not create virtual environment"
            exit 1
        fi
    }
fi

# Activate venv
if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
elif [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
fi

if [ ! -f ".venv/bin/streamlit" ] && [ ! -f ".venv/Scripts/streamlit.exe" ]; then
    pip install -q --upgrade pip || true
    pip install -q -r requirements.txt || {
        pip install --no-cache-dir -r requirements.txt || {
            echo "❌ Failed to install Streamlit dependencies"
            exit 1
        }
    }
fi

streamlit run app.py \
  --server.port 8501 \
  --server.headless true \
  --server.address 0.0.0.0 \
  --server.enableCORS true \
  --server.enableXsrfProtection false \
  --browser.gatherUsageStats false \
  > /tmp/streamlit.log 2>&1 &
STREAMLIT_PID=$!
echo "   Streamlit running (PID: $STREAMLIT_PID) → http://localhost:8501"

echo ""
echo -e "${GREEN}✅ All services started!${NC}"
echo "================================"
echo "📚 Backend API:    http://localhost:8000/docs"
echo "🎨 Frontend:       http://localhost:5173"
echo "📊 Streamlit:      http://localhost:8501"
echo ""
echo -e "${YELLOW}Press Ctrl+C to stop all services${NC}"
echo ""

# Wait for all background jobs
wait
