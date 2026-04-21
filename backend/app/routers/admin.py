from fastapi import APIRouter

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats")
async def get_stats():
    """Get admin statistics."""
    return {
        "message": "Admin stats endpoint (placeholder)",
        "stats": {}
    }


@router.post("/seed-products")
async def seed_products():
    """Seed initial products into database."""
    return {
        "message": "Seed products endpoint (placeholder)",
        "products_added": 0
    }
