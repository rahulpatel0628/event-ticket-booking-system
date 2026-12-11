import pytest

from app.core.exceptions import EmailAlreadyRegisteredError, InvalidCredentialsError
from app.core.security import verify_password
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService


def make_service(db_session) -> AuthService:
    return AuthService(UserRepository(db_session))


def test_register_creates_user_with_default_role(db_session):
    service = make_service(db_session)

    user = service.register("Rahul Patel", "rahul@example.com", "StrongPass123")

    assert user.id is not None
    assert user.email == "rahul@example.com"
    assert user.role == "user"


def test_register_stores_hashed_password_not_plain_text(db_session):
    service = make_service(db_session)

    user = service.register("Rahul Patel", "rahul@example.com", "StrongPass123")

    assert user.password_hash != "StrongPass123"
    assert verify_password("StrongPass123", user.password_hash) is True


def test_register_rejects_duplicate_email(db_session):
    service = make_service(db_session)
    service.register("Rahul Patel", "rahul@example.com", "StrongPass123")

    with pytest.raises(EmailAlreadyRegisteredError):
        service.register("Someone Else", "rahul@example.com", "AnotherPass456")

def test_authenticate_returns_user_for_correct_credentials(db_session):
    service = make_service(db_session)
    registered = service.register("Rahul Patel", "rahul@example.com", "StrongPass123")

    user = service.authenticate("rahul@example.com", "StrongPass123")

    assert user.id == registered.id


def test_authenticate_rejects_wrong_password(db_session):
    service = make_service(db_session)
    service.register("Rahul Patel", "rahul@example.com", "StrongPass123")

    with pytest.raises(InvalidCredentialsError):
        service.authenticate("rahul@example.com", "WrongPass456")


def test_authenticate_rejects_unknown_email(db_session):
    service = make_service(db_session)

    with pytest.raises(InvalidCredentialsError):
        service.authenticate("nobody@example.com", "StrongPass123")