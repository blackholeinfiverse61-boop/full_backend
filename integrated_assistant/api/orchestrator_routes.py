"""
Orchestrator API Routes
Mirrors the functionality of the TypeScript MCP server
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, validator
from typing import Optional
import logging
from datetime import datetime
import uuid
import re

# Import components from secure embeddings system
from services.embedding_service import embedding_service
from services.rl_agent import rl_agent
from database.database_manager import db_manager

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/orchestrator", tags=["orchestrator"])

# Pydantic models for request/response
class PipelineRequest(BaseModel):
    user_id: str = Field(..., min_length=1, max_length=100, description="User ID for the message")
    platform: str = Field(..., min_length=1, max_length=50, description="Platform of the message (e.g., email, whatsapp, instagram)")
    message_text: str = Field(..., min_length=1, max_length=10000, description="The text content of the message")
    timestamp: str = Field(..., description="ISO 8601 timestamp of the message")
    conversation_id: Optional[str] = Field(None, min_length=1, max_length=100, description="Optional conversation ID")
    message_id: Optional[str] = Field(None, min_length=1, max_length=100, description="Optional message ID")
    
    @validator('timestamp')
    def validate_timestamp(cls, v):
        try:
            datetime.fromisoformat(v.replace('Z', '+00:00'))
            return v
        except ValueError:
            raise ValueError('Timestamp must be in ISO 8601 format')
    
    @validator('platform')
    def validate_platform(cls, v):
        allowed_platforms = ['email', 'whatsapp', 'instagram', 'facebook', 'twitter', 'sms', 'web']
        if v.lower() not in allowed_platforms:
            raise ValueError(f'Platform must be one of: {", ".join(allowed_platforms)}')
        return v.lower()

class SummarizeRequest(BaseModel):
    user_id: str = Field(..., min_length=1, max_length=100, description="User ID for the message")
    platform: str = Field(..., min_length=1, max_length=50, description="Platform of the message")
    message_text: str = Field(..., min_length=1, max_length=10000, description="The text content of the message")
    timestamp: str = Field(..., description="ISO 8601 timestamp of the message")
    conversation_id: Optional[str] = Field(None, min_length=1, max_length=100, description="Optional conversation ID")
    message_id: Optional[str] = Field(None, min_length=1, max_length=100, description="Optional message ID")
    
    @validator('timestamp')
    def validate_timestamp(cls, v):
        try:
            datetime.fromisoformat(v.replace('Z', '+00:00'))
            return v
        except ValueError:
            raise ValueError('Timestamp must be in ISO 8601 format')
    
    @validator('platform')
    def validate_platform(cls, v):
        allowed_platforms = ['email', 'whatsapp', 'instagram', 'facebook', 'twitter', 'sms', 'web']
        if v.lower() not in allowed_platforms:
            raise ValueError(f'Platform must be one of: {", ".join(allowed_platforms)}')
        return v.lower()

class ProcessSummaryRequest(BaseModel):
    summary_id: str = Field(..., min_length=1, max_length=100, description="Summary ID to process into a task", pattern=r'^[a-zA-Z0-9_-]+$')

class SubmitFeedbackRequest(BaseModel):
    summary_id: str = Field(..., min_length=1, max_length=100, description="Summary ID to provide feedback on", pattern=r'^[a-zA-Z0-9_-]+$')
    rating: str = Field(..., description="Feedback rating")
    comment: Optional[str] = Field(None, max_length=1000, description="Optional comment")
    
    @validator('rating')
    def validate_rating(cls, v):
        if v not in ['up', 'down']:
            raise ValueError('Rating must be either "up" or "down"')
        return v

class RLFeedbackRequest(BaseModel):
    summary_id: str = Field(..., min_length=1, max_length=100, description="Summary ID for RL feedback", pattern=r'^[a-zA-Z0-9_-]+$')
    reward: float = Field(..., ge=-10.0, le=10.0, description="Reward value for reinforcement learning")
    metadata: Optional[dict] = Field(None, description="Optional metadata for RL feedback")

class PipelineResponse(BaseModel):
    success: bool
    data: dict
    message: Optional[str] = None

# Helper function to generate unique IDs
def generate_unique_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:8]}"

# Mock pipeline processing function (would connect to actual pipeline in production)
def run_full_pipeline(user_id: str, platform: str, message_text: str, timestamp: str, 
                     conversation_id: Optional[str] = None, message_id: Optional[str] = None):
    """
    Simulate running the full pipeline
    In a real implementation, this would call the actual pipeline service
    """
    # For demonstration, we'll just create a simple summary
    summary_text = f"Summary of message from {user_id} on {platform}: {message_text[:100]}..."
    
    # Store the message in database
    message_id = message_id or generate_unique_id("msg")
    db_manager.execute_update(
        '''
        INSERT OR REPLACE INTO messages 
        (message_id, user_id, platform, message_text, timestamp)
        VALUES (:message_id, :user_id, :platform, :message_text, :timestamp)
        ''',
        {
            "message_id": message_id,
            "user_id": user_id,
            "platform": platform,
            "message_text": message_text,
            "timestamp": timestamp
        }
    )
    
    # Create summary
    summary_id = generate_unique_id("summary")
    db_manager.execute_update(
        '''
        INSERT OR REPLACE INTO summaries 
        (summary_id, message_id, user_id, summary_text, timestamp)
        VALUES (:summary_id, :message_id, :user_id, :summary_text, :timestamp)
        ''',
        {
            "summary_id": summary_id,
            "message_id": message_id,
            "user_id": user_id,
            "summary_text": summary_text,
            "timestamp": timestamp
        }
    )
    
    return {
        "message_id": message_id,
        "summary_id": summary_id,
        "summary_text": summary_text,
        "status": "completed",
        "processing_time": 0.5
    }

# Mock summarize function
def summarize_message(user_id: str, platform: str, message_text: str, timestamp: str,
                     conversation_id: Optional[str] = None, message_id: Optional[str] = None):
    """
    Simulate message summarization
    """
    summary_text = f"Summary: {message_text[:50]}..." if len(message_text) > 50 else message_text
    summary_id = generate_unique_id("summary")
    
    # Store message if not already stored
    if not message_id:
        message_id = generate_unique_id("msg")
        db_manager.execute_update(
            '''
            INSERT OR REPLACE INTO messages 
            (message_id, user_id, platform, message_text, timestamp)
            VALUES (:message_id, :user_id, :platform, :message_text, :timestamp)
            ''',
            {
                "message_id": message_id,
                "user_id": user_id,
                "platform": platform,
                "message_text": message_text,
                "timestamp": timestamp
            }
        )
    
    # Store summary
    db_manager.execute_update(
        '''
        INSERT OR REPLACE INTO summaries 
        (summary_id, message_id, user_id, summary_text, timestamp)
        VALUES (:summary_id, :message_id, :user_id, :summary_text, :timestamp)
        ''',
        {
            "summary_id": summary_id,
            "message_id": message_id,
            "user_id": user_id,
            "summary_text": summary_text,
            "timestamp": timestamp
        }
    )
    
    return {
        "summary_id": summary_id,
        "summary_text": summary_text,
        "status": "completed"
    }

# Mock process summary function
def process_summary_to_task(summary_id: str):
    """
    Simulate processing summary to task
    """
    # Get summary from database
    results = db_manager.execute_query_all(
        'SELECT summary_text, user_id FROM summaries WHERE summary_id = :summary_id',
        {"summary_id": summary_id}
    )
    
    if not results:
        raise ValueError(f"Summary {summary_id} not found")
    
    summary_text, user_id = results[0]
    task_text = f"Task generated from summary: {summary_text}"
    task_id = generate_unique_id("task")
    
    # Store task
    db_manager.execute_update(
        '''
        INSERT OR REPLACE INTO tasks 
        (task_id, summary_id, user_id, task_text, priority, timestamp)
        VALUES (:task_id, :summary_id, :user_id, :task_text, :priority, :timestamp)
        ''',
        {
            "task_id": task_id,
            "summary_id": summary_id,
            "user_id": user_id,
            "task_text": task_text,
            "priority": "medium",
            "timestamp": datetime.now().isoformat()
        }
    )
    
    return {
        "task_id": task_id,
        "task_text": task_text,
        "priority": "medium",
        "status": "created"
    }

@router.post("/pipeline", response_model=PipelineResponse)
async def run_pipeline(request: PipelineRequest):
    """Run the full pipeline"""
    try:
        logger.info(f"Running pipeline for user {request.user_id}")
        
        # Run the pipeline
        result = run_full_pipeline(
            user_id=request.user_id,
            platform=request.platform,
            message_text=request.message_text,
            timestamp=request.timestamp,
            conversation_id=request.conversation_id,
            message_id=request.message_id
        )
        
        # Store embedding for the message
        embedding_service.store_embedding("message", result["message_id"], request.message_text)
        
        # Store embedding for the summary
        embedding_service.store_embedding("summary", result["summary_id"], result["summary_text"])
        
        return PipelineResponse(
            success=True,
            data=result,
            message="Pipeline executed successfully"
        )
    except Exception as e:
        logger.error(f"Pipeline execution failed: {e}")
        raise HTTPException(status_code=500, detail=f"Pipeline execution failed: {str(e)}")

@router.post("/summarize", response_model=PipelineResponse)
async def summarize_message_endpoint(request: SummarizeRequest):
    """Summarize a message"""
    try:
        logger.info(f"Summarizing message for user {request.user_id}")
        
        # Generate summary
        result = summarize_message(
            user_id=request.user_id,
            platform=request.platform,
            message_text=request.message_text,
            timestamp=request.timestamp,
            conversation_id=request.conversation_id,
            message_id=request.message_id
        )
        
        # Store embedding for the summary
        embedding_service.store_embedding("summary", result["summary_id"], result["summary_text"])
        
        return PipelineResponse(
            success=True,
            data=result,
            message="Message summarized successfully"
        )
    except Exception as e:
        logger.error(f"Summarization failed: {e}")
        raise HTTPException(status_code=500, detail=f"Summarization failed: {str(e)}")

@router.post("/process_summary", response_model=PipelineResponse)
async def process_summary(request: ProcessSummaryRequest):
    """Process summary to task"""
    try:
        logger.info(f"Processing summary {request.summary_id}")
        
        # Process summary to task
        result = process_summary_to_task(request.summary_id)
        
        # Store embedding for the task
        embedding_service.store_embedding("task", result["task_id"], result["task_text"])
        
        return PipelineResponse(
            success=True,
            data=result,
            message="Summary processed to task successfully"
        )
    except Exception as e:
        logger.error(f"Summary processing failed: {e}")
        raise HTTPException(status_code=500, detail=f"Summary processing failed: {str(e)}")

@router.post("/feedback", response_model=PipelineResponse)
async def submit_feedback(request: SubmitFeedbackRequest):
    """Submit feedback on a summary"""
    try:
        logger.info(f"Submitting feedback for summary {request.summary_id}")
        
        # Generate feedback ID
        feedback_id = generate_unique_id("feedback")
        
        # Store feedback in database
        db_manager.execute_update(
            '''
            INSERT INTO feedback 
            (feedback_id, summary_id, rating, comment, timestamp)
            VALUES (:feedback_id, :summary_id, :rating, :comment, :timestamp)
            ''',
            {
                "feedback_id": feedback_id,
                "summary_id": request.summary_id,
                "rating": request.rating,
                "comment": request.comment,
                "timestamp": datetime.now().isoformat()
            }
        )
        
        # Update RL agent with feedback
        # Convert rating to numeric score
        score = 1 if request.rating == "up" else -1 if request.rating == "down" else 0
        
        # Log the feedback
        logger.info(f"Feedback received: {feedback_id} for summary {request.summary_id} with rating {request.rating}")
        
        return PipelineResponse(
            success=True,
            data={"feedback_id": feedback_id},
            message="Feedback submitted successfully"
        )
    except Exception as e:
        logger.error(f"Feedback submission failed: {e}")
        raise HTTPException(status_code=500, detail=f"Feedback submission failed: {str(e)}")

@router.post("/rl_feedback", response_model=PipelineResponse)
async def rl_feedback_hook(request: RLFeedbackRequest):
    """Handle RL feedback hook"""
    try:
        logger.info(f"Processing RL feedback for summary {request.summary_id}")
        
        # Process RL feedback
        # In a real implementation, this would update the RL agent's training data
        rl_data = {
            "summary_id": request.summary_id,
            "reward": request.reward,
            "metadata": request.metadata,
            "timestamp": datetime.now().isoformat()
        }
        
        # Log the RL feedback
        logger.info(f"RL feedback received: {rl_data}")
        
        # In a real implementation, we would:
        # 1. Store this data for the RL agent to process
        # 2. Potentially trigger an RL training update
        
        return PipelineResponse(
            success=True,
            data={"processed": True},
            message="RL feedback processed successfully"
        )
    except Exception as e:
        logger.error(f"RL feedback processing failed: {e}")
        raise HTTPException(status_code=500, detail=f"RL feedback processing failed: {str(e)}")