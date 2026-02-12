from sqlmodel import Session, select
from fastapi import HTTPException
from app.models import Product, Location, Inventory, StockMovement, MovementType
from app.schemas import ProductCreate, ProductUpdate, LocationCreate, StockMovementCreate

def create_product(session: Session, product: ProductCreate) -> Product:
    db_product = Product.model_validate(product)
    session.add(db_product)
    session.commit()
    session.refresh(db_product)
    return db_product

def get_product_by_sku(session: Session, sku: str) -> Product | None:
    return session.exec(select(Product).where(Product.sku == sku)).first()

def get_products(session: Session, skip: int = 0, limit: int = 100) -> list[Product]:
    return session.exec(select(Product).offset(skip).limit(limit)).all()

def create_location(session: Session, location: LocationCreate) -> Location:
    db_location = Location.model_validate(location)
    session.add(db_location)
    session.commit()
    session.refresh(db_location)
    return db_location

def get_location_by_name(session: Session, name: str) -> Location | None:
    return session.exec(select(Location).where(Location.name == name)).first()

def get_locations(session: Session, skip: int = 0, limit: int = 100) -> list[Location]:
    return session.exec(select(Location).offset(skip).limit(limit)).all()

def get_inventory(session: Session, product_id: int, location_id: int) -> Inventory | None:
    return session.exec(select(Inventory).where(Inventory.product_id == product_id, Inventory.location_id == location_id)).first()

def get_inventory_list(session: Session, location_id: int | None = None, skip: int = 0, limit: int = 100) -> list[Inventory]:
    query = select(Inventory)
    if location_id:
        query = query.where(Inventory.location_id == location_id)
    return session.exec(query.offset(skip).limit(limit)).all()

def process_movement(session: Session, movement_data: StockMovementCreate) -> StockMovement:
    # 1. Validate Product
    product = get_product_by_sku(session, movement_data.product_sku)
    if not product:
        raise HTTPException(status_code=404, detail=f"Product SKU {movement_data.product_sku} not found")
    
    # 2. Resolve Locations
    from_loc = None
    to_loc = None

    if movement_data.from_location_name:
        from_loc = get_location_by_name(session, movement_data.from_location_name)
        if not from_loc:
             raise HTTPException(status_code=404, detail=f"Source Location {movement_data.from_location_name} not found")

    if movement_data.to_location_name:
        to_loc = get_location_by_name(session, movement_data.to_location_name)
        if not to_loc:
             raise HTTPException(status_code=404, detail=f"Destination Location {movement_data.to_location_name} not found")

    # 3. Validate Movement Logic & Quantity
    if movement_data.quantity <= 0:
        raise HTTPException(status_code=400, detail="Quantity must be positive")

    # Handle Logic based on type
    if movement_data.movement_type == MovementType.INBOUND:
        if not to_loc:
             raise HTTPException(status_code=400, detail="INBOUND requires a destination location")
        _add_stock(session, product.id, to_loc.id, movement_data.quantity)
        
    elif movement_data.movement_type == MovementType.OUTBOUND:
        if not from_loc:
             raise HTTPException(status_code=400, detail="OUTBOUND requires a source location")
        _remove_stock(session, product.id, from_loc.id, movement_data.quantity)

    elif movement_data.movement_type == MovementType.TRANSFER:
        if not from_loc or not to_loc:
             raise HTTPException(status_code=400, detail="TRANSFER requires both source and destination locations")
        _remove_stock(session, product.id, from_loc.id, movement_data.quantity)
        _add_stock(session, product.id, to_loc.id, movement_data.quantity)

    elif movement_data.movement_type == MovementType.ADJUSTMENT:
        # Adjustment handles absolute corrections. Here we assume 'quantity' is the delta.
        if from_loc and to_loc:
             raise HTTPException(status_code=400, detail="ADJUSTMENT cannot have both source and destination. Use TRANSFER instead.")
        elif to_loc:
            _add_stock(session, product.id, to_loc.id, movement_data.quantity)
        elif from_loc:
            _remove_stock(session, product.id, from_loc.id, movement_data.quantity)
        else:
             raise HTTPException(status_code=400, detail="ADJUSTMENT requires one location (source to remove, destination to add)")

    # 4. Record Movement Log
    db_movement = StockMovement(
        product_id=product.id,
        from_location_id=from_loc.id if from_loc else None,
        to_location_id=to_loc.id if to_loc else None,
        quantity=movement_data.quantity,
        movement_type=movement_data.movement_type,
        reference_id=movement_data.reference_id
    )
    session.add(db_movement)
    session.commit()
    session.refresh(db_movement)
    return db_movement

def _add_stock(session: Session, product_id: int, location_id: int, quantity: int):
    inventory = get_inventory(session, product_id, location_id)
    if not inventory:
        inventory = Inventory(product_id=product_id, location_id=location_id, quantity=0)
        session.add(inventory)
    
    inventory.quantity += quantity
    session.add(inventory)
    # No commit here, handled by caller

def _remove_stock(session: Session, product_id: int, location_id: int, quantity: int):
    inventory = get_inventory(session, product_id, location_id)
    if not inventory or inventory.quantity < quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock at source location")
    
    inventory.quantity -= quantity
    session.add(inventory)
    # No commit here, handled by caller
