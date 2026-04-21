from pydantic import BaseModel
from typing import Optional, List
from decimal import Decimal


class Product(BaseModel):
    id: Optional[int] = None
    name: str
    description: str
    price: Decimal
    spice_level: int = 0
    tags: List[str] = []
    image_emoji: Optional[str] = None
    available: bool = True

    class Config:
        json_encoders = {
            Decimal: lambda v: float(v)
        }


class ProductResponse(Product):
    id: int
