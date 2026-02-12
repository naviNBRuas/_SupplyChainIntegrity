from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from app.database import get_session
from app.schemas import StockMovementCreate, StockMovementRead
from app import crud

router = APIRouter(
    prefix="/movements",
    tags=["movements"],
)

@router.post("/", response_model=StockMovementRead)
def create_movement(movement: StockMovementCreate, session: Session = Depends(get_session)):
    try:
        db_movement = crud.process_movement(session=session, movement_data=movement)
        # Manually constructing response because the db_movement relations might not be eagerly loaded for Pydantic response model if not careful.
        # However, SQLModel lazy loading usually works if session is active.
        # But for 'product_name' we need to make sure we have it.
        # Let's rely on SQLModel relationship loading.
        return StockMovementRead(
            id=db_movement.id,
            product_id=db_movement.product_id,
            from_location_id=db_movement.from_location_id,
            to_location_id=db_movement.to_location_id,
            quantity=db_movement.quantity,
            movement_type=db_movement.movement_type,
            reference_id=db_movement.reference_id,
            timestamp=db_movement.timestamp,
            product_name=db_movement.product.name,
            from_location_name=db_movement.from_location.name if db_movement.from_location else None,
            to_location_name=db_movement.to_location.name if db_movement.to_location else None
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        # Catch unexpected errors to avoid 500 without details
        raise HTTPException(status_code=500, detail=str(e))
