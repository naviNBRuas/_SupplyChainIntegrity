from typing import Optional
from sqlmodel import SQLModel
from app.models import ProductBase, LocationBase, InventoryBase, StockMovementBase, MovementType

# Product Schemas
class ProductCreate(ProductBase):
    pass

class ProductRead(ProductBase):
    id: int

class ProductUpdate(SQLModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    unit_price: Optional[float] = None

# Location Schemas
class LocationCreate(LocationBase):
    pass

class LocationRead(LocationBase):
    id: int

# Inventory Schemas
class InventoryRead(InventoryBase):
    id: int
    product_id: int
    location_id: int
    product_name: str
    location_name: str

# Stock Movement Schemas
class StockMovementCreate(SQLModel):
    product_sku: str # Use SKU for API friendliness
    from_location_name: Optional[str] = None
    to_location_name: Optional[str] = None
    quantity: int
    movement_type: MovementType
    reference_id: Optional[str] = None

class StockMovementRead(StockMovementBase):
    id: int
    product_name: str
    from_location_name: Optional[str] = None
    to_location_name: Optional[str] = None
