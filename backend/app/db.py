"""Database connection and session management."""

from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from typing import Generator
import logging

from app.config import settings

logger = logging.getLogger(__name__)

# Create database engine with connection pool settings
try:
    # Parse connection string - Neon URL already has sslmode in query params
    db_url = settings.DATABASE_URL
    
    # For Neon, ensure SSL is properly configured
    if "neon.tech" in db_url and "sslmode" not in db_url:
        if "?" in db_url:
            db_url += "&sslmode=require"
        else:
            db_url += "?sslmode=require"
    
    # Use psycopg2 connection pool for PostgreSQL
    engine = create_engine(
        db_url,
        poolclass=QueuePool,
        pool_pre_ping=True,  # Verify connections before using
        pool_size=3,
        max_overflow=5,
        pool_recycle=300,  # Recycle connections after 5 minutes
        echo=False,  # Set to True for SQL logging
    )
    logger.info("Database engine created successfully")
except Exception as e:
    logger.error(f"Failed to create database engine: {e}")
    raise

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class for models
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """Database session dependency."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables."""
    try:
        # Import models to register them with Base
        from app.models import user_db  # noqa: F401
        
        # Test connection first
        from sqlalchemy import text
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            result.fetchone()
        
        logger.info("Database connection successful")
        
        # Create tables if they don't exist (won't overwrite existing ones)
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables initialized")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        # Don't crash the app if DB init fails - might be connection issue
        # But still raise so we know something is wrong
        raise

