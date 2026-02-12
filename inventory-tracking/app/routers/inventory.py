from typing import List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlmodel import Session
from app.database import get_session
from app.schemas import InventoryRead
from app import crud

router = APIRouter(
    prefix="/inventory",
    tags=["inventory"],
)

@router.get("/", response_model=List[InventoryRead])
def read_inventory(
    location_name: Optional[str] = None,
    skip: int = 0,
    limit: int = Query(default=100, le=100),
    session: Session = Depends(get_session)
):
    location_id = None
    if location_name:
        location = crud.get_location_by_name(session, location_name)
        if not location:
            raise HTTPException(status_code=404, detail=f"Location '{location_name}' not found")
        location_id = location.id
        
    inventory_items = crud.get_inventory_list(session, location_id=location_id, skip=skip, limit=limit)
    
    # Transform to schema (needs product_name and location_name)
    result = []
    for item in inventory_items:
        result.append(InventoryRead(
            id=item.id,
            product_id=item.product_id,
            location_id=item.location_id,
            quantity=item.quantity,
            product_name=item.product.name,
            location_name=item.location.name
        ))
    return result
