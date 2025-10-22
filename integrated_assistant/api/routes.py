"""
API Routes for Integrated Assistant System
"""
from fastapi import APIRouter
from api.orchestrator_routes import router as orchestrator_router
from api.embeddings_routes import router as embeddings_router
from api.rl_routes import router as rl_router

# Export the routers
__all__ = ['orchestrator_router', 'embeddings_router', 'rl_router']