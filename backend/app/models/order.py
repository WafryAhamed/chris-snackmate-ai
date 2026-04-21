from pydantic import BaseModel
from typing import Optional, Any, List
from decimal import Decimal
from datetime import datetime


class OrderItem(BaseModel):
    product_id: int
    quantity: int = 1


class Order(BaseModel):
    id: Optional[int] = None
    session_id: int
    items: List[OrderItem]
    total: Decimal
    status: str = "pending"
    created_at: Optional[datetime] = None


class OrderResponse(Order):
    id: int
