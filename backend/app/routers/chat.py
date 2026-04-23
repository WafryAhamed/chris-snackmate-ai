"""Chat router for AI-powered food recommendations."""

import json
import re
import uuid
from typing import AsyncGenerator, Optional
from datetime import datetime, timedelta

from fastapi import APIRouter, Request, HTTPException, Depends
from fastapi.responses import StreamingResponse

from app.models.conversation import ChatRequest, MessageRole
from app.database import get_db


router = APIRouter(prefix="/chat", tags=["chat"])


# ===== Helper Functions =====

def extract_products_from_reply(reply: str) -> list:
    """
    Extract products JSON from LLM reply.
    Looks for <products>[...]</products> tags.
    
    Args:
        reply: Full LLM response text
        
    Returns:
        List of product dicts, or empty list if none found
    """
    try:
        match = re.search(r"<products>\s*(.*?)\s*</products>", reply, re.DOTALL)
        if match:
            json_str = match.group(1)
            return json.loads(json_str)
    except (json.JSONDecodeError, AttributeError):
        pass
    
    return []


# ===== Session Management =====

async def get_or_create_session(session_token: Optional[str], conn) -> tuple[int, str]:
    """
    Get existing session or create new one.
    
    Args:
        session_token: Optional session token (UUID)
        conn: Database connection
        
    Returns:
        Tuple of (session_id, session_token)
    """
    if session_token:
        # Try to fetch existing session
        row = await conn.fetchrow(
            "SELECT id, token FROM sessions WHERE token = $1 AND expires_at > NOW()",
            session_token
        )
        if row:
            return row["id"], row["token"]
    
    # Create new session with 7-day expiration
    token = str(uuid.uuid4())
    expires_at = datetime.utcnow() + timedelta(days=7)
    
    row = await conn.fetchrow(
        """INSERT INTO sessions (token, expires_at) 
           VALUES ($1, $2) 
           RETURNING id, token""",
        token, expires_at
    )
    
    return row["id"], row["token"]


async def save_user_message(session_id: int, message: str, conn) -> None:
    """Save user message to database."""
    await conn.execute(
        "INSERT INTO conversations (session_id, role, content) VALUES ($1, $2, $3)",
        session_id, MessageRole.USER, message
    )


async def save_assistant_message(session_id: int, reply: str, conn) -> None:
    """Save assistant message to database."""
    await conn.execute(
        "INSERT INTO conversations (session_id, role, content) VALUES ($1, $2, $3)",
        session_id, MessageRole.ASSISTANT, reply
    )


async def load_conversation_history(session_id: int, conn, limit: int = 8) -> list:
    """
    Load conversation history for a session.
    
    Args:
        session_id: Session ID
        conn: Database connection
        limit: Number of messages to load (default 8 = 4 turns)
        
    Returns:
        List of message dicts in chronological order
    """
    rows = await conn.fetch(
        """SELECT role, content, created_at 
           FROM conversations 
           WHERE session_id = $1 
           ORDER BY created_at DESC 
           LIMIT $2""",
        session_id, limit
    )
    
    # Reverse to chronological order (oldest first)
    messages = [{"role": row["role"], "content": row["content"]} for row in reversed(rows)]
    return messages


# ===== Endpoints =====

@router.post("/send")
async def chat_endpoint(request: ChatRequest, req: Request):
    """
    Stream chat response using SSE (Server-Sent Events).
    
    Flow:
    1. Get or create session
    2. Save user message
    3. Load conversation history
    4. Extract filters from message
    5. Retrieve products using RAG
    6. Build system prompt
    7. Stream LLM response
    8. Save assistant message
    """
    conn = await get_db(req.app.state.pool)
    
    try:
        # === STEP 1: Session Management ===
        session_id, session_token = await get_or_create_session(request.session_id, conn)
        
        # === STEP 2: Save User Message ===
        await save_user_message(session_id, request.message, conn)
        
        # === STEP 3: Load Conversation History ===
        history = await load_conversation_history(session_id, conn, limit=8)
        
        # === STEP 4: Extract Filters & STEP 5: Retrieve Products ===
        filters = req.app.state.rag_service.extract_filters(request.message)
        top_products, context = await req.app.state.rag_service.retrieve(
            request.message, 
            filters
        )
        
        # === STEP 6: Build System Prompt ===
        system_prompt = f"""You are Chris, SnackMate's friendly AI food buddy. You recommend food based on what the user wants.

AVAILABLE PRODUCTS (use ONLY these):
{context}

RULES:
- Recommend from the products above only
- When recommending products, output them in this exact JSON format within your response:
  <products>[{{"id": 1, "name": "...", "price": 0.00}}]</products>
- Be friendly, conversational, use food emojis
- If no products match, say so honestly
- Keep responses concise (2-3 sentences + products)
"""
        
        # === STEP 7: Build Messages Array ===
        messages = [
            {"role": "system", "content": system_prompt}
        ]
        messages.extend(history)
        messages.append({"role": "user", "content": request.message})
        
        # === STEP 8: Stream Response via SSE ===
        async def event_generator() -> AsyncGenerator[str, None]:
            """Stream LLM response chunks via SSE."""
            full_reply = ""
            
            # Stream response chunks
            async for chunk in req.app.state.llm_service.chat_stream(messages):
                full_reply += chunk
                yield f'data: {json.dumps({"chunk": chunk, "sessionId": session_token})}\n\n'
            
            # Save assistant message after streaming complete
            await save_assistant_message(session_id, full_reply, conn)
            
            # Extract and send products
            products_json = extract_products_from_reply(full_reply)
            yield f'data: {json.dumps({{"done": True, "products": products_json, "sessionId": session_token}})}\n\n'
        
        return StreamingResponse(
            event_generator(),
            media_type="text/event-stream"
        )
    
    except Exception as e:
        # Log error and return error event
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Chat error: {e}")
        
        async def error_generator():
            yield f'data: {json.dumps({{"error": str(e)}})}\n\n'
        
        return StreamingResponse(
            error_generator(),
            media_type="text/event-stream",
            status_code=500
        )


@router.get("/history/{session_id}")
async def get_chat_history(session_id: str, req: Request):
    """
    Get conversation history for a session.
    
    Args:
        session_id: Session UUID token
        
    Returns:
        List of messages (last 20)
    """
    conn = await get_db(req.app.state.pool)
    
    try:
        # Verify session exists and is not expired
        session_row = await conn.fetchrow(
            "SELECT id FROM sessions WHERE token = $1 AND expires_at > NOW()",
            session_id
        )
        
        if not session_row:
            raise HTTPException(status_code=404, detail="Session not found or expired")
        
        session_db_id = session_row["id"]
        
        # Fetch last 20 messages
        rows = await conn.fetch(
            """SELECT role, content, created_at 
               FROM conversations 
               WHERE session_id = $1 
               ORDER BY created_at DESC 
               LIMIT 20""",
            session_db_id
        )
        
        # Reverse to chronological order
        messages = [
            {
                "role": row["role"],
                "content": row["content"],
                "created_at": row["created_at"].isoformat()
            }
            for row in reversed(rows)
        ]
        
        return {
            "session_id": session_id,
            "messages": messages,
            "count": len(messages)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"History retrieval error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve history")
