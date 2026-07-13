from typing import Optional, List
from datetime import datetime
from sqlmodel import Field, SQLModel, Relationship
from enum import Enum

class MovementType(str, Enum):
    INBOUND = "inbound"
    OUTBOUND = "outbound"
    TRANSFER = "transfer"
    ADJUSTMENT = "adjustment"

# --- Shared Properties ---

class ProductBase(SQLModel):
    sku: str = Field(index=True, unique=True)
    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    unit_price: Optional[float] = None

class LocationBase(SQLModel):
    name: str = Field(index=True, unique=True)
    description: Optional[str] = None
    type: str = "warehouse" # warehouse, store, shelf, etc.

class InventoryBase(SQLModel):
    quantity: int = 0

class StockMovementBase(SQLModel):
    product_id: int
    from_location_id: Optional[int] = None
    to_location_id: Optional[int] = None
    quantity: int
    movement_type: MovementType
    reference_id: Optional[str] = None # e.g. Order ID
    timestamp: datetime = Field(default_factory=datetime.utcnow)

# --- Database Models ---

class Product(ProductBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    inventory_items: List["Inventory"] = Relationship(back_populates="product")
    movements: List["StockMovement"] = Relationship(back_populates="product")

class Location(LocationBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    inventory_items: List["Inventory"] = Relationship(back_populates="location")

class Inventory(InventoryBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int = Field(foreign_key="product.id")
    location_id: int = Field(foreign_key="location.id")
    
    product: Product = Relationship(back_populates="inventory_items")
    location: Location = Relationship(back_populates="inventory_items")

class StockMovement(StockMovementBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int = Field(foreign_key="product.id")
    from_location_id: Optional[int] = Field(default=None, foreign_key="location.id")
    to_location_id: Optional[int] = Field(default=None, foreign_key="location.id")

    product: Product = Relationship(back_populates="movements")
    from_location: Optional[Location] = Relationship(
        sa_relationship_kwargs={"foreign_keys": "StockMovement.from_location_id"}
    )
    to_location: Optional[Location] = Relationship(
        sa_relationship_kwargs={"foreign_keys": "StockMovement.to_location_id"}
    )
