def test_login_with_correct_credentials_returns_token(
    client, unique_email, register_user, password
):
    register_user(unique_email)

    response = client.post(
        "/api/auth/login", json={"email": unique_email, "password": password}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str)
    assert body["access_token"] != ""


def test_login_with_wrong_password_returns_401(client, unique_email, register_user):
    register_user(unique_email)

    response = client.post(
        "/api/auth/login", json={"email": unique_email, "password": "WrongPass456"}
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid email or password"}
    assert response.headers["www-authenticate"] == "Bearer"


def test_login_with_unknown_email_returns_401(client, unique_email, password):
    response = client.post(
        "/api/auth/login", json={"email": unique_email, "password": password}
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid email or password"}