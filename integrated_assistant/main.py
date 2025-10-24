#!/usr/bin/env python3
"""
Integrated Assistant System
Combines the orchestrator functionality with secure embeddings and RL feedback
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

# Import components from both systems
from api.orchestrator_routes import router as orchestrator_router
from api.embeddings_routes import router as embeddings_router
from api.rl_routes import router as rl_router
from config.config import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Integrated Assistant API",
    description="Combined API for assistant orchestration, secure embeddings, and RL feedback",
    version="1.0.0"
)

# Configure CORS with more restrictive settings for production
# In production, replace with your actual frontend domains
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://your-frontend.com",
        "https://admin.yourdomain.com",
        "http://localhost:3000",  # For local development
        "http://127.0.0.1:3000"   # For local development
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    # Expose headers that might be needed by the frontend
    expose_headers=["Content-Disposition"],
)

# Include routers from both systems
app.include_router(orchestrator_router, prefix="/api/v1/orchestrator", tags=["orchestrator"])
app.include_router(embeddings_router, prefix="/api/v1/embeddings", tags=["embeddings"])
app.include_router(rl_router, prefix="/api/v1/rl", tags=["reinforcement-learning"])

@app.get("/")
async def root():
    return {
        "message": "Integrated Assistant API",
        "description": "Combined API for assistant orchestration, secure embeddings, and RL feedback",
        "endpoints": {
            "orchestrator": "/api/v1/orchestrator",
            "embeddings": "/api/v1/embeddings",
            "rl": "/api/v1/rl"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(app, host=config.API_HOST, port=config.API_PORT)