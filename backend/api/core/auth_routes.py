"""
Core Auth Routes - DO NOT MODIFY

Provides login, signup, and token refresh endpoints.
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr
from core.auth import create_access_token, verify_token
from core.database import db
from datetime import timedelta
import hashlib

router = APIRouter()

class SignupRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str

def hash_password(password: str) -> str:
    """Hash password using SHA256 (use bcrypt in production)"""
    return hashlib.sha256(password.encode()).hexdigest()

@router.post("/signup", response_model=TokenResponse)
async def signup(request: SignupRequest):
    """Create a new user account"""
    try:
        # Check if user exists
        existing = db.table("users").select("id").eq("email", request.email).execute()
        if existing.data:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered"
            )
        
        # Create user
        hashed_password = hash_password(request.password)
        result = db.table("users").insert({
            "email": request.email,
            "password_hash": hashed_password,
            "full_name": request.full_name
        }).execute()
        
        user = result.data[0]
        access_token = create_access_token(data={"sub": user["id"]})
        
        return TokenResponse(
            access_token=access_token,
            user_id=user["id"]
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    """Login existing user"""
    try:
        hashed_password = hash_password(request.password)
        result = db.table("users").select("*").eq("email", request.email).eq("password_hash", hashed_password).execute()
        
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        user = result.data[0]
        access_token = create_access_token(data={"sub": user["id"]})
        
        return TokenResponse(
            access_token=access_token,
            user_id=user["id"]
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
