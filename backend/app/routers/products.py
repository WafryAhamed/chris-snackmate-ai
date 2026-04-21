from fastapi import APIRouter

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/")
async def list_products():
    """Get all available products."""
    return {
        "message": "List products endpoint (placeholder)",
        "products": []
    }


@router.get("/{product_id}")
async def get_product(product_id: int):
    """Get a specific product."""
    return {
        "message": "Get product endpoint (placeholder)",
        "product_id": product_id
    }


@router.post("/")
async def create_product(name: str, description: str, price: float):
    """Create a new product (admin only)."""
    return {
        "message": "Create product endpoint (placeholder)",
        "product": {"name": name, "description": description, "price": price}
    }
