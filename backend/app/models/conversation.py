from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ConversationMessage(BaseModel):
    role: str  # 'user' or 'assistant'
    content: str


class Conversation(BaseModel):
    id: Optional[int] = None
    session_id: int
    role: str
    content: str
    created_at: Optional[datetime] = None


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    role: str
    content: str
    products: Optional[List] = None
    suggestions: Optional[List[str]] = None
