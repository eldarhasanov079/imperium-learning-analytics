from fastapi import APIRouter

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
async def login():
    """User login endpoint."""
    # TODO: Implement authentication
    return {"message": "Login endpoint - TODO"}


@router.post("/logout")
async def logout():
    """User logout endpoint."""
    # TODO: Implement logout
    return {"message": "Logout endpoint - TODO"}

