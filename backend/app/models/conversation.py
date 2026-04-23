from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum


class MessageRole(str, Enum):
    """Enum for message roles in conversations."""
    USER = "user"
    ASSISTANT = "assistant"


class ConversationMessage(BaseModel):
    """Message in a conversation."""
    role: MessageRole
    content: str
    created_at: datetime


class ChatRequest(BaseModel):
    """Request schema for sending a chat message."""
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Response schema for chat endpoint."""
    reply: str
    session_id: str
    products: List["ProductResponse"] = []
    
    class Config:
        from_attributes = True


# Import ProductResponse for forward reference
from app.models.product import ProductResponse
ChatResponse.model_rebuild()
