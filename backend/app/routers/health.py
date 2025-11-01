from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.deps import get_db

router = APIRouter(tags=["health"])

@router.get("/health")
def health(db: Session = Depends(get_db)):
    """Health check with database connectivity test."""
    try:
        # Test database connection
        result = db.execute(text("SELECT 1"))
        result.fetchone()
        db_healthy = True
        db_error = None
    except Exception as e:
        db_healthy = False
        db_error = str(e)
    
    return {
        "status": "ok",
        "database": "connected" if db_healthy else "disconnected",
        "db_error": db_error if not db_healthy else None
    }

@router.get("/health/db")
def health_db(db: Session = Depends(get_db)):
    """Detailed database health check."""
    checks = {
        "connection": False,
        "users_table": False,
        "user_count": 0,
        "errors": []
    }
    
    try:
        # Test connection
        result = db.execute(text("SELECT 1"))
        result.fetchone()
        checks["connection"] = True
        
        # Check if users table exists and get count
        try:
            result = db.execute(text("SELECT COUNT(*) FROM users"))
            checks["user_count"] = result.fetchone()[0]
            checks["users_table"] = True
        except Exception as e:
            checks["errors"].append(f"Users table check failed: {str(e)}")
            
    except Exception as e:
        checks["errors"].append(f"Database connection failed: {str(e)}")
    
    return {
        "status": "ok" if checks["connection"] else "error",
        "checks": checks
    }

@router.get("/health/auth")
def health_auth(db: Session = Depends(get_db)):
    """Check auth endpoints functionality."""
    checks = {
        "db_accessible": False,
        "recent_logins": 0,
        "errors": []
    }
    
    try:
        # Check if we can query users
        result = db.execute(text("SELECT COUNT(*) FROM users WHERE last_login_at > NOW() - INTERVAL '1 hour'"))
        checks["recent_logins"] = result.fetchone()[0]
        checks["db_accessible"] = True
    except Exception as e:
        checks["errors"].append(f"Auth health check failed: {str(e)}")
    
    return {
        "status": "ok" if checks["db_accessible"] else "error",
        "checks": checks
    }
