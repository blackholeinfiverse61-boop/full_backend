"""
Configuration for Integrated Assistant
Based on the secure embeddings implementation
"""

import os
from typing import Optional

class Config:
    """Configuration class for the integrated assistant."""
    
    def __init__(self):
        # Model configuration
        self.MODEL_NAME = os.getenv("MODEL_NAME", "all-MiniLM-L6-v2")
        self.MODEL_CACHE_DIR = os.getenv("MODEL_CACHE_DIR", "./model_cache")
        
        # Database configuration
        self.DATABASE_PATH = os.getenv("DATABASE_PATH", "assistant_demo.db")
        
        # API configuration
        self.API_HOST = os.getenv("API_HOST", "0.0.0.0")
        self.API_PORT = int(os.getenv("API_PORT", "8000"))
        
        # Cache configuration
        self.CACHE_TTL = int(os.getenv("CACHE_TTL", "3600"))  # 1 hour default
        
        # Vector DB configuration
        self.VECTOR_DB_ENABLED = os.getenv("VECTOR_DB_ENABLED", "false").lower() == "true"

# Global config instance
config = Config()