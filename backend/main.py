from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import db
from app.middleware.cors import setup_cors
from app.routers import products, chat, orders, admin
from app.config import settings
from app.services import EmbeddingService, LLMService, RAGService


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan: startup and shutdown."""
    # Startup
    try:
        await db.connect()
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        # Continue anyway - app can still run without database initially
    
    try:
        # Initialize AI services and store on app state
        app.state.pool = db.pool
        app.state.embedding_service = EmbeddingService()  # Loads model once (~90MB)
        app.state.llm_service = LLMService(settings)  # Configures Ollama or Groq
        app.state.rag_service = RAGService(db.pool, app.state.embedding_service)  # RAG pipeline
        print("✓ AI Services initialized and ready")
    except Exception as e:
        print(f"✗ AI Services initialization failed: {e}")
        # Store None values so handlers can check
        app.state.pool = None
        app.state.embedding_service = None
        app.state.llm_service = None
        app.state.rag_service = None
    
    yield
    
    # Shutdown
    try:
        await db.disconnect()
    except Exception as e:
        print(f"✗ Database disconnection error: {e}")


# Initialize FastAPI app
app = FastAPI(
    title="SnackMate AI",
    description="AI-powered food recommendation API",
    version="0.1.0",
    lifespan=lifespan
)

# Setup CORS
setup_cors(app)

# Include routers with /api prefix
app.include_router(products.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(orders.router, prefix="/api")
app.include_router(admin.router, prefix="/api")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    if db.pool:
        return {"status": "ok", "db": "connected"}
    else:
        return {"status": "ok", "db": "disconnected"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
