"""
Main FastAPI entry point for the app backend.

Dev Agent: Register new app routes in app/api/app/__init__.py
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import logging

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import core routes (auth, health)
from api.core import auth_routes, health_routes

# Import app-specific routes (Dev Agent adds these)
from api.app import app_router

app = FastAPI(
    title="My SaaS App",
    description="Built with the App Framework",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(health_routes.router, prefix="/api", tags=["health"])
app.include_router(auth_routes.router, prefix="/api/auth", tags=["auth"])
app.include_router(app_router, prefix="/api", tags=["app"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
