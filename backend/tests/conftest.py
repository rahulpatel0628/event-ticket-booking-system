import os
import uuid
from pathlib import Path

import pytest
from dotenv import dotenv_values
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

PASSWORD = "StrongPass123"
TEST_DB_NAME = "event_booking_test"
BACKEND_DIR = Path(__file__).resolve().parents[1]


def _configure_test_database() -> None:
    raw_url = os.environ.get("DATABASE_URL") or dotenv_values(BACKEND_DIR / ".env")["DATABASE_URL"]
    test_url = make_url(raw_url).set(database=TEST_DB_NAME)

    admin_url = test_url.set(database="postgres")
    admin_engine = create_engine(admin_url, isolation_level="AUTOCOMMIT")
    with admin_engine.connect() as connection:
        exists = connection.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :name"),
            {"name": TEST_DB_NAME},
        )
        if not exists:
            connection.execute(text(f'CREATE DATABASE "{TEST_DB_NAME}"'))
    admin_engine.dispose()

    os.environ["DATABASE_URL"] = test_url.render_as_string(hide_password=False)


# Must run before any module imports app.core.config.
_configure_test_database()


@pytest.fixture(scope="session", autouse=True)
def _create_tables():
    from app.db.base import Base
    from app.db.session import engine
    import app.models  # noqa: F401  (registers models on Base.metadata)

    assert engine.url.database == TEST_DB_NAME
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield


@pytest.fixture
def db_session(_create_tables):
    from sqlalchemy.orm import Session

    from app.db.session import engine

    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture(scope="session")
def client() -> TestClient:
    from app.main import app

    return TestClient(app)


@pytest.fixture
def password() -> str:
    return PASSWORD


@pytest.fixture
def unique_email() -> str:
    return f"user-{uuid.uuid4().hex[:8]}@example.com"


@pytest.fixture
def register_user(client, password):
    def _register(email: str, name: str = "Rahul Patel") -> None:
        response = client.post(
            "/api/auth/register",
            json={"name": name, "email": email, "password": password},
        )
        assert response.status_code == 201

    return _register


@pytest.fixture
def auth_headers(client, register_user, password):
    def _headers(email: str) -> dict:
        register_user(email)
        login = client.post(
            "/api/auth/login", json={"email": email, "password": password}
        )
        assert login.status_code == 200
        return {"Authorization": f"Bearer {login.json()['access_token']}"}

    return _headers


@pytest.fixture
def unique_code() -> str:
    return f"EVT-{uuid.uuid4().hex[:10].upper()}"


@pytest.fixture
def admin_headers(auth_headers) -> dict:
    from sqlalchemy import update

    from app.db.session import SessionLocal
    from app.models.user import User

    email = f"admin-{uuid.uuid4().hex[:8]}@example.com"
    headers = auth_headers(email)

    with SessionLocal() as session:
        session.execute(update(User).where(User.email == email).values(role="admin"))
        session.commit()

    return headers