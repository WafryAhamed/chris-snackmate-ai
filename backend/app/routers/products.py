from fastapi import APIRouter, Query, HTTPException, Depends
from typing import Optional, List
from app.database import db
from app.models.product import ProductResponse

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/", response_model=List[ProductResponse])
async def list_products(
    max_price: Optional[float] = Query(None, ge=0),
    spice_level: Optional[int] = Query(None, ge=0, le=3),
    tags: Optional[str] = Query(None, description="Comma-separated tags"),
    search: Optional[str] = Query(None)
):
    """
    Get all available products with optional filtering.
    
    Query Parameters:
    - max_price: Filter by maximum price
    - spice_level: Filter by spice level (0-3)
    - tags: Comma-separated tags to filter by
    - search: Search in product name or description
    """
    conn = await db.get_connection()
    try:
        # Build dynamic SQL query
        query = "SELECT id, name, description, price, spice_level, tags, image_emoji, available, created_at FROM products WHERE available = true"
        params = []
        param_count = 1
        
        # Add price filter
        if max_price is not None:
            query += f" AND price <= ${param_count}"
            params.append(max_price)
            param_count += 1
        
        # Add spice level filter
        if spice_level is not None:
            query += f" AND spice_level <= ${param_count}"
            params.append(spice_level)
            param_count += 1
        
        # Add tags filter (using PostgreSQL array contains operator)
        if tags:
            tag_list = [tag.strip() for tag in tags.split(",")]
            query += f" AND tags @> ${param_count}::text[]"
            params.append(tag_list)
            param_count += 1
        
        # Add search filter (case-insensitive)
        if search:
            search_pattern = f"%{search}%"
            query += f" AND (name ILIKE ${param_count} OR description ILIKE ${param_count + 1})"
            params.append(search_pattern)
            params.append(search_pattern)
            param_count += 2
        
        # Execute query
        query += " ORDER BY created_at DESC"
        rows = await conn.fetch(query, *params)
        
        # Convert rows to ProductResponse objects
        products = [
            ProductResponse(
                id=row['id'],
                name=row['name'],
                description=row['description'],
                price=row['price'],
                spice_level=row['spice_level'],
                tags=row['tags'],
                image_emoji=row['image_emoji'],
                available=row['available'],
                created_at=row['created_at']
            )
            for row in rows
        ]
        
        return products
    
    finally:
        await db.pool.release(conn)


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(product_id: int):
    """
    Get a specific product by ID.
    
    Path Parameters:
    - product_id: The ID of the product
    """
    conn = await db.get_connection()
    try:
        query = """
            SELECT id, name, description, price, spice_level, tags, image_emoji, available, created_at
            FROM products
            WHERE id = $1
        """
        row = await conn.fetchrow(query, product_id)
        
        if not row:
            raise HTTPException(status_code=404, detail=f"Product with id {product_id} not found")
        
        product = ProductResponse(
            id=row['id'],
            name=row['name'],
            description=row['description'],
            price=row['price'],
            spice_level=row['spice_level'],
            tags=row['tags'],
            image_emoji=row['image_emoji'],
            available=row['available'],
            created_at=row['created_at']
        )
        
        return product
    
    finally:
        await db.pool.release(conn)
