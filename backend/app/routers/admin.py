"""Admin router for product management with auto-embedding regeneration."""

import logging
from typing import List, Optional
from decimal import Decimal

from fastapi import APIRouter, HTTPException, Depends, Header, Request

from app.database import get_db
from app.config import settings
from app.models.product import ProductCreate, ProductResponse
from app.services import EmbeddingService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin", tags=["admin"])


# ===== API Key Authentication =====

async def verify_admin_key(x_admin_key: str = Header(...)) -> str:
    """
    Verify admin API key from X-Admin-Key header.
    
    Args:
        x_admin_key: API key from request header
        
    Returns:
        API key if valid
        
    Raises:
        HTTPException 401 if invalid
    """
    if x_admin_key != settings.ADMIN_API_KEY:
        logger.warning(f"Invalid admin API key attempt: {x_admin_key[:10]}...")
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    return x_admin_key


# ===== Helper Functions =====

def build_product_text(product: dict) -> str:
    """Build text for embedding from product data."""
    tags_str = ", ".join(product.get("tags", []))
    return f"{product['name']}. {product['description']}. Tags: {tags_str}"


async def embed_and_store_product(product_id: int, product: dict, embedding_service: EmbeddingService, conn):
    """
    Generate embedding for product and store in database.
    
    Args:
        product_id: Product database ID
        product: Product dict with name, description, tags
        embedding_service: EmbeddingService instance
        conn: Database connection
    """
    # Generate embedding
    text = build_product_text(product)
    embedding = embedding_service.embed_text(text)
    
    # Store in database
    await conn.execute(
        """INSERT INTO product_embeddings (product_id, embedding, model_name) 
           VALUES ($1, $2, $3)""",
        product_id,
        embedding,
        "all-MiniLM-L6-v2"
    )


# ===== Endpoints =====

@router.post("/products")
async def create_product(
    product_data: ProductCreate,
    req: Request,
    _: str = Depends(verify_admin_key),
    conn=Depends(get_db)
):
    """
    Create a new product with auto-generated embedding.
    
    Flow:
    1. INSERT product
    2. Generate embedding
    3. INSERT embedding
    4. Return ProductResponse
    """
    try:
        # Get embedding service from app state
        embedding_service = req.app.state.embedding_service
        
        # STEP 1: Insert product
        row = await conn.fetchrow(
            """INSERT INTO products (name, description, price, spice_level, tags, image_emoji, available) 
               VALUES ($1, $2, $3, $4, $5, $6, $7) 
               RETURNING id, name, description, price, spice_level, tags, image_emoji, available, created_at""",
            product_data.name,
            product_data.description,
            product_data.price,
            product_data.spice_level,
            product_data.tags,
            product_data.image_emoji,
            product_data.available
        )
        
        product_id = row["id"]
        
        # STEP 2 & 3: Generate and store embedding
        product_dict = {
            "name": row["name"],
            "description": row["description"],
            "tags": row["tags"] or []
        }
        await embed_and_store_product(product_id, product_dict, embedding_service, conn)
        
        # STEP 4: Return response
        logger.info(f"Product created: {product_id} - {row['name']}")
        return ProductResponse(
            id=product_id,
            name=row["name"],
            description=row["description"],
            price=row["price"],
            spice_level=row["spice_level"],
            tags=row["tags"] or [],
            image_emoji=row["image_emoji"],
            available=row["available"],
            created_at=row["created_at"]
        )
    
    except Exception as e:
        logger.error(f"Product creation failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to create product")


@router.put("/products/{product_id}")
async def update_product(
    product_id: int,
    product_data: ProductCreate,
    req: Request,
    _: str = Depends(verify_admin_key),
    conn=Depends(get_db)
):
    """
    Update product and regenerate embedding.
    
    Flow:
    1. UPDATE product
    2. DELETE old embedding
    3. Generate and INSERT new embedding
    4. Return updated ProductResponse
    """
    try:
        # Get embedding service from app state
        embedding_service = req.app.state.embedding_service
        
        # STEP 1: Update product
        row = await conn.fetchrow(
            """UPDATE products 
               SET name = $2, description = $3, price = $4, spice_level = $5, 
                   tags = $6, image_emoji = $7, available = $8 
               WHERE id = $1 
               RETURNING id, name, description, price, spice_level, tags, image_emoji, available, created_at""",
            product_id,
            product_data.name,
            product_data.description,
            product_data.price,
            product_data.spice_level,
            product_data.tags,
            product_data.image_emoji,
            product_data.available
        )
        
        if not row:
            raise HTTPException(status_code=404, detail="Product not found")
        
        # STEP 2: Delete old embedding
        await conn.execute(
            "DELETE FROM product_embeddings WHERE product_id = $1",
            product_id
        )
        
        # STEP 3: Generate and store new embedding
        product_dict = {
            "name": row["name"],
            "description": row["description"],
            "tags": row["tags"] or []
        }
        await embed_and_store_product(product_id, product_dict, embedding_service, conn)
        
        logger.info(f"Product updated: {product_id} - {row['name']}")
        return ProductResponse(
            id=product_id,
            name=row["name"],
            description=row["description"],
            price=row["price"],
            spice_level=row["spice_level"],
            tags=row["tags"] or [],
            image_emoji=row["image_emoji"],
            available=row["available"],
            created_at=row["created_at"]
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Product update failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to update product")


@router.delete("/products/{product_id}")
async def delete_product(
    product_id: int,
    _: str = Depends(verify_admin_key),
    conn=Depends(get_db)
):
    """
    Delete product (cascades to embeddings).
    """
    try:
        result = await conn.execute(
            "DELETE FROM products WHERE id = $1",
            product_id
        )
        
        logger.info(f"Product deleted: {product_id}")
        return {"deleted": True, "id": product_id}
    
    except Exception as e:
        logger.error(f"Product deletion failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete product")


@router.post("/products/{product_id}/toggle-availability")
async def toggle_availability(
    product_id: int,
    _: str = Depends(verify_admin_key),
    conn=Depends(get_db)
):
    """
    Toggle product availability.
    No re-embedding needed (availability doesn't affect semantic search).
    """
    try:
        row = await conn.fetchrow(
            """UPDATE products 
               SET available = NOT available 
               WHERE id = $1 
               RETURNING id, name, available""",
            product_id
        )
        
        if not row:
            raise HTTPException(status_code=404, detail="Product not found")
        
        logger.info(f"Product availability toggled: {product_id} - now {row['available']}")
        return {"id": product_id, "available": row["available"], "name": row["name"]}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Availability toggle failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to toggle availability")


@router.get("/products")
async def list_all_products(
    _: str = Depends(verify_admin_key),
    conn=Depends(get_db)
):
    """
    List ALL products including unavailable ones, with embedding status.
    """
    try:
        rows = await conn.fetch(
            """SELECT p.id, p.name, p.description, p.price, p.spice_level, 
                      p.tags, p.image_emoji, p.available, p.created_at,
                      CASE WHEN pe.id IS NOT NULL THEN true ELSE false END as has_embedding
               FROM products p
               LEFT JOIN product_embeddings pe ON p.id = pe.product_id
               ORDER BY p.id DESC"""
        )
        
        products = []
        for row in rows:
            products.append({
                "id": row["id"],
                "name": row["name"],
                "description": row["description"],
                "price": float(row["price"]),
                "spice_level": row["spice_level"],
                "tags": row["tags"] or [],
                "image_emoji": row["image_emoji"],
                "available": row["available"],
                "has_embedding": row["has_embedding"],
                "created_at": row["created_at"].isoformat()
            })
        
        return {"products": products, "count": len(products)}
    
    except Exception as e:
        logger.error(f"Failed to list products: {e}")
        raise HTTPException(status_code=500, detail="Failed to list products")


@router.post("/reembed-all")
async def reembed_all(
    req: Request,
    _: str = Depends(verify_admin_key),
    conn=Depends(get_db)
):
    """
    Regenerate ALL embeddings from scratch.
    """
    try:
        # Get embedding service from app state
        embedding_service = req.app.state.embedding_service
        
        # Delete all embeddings
        await conn.execute("DELETE FROM product_embeddings")
        
        # Fetch all available products
        rows = await conn.fetch(
            """SELECT id, name, description, tags 
               FROM products 
               WHERE available = true 
               ORDER BY id"""
        )
        
        # Re-embed each product
        count = 0
        for row in rows:
            product_dict = {
                "name": row["name"],
                "description": row["description"],
                "tags": row["tags"] or []
            }
            try:
                await embed_and_store_product(row["id"], product_dict, embedding_service, conn)
                count += 1
            except Exception as e:
                logger.error(f"Failed to embed product {row['id']}: {e}")
                continue
        
        logger.info(f"Re-embedded {count} products")
        return {"reembedded": count, "total_products": len(rows)}
    
    except Exception as e:
        logger.error(f"Re-embedding failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to regenerate embeddings")
