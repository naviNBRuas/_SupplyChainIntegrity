from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session
from app.database import get_session
from app.schemas import LocationCreate, LocationRead
from app import crud

router = APIRouter(
    prefix="/locations",
    tags=["locations"],
)

@router.post("/", response_model=LocationRead)
def create_location(location: LocationCreate, session: Session = Depends(get_session)):
    db_location = crud.get_location_by_name(session, name=location.name)
    if db_location:
        raise HTTPException(status_code=400, detail="Location with this name already exists")
    return crud.create_location(session=session, location=location)

@router.get("/", response_model=List[LocationRead])
def read_locations(
    skip: int = 0,
    limit: int = Query(default=100, le=100),
    session: Session = Depends(get_session)
):
    locations = crud.get_locations(session, skip=skip, limit=limit)
    return locations

@router.get("/{name}", response_model=LocationRead)
def read_location(name: str, session: Session = Depends(get_session)):
    location = crud.get_location_by_name(session, name=name)
    if not location:
        raise HTTPException(status_code=404, detail="Location not found")
    return location
