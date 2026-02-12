from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session
from app.database import get_session
from app.models import Product
from app.schemas import ProductCreate, ProductRead, ProductUpdate
from app import crud

router = APIRouter(
    prefix="/products",
    tags=["products"],
)

@router.post("/", response_model=ProductRead)
def create_product(product: ProductCreate, session: Session = Depends(get_session)):
    db_product = crud.get_product_by_sku(session, sku=product.sku)
    if db_product:
        raise HTTPException(status_code=400, detail="Product with this SKU already exists")
    return crud.create_product(session=session, product=product)

@router.get("/", response_model=List[ProductRead])
def read_products(
    skip: int = 0,
    limit: int = Query(default=100, le=100),
    session: Session = Depends(get_session)
):
    products = crud.get_products(session, skip=skip, limit=limit)
    return products

@router.get("/{sku}", response_model=ProductRead)
def read_product(sku: str, session: Session = Depends(get_session)):
    product = crud.get_product_by_sku(session, sku=sku)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product
