"""User data models."""

from datetime import datetime
from typing import Optional
from enum import Enum

from pydantic import BaseModel, EmailStr, Field


class UserRole(str, Enum):
    """User roles."""
    STUDENT = "student"
    EDUCATOR = "educator"
    ADMIN = "admin"


class UserBase(BaseModel):
    """Base user model."""
    email: EmailStr
    full_name: Optional[str] = None
    role: UserRole = UserRole.STUDENT


class UserCreate(UserBase):
    """User creation model."""
    firebase_uid: str = Field(..., description="Firebase Authentication UID")


class UserUpdate(BaseModel):
    """User update model."""
    full_name: Optional[str] = None
    role: Optional[UserRole] = None
    preferences: Optional[dict] = None
    is_active: Optional[bool] = None


class User(UserBase):
    """User model."""
    id: int
    firebase_uid: str
    preferences: dict = Field(default_factory=dict)
    is_active: bool = True
    created_at: datetime
    updated_at: datetime
    last_login_at: Optional[datetime] = None
    
    # Optional learning analytics fields
    student_id: Optional[str] = None  # External student ID from learning system
    module_ids: list[str] = Field(default_factory=list)  # Modules student is enrolled in
    cohort: Optional[str] = None  # Cohort/class identifier
    
    class Config:
        from_attributes = True


# SQL Schema example (for SQLAlchemy/PostgreSQL/MySQL)
"""
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    firebase_uid VARCHAR(128) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255),
    role VARCHAR(20) NOT NULL DEFAULT 'student',
    student_id VARCHAR(100),
    module_ids TEXT[],  -- PostgreSQL array, or JSON in MySQL
    cohort VARCHAR(100),
    preferences JSONB DEFAULT '{}',  -- PostgreSQL JSONB, or JSON in MySQL
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login_at TIMESTAMP,
    
    CONSTRAINT users_firebase_uid_key UNIQUE (firebase_uid),
    CONSTRAINT users_email_key UNIQUE (email)
);

CREATE INDEX idx_users_firebase_uid ON users(firebase_uid);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_student_id ON users(student_id) WHERE student_id IS NOT NULL;
CREATE INDEX idx_users_cohort ON users(cohort) WHERE cohort IS NOT NULL;
"""

# SQLite version (since you're using SQLite by default)
"""
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    firebase_uid TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    full_name TEXT,
    role TEXT NOT NULL DEFAULT 'student',
    student_id TEXT,
    module_ids TEXT,  -- JSON array as string
    cohort TEXT,
    preferences TEXT DEFAULT '{}',  -- JSON as string
    is_active INTEGER DEFAULT 1,  -- SQLite uses 0/1 for boolean
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now')),
    last_login_at TEXT
);

CREATE INDEX idx_users_firebase_uid ON users(firebase_uid);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_student_id ON users(student_id) WHERE student_id IS NOT NULL;
"""

