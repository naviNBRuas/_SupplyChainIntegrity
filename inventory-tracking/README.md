# Inventory Tracking System

A robust, production-ready REST API for managing inventory, products, locations, and stock movements. Built with FastAPI and SQLModel.

## Features

- **Product Management**: Create and list products with SKUs.
- **Location Management**: Manage warehouses, stores, and other locations.
- **Inventory Tracking**: Real-time inventory levels by location.
- **Stock Movements**:
  - **Inbound**: Add stock to a location.
  - **Outbound**: Remove stock from a location.
  - **Transfer**: Move stock between locations.
  - **Adjustment**: Correct stock levels (add or remove).

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**:
   ```bash
   uvicorn app.main:app --reload
   ```

3. **Access Documentation**:
   Open [http://localhost:8000/docs](http://localhost:8000/docs) to view the interactive Swagger UI.

## Testing

Run the test suite using `pytest`:

```bash
pytest
```

## Project Structure

- `app/`: Application source code.
  - `main.py`: Entry point.
  - `routers/`: API endpoints.
  - `models.py`: Database models.
  - `schemas.py`: Pydantic schemas.
  - `crud.py`: Business logic.
  - `database.py`: Database connection.
- `tests/`: Test suite.

## Standalone Installation

```bash
git clone https://github.com/navinBRuas/_SupplyChainIntegrity.git
cd _SupplyChainIntegrity/inventory-tracking
pip install -r requirements.txt
```

## Usage

```bash
uvicorn app.main:app --reload
```

## Configuration

Configure database connection and runtime settings in `app/database.py` and
environment variables used by the FastAPI app.

## Version

Current version: **0.1.0** (see `VERSION.md`).

## Changelog

See `CHANGELOG.md` for release history.

## License

MIT License. See `LICENSE` in the repository root.
