from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_read_root():
    """Тест главной страницы"""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to FastAPI API"}


def test_create_item():
    """Тест создания товара"""
    item_data = {"name": "Laptop", "price": 999.99, "description": "Gaming laptop"}
    response = client.post("/items/", json=item_data)

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Laptop"
    assert data["price"] == 999.99
    assert data["description"] == "Gaming laptop"
    assert "id" in data


def test_read_item():
    """Тест получения товара по ID"""
    item_data = {"name": "Phone", "price": 599.99}
    create_response = client.post("/items/", json=item_data)
    item_id = create_response.json()["id"]

    response = client.get(f"/items/{item_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Phone"
    assert response.json()["price"] == 599.99


def test_read_item_not_found():
    """Тест получения несуществующего товара"""
    response = client.get("/items/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Item not found"


def test_read_items():
    """Тест получения списка товаров"""
    for i in range(3):
        item_data = {"name": f"Item {i}", "price": float(i * 100)}
        client.post("/items/", json=item_data)

    response = client.get("/items/")

    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 3
    for item in data:
        assert "id" in item
        assert "name" in item
        assert "price" in item


def test_update_item():
    """Тест обновления товара"""
    item_data = {"name": "Tablet", "price": 399.99}
    create_response = client.post("/items/", json=item_data)
    item_id = create_response.json()["id"]

    update_data = {
        "name": "Updated Tablet",
        "price": 449.99,
        "description": "New description",
    }
    response = client.put(f"/items/{item_id}", json=update_data)

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Tablet"
    assert response.json()["price"] == 449.99


def test_delete_item():
    """Тест удаления товара"""
    item_data = {"name": "ToDelete", "price": 100.0}
    create_response = client.post("/items/", json=item_data)
    item_id = create_response.json()["id"]

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 200
    assert "deleted successfully" in response.json()["message"]

    get_response = client.get(f"/items/{item_id}")
    assert get_response.status_code == 404
