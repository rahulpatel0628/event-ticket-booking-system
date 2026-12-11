import pytest
from pydantic import ValidationError

from app.schemas.user import RegisterRequest, UserResponse


def valid_payload(**overrides):
    payload = {
        "name": "Rahul Patel",
        "email": "rahul@example.com",
        "password": "StrongPass123",
    }
    payload.update(overrides)
    return payload


def test_register_request_accepts_valid_data():
    request = RegisterRequest(**valid_payload())

    assert request.email == "rahul@example.com"


def test_register_request_rejects_invalid_email():
    with pytest.raises(ValidationError):
        RegisterRequest(**valid_payload(email="not-an-email"))


def test_register_request_rejects_short_password():
    with pytest.raises(ValidationError):
        RegisterRequest(**valid_payload(password="short"))


def test_register_request_rejects_empty_name():
    with pytest.raises(ValidationError):
        RegisterRequest(**valid_payload(name=""))


def test_register_request_ignores_client_supplied_role():
    request = RegisterRequest(**valid_payload(role="admin"))

    assert not hasattr(request, "role")


def test_user_response_exposes_no_password_data():
    fields = UserResponse.model_fields.keys()

    assert "password" not in fields
    assert "password_hash" not in fields
    assert set(fields) == {"id", "name", "email", "role"}