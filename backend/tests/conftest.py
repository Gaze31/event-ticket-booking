import pytest
from fastapi.testclient import TestClient

from app.main import app

@pytest.fixture
def client():
    """A test client that calls our API without starting a real server."""
    return TestClient(app)

def test_register_returns_created_user_without_password(client):
    response = client.post(
        "/api/auth/register",
        json = {"email": "asha@example.com", "password":"Secret123"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "asha@example.com"
    assert "id" in body
    assert "password" not in body