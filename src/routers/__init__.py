"""
Router package initialization.
Combines all routers into a single router.
"""
from fastapi import APIRouter
from src.routers import main, security

# Create main API router
api_router = APIRouter()

# Include all routers
api_router.include_router(main.router)
api_router.include_router(security.router, prefix="/security")
