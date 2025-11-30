"""
Pydantic models for request/response validation
"""
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Chat request model"""
    message: str = Field(..., min_length=1, max_length=5000, description="User message")

    class Config:
        json_schema_extra = {
            "example": {
                "message": "What is machine learning?"
            }
        }


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    llm_provider: str
    message: str = "Service is healthy"


class ChatResponse(BaseModel):
    """Chat response model (for non-streaming)"""
    response: str = Field(..., description="Chat response")
