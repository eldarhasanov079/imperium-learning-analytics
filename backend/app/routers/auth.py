"""Authentication routes."""

from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import text
from pydantic import BaseModel, EmailStr
import logging

from app.deps import get_db
from app.models.user import UserCreate, UserUpdate, User as UserPydantic, UserRole
from app.models.user_db import User as UserDB

router = APIRouter(prefix="/auth", tags=["auth"])
logger = logging.getLogger(__name__)


def get_random_p_id(db: Session) -> Optional[str]:
    """
    Get a random p_id from la_dataset_person_dim table.
    Returns None if table doesn't exist or is empty.
    """
    try:
        logger.debug("Fetching random p_id from la_dataset_person_dim...")
        
        # Use PostgreSQL's RANDOM() function to get a random row
        result = db.execute(
            text("SELECT p_id FROM la_dataset_person_dim ORDER BY RANDOM() LIMIT 1")
        ).fetchone()
        
        logger.debug(f"Query result: {result}")
        
        if result:
            p_id_raw = result[0]
            logger.debug(f"Raw p_id value: {p_id_raw} (type: {type(p_id_raw)})")
            
            if p_id_raw is None:
                logger.warning("⚠️ Query returned row but p_id column is NULL")
                return None
                
            p_id = str(p_id_raw).strip()  # Ensure it's a string and trim whitespace
            
            if p_id:  # Make sure it's not empty
                logger.info(f"✅ Retrieved random p_id: {p_id}")
                return p_id
            else:
                logger.warning("⚠️ Retrieved p_id but it was empty after strip")
                return None
        else:
            logger.warning("⚠️ la_dataset_person_dim query returned no rows")
            return None
    except Exception as e:
        logger.error(f"❌ Failed to get random p_id: {e}", exc_info=True)
        # Don't fail auth if we can't get p_id - just log and continue
        return None


class SyncUserRequest(BaseModel):
    """Request model for syncing Firebase user to database."""
    firebase_uid: str
    email: EmailStr
    full_name: Optional[str] = None
    photo_url: Optional[str] = None
    email_verified: Optional[bool] = False


@router.get("/current-uid")
async def get_current_firebase_uid(
    email: str,
    db: Session = Depends(get_db)
):
    """
    Get Firebase UID for a user by email.
    Used by Streamlit to automatically fetch user's Firebase UID.
    """
    user = db.query(UserDB).filter(UserDB.email == email).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "firebase_uid": user.firebase_uid,
        "student_id": user.student_id,
        "email": user.email
    }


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
        
        # Assign random p_id if user doesn't have one yet
        if not user.student_id:
            logger.info(f"User {firebase_uid} doesn't have student_id, assigning random p_id...")
            random_p_id = get_random_p_id(db)
            if random_p_id:
                user.student_id = random_p_id
                logger.info(f"✅ Assigned random p_id {random_p_id} to existing user {firebase_uid}")
            else:
                logger.warning(f"⚠️ Could not assign p_id to user {firebase_uid}")
        
        db.commit()
        db.refresh(user)
        logger.info(f"User {firebase_uid} updated via verify_token - student_id: {user.student_id}")
    else:
        # Create new user
        try:
            logger.info(f"Creating new user {firebase_uid}, fetching random p_id...")
            # Get a random p_id from la_dataset_person_dim
            random_p_id = get_random_p_id(db)
            
            user = UserDB(
                firebase_uid=firebase_uid,
                email=email,
                full_name=full_name,
                role="student",
                student_id=random_p_id,  # Assign random p_id from learning analytics dataset
                last_login_at=datetime.now(timezone.utc)
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            
            logger.info(f"✅ Created new user {firebase_uid} - student_id: {user.student_id}")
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


@router.post("/assign-pid")
async def assign_p_id(
    firebase_uid: str,
    db: Session = Depends(get_db)
):
    """
    Manually assign a random p_id to a user (for testing/debugging).
    """
    user = db.query(UserDB).filter(UserDB.firebase_uid == firebase_uid).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user.student_id:
        return {
            "message": f"User already has student_id: {user.student_id}",
            "student_id": user.student_id
        }
    
    random_p_id = get_random_p_id(db)
    if not random_p_id:
        raise HTTPException(status_code=500, detail="Could not get random p_id from database")
    
    user.student_id = random_p_id
    db.commit()
    db.refresh(user)
    
    logger.info(f"✅ Manually assigned p_id {random_p_id} to user {firebase_uid}")
    
    return {
        "success": True,
        "student_id": user.student_id,
        "message": f"Assigned p_id {random_p_id} to user {firebase_uid}"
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
    Automatically assigns a random p_id from la_dataset_person_dim on first login/signup.
    """
    firebase_uid = request.firebase_uid
    email = request.email
    full_name = request.full_name
    photo_url = request.photo_url
    email_verified = request.email_verified or False
    
    logger.info(f"🔄 Syncing user: {firebase_uid} ({email})")
    
    # First, try to find user by Firebase UID (most common case)
    user = db.query(UserDB).filter(UserDB.firebase_uid == firebase_uid).first()
    
    # If not found by UID, check by email (in case user was created with different UID)
    if not user and email:
        logger.info(f"   User not found by Firebase UID, checking by email: {email}")
        user = db.query(UserDB).filter(UserDB.email == email).first()
        if user:
            logger.info(f"   ✅ Found user by email with different Firebase UID: {user.firebase_uid}")
            logger.info(f"   Updating Firebase UID from {user.firebase_uid} to {firebase_uid}")
            # Update the Firebase UID to match the current authentication
            user.firebase_uid = firebase_uid
    
    if user:
        logger.info(f"   User exists, checking student_id: {user.student_id}")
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
        
        # Assign random p_id if user doesn't have one yet (for existing users)
        if not user.student_id:
            logger.info(f"   ⚠️ User {firebase_uid} doesn't have student_id, assigning random p_id...")
            try:
                random_p_id = get_random_p_id(db)
                logger.info(f"   get_random_p_id returned: {random_p_id}")
                if random_p_id:
                    user.student_id = random_p_id
                    logger.info(f"   ✅ Set user.student_id to {random_p_id}")
                else:
                    logger.warning(f"   ⚠️ Could not assign p_id to user {firebase_uid} - get_random_p_id returned None")
            except Exception as e:
                logger.error(f"   ❌ Exception assigning p_id: {e}", exc_info=True)
        else:
            logger.info(f"   ✅ User already has student_id: {user.student_id}")
        
        user.last_login_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(user)
        logger.info(f"   ✅ User {firebase_uid} synced - final student_id: {user.student_id}")
    else:
        # Create new user with all Firebase data
        logger.info(f"   Creating new user {firebase_uid}...")
        try:
            preferences = {
                "email_verified": email_verified
            }
            if photo_url:
                preferences["photo_url"] = photo_url
            
            # Get a random p_id from la_dataset_person_dim for new users
            logger.info(f"   Fetching random p_id for new user...")
            
            # Try to get p_id - use a separate query to ensure it works
            try:
                # Direct SQL query as fallback
                result = db.execute(
                    text("SELECT p_id FROM la_dataset_person_dim ORDER BY RANDOM() LIMIT 1")
                ).fetchone()
                
                if result and result[0]:
                    random_p_id = str(result[0]).strip()
                    logger.info(f"   ✅ Direct query got p_id: {random_p_id}")
                else:
                    # Try the function
                    random_p_id = get_random_p_id(db)
                    logger.info(f"   Function returned: {random_p_id}")
            except Exception as e:
                logger.error(f"   ❌ Exception getting p_id: {e}", exc_info=True)
                random_p_id = None
            
            if random_p_id:
                logger.info(f"   ✅ Got p_id {random_p_id} for new user")
            else:
                logger.warning(f"   ⚠️ No p_id available for new user - get_random_p_id returned None")
            
            # Create user object - ensure student_id is set correctly
            user_kwargs = {
                "firebase_uid": firebase_uid,
                "email": email,
                "full_name": full_name,
                "role": "student",
                "preferences": preferences,
                "last_login_at": datetime.now(timezone.utc)
            }
            
            # Only set student_id if we have a valid p_id
            if random_p_id:
                user_kwargs["student_id"] = random_p_id
                logger.info(f"Setting student_id={random_p_id} in UserDB kwargs")
            else:
                logger.warning(f"Not setting student_id (random_p_id is None)")
            
            user = UserDB(**user_kwargs)
            logger.info(f"UserDB object created - user.student_id = {repr(user.student_id)}")
            
            # Add to session
            db.add(user)
            logger.info(f"User added to session")
            
            # Commit immediately
            db.commit()
            logger.info(f"✅ Committed to database")
            
            # Refresh to verify
            db.refresh(user)
            logger.info(f"✅ Refreshed - final user.student_id = {repr(user.student_id)}")
            
            logger.info(f"✅ Created new user {firebase_uid} - final student_id: {user.student_id}")
                
        except IntegrityError as e:
            db.rollback()
            logger.error(f"   ❌ IntegrityError creating user: {e}")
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
