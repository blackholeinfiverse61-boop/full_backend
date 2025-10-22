"""
Vector Database for Integrated Assistant
Simplified version based on the secure embeddings implementation
"""

import logging
from typing import List, Dict, Any, Optional

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VectorDB:
    """Simple vector database for storing and searching embeddings."""
    
    def __init__(self):
        self.enabled = False
        self.embeddings = {}  # In-memory storage for demonstration
        self.metadata = {}
    
    def upsert_embedding(self, item_key: str, embedding: List[float], metadata: Dict[str, Any]) -> bool:
        """Store or update an embedding with metadata."""
        try:
            self.embeddings[item_key] = embedding
            self.metadata[item_key] = metadata
            return True
        except Exception as e:
            logger.error(f"Error upserting embedding: {e}")
            return False
    
    def query_similar(self, query_embedding: List[float], top_k: int = 5, 
                     filter_dict: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """Find similar embeddings to the query."""
        try:
            # Simple cosine similarity implementation
            def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
                import math
                dot_product = sum(a * b for a, b in zip(vec1, vec2))
                magnitude1 = math.sqrt(sum(a * a for a in vec1))
                magnitude2 = math.sqrt(sum(b * b for b in vec2))
                if magnitude1 == 0 or magnitude2 == 0:
                    return 0.0
                return dot_product / (magnitude1 * magnitude2)
            
            # Calculate similarities
            similarities = []
            for item_key, embedding in self.embeddings.items():
                # Apply filters if provided
                if filter_dict:
                    skip = False
                    item_metadata = self.metadata.get(item_key, {})
                    for filter_key, filter_value in filter_dict.items():
                        if isinstance(filter_value, dict) and "$ne" in filter_value:
                            # Not equal filter
                            if item_metadata.get(filter_key) == filter_value["$ne"]:
                                skip = True
                                break
                        else:
                            # Equal filter
                            if item_metadata.get(filter_key) != filter_value:
                                skip = True
                                break
                    if skip:
                        continue
                
                similarity = cosine_similarity(query_embedding, embedding)
                similarities.append({
                    "item_key": item_key,
                    "score": similarity,
                    "metadata": self.metadata.get(item_key, {})
                })
            
            # Sort by similarity and return top_k
            similarities.sort(key=lambda x: x["score"], reverse=True)
            return similarities[:top_k]
            
        except Exception as e:
            logger.error(f"Error querying similar embeddings: {e}")
            return []

# Global vector database instance
vector_db = VectorDB()