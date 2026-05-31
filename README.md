# Imperium - Learning Analytics Platform

🏆 This project was built for the Imperial Learning Analytics Hackathon and won **1st place in "Best Technical Execution"**.

Imperium is a student-facing learning analytics platform that turns activity traces into actionable progress insights, engagement trends, and personalized nudges.


## What It Does

- Ingests and analyzes student engagement/activity data.
- Provides module-level and cohort-aware engagement analytics.
- Surfaces low-friction, personalized nudges for study behavior.
- Combines a production-style API layer with two UX surfaces.

## Architecture

- `backend/` - FastAPI service for analytics, attendance, auth scaffolding, and nudge endpoints.
- `frontend/` - React + Vite web application for interactive analytics views.
- `streamlit/` - rapid analytics dashboard and exploratory interface.
- `models/` - model artifacts and prepared analytics data.

## Tech Stack

- Backend: FastAPI, SQLAlchemy/SQLModel, Pandas
- Frontend: React, TypeScript, Vite
- Analytics UI: Streamlit
- Optional local LLM integration: Ollama-compatible endpoint

## Quick Start

```bash
./setup.sh
./run.sh
```

Services:
- Frontend: `http://localhost:5173`
- Backend API: `http://localhost:8000` (docs at `/docs`)
- Streamlit: `http://localhost:8501`

## Run Services Individually

```bash
./run-backend.sh
./run-frontend.sh
./run-streamlit.sh
```

## Configuration

Create local config in `backend/.env` (example variables):
- `API_PREFIX`
- `CORS_ORIGINS`
- `MODELS_DIR`
- `OLLAMA_HOST`

## Notes

- This repository is presented as an engineering portfolio project.
- Hackathon administration docs were intentionally trimmed to keep focus on the product and implementation.
