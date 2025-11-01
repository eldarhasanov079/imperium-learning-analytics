#!/usr/bin/env bash
# Unified script to run all services
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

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
    python3 -m venv .venv
fi
source .venv/bin/activate
if [ ! -f ".venv/bin/uvicorn" ]; then
    pip install -q --upgrade pip && pip install -q -e .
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
    npm install --silent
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
    python3 -m venv .venv
fi
source .venv/bin/activate
if [ ! -f ".venv/bin/streamlit" ]; then
    pip install -q --upgrade pip && pip install -q -r requirements.txt
fi
streamlit run app.py --server.port 8501 --server.headless true > /tmp/streamlit.log 2>&1 &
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

