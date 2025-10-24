"""
Reinforcement Learning API Routes
Provides endpoints for RL feedback processing and performance monitoring
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
import logging

from services.rl_agent import rl_agent, start_feedback_processing_loop, get_rl_agent_performance

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/rl", tags=["reinforcement-learning"])

# Pydantic models for request/response
class FeedbackProcessingResponse(BaseModel):
    feedback_processed: int = Field(..., ge=0, description="Number of feedback records processed")
    weights: Dict[str, float] = Field(..., description="Current weights of the RL agent")
    recommendations: Dict[str, str] = Field(..., description="Recommendations for improvement")
    analysis: Dict[str, Any] = Field(..., description="Analysis of feedback patterns")

class PerformanceReportResponse(BaseModel):
    current_weights: Dict[str, float] = Field(..., description="Current weights of the RL agent")
    latest_analysis: Dict[str, Any] = Field(..., description="Latest feedback analysis")
    total_feedback_cycles: int = Field(..., ge=0, description="Total number of feedback cycles")
    last_updated: str = Field(..., description="Timestamp of last update")

@router.post("/process_feedback", response_model=FeedbackProcessingResponse)
async def process_feedback():
    """Process feedback loop and update RL agent weights."""
    try:
        logger.info("Processing RL feedback loop")
        
        result = start_feedback_processing_loop()
        
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        
        # Ensure proper types for all fields
        feedback_processed = int(result.get("feedback_processed", 0))
        weights = result.get("weights", {})
        if not isinstance(weights, dict):
            weights = {}
        
        recommendations = result.get("recommendations", {})
        if not isinstance(recommendations, dict):
            recommendations = {}
            
        analysis = result.get("analysis", {})
        if not isinstance(analysis, dict):
            analysis = {}
        
        return FeedbackProcessingResponse(
            feedback_processed=feedback_processed,
            weights=weights,
            recommendations=recommendations,
            analysis=analysis
        )
    except Exception as e:
        logger.error(f"Error processing feedback: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing feedback: {str(e)}")

@router.get("/performance", response_model=PerformanceReportResponse)
async def get_performance():
    """Get RL agent performance report."""
    try:
        logger.info("Getting RL agent performance report")
        
        result = get_rl_agent_performance()
        
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        
        # Ensure proper types for all fields
        total_feedback_cycles = int(result.get("total_feedback_cycles", 0))
        current_weights = result.get("current_weights", {})
        if not isinstance(current_weights, dict):
            current_weights = {}
            
        latest_analysis = result.get("latest_analysis", {})
        if not isinstance(latest_analysis, dict):
            latest_analysis = {}
            
        last_updated = str(result.get("last_updated", ""))
        
        return PerformanceReportResponse(
            total_feedback_cycles=total_feedback_cycles,
            current_weights=current_weights,
            latest_analysis=latest_analysis,
            last_updated=last_updated
        )
    except Exception as e:
        logger.error(f"Error getting performance report: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting performance report: {str(e)}")