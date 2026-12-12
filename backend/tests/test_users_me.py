from datetime import timedelta

from app.core.security import create_access_token


def test_me_returns_current_user_for_valid_token(client, unique_email, auth_headers):
    response = client.get("/api/users/me", headers=auth_headers(unique_email))

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == unique_email
    assert body["name"] == "Rahul Patel"
    assert body["role"] == "user"
    assert "password_hash" not in body


def test_me_without_token_returns_401(client):
    response = client.get("/api/users/me")

    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}
    assert response.headers["www-authenticate"] == "Bearer"


def test_me_with_malformed_token_returns_401(client):
    response = client.get(
        "/api/users/me", headers={"Authorization": "Bearer not-a-jwt"}
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid or expired token"}
    assert response.headers["www-authenticate"] == "Bearer"


def test_me_with_expired_token_returns_401(client):
    token = create_access_token(
        user_id=1, role="user", expires_delta=timedelta(seconds=-1)
    )

    response = client.get(
        "/api/users/me", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid or expired token"}


def test_me_for_token_of_nonexistent_user_returns_401(client):
    token = create_access_token(user_id=2_000_000_000, role="user")

    response = client.get(
        "/api/users/me", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid or expired token"}