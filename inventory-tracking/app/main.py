from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import create_db_and_tables
from app.routers import products, locations, movements, inventory

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield

app = FastAPI(
    title="Inventory Tracking API",
    description="API for tracking inventory, products, locations, and stock movements.",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(products.router)
app.include_router(locations.router)
app.include_router(movements.router)
app.include_router(inventory.router)

@app.get("/")
def root():
    return {"message": "Welcome to the Inventory Tracking API"}
