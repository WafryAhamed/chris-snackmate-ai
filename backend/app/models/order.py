from pydantic import BaseModel, Field
from typing import Optional, List
from decimal import Decimal
from datetime import datetime


class OrderItem(BaseModel):
    """Item in an order."""
    product_id: int
    name: str
    price: Decimal
    quantity: int = Field(default=1, ge=1)

    class Config:
        json_encoders = {
            Decimal: lambda v: float(v)
        }


class OrderCreate(BaseModel):
    """Schema for creating a new order."""
    session_id: int
    items: List[OrderItem] = Field(min_items=1)


class OrderResponse(BaseModel):
    """Response schema for order queries."""
    id: int
    session_id: int
    items: List[OrderItem]
    total: Decimal
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
        json_encoders = {
            Decimal: lambda v: float(v),
            datetime: lambda v: v.isoformat()
        }
