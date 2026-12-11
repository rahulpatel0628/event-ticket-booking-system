from datetime import timedelta

import pytest

from app.core.exceptions import InvalidTokenError
from app.core.security import create_access_token, decode_access_token


def test_token_round_trip_preserves_subject_and_role():
    token = create_access_token(user_id=42, role="admin")

    payload = decode_access_token(token)

    assert payload["sub"] == "42"
    assert payload["role"] == "admin"


def test_token_contains_expiry():
    token = create_access_token(user_id=1, role="user")

    assert "exp" in decode_access_token(token)


def test_expired_token_is_rejected():
    token = create_access_token(
        user_id=1, role="user", expires_delta=timedelta(seconds=-1)
    )

    with pytest.raises(InvalidTokenError):
        decode_access_token(token)


def test_tampered_token_is_rejected():
    token = create_access_token(user_id=1, role="user")
    tampered = token[:-4] + ("AAAA" if not token.endswith("AAAA") else "BBBB")

    with pytest.raises(InvalidTokenError):
        decode_access_token(tampered)


def test_malformed_token_is_rejected():
    with pytest.raises(InvalidTokenError):
        decode_access_token("this-is-not-a-jwt")