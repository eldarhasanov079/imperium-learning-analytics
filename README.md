# 🧠 Imperium — Learning Analytics Platform

**Take command of your progress**

Imperium is a student-centred learning-analytics platform designed for Imperial College London students. It transforms raw activity traces into simple, meaningful insights, helping you understand "How am I really doing?" each week.

---

## ⚙️ Tech Stack

| Layer | Framework | Description |
|-------|------------|-------------|
| Backend | [FastAPI](https://fastapi.tiangolo.com) | REST API for analytics and nudges |
| Frontend | [React + Vite](https://vitejs.dev) | Web UI with multiple tabs |
| Analytics UI | [Streamlit](https://streamlit.io) | Interactive dashboards |
| Language Model | Local LLM (e.g. Ollama) | Generates student nudges |
| Data | LA Dataset | Used for analysis & predictions |

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+** (with `pip` and `venv` or `virtualenv`)
  - The script will automatically detect `python3` or `python`
  - Works with various Python versions (3.8, 3.9, 3.10, 3.11, 3.12, etc.)
- **Node.js** (with `npm`)
  - Any modern version works - no version restrictions
- **Bash** (for running scripts on Unix-like systems)
  - On Windows, use Git Bash or WSL

### Setup (One Command)

```bash
./setup.sh
```

This will:
- Automatically detect and use available Python version (`python3` or `python`)
- Create Python virtual environments for backend and Streamlit
- Install all Python dependencies
- Install all frontend dependencies
- Set up configuration files

**Note:** The setup script is flexible and works with various Python and npm versions. It will warn about potential issues but won't enforce a single specific version.

### Run (One Command)

```bash
./run.sh
```

This starts all three services:
- **Backend API** → http://localhost:8000 (API docs at `/docs`)
- **Frontend** → http://localhost:5173
- **Streamlit** → http://localhost:8501

Press `Ctrl+C` to stop all services.

---

## 📋 Manual Setup (Alternative)

If you prefer to set up manually:

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e .
```

### Frontend

```bash
cd frontend
npm install
```

### Streamlit

```bash
cd streamlit
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

---

## 🎯 Running Individual Services

If you need to run services separately (e.g., for debugging):

```bash
# Backend only
./run-backend.sh

# Frontend only  
./run-frontend.sh

# Streamlit only
./run-streamlit.sh
```

---

## 📁 Project Structure

```
team-f/
├── backend/           # FastAPI backend
│   ├── app/
│   │   ├── main.py   # FastAPI app entry point
│   │   ├── config.py # Configuration
│   │   ├── routers/  # API routes
│   │   ├── models/   # Data models
│   │   └── services/ # Business logic
│   ├── tests/        # Tests
│   └── pyproject.toml # Dependencies
│
├── frontend/         # React frontend
│   ├── src/
│   │   ├── App.tsx   # Main app component
│   │   ├── pages/    # Page components
│   │   └── lib/      # Utilities (API client)
│   └── package.json  # Dependencies
│
├── streamlit/        # Streamlit dashboards
│   ├── app.py        # Main app
│   └── pages/        # Dashboard pages
│
├── models/           # AI models/artifacts
├── setup.sh          # Setup script
├── run.sh            # Run all services
└── README.md         # This file
```

---

## 🔧 API Endpoints

### Health
- `GET /api/health` - Health check

### Engagement
- `GET /api/engagement/weekly` - Get weekly engagement metrics

### Attendance
- `POST /api/attendance` - Record attendance

### Nudges
- `GET /api/nudges` - List nudges
- `POST /api/nudges/ai-nudge` - Generate AI nudge

### Auth
- `POST /api/auth/login` - Login (TODO)
- `POST /api/auth/logout` - Logout (TODO)

**Interactive API Documentation**: http://localhost:8000/docs

---

## 🛠️ Development

### Backend Development

```bash
cd backend
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```

Or use the Makefile:

```bash
cd backend
make dev
```

**Note:** The scripts automatically detect your Python installation (`python3` or `python`) and work with Python 3.8+.

### Frontend Development

```bash
cd frontend
npm run dev
```

### Testing

```bash
# Backend tests
cd backend
pytest

# Or with Makefile
make test
```

---

## 📝 Environment Variables

Backend configuration can be customized via `.env` file:

```bash
cd backend
cp .env.example .env
# Edit .env with your settings
```

Key variables:
- `API_PREFIX` - API route prefix (default: `/api`)
- `CORS_ORIGINS` - Allowed CORS origins
- `DATABASE_URL` - Database connection string
- `OLLAMA_HOST` - Ollama server URL (if using local LLM)

---

## 🐛 Troubleshooting

### Port Already in Use

If a port is already in use, you can:
- Kill the process using that port
- Or modify the port in the respective configuration file

### Virtual Environment Issues

If virtual environments aren't working:
```bash
# Remove and recreate
rm -rf backend/.venv streamlit/.venv
./setup.sh
```

### Frontend Dependencies

If frontend has issues:
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Backend Import Errors

If you see import errors in the backend:
```bash
cd backend
source .venv/bin/activate
pip install -e .
```

---

## 👥 For Teammates

1. **Clone the repository**
2. **Run setup**: `./setup.sh`
3. **Run the app**: `./run.sh`
4. **Open browser**: http://localhost:5173

That's it! The setup script handles everything automatically.

---

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com)
- [React Documentation](https://react.dev)
- [Streamlit Documentation](https://docs.streamlit.io)
- [Vite Documentation](https://vitejs.dev)

---

## 📄 License

This project is for educational/hackathon purposes.
