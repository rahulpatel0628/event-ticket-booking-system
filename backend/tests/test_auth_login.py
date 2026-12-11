import uuid

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

PASSWORD = "StrongPass123"


def unique_email() -> str:
    return f"user-{uuid.uuid4().hex[:8]}@example.com"


def register_user(email: str) -> None:
    response = client.post(
        "/api/auth/register",
        json={"name": "Rahul Patel", "email": email, "password": PASSWORD},
    )
    assert response.status_code == 201


def test_login_with_correct_credentials_returns_token():
    email = unique_email()
    register_user(email)

    response = client.post(
        "/api/auth/login", json={"email": email, "password": PASSWORD}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str)
    assert body["access_token"] != ""


def test_login_with_wrong_password_returns_401():
    email = unique_email()
    register_user(email)

    response = client.post(
        "/api/auth/login", json={"email": email, "password": "WrongPass456"}
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid email or password"}
    assert response.headers["www-authenticate"] == "Bearer"


def test_login_with_unknown_email_returns_401():
    response = client.post(
        "/api/auth/login",
        json={"email": unique_email(), "password": PASSWORD},
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid email or password"}