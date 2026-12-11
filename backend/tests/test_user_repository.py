from app.models.user import User
from app.repositories.user_repository import UserRepository


def test_create_persists_user_and_assigns_id(db_session):
    repository = UserRepository(db_session)

    user = repository.create(
        name="Rahul Patel",
        email="rahul@example.com",
        password_hash="hashed-value",
    )

    assert user.id is not None
    assert user.email == "rahul@example.com"
    assert user.password_hash == "hashed-value"
    assert user.role == "user"


def test_get_by_email_returns_existing_user(db_session):
    repository = UserRepository(db_session)
    created = repository.create(
        name="Rahul Patel",
        email="rahul@example.com",
        password_hash="hashed-value",
    )

    found = repository.get_by_email("rahul@example.com")

    assert found is not None
    assert found.id == created.id


def test_get_by_email_returns_none_when_missing(db_session):
    repository = UserRepository(db_session)

    assert repository.get_by_email("nobody@example.com") is None


def test_get_by_id_returns_existing_user(db_session):
    repository = UserRepository(db_session)
    created = repository.create(
        name="Rahul Patel",
        email="rahul@example.com",
        password_hash="hashed-value",
    )

    found = repository.get_by_id(created.id)

    assert found is not None
    assert found.email == "rahul@example.com"


def test_get_by_id_returns_none_when_missing(db_session):
    repository = UserRepository(db_session)

    assert repository.get_by_id(2_000_000_000) is None