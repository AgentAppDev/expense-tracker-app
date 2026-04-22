from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from ..core.auth import get_current_user
from ..core.supabase import get_supabase_client

router = APIRouter(prefix="/profile", tags=["profile"])

class ProfileResponse(BaseModel):
    id: str
    email: str
    currency: str
    created_at: datetime
    updated_at: datetime

class ProfileUpdate(BaseModel):
    currency: Optional[str] = None

@router.get("/", response_model=ProfileResponse)
async def get_profile(user: dict = Depends(get_current_user)):
    """Get current user's profile"""
    supabase = get_supabase_client()
    user_id = user["sub"]
    
    result = supabase.table("users").select("*").eq("id", user_id).execute()
    
    if not result.data:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    return result.data[0]

@router.put("/", response_model=ProfileResponse)
async def update_profile(profile: ProfileUpdate, user: dict = Depends(get_current_user)):
    """Update current user's profile"""
    supabase = get_supabase_client()
    user_id = user["sub"]
    
    update_data = {}
    if profile.currency is not None:
        update_data["currency"] = profile.currency
    
    if not update_data:
        # Nothing to update, just return current profile
        result = supabase.table("users").select("*").eq("id", user_id).execute()
        return result.data[0]
    
    result = supabase.table("users").update(update_data).eq("id", user_id).execute()
    
    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to update profile")
    
    return result.data[0]
