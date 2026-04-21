from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import db
from app.middleware.cors import setup_cors
from app.routers import products, chat, orders, admin


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan: startup and shutdown."""
    # Startup
    await db.connect()
    yield
    # Shutdown
    await db.disconnect()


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
