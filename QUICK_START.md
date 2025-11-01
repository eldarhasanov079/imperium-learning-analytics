# 🚀 Quick Start Guide

## Setup & Run (2 Commands)

```bash
# 1. Setup (install all dependencies)
./setup.sh

# 2. Run (start all services)
./run.sh
```

That's it! The app will be available at:
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000/docs
- **Streamlit**: http://localhost:8501

Press `Ctrl+C` to stop all services.

---

## For Teammates

1. Clone the repo
2. Run `./setup.sh` (one-time setup)
3. Run `./run.sh` (start the app)

No additional configuration needed!

---

## Individual Services

If you need to run services separately:

```bash
./run-backend.sh    # Backend only (port 8000)
./run-frontend.sh   # Frontend only (port 5173)
./run-streamlit.sh  # Streamlit only (port 8501)
```

---

## Troubleshooting

### Port already in use?
Kill the process or change the port in the respective config file.

### Dependencies not found?
Run `./setup.sh` again.

### Virtual environment issues?
```bash
rm -rf backend/.venv streamlit/.venv
./setup.sh
```

