"""SQLAlchemy database model for User."""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON, ARRAY, Text
from sqlalchemy.dialects.postgresql import ARRAY as PG_ARRAY
from sqlalchemy.sql import func
from app.db import Base


class User(Base):
    """User database model."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    firebase_uid = Column(String(128), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(255), nullable=True)
    role = Column(String(20), nullable=False, default="student", index=True)
    student_id = Column(String(100), nullable=True, index=True)
    # Use PostgreSQL-specific ARRAY type
    module_ids = Column(PG_ARRAY(Text), default=[], nullable=True)
    cohort = Column(String(100), nullable=True, index=True)
    # Use JSONB for PostgreSQL (falls back to JSON if not available)
    preferences = Column(JSON, default={}, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    last_login_at = Column(DateTime(timezone=True), nullable=True)

