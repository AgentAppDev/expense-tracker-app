from fastapi import APIRouter
from .expenses import router as expenses_router
from .profile import router as profile_router

app_router = APIRouter()
app_router.include_router(expenses_router)
app_router.include_router(profile_router)
