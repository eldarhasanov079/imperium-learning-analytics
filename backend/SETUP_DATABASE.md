# Database Setup Guide

## Neon PostgreSQL Integration

Your Neon database is now wired up to the StudyCoach backend.

## Quick Start

1. **Install dependencies** (if not already done):
   ```bash
   cd backend
   source .venv/bin/activate
   pip install -e .
   ```

2. **Verify connection**:
   ```bash
   # Start the backend
   make dev
   # Or: uvicorn app.main:app --reload
   
   # Test the health endpoint
   curl http://localhost:8000/api/health
   ```

## How It Works

### Authentication Flow

1. **User signs up/logs in via Firebase** (frontend)
2. **Frontend calls `/api/auth/sync`** with Firebase UID and email
3. **Backend creates/updates user** in Neon database:
   - Creates new user record if doesn't exist
   - Updates `last_login_at` if user exists
   - Returns user data

### API Endpoints

- `POST /api/auth/sync` - Sync user after Firebase auth
  - Body: `{ firebase_uid, email, full_name? }`
  - Creates user if new, updates last_login if exists

- `GET /api/auth/me?firebase_uid=<uid>` - Get user by Firebase UID

- `PUT /api/auth/me?firebase_uid=<uid>` - Update user profile

- `GET /api/health` - Health check (includes DB connection status)

## Frontend Integration

The frontend automatically:
- Calls `/api/auth/sync` after successful Firebase signup/login
- Fetches user data from database
- Stores `dbUser` in AuthContext for use throughout the app

## Database Connection

The connection string is configured in:
- `backend/app/config.py` (default)
- `backend/.env` (override with environment variable)

**Note:** For production, move the database URL to `.env` file and add `.env` to `.gitignore`.

## Testing

1. **Sign up** a new user in the frontend
2. **Check database**:
   ```sql
   SELECT * FROM users ORDER BY created_at DESC LIMIT 5;
   ```
3. **Login** as the same user - should update `last_login_at`
4. **Check Account page** - should show database user info

## Troubleshooting

### Database connection fails
- Check Neon connection string in `config.py`
- Verify network allows connections to Neon
- Check if database exists in Neon console

### User not syncing
- Check browser console for API errors
- Verify backend is running on port 8000
- Check CORS settings if frontend can't reach backend

### Import errors
- Run: `pip install -e .` in backend directory
- Ensure all dependencies are installed

