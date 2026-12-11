import pytest
from sqlalchemy.exc import IntegrityError

from app.models.user import User


def test_user_is_saved_with_defaults(db_session):
    user = User(
        name="Rahul Patel",
        email="rahul@example.com",
        password_hash="not-a-real-hash",
    )

    db_session.add(user)
    db_session.flush()
    db_session.expire_all()

    loaded = db_session.get(User, user.id)
    assert loaded is not None
    assert loaded.email == "rahul@example.com"
    assert loaded.role == "user"
    assert loaded.created_at is not None


def test_duplicate_email_is_rejected_by_database(db_session):
    db_session.add(User(name="A", email="same@example.com", password_hash="x"))
    db_session.flush()

    db_session.add(User(name="B", email="same@example.com", password_hash="y"))

    with pytest.raises(IntegrityError):
        db_session.flush()