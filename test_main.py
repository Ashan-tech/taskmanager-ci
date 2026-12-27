from fastapi.testclient import TestClient

from main import app


def test_add_task():
    client = TestClient(app)
    response = client.post("/tasks", data={"title": "Learn CI"})
    assert response.status_code == 200
    assert "Learn CI" in response.text
