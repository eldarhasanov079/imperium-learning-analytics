# Local Development Guide

This guide provides instructions for setting up and running the Learning Analytics application locally.

## Prerequisites

- Python 3.11+
- Node.js 18+ and npm
- `uv` (optional, for Python dependency management) or `pip`
- Streamlit (for the analytics dashboard)

## Project Structure

```
team-f/
├── backend/      # FastAPI backend
├── frontend/     # React + Vite frontend
├── streamlit/    # Streamlit analytics dashboard
└── models/       # AI models and artifacts
```

## Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install dependencies:
   ```bash
   # Using uv (recommended)
   uv pip install -e ".[dev]"
   
   # Or using pip
   pip install -e ".[dev]"
   ```

3. Copy environment file:
   ```bash
   cp .env.example .env
   ```

4. Update `.env` with your configuration (LLM API keys, etc.)

5. Run the backend:
   ```bash
   make run
   # Or manually:
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

The API will be available at `http://localhost:8000`
API docs at `http://localhost:8000/docs`

## Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

The frontend will be available at `http://localhost:5173`

## Streamlit Setup

1. Navigate to the streamlit directory:
   ```bash
   cd streamlit
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the Streamlit app:
   ```bash
   streamlit run app.py
   ```

The Streamlit dashboard will be available at `http://localhost:8501`

## Running All Services

### Option 1: Using Docker Compose

```bash
docker-compose up
```

This will start all three services (backend, frontend, streamlit) simultaneously.

### Option 2: Manual (Three Terminals)

**Terminal 1 - Backend:**
```bash
cd backend && make run
```

**Terminal 2 - Frontend:**
```bash
cd frontend && npm run dev
```

**Terminal 3 - Streamlit:**
```bash
cd streamlit && streamlit run app.py
```

## Testing

### Backend Tests

```bash
cd backend
make test
```

### Frontend Tests

```bash
cd frontend
npm run test
```

## Linting and Formatting

### Backend

```bash
cd backend
make lint    # Run linters
make format  # Auto-format code
```

### Frontend

```bash
cd frontend
npm run lint
```

## Development Workflow

1. Start all services
2. Backend API: `http://localhost:8000`
3. Frontend UI: `http://localhost:5173`
4. Streamlit Dashboard: `http://localhost:8501`
5. Frontend automatically embeds Streamlit in an iframe on the "Streamlit" tab

## Troubleshooting

### Backend won't start
- Check if port 8000 is already in use
- Verify Python version (3.11+)
- Ensure dependencies are installed

### Frontend won't connect to backend
- Verify backend is running on port 8000
- Check CORS settings in `backend/app/config.py`
- Ensure proxy is configured in `vite.config.ts`

### Streamlit iframe not loading
- Ensure Streamlit is running on port 8501
- Check browser console for CORS errors
- Verify `streamlit/.streamlit/config.toml` settings

## Next Steps

- [ ] Set up database connection
- [ ] Implement data models
- [ ] Connect frontend to backend APIs
- [ ] Add authentication
- [ ] Implement analytics calculations
- [ ] Set up LLM integration for nudges

