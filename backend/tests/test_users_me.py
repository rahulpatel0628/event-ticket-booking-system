import uuid
from datetime import timedelta

from fastapi.testclient import TestClient

from app.core.security import create_access_token
from app.main import app

client = TestClient(app)

PASSWORD = "StrongPass123"


def unique_email() -> str:
    return f"user-{uuid.uuid4().hex[:8]}@example.com"


def register_and_login(email: str) -> str:
    register = client.post(
        "/api/auth/register",
        json={"name": "Rahul Patel", "email": email, "password": PASSWORD},
    )
    assert register.status_code == 201

    login = client.post(
        "/api/auth/login", json={"email": email, "password": PASSWORD}
    )
    assert login.status_code == 200
    return login.json()["access_token"]


def bearer(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_me_returns_current_user_for_valid_token():
    email = unique_email()
    token = register_and_login(email)

    response = client.get("/api/users/me", headers=bearer(token))

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == email
    assert body["name"] == "Rahul Patel"
    assert body["role"] == "user"
    assert "password_hash" not in body


def test_me_without_token_returns_401():
    response = client.get("/api/users/me")

    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}
    assert response.headers["www-authenticate"] == "Bearer"


def test_me_with_malformed_token_returns_401():
    response = client.get("/api/users/me", headers=bearer("not-a-jwt"))

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid or expired token"}
    assert response.headers["www-authenticate"] == "Bearer"


def test_me_with_expired_token_returns_401():
    token = create_access_token(
        user_id=1, role="user", expires_delta=timedelta(seconds=-1)
    )

    response = client.get("/api/users/me", headers=bearer(token))

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid or expired token"}


def test_me_for_token_of_nonexistent_user_returns_401():
    token = create_access_token(user_id=2_000_000_000, role="user")

    response = client.get("/api/users/me", headers=bearer(token))

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid or expired token"}