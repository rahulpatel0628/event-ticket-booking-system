import uuid

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def unique_email() -> str:
    return f"user-{uuid.uuid4().hex[:8]}@example.com"


def test_register_with_valid_details_creates_user():
    email = unique_email()
    payload = {
        "name": "Rahul Patel",
        "email": email,
        "password": "StrongPass123",
    }

    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == email
    assert body["name"] == "Rahul Patel"
    assert body["role"] == "user"
    assert "id" in body
    assert "password" not in body
    assert "password_hash" not in body