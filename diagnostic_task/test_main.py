from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_get_items():
    response = client.get("/items")

    assert response.status_code == 200
    assert response.json() == [
        {"id": 1, "name": "Laptop"},
        {"id": 2, "name": "Keyboard"},
        {"id": 3, "name": "Mouse"}
    ]