from fastapi import APIRouter

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/send")
async def send_message(message: str):
    """Send a chat message and get a response."""
    return {
        "message": "Chat endpoint (placeholder)",
        "user_message": message,
        "bot_response": "This is a placeholder response"
    }


@router.get("/history")
async def get_chat_history(session_id: int):
    """Get conversation history for a session."""
    return {
        "message": "Chat history endpoint (placeholder)",
        "session_id": session_id,
        "history": []
    }


@router.post("/session")
async def create_session():
    """Create a new chat session."""
    return {
        "message": "Create session endpoint (placeholder)",
        "session_id": 1,
        "token": "placeholder-token"
    }
