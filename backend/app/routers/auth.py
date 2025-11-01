"""Authentication routes."""

from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from pydantic import BaseModel, EmailStr

from app.deps import get_db
from app.models.user import UserCreate, UserUpdate, User as UserPydantic, UserRole
from app.models.user_db import User as UserDB

router = APIRouter(prefix="/auth", tags=["auth"])


class SyncUserRequest(BaseModel):
    """Request model for syncing Firebase user to database."""
    firebase_uid: str
    email: EmailStr
    full_name: Optional[str] = None
    photo_url: Optional[str] = None
    email_verified: Optional[bool] = False


@router.post("/verify-token")
async def verify_token(
    firebase_uid: str,
    email: str,
    full_name: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Verify Firebase token and create/update user in database.
    Called after successful Firebase authentication.
    """
    # Check if user exists
    user = db.query(UserDB).filter(UserDB.firebase_uid == firebase_uid).first()
    
    if user:
        # Update last login
        user.last_login_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(user)
    else:
        # Create new user
        try:
            user = UserDB(
                firebase_uid=firebase_uid,
                email=email,
                full_name=full_name,
                role="student",
                last_login_at=datetime.now(timezone.utc)
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=400, detail="User already exists")
    
    # Convert to Pydantic model
    return {
        "id": user.id,
        "firebase_uid": user.firebase_uid,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "student_id": user.student_id,
        "module_ids": user.module_ids or [],
        "cohort": user.cohort,
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "last_login_at": user.last_login_at.isoformat() if user.last_login_at else None,
    }


@router.get("/me")
async def get_current_user(
    firebase_uid: str,
    db: Session = Depends(get_db)
):
    """Get current user by Firebase UID."""
    user = db.query(UserDB).filter(UserDB.firebase_uid == firebase_uid).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not user.is_active:
        raise HTTPException(status_code=403, detail="User account is inactive")
    
    return {
        "id": user.id,
        "firebase_uid": user.firebase_uid,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "student_id": user.student_id,
        "module_ids": user.module_ids or [],
        "cohort": user.cohort,
        "preferences": user.preferences or {},
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "last_login_at": user.last_login_at.isoformat() if user.last_login_at else None,
    }


@router.put("/me")
async def update_user(
    firebase_uid: str,
    user_update: UserUpdate,
    db: Session = Depends(get_db)
):
    """Update current user profile."""
    user = db.query(UserDB).filter(UserDB.firebase_uid == firebase_uid).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update fields
    if user_update.full_name is not None:
        user.full_name = user_update.full_name
    if user_update.role is not None:
        user.role = user_update.role.value
    if user_update.preferences is not None:
        user.preferences = user_update.preferences
    if user_update.is_active is not None:
        user.is_active = user_update.is_active
    
    db.commit()
    db.refresh(user)
    
    return {
        "id": user.id,
        "firebase_uid": user.firebase_uid,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "preferences": user.preferences or {},
        "is_active": user.is_active,
    }


@router.post("/sync")
async def sync_user(
    request: SyncUserRequest = Body(...),
    db: Session = Depends(get_db)
):
    """
    Sync user after Firebase signup/login.
    Creates user if doesn't exist, updates last_login if exists.
    Receives all Firebase user data and stores it in database.
    """
    firebase_uid = request.firebase_uid
    email = request.email
    full_name = request.full_name
    photo_url = request.photo_url
    email_verified = request.email_verified or False
    
    user = db.query(UserDB).filter(UserDB.firebase_uid == firebase_uid).first()
    
    if user:
        # Update existing user with latest Firebase data
        if email and user.email != email:
            user.email = email
        if full_name:
            user.full_name = full_name
        
        # Store photo_url and email_verified in preferences
        if not user.preferences:
            user.preferences = {}
        if photo_url:
            user.preferences["photo_url"] = photo_url
        user.preferences["email_verified"] = email_verified
        
        user.last_login_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(user)
    else:
        # Create new user with all Firebase data
        try:
            preferences = {
                "email_verified": email_verified
            }
            if photo_url:
                preferences["photo_url"] = photo_url
            
            user = UserDB(
                firebase_uid=firebase_uid,
                email=email,
                full_name=full_name,
                role="student",
                preferences=preferences,
                last_login_at=datetime.now(timezone.utc)
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        except IntegrityError as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=f"Failed to create user: {str(e)}")
    
    return {
        "success": True,
        "user": {
            "id": user.id,
            "firebase_uid": user.firebase_uid,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "student_id": user.student_id,
            "module_ids": user.module_ids or [],
            "cohort": user.cohort,
            "preferences": user.preferences or {},
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "last_login_at": user.last_login_at.isoformat() if user.last_login_at else None,
        }
    }
