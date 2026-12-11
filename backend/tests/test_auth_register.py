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

def test_register_duplicate_email_returns_409():
    payload = {
        "name": "Rahul Patel",
        "email": unique_email(),
        "password": "StrongPass123",
    }

    first = client.post("/api/auth/register", json=payload)
    second = client.post("/api/auth/register", json=payload)

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json() == {"detail": "Email already registered"}