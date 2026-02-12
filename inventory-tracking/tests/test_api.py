from fastapi.testclient import TestClient
from app.models import MovementType

def test_create_product(client: TestClient):
    response = client.post(
        "/products/",
        json={"sku": "PROD-001", "name": "Test Product", "description": "A test product", "unit_price": 10.5}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["sku"] == "PROD-001"
    assert data["name"] == "Test Product"
    assert "id" in data

def test_create_duplicate_product(client: TestClient):
    client.post(
        "/products/",
        json={"sku": "PROD-001", "name": "Test Product"}
    )
    response = client.post(
        "/products/",
        json={"sku": "PROD-001", "name": "Another Product"}
    )
    assert response.status_code == 400

def test_create_location(client: TestClient):
    response = client.post(
        "/locations/",
        json={"name": "Warehouse A", "type": "warehouse"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Warehouse A"
    assert "id" in data

def test_full_inventory_flow(client: TestClient):
    # 1. Setup Data
    client.post("/products/", json={"sku": "P1", "name": "Widget"})
    client.post("/locations/", json={"name": "LocA", "type": "warehouse"})
    client.post("/locations/", json={"name": "LocB", "type": "store"})

    # 2. Inbound Movement to LocA
    response = client.post(
        "/movements/",
        json={
            "product_sku": "P1",
            "to_location_name": "LocA",
            "quantity": 100,
            "movement_type": "inbound",
            "reference_id": "PO-123"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["quantity"] == 100
    assert data["movement_type"] == "inbound"
    assert data["to_location_name"] == "LocA"

    # 3. Check Inventory at LocA
    response = client.get("/inventory/?location_name=LocA")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["quantity"] == 100
    assert data[0]["location_name"] == "LocA"

    # 4. Transfer from LocA to LocB
    response = client.post(
        "/movements/",
        json={
            "product_sku": "P1",
            "from_location_name": "LocA",
            "to_location_name": "LocB",
            "quantity": 30,
            "movement_type": "transfer"
        }
    )
    assert response.status_code == 200

    # 5. Check Inventory at both locations
    response = client.get("/inventory/") # Get all
    data = response.json()
    # Should have 2 entries now
    assert len(data) == 2
    
    loc_a_item = next(item for item in data if item["location_name"] == "LocA")
    loc_b_item = next(item for item in data if item["location_name"] == "LocB")
    
    assert loc_a_item["quantity"] == 70
    assert loc_b_item["quantity"] == 30

    # 6. Outbound from LocB
    response = client.post(
        "/movements/",
        json={
            "product_sku": "P1",
            "from_location_name": "LocB",
            "quantity": 5,
            "movement_type": "outbound",
            "reference_id": "ORDER-999"
        }
    )
    assert response.status_code == 200

    # Verify LocB has 25
    response = client.get("/inventory/?location_name=LocB")
    assert response.json()[0]["quantity"] == 25

def test_insufficient_stock(client: TestClient):
    client.post("/products/", json={"sku": "P2", "name": "Gadget"})
    client.post("/locations/", json={"name": "LocC", "type": "warehouse"})
    
    # Try to move stock that doesn't exist
    response = client.post(
        "/movements/",
        json={
            "product_sku": "P2",
            "from_location_name": "LocC",
            "quantity": 10,
            "movement_type": "outbound"
        }
    )
    assert response.status_code == 400
    assert "Insufficient stock" in response.json()["detail"]

def test_invalid_locations(client: TestClient):
    client.post("/products/", json={"sku": "P3", "name": "Thing"})
    
    # Inbound to non-existent location
    response = client.post(
        "/movements/",
        json={
            "product_sku": "P3",
            "to_location_name": "Nowhere",
            "quantity": 10,
            "movement_type": "inbound"
        }
    )
    assert response.status_code == 404
