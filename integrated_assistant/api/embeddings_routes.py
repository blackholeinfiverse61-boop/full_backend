"""
Embeddings API Routes
Provides endpoints for embedding generation and similarity search
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, validator
from typing import List, Optional
import logging

from services.embedding_service import embedding_service

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/embeddings", tags=["embeddings"])

# Pydantic models for request/response
class EmbeddingRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=10000, description="Text to generate embedding for")

class EmbeddingResponse(BaseModel):
    embedding: List[float]
    dimensions: int

class StoreEmbeddingRequest(BaseModel):
    item_type: str = Field(..., min_length=1, max_length=20, description="Type of item (message, summary, task)")
    item_id: str = Field(..., min_length=1, max_length=100, description="ID of the item", pattern=r'^[a-zA-Z0-9_-]+$')
    text: str = Field(..., min_length=1, max_length=10000, description="Text content to generate and store embedding for")
    
    @validator('item_type')
    def validate_item_type(cls, v):
        allowed_types = ['message', 'summary', 'task']
        if v.lower() not in allowed_types:
            raise ValueError(f'Item type must be one of: {", ".join(allowed_types)}')
        return v.lower()

class StoreEmbeddingResponse(BaseModel):
    success: bool
    message: str

class SimilaritySearchRequest(BaseModel):
    query_text: Optional[str] = Field(None, min_length=1, max_length=10000, description="Text to search for similar items")
    summary_id: Optional[str] = Field(None, min_length=1, max_length=100, description="Summary ID to search for similar items", pattern=r'^[a-zA-Z0-9_-]+$')
    top_k: int = Field(3, ge=1, le=100, description="Number of similar items to return")
    
    @validator('top_k')
    def validate_top_k(cls, v):
        if v < 1 or v > 100:
            raise ValueError('top_k must be between 1 and 100')
        return v

class SimilarItem(BaseModel):
    item_type: str
    item_id: str
    score: float
    text: str

class SimilaritySearchResponse(BaseModel):
    results: List[SimilarItem]

class IndexingResponse(BaseModel):
    summaries_indexed: int
    tasks_indexed: int

@router.post("/generate", response_model=EmbeddingResponse)
async def generate_embedding(request: EmbeddingRequest):
    """Generate embedding for text."""
    try:
        logger.info(f"Generating embedding for text: {request.text[:50]}...")
        
        embedding = embedding_service.generate_embedding(request.text)
        
        return EmbeddingResponse(
            embedding=embedding,
            dimensions=len(embedding)
        )
    except Exception as e:
        logger.error(f"Error generating embedding: {e}")
        raise HTTPException(status_code=500, detail=f"Error generating embedding: {str(e)}")

@router.post("/store", response_model=StoreEmbeddingResponse)
async def store_embedding(request: StoreEmbeddingRequest):
    """Store embedding for an item."""
    try:
        logger.info(f"Storing embedding for {request.item_type} {request.item_id}")
        
        success = embedding_service.store_embedding(
            request.item_type, 
            request.item_id, 
            request.text
        )
        
        return StoreEmbeddingResponse(
            success=success,
            message=f"Embedding stored successfully for {request.item_type} {request.item_id}" if success 
                   else f"Failed to store embedding for {request.item_type} {request.item_id}"
        )
    except Exception as e:
        logger.error(f"Error storing embedding: {e}")
        raise HTTPException(status_code=500, detail=f"Error storing embedding: {str(e)}")

@router.post("/search", response_model=SimilaritySearchResponse)
async def search_similar_items(request: SimilaritySearchRequest):
    """Search for similar items."""
    try:
        logger.info(f"Searching for similar items: {request.query_text or request.summary_id}")
        
        results = embedding_service.search_similar_items(
            query_text=request.query_text,
            summary_id=request.summary_id,
            top_k=request.top_k
        )
        
        similar_items = [
            SimilarItem(
                item_type=result['item_type'],
                item_id=result['item_id'],
                score=result['score'],
                text=result['text']
            )
            for result in results
        ]
        
        return SimilaritySearchResponse(results=similar_items)
    except Exception as e:
        logger.error(f"Error searching similar items: {e}")
        raise HTTPException(status_code=500, detail=f"Error searching similar items: {str(e)}")

@router.post("/index", response_model=IndexingResponse)
async def index_existing_items():
    """Index all existing summaries and tasks that don't have embeddings yet."""
    try:
        logger.info("Indexing existing items")
        
        summaries_count = embedding_service.index_existing_summaries()
        tasks_count = embedding_service.index_existing_tasks()
        
        return IndexingResponse(
            summaries_indexed=summaries_count,
            tasks_indexed=tasks_count
        )
    except Exception as e:
        logger.error(f"Error indexing items: {e}")
        raise HTTPException(status_code=500, detail=f"Error indexing items: {str(e)}")