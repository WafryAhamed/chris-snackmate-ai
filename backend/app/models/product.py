from pydantic import BaseModel, Field
from typing import Optional, List
from decimal import Decimal
from datetime import datetime


class ProductBase(BaseModel):
    """Base product schema with common fields."""
    name: str
    description: str
    price: Decimal
    spice_level: int = Field(default=0, ge=0, le=3)
    tags: List[str] = Field(default_factory=list)
    image_emoji: Optional[str] = None
    available: bool = True


class ProductCreate(ProductBase):
    """Schema for creating a new product."""
    pass


class ProductResponse(ProductBase):
    """Response schema for product queries."""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
        json_encoders = {
            Decimal: lambda v: float(v),
            datetime: lambda v: v.isoformat()
        }


class ProductFilter(BaseModel):
    """Query filters for product search."""
    max_price: Optional[float] = Field(default=None, ge=0)
    spice_level: Optional[int] = Field(default=None, ge=0, le=3)
    tags: Optional[List[str]] = Field(default_factory=list)
    search: Optional[str] = None
