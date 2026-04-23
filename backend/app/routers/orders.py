"""Orders router for checkout and order management."""

import json
from typing import List, Optional
from decimal import Decimal
from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field

from app.database import get_db


router = APIRouter(prefix="/orders", tags=["orders"])


# ===== Request/Response Models =====

class OrderItemRequest(BaseModel):
    """Item in order creation request (client provides product ID and quantity only)."""
    product_id: int
    quantity: int = Field(default=1, ge=1)


class CreateOrderRequest(BaseModel):
    """Schema for creating a new order."""
    session_id: str  # Session token (UUID)
    items: List[OrderItemRequest] = Field(min_items=1)


class OrderItemResponse(BaseModel):
    """Item in order response (includes server-calculated price)."""
    product_id: int
    name: str
    price: float
    quantity: int
    subtotal: float


class OrderResponse(BaseModel):
    """Response schema for order queries."""
    id: int
    session_id: str  # Session token
    items: List[OrderItemResponse]
    total: float
    status: str
    created_at: str  # ISO format


# ===== Helper Functions =====

async def validate_session(session_token: str, conn) -> int:
    """
    Validate session token and return session database ID.
    
    Args:
        session_token: UUID token from client
        conn: Database connection
        
    Returns:
        Session database ID
        
    Raises:
        HTTPException 404 if session not found or expired
    """
    row = await conn.fetchrow(
        "SELECT id FROM sessions WHERE token = $1 AND expires_at > NOW()",
        session_token
    )
    
    if not row:
        raise HTTPException(status_code=404, detail="Session not found or expired")
    
    return row["id"]


async def validate_and_fetch_product(product_id: int, conn):
    """
    Validate product exists and is available, then fetch details.
    
    Args:
        product_id: Product ID
        conn: Database connection
        
    Returns:
        Product dict with id, name, price
        
    Raises:
        HTTPException 400 if product not found or unavailable
    """
    row = await conn.fetchrow(
        "SELECT id, name, price FROM products WHERE id = $1 AND available = true",
        product_id
    )
    
    if not row:
        raise HTTPException(
            status_code=400,
            detail=f"Product {product_id} not found or unavailable"
        )
    
    return dict(row)


# ===== Endpoints =====

@router.post("")
async def create_order(request: CreateOrderRequest, conn=Depends(get_db)):
    """
    Create a new order.
    
    Flow:
    1. Validate session token
    2. Validate all products exist and are available
    3. Calculate total server-side from database prices
    4. Build items JSONB array
    5. Insert order and return details
    """
    try:
        # STEP 1: Validate session
        session_id = await validate_session(request.session_id, conn)
        
        # STEP 2: Validate and fetch all products
        products_map = {}
        for item in request.items:
            if item.product_id not in products_map:
                product = await validate_and_fetch_product(item.product_id, conn)
                products_map[item.product_id] = product
        
        # STEP 3: Calculate total server-side (DO NOT trust client prices)
        total = Decimal(0)
        items_jsonb = []
        
        for item in request.items:
            product = products_map[item.product_id]
            price = Decimal(str(product["price"]))
            subtotal = price * item.quantity
            total += subtotal
            
            # Build JSONB item
            items_jsonb.append({
                "product_id": product["id"],
                "name": product["name"],
                "price": float(price),
                "quantity": item.quantity,
                "subtotal": float(subtotal)
            })
        
        # STEP 4: Insert order
        row = await conn.fetchrow(
            """INSERT INTO orders (session_id, items, total, status) 
               VALUES ($1, $2, $3, 'pending') 
               RETURNING id, status, total, created_at""",
            session_id,
            json.dumps(items_jsonb),
            total
        )
        
        # STEP 5: Return response
        return OrderResponse(
            id=row["id"],
            session_id=request.session_id,
            items=[OrderItemResponse(**item) for item in items_jsonb],
            total=float(row["total"]),
            status=row["status"],
            created_at=row["created_at"].isoformat()
        )
    
    except HTTPException:
        raise
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Order creation error: {e}")
        raise HTTPException(status_code=500, detail="Failed to create order")


@router.get("/{session_token}")
async def get_orders(session_token: str, conn=Depends(get_db)):
    """
    Get all orders for a session.
    
    Returns orders newest first with parsed items.
    """
    try:
        # Validate session
        session_id = await validate_session(session_token, conn)
        
        # Fetch orders
        rows = await conn.fetch(
            """SELECT id, session_id, items, total, status, created_at 
               FROM orders 
               WHERE session_id = $1 
               ORDER BY created_at DESC""",
            session_id
        )
        
        # Parse and return
        orders = []
        for row in rows:
            items_data = json.loads(row["items"]) if isinstance(row["items"], str) else row["items"]
            orders.append(OrderResponse(
                id=row["id"],
                session_id=session_token,
                items=[OrderItemResponse(**item) for item in items_data],
                total=float(row["total"]),
                status=row["status"],
                created_at=row["created_at"].isoformat()
            ))
        
        return {"session_id": session_token, "orders": orders, "count": len(orders)}
    
    except HTTPException:
        raise
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Failed to fetch orders: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch orders")


@router.get("/detail/{order_id}")
async def get_order_detail(order_id: int, conn=Depends(get_db)):
    """
    Get single order with full details.
    """
    try:
        row = await conn.fetchrow(
            """SELECT id, session_id, items, total, status, created_at 
               FROM orders 
               WHERE id = $1""",
            order_id
        )
        
        if not row:
            raise HTTPException(status_code=404, detail="Order not found")
        
        # Get session token for response
        session_row = await conn.fetchrow(
            "SELECT token FROM sessions WHERE id = $1",
            row["session_id"]
        )
        session_token = session_row["token"] if session_row else "unknown"
        
        # Parse items and return
        items_data = json.loads(row["items"]) if isinstance(row["items"], str) else row["items"]
        
        return OrderResponse(
            id=row["id"],
            session_id=session_token,
            items=[OrderItemResponse(**item) for item in items_data],
            total=float(row["total"]),
            status=row["status"],
            created_at=row["created_at"].isoformat()
        )
    
    except HTTPException:
        raise
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Failed to fetch order detail: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch order")

