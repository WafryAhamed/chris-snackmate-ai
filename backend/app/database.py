import asyncpg
from typing import Optional
from contextlib import asynccontextmanager
from app.config import settings


class Database:
    """PostgreSQL database connection pool manager."""
    
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None
    
    async def connect(self):
        """Create connection pool."""
        self.pool = await asyncpg.create_pool(
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            database=settings.DB_NAME,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD,
            min_size=5,
            max_size=20,
        )
        print("✓ Database pool created")
    
    async def disconnect(self):
        """Close connection pool."""
        if self.pool:
            await self.pool.close()
            print("✓ Database pool closed")
    
    async def get_connection(self):
        """Get a connection from the pool."""
        if not self.pool:
            raise RuntimeError("Database not connected")
        return await self.pool.acquire()


# Global database instance
db = Database()


async def get_db():
    """Dependency injection for database connection."""
    conn = await db.get_connection()
    try:
        yield conn
    finally:
        await db.pool.release(conn)
